import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str], cwd: Path | None = None, env: dict | None = None) -> int:
    print(f"[PIPELINE] $ {' '.join(cmd)}")
    proc_env = os.environ.copy()
    if env:
        proc_env.update(env)
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=proc_env)
    return proc.returncode


def main():
    parser = argparse.ArgumentParser(description="Orquestrador local: SAST (semgrep preferencial) + IA (local opcional) + STRIDE (local) + RelatÃ³rio")
    parser.add_argument("--target", default="data/juice-shop-source", help="DiretÃ³rio alvo para anÃ¡lise")
    parser.add_argument("--outdir", default="runs", help="DiretÃ³rio de saÃ­das por execuÃ§Ã£o")
    parser.add_argument("--llm-model", default=None, help="Model id HuggingFace para LLM local (ex.: microsoft/phi-3.5-mini-instruct)")
    parser.add_argument("--llm-batch-size", type=int, default=8, help="EvidÃªncias por chamada ao LLM")
    parser.add_argument("--llm-max-new-tokens", type=int, default=256, help="Tokens de saÃ­da do LLM")
    parser.add_argument("--llm-device", choices=["auto", "cpu"], default="auto", help="ForÃ§ar CPU se faltar VRAM")
    parser.add_argument("--llm-dtype", choices=["auto", "float16", "bfloat16", "float32"], default="auto", help="PrecisÃ£o do LLM")
    parser.add_argument("--llm-limit", type=int, default=200, help="Limita evidÃªncias enviadas ao LLM")
    parser.add_argument("--llm-backend", choices=["transformers", "ollama"], default="ollama", help="Backend do revisor LLM")
    parser.add_argument("--ollama-url", default="http://localhost:11434", help="URL do servidor Ollama (se backend=ollama)")
    parser.add_argument("--semgrep-config", default="auto", help="Config do Semgrep (ex.: auto ou caminho para regras locais)")
    args = parser.parse_args()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_out = Path(args.outdir)
    run_dir = base_out / ts
    ensure_dir(run_dir)

    target = Path(args.target)
    if not target.exists():
        print(f"[PIPELINE] ERRO: alvo nÃ£o encontrado: {target}")
        sys.exit(1)

    # 1) Scanner: Semgrep preferencial, fallback regex
    t0 = time.time()
    facts_path = run_dir / "fatos.json"
    raw_count = 0

    def _normalize_semgrep_to_facts(semgrep_json: Path) -> list[dict]:
        try:
            data = json.loads(semgrep_json.read_text(encoding="utf-8"))
        except Exception:
            return []
        findings = []
        for r in data.get("results", []):
            file = r.get("path")
            start = r.get("start") or {}
            line = start.get("line") or 1
            rule_id = r.get("check_id") or "semgrep"
            msg = (r.get("extra", {}) or {}).get("message") or (r.get("extra", {}) or {}).get("lines", "")
            findings.append({"key": f"semgrep:{rule_id}", "file": file, "line": line, "text": msg})
        return findings

    # Tenta semgrep
    semgrep_json = run_dir / "semgrep.json"
    used_scanner = "regex"
    rc = run(["semgrep", "--version"], env={"PYTHONUTF8": "1"})  # detecta presenÃ§a e forÃ§a UTF-8
    if rc == 0:
        cmd = [
            "semgrep",
            "--config",
            args.semgrep_config,
            "--json",
            "-o",
            str(semgrep_json),
            str(target),
        ]
        # ForÃ§a UTF-8 na execuÃ§Ã£o para evitar UnicodeEncodeError no Windows
        rc2 = run(cmd, env={"PYTHONUTF8": "1"})
        if rc2 == 0 and semgrep_json.exists():
            semgrep_findings = _normalize_semgrep_to_facts(semgrep_json)
            report = {"scanner": "semgrep", "security_evidence": semgrep_findings}
            facts_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
            raw_count = len(semgrep_findings)
            used_scanner = "semgrep"
        else:
            print("[PIPELINE] Semgrep falhou, usando scanner regex.")
    if not facts_path.exists():
        rc3 = run([sys.executable, "scanner.py", str(target), "--output", str(facts_path)])
        if rc3 != 0:
            print("[PIPELINE] Scanner retornou erro; abortando.")
            sys.exit(rc3)
        try:
            raw_count = len(json.loads(facts_path.read_text(encoding="utf-8")).get("security_evidence", []))
        except Exception:
            raw_count = 0

    # 2) RevisÃ£o por IA local
# filtered_codebert disabled
# removed CodeBERT reviewer
    
    filtered_llm = run_dir / "fatos_filtrados_llm.json"
    if args.llm_model:
        cmd_llm = [
            sys.executable,
            "llm_reviewer.py",
            str(facts_path),
            "--model",
            args.llm_model,
            "--filtered-facts",
            str(filtered_llm),
            "--batch-size",
            str(args.llm_batch_size),
            "--max-new-tokens",
            str(args.llm_max_new_tokens),
            "--limit",
            str(args.llm_limit),
        ]
        if args.llm_backend == "transformers":
            cmd_llm += ["--device", args.llm_device, "--dtype", args.llm_dtype]
        else:
            cmd_llm += ["--backend", "ollama", "--ollama-url", args.ollama_url]
        _ = run(cmd_llm)

    # Prioridade: LLM > raw
    use_facts = filtered_llm if filtered_llm.exists() else facts_path

    def _count(path: Path) -> int:
        try:
            return len(json.loads(path.read_text(encoding="utf-8")).get("security_evidence", []))
        except Exception:
            return 0

    llm_count = _count(filtered_llm) if filtered_llm.exists() else None
    cb_count = None
    t1 = time.time()

    # 3) Analisador STRIDE local
    md_report = run_dir / "REPORT.md"
    json_report = run_dir / "analysis.json"
    metrics_path = run_dir / "metrics.json"
    # Category breakdowns for reduction by category
    def _categorize(key: str, text: str) -> str:
        s = ((key or "") + " " + (text or "")).lower()
        if "sequelize" in s or "sql" in s:
            return "SQL injection"
        if "xss" in s or "innerhtml" in s or "document.write" in s or "outerhtml" in s:
            return "XSS"
        if "prototype" in s and "pollution" in s:
            return "Prototype pollution"
        if "csrf" in s:
            return "CSRF"
        if "ssrf" in s:
            return "SSRF"
        if "cors" in s:
            return "CORS"
        if "jwt" in s:
            return "JWT"
        if "secret" in s or "token" in s:
            return "Secrets"
        return "Other"

    def _cat_counts(fpath: Path) -> dict:
        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
            items = data.get("security_evidence", [])
        except Exception:
            items = []
        out = {}
        for it in items:
            cat = _categorize(str(it.get("key")), str(it.get("text")))
            out[cat] = out.get(cat, 0) + 1
        return out

    categories = {
        "raw": _cat_counts(facts_path),
        "llm": _cat_counts(filtered_llm) if filtered_llm.exists() else {},
    }

    metrics = {
        "scanner": used_scanner,
        "counts": {
            "raw": raw_count,
            "llm": llm_count,
            "codebert": cb_count,
        },
        "categories": categories,
        "timings_sec": {
            "total": round(t1 - t0, 3),
        },
        "llm": {
            "model": args.llm_model,
            "backend": args.llm_backend,
            "batch_size": args.llm_batch_size,
            "limit": args.llm_limit,
        },
    }
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    rc = run([sys.executable, "local_stride_report.py", "--root", str(target), "--facts", str(use_facts), "--out", str(md_report), "--json", str(json_report), "--metrics", str(metrics_path)])
    if rc != 0:
        print("[PIPELINE] Analisador STRIDE retornou erro; abortando.")
        sys.exit(rc)

    # 3) Metadados e Ã­ndice
    metadata = {
        "timestamp": ts,
        "target": str(target),
        "facts": str(facts_path),
        "facts_filtered_codebert": None,
        "facts_filtered_llm": str(filtered_llm) if filtered_llm.exists() else None,
        "report_md": str(md_report),
        "report_json": str(json_report),
        "metrics": str(metrics_path),
    }
    (run_dir / "meta.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    ensure_dir(base_out)
    index_path = base_out / "index.json"
    try:
        idx = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception:
        idx = {"runs": []}
    idx["runs"].append(metadata)
    index_path.write_text(json.dumps(idx, indent=2, ensure_ascii=False), encoding="utf-8")

    print("[PIPELINE] ConcluÃ­do.")
    print(f"[PIPELINE] Artefatos: {run_dir}")


if __name__ == "__main__":
    main()

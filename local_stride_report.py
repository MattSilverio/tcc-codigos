from __future__ import annotations
import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


# ------------------------------- MODELOS ----------------------------------------

@dataclass
class Endpoint:
    method: str
    path: str
    file: str
    framework: Optional[str] = None
    language: Optional[str] = None


@dataclass
class ArchGuess:
    is_microservices: bool
    is_monolith: bool
    drivers: List[str]
    data_stores: List[str]
    infra_signals: List[str]


@dataclass
class Evidence:
    key: str
    file: str
    line: int
    text: str


# ------------------------------- UTIL -------------------------------------------

FILE_SKIP_PAT = re.compile(r"\.(min|lock|svg|png|jpg|jpeg|gif|pdf|ico|wasm|class|jar|zip|tar|gz|7z)$", re.I)
DIR_SKIP = {"node_modules", "dist", "build", "out", "coverage", "__pycache__", ".git", ".venv", "venv"}
NAME_SKIP_PAT = re.compile(r"(\.spec\.|\.test\.|\.mock\.|\.snap\.|\.d\.ts$)", re.I)


def iter_code_files(root: Path, max_files: int = 15000, max_size_kb: int = 8192) -> Iterable[Path]:
    count = 0
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if FILE_SKIP_PAT.search(p.name) or NAME_SKIP_PAT.search(p.name):
            continue
        if any(d in DIR_SKIP for d in p.parts):
            continue
        try:
            if p.stat().st_size / 1024 > max_size_kb:
                continue
        except Exception:
            continue
        if (
            p.suffix.lower() in {".py", ".js", ".ts", ".tsx"}
            or p.name in {"package.json", "docker-compose.yml", "docker-compose.yaml", "Dockerfile"}
        ):
            yield p
            count += 1
            if count >= max_files:
                return


def m_escape(s: str) -> str:
    if s is None:
        return ""
    return (
        s.replace("\\", "\\\\")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', '\\"')
        .replace("|", "\\|")
    )


# --------------------------- DETECÇÃO DE ROTAS ----------------------------------

EXPRESS_ROUTE = re.compile(r"\b(?:app|router)\.(get|post|put|delete|patch|options|head)\(\s*['\"]([^'\"]+)", re.I)
NEST_CONTROLLER = re.compile(r"@Controller\(\s*['\"]?([^'\"\)]*)['\"]?\s*\)", re.I)
NEST_METHOD = re.compile(r"@(Get|Post|Put|Delete|Patch|Options|Head)\(\s*['\"]?([^'\"\)]*)['\"]?\s*\)", re.I)


def extract_endpoints_for_file(p: Path, text: str) -> List[Endpoint]:
    out: List[Endpoint] = []
    # Express/Router
    for m in EXPRESS_ROUTE.finditer(text):
        out.append(Endpoint(m.group(1).upper(), m.group(2), str(p), framework="express", language="ts/js"))
    # NestJS
    ctl_base = ""
    mctl = NEST_CONTROLLER.search(text)
    if mctl:
        ctl_base = mctl.group(1).strip()
    for m in NEST_METHOD.finditer(text):
        method = m.group(1).upper()
        mpath = (m.group(2) or "").strip()
        pieces = []
        if ctl_base:
            pieces.append(ctl_base.strip("/"))
        if mpath:
            pieces.append(mpath.strip("/"))
        full = "/" + "/".join([px for px in pieces if px])
        if full == "/":
            full = "/" + (ctl_base.strip("/") if ctl_base else "")
        out.append(Endpoint(method, full or "/", str(p), framework="nestjs", language="ts"))
    return out


# --------------------- HEURÍSTICAS DE SEGURANÇA + STRIDE ------------------------

SECRET_PAT = re.compile(r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"\n]{8,}['\"]")
CORS_STAR = re.compile(r"(Access-Control-Allow-Origin|\bcors\().*[\*]", re.I)


def extract_security_and_stride(texts: Dict[Path, str]) -> Tuple[Dict[str, List[str]], List[Evidence]]:
    stride_msgs = {"S": [], "T": [], "R": [], "I": [], "D": [], "E": []}
    evidence: List[Evidence] = []

    def add_ev(key: str, p: Path, idx: int, line: str):
        snippet = (line or "").strip()
        if len(snippet) > 160:
            snippet = snippet[:157] + "..."
        evidence.append(Evidence(key=key, file=str(p), line=idx + 1, text=snippet))

    for p, t in texts.items():
        for idx, line in enumerate(t.splitlines()):
            if CORS_STAR.search(line):
                add_ev("cors_overly_permissive", p, idx, line)
            if SECRET_PAT.search(line):
                add_ev("secret", p, idx, line)
            if re.search(r"\bjwt\b", line, re.I):
                add_ev("jwt_usage", p, idx, line)
            if re.search(r"innerHTML\s*=|dangerouslySetInnerHTML|\.html\(.+\)", line):
                add_ev("xss_raw_html", p, idx, line)
            if re.search(r"(SELECT|INSERT|UPDATE|DELETE).*(\+|\$\{)", line, re.I):
                add_ev("sql_injection", p, idx, line)

    # STRIDE msgs a partir de evidências
    if any(ev.key == "cors_overly_permissive" for ev in evidence):
        stride_msgs["I"].append("CORS permissivo ('*')")
    if any(ev.key == "secret" for ev in evidence):
        stride_msgs["I"].append("Segredos em código")
    if any(ev.key == "xss_raw_html" for ev in evidence):
        stride_msgs["I"].append("XSS via HTML cru/innerHTML")
    if any(ev.key == "sql_injection" for ev in evidence):
        stride_msgs["T"].append("Possível SQL Injection")

    return stride_msgs, evidence


# --------------------------- ARQUITETURA -----------------------------------------

def guess_arch(files: List[Path], texts: Dict[Path, str]) -> ArchGuess:
    bigtxt = " ".join(texts.values()).lower()
    drivers = []
    if "express" in bigtxt or "app.listen(" in bigtxt:
        drivers.append("express")
    if "nestjs" in bigtxt or "@nestjs/common" in bigtxt:
        drivers.append("nestjs")
    if "fastify" in bigtxt:
        drivers.append("fastify")

    docker_compose = any(p.name in {"docker-compose.yml", "docker-compose.yaml"} for p in files)
    dockerfiles = [p for p in files if p.name == "Dockerfile"]
    is_micro = (1 if docker_compose else 0) + (1 if len(dockerfiles) >= 2 else 0) >= 2
    is_monolith = not is_micro

    data_stores = [k for k in ["postgres", "mysql", "mongodb", "redis"] if k in bigtxt]
    infra = ["docker-compose"] if docker_compose else []

    return ArchGuess(
        is_microservices=is_micro,
        is_monolith=is_monolith,
        drivers=sorted(set(drivers)),
        data_stores=sorted(set(data_stores)),
        infra_signals=infra,
    )


# --------------------------- RENDER MARKDOWN -------------------------------------

def mermaid_flow(endpoints: List[Endpoint], arch: ArchGuess) -> str:
    return ""

def mermaid_sequence(endpoints: List[Endpoint]) -> str:
    return ""

def generate_markdown(
    root: Path,
    endpoints: List[Endpoint],
    arch: ArchGuess,
    stride: Dict[str, List[str]],
    evidence: List[Evidence],
    metrics: Dict | None = None,
) -> str:
    md: List[str] = []
    md.append(f"# Analise de Repositorio – {root}")
    md.append("## Resumo Arquitetural")
    md.append(f"- Arquitetura: {'microservicos' if arch.is_microservices else 'monolito'}")
    if arch.drivers:
        md.append("- Frameworks: " + ", ".join(arch.drivers))
    if arch.data_stores:
        md.append("- Bancos de dados: " + ", ".join(arch.data_stores))
    if arch.infra_signals:
        md.append("- Infraestrutura: " + ", ".join(arch.infra_signals))

    if endpoints:
        md.append("\n## Endpoints Detectados")
        md.append("| Metodo | Path | Arquivo |")
        md.append("|--------|------|---------|")
        for e in sorted(endpoints, key=lambda x: (x.path, x.method)):
            md.append(f"| {e.method} | {e.path} | {Path(e.file).name} |")

    md.append("\n## Seguranca e STRIDE")
    md.append("| Categoria | Observação |")
    md.append("|:--------- |:----------|")
    label = {
        "S": "Spoofing",
        "T": "Tampering",
        "R": "Repudiation",
        "I": "Information Disclosure",
        "D": "Denial of Service",
        "E": "Elevation of Privilege",
    }
    for k in ["S", "T", "R", "I", "D", "E"]:
        items = stride.get(k) or []
        if not items:
            md.append(f"| {label[k]} | (sem achados) |")
        else:
            for msg in items:
                safe_msg = msg.replace("|", "\\|")
                md.append(f"| {label[k]} | {safe_msg} |")

    if evidence:
        md.append("\n### Evidencias")
        md.append("| Tipo | Arquivo:linha | Trecho |")
        md.append("|------|---------------|--------|")
        for ev in evidence[:200]:
            snippet = (ev.text or "").strip()
            if len(snippet) > 90:
                snippet = snippet[:87] + "..."
            # Escapa pipes para a tabela e normaliza aspas duplas (evita explosão de string)
            safe_snippet = snippet.replace("|", "\\|").replace('"', "'")
            md.append(f"| {ev.key} | {Path(ev.file).name}:{ev.line} | {safe_snippet} |")

    if metrics:
        md.append("\n## Reducao de FP")
        counts = (metrics.get("counts") or {})
        raw = counts.get("raw")
        llm = counts.get("llm")
        cb = counts.get("codebert")
        md.append("| Estagio | Evidencias | Reducao vs Raw |")
        md.append("|:------- | ---------:| --------------:|")
        if raw is not None:
            md.append(f"| Bruto (scanner) | {raw} | - |")
        if llm is not None and raw is not None:
            red = f"{(1 - (llm / raw)) * 100:.1f}%" if raw else "-"
            md.append(f"| Após LLM | {llm} | {red} |")
        if cb is not None and raw is not None:
            red = f"{(1 - (cb / raw)) * 100:.1f}%" if raw else "-"
            md.append(f"| Após CodeBERT | {cb} | {red} |")

    return "\n".join(md)


def load_repo_texts(path: str, max_files: int = 15000, max_size_kb: int = 8192) -> Tuple[Path, List[Path], Dict[Path, str]]:
    root = Path(path).resolve()
    files = list(iter_code_files(root, max_files=max_files, max_size_kb=max_size_kb))
    texts: Dict[Path, str] = {}
    for p in files:
        try:
            texts[p] = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
    return root, files, texts


def from_scanner_facts(facts_path: Optional[Path]) -> List[Evidence]:
    if not facts_path or not facts_path.exists():
        return []
    try:
        data = json.loads(facts_path.read_text(encoding="utf-8"))
    except Exception:
        return []
    items: List[Evidence] = []
    for ev in data.get("security_evidence", []):
        items.append(
            Evidence(
                key=str(ev.get("key")),
                file=str(ev.get("file")),
                line=int(ev.get("line", 0)),
                text=str(ev.get("text", "")),
            )
        )
    # Filtro simples: ignorar arquivos de teste/mocks
    filtered = []
    for ev in items:
        name = Path(ev.file).name.lower()
        if NAME_SKIP_PAT.search(name) or any(part in {"__tests__", "tests", "spec", "mocks"} for part in Path(ev.file).parts):
            continue
        filtered.append(ev)
    # Deduplicar
    seen = set()
    uniq: List[Evidence] = []
    for ev in filtered:
        k = (ev.key, ev.file, ev.line, ev.text[:60])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(ev)
    return uniq


def main():
    parser = argparse.ArgumentParser(description="Analisador local STRIDE + arquitetura (sem LLM)")
    parser.add_argument("--root", default=".", help="Diretório a analisar")
    parser.add_argument("--facts", default=None, help="Opcional: fatos do scanner (fatos.json)")
    parser.add_argument("--out", default="REPORT.md", help="Saída Markdown")
    parser.add_argument("--json", dest="json_out", default="analysis.json", help="Saída JSON")
    parser.add_argument("--metrics", default=None, help="Caminho de um metrics.json opcional")
    args = parser.parse_args()

    root, files, texts = load_repo_texts(args.root)

    endpoints: List[Endpoint] = []
    for p in files:
        t = texts.get(p)
        if t:
            endpoints.extend(extract_endpoints_for_file(p, t))

    arch = guess_arch(files, texts)
    stride, ev_auto = extract_security_and_stride(texts)
    ev_from_facts = from_scanner_facts(Path(args.facts)) if args.facts else []

    # Consolidar
    all_ev = ev_auto + ev_from_facts
    seen = set()
    uniq: List[Evidence] = []
    for ev in all_ev:
        k = (ev.key, ev.file, ev.line, ev.text[:60])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(ev)

    # Carregar métricas se fornecidas
    metrics = None
    if args.metrics:
        try:
            metrics = json.loads(Path(args.metrics).read_text(encoding="utf-8"))
        except Exception:
            metrics = None

    md = generate_markdown(root, endpoints, arch, stride, uniq, metrics)
    Path(args.out).write_text(md, encoding="utf-8")

    out = {
        "root": str(root),
        "endpoints": [asdict(e) for e in endpoints],
        "arch": asdict(arch),
        "stride": stride,
        "security_evidence": [asdict(e) for e in uniq],
    }
    Path(args.json_out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[LOCAL-STRIDE] Markdown: {args.out}")
    print(f"[LOCAL-STRIDE] JSON: {args.json_out}")


if __name__ == "__main__":
    main()

import argparse
import json
import re
from pathlib import Path
from typing import List, Dict, Any


def try_import_transformers():
    try:
        from transformers import pipeline  # type: ignore
        import torch  # noqa: F401
        return pipeline
    except Exception:
        return None


def extract_json_from_text(text: str) -> Dict[str, Any]:
    # Captura o primeiro bloco {...} (tolerante)
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        raise ValueError("Nenhum JSON encontrado na saída do LLM.")
    return json.loads(m.group(0))

def repair_json_text(text: str) -> Dict[str, Any]:
    # Remove code fences and try to extract JSON block
    cleaned = text.strip()
    cleaned = cleaned.replace('```json', '```').replace('```JSON', '```')
    if cleaned.startswith('```') and cleaned.endswith('```'):
        cleaned = cleaned[3:-3].strip()
    # Take substring between first { and last }
    start = cleaned.find('{')
    end = cleaned.rfind('}')
    if start != -1 and end != -1 and end > start:
        candidate = cleaned[start:end+1]
    else:
        candidate = cleaned
    # Remove trailing commas before } or ]
    candidate = re.sub(r",\s*(}\s*)", r"\1", candidate)
    candidate = re.sub(r",\s*(]\s*)", r"\1", candidate)
    return json.loads(candidate)


def batch(items: List[Any], size: int) -> List[List[Any]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def build_messages(evidence_batch: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    # System + user messages (harmonizado para chat template do Transformers)
    system = (
        "Você é um Analista de AppSec sênior. Revise evidências de um SAST e classifique cada item "
        "em 'Risco Provável' ou 'Provável Falso Positivo'. Foque no contexto do arquivo/linha. "
        "Saída obrigatória: um único objeto JSON com a chave 'reviewed_findings' contendo uma lista, "
        "cada item com: classification, justification (curta), evidence (o objeto original). Responda apenas JSON."
    )
    user = {
        "evidence": evidence_batch,
        "schema": {
            "reviewed_findings": [
                {
                    "classification": "Risco Provável | Provável Falso Positivo",
                    "justification": "string",
                    "evidence": {},
                }
            ]
        },
    }
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps(user, ensure_ascii=False, indent=2)},
    ]


def run_llm_review(
    model_id: str,
    evidence: List[Dict[str, Any]],
    max_new_tokens: int = 512,
    batch_size: int = 8,
    device: str = "auto",
    dtype: str = "auto",
    backend: str = "transformers",
    ollama_url: str = "http://localhost:11434",
) -> Dict[str, Any]:
    if backend == "transformers":
        hf_pipeline = try_import_transformers()
        if hf_pipeline is None:
            raise RuntimeError("Transformers/torch ausentes. Instale: pip install -U transformers torch")

        import torch

        kwargs = {}
        if dtype != "auto":
            dmap = {"float16": torch.float16, "bfloat16": torch.bfloat16, "float32": torch.float32}
            kwargs["torch_dtype"] = dmap.get(dtype, torch.float16)
        else:
            kwargs["torch_dtype"] = "auto"

        if device == "cpu":
            kwargs["device_map"] = {"": "cpu"}
        else:
            kwargs["device_map"] = "auto"

        gen = hf_pipeline(
            "text-generation",
            model=model_id,
            **kwargs,
        )
    else:
        import requests
        gen = None  # not used; we will call Ollama HTTP API per-batch

    reviewed_all: List[Dict[str, Any]] = []
    def process_chunk(chunk: List[Dict[str, Any]], bs: int) -> List[Dict[str, Any]]:
        messages = build_messages(chunk)
        if backend == "transformers":
            outputs = gen(messages, max_new_tokens=max_new_tokens, do_sample=False)
            # Compat com outputs do chat template
            if isinstance(outputs, list) and outputs and isinstance(outputs[0], dict):
                try:
                    last_turn = outputs[0]["generated_text"][-1]
                    text = last_turn.get("content") if isinstance(last_turn, dict) else str(last_turn)
                except Exception:
                    text = str(outputs)
            else:
                text = str(outputs)
        else:
            # Ollama chat API
            payload = {
                "model": model_id,
                "messages": messages,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
            }
            try:
                resp = requests.post(f"{ollama_url.rstrip('/')}/api/chat", json=payload, timeout=180)
                resp.raise_for_status()
                data_resp = resp.json()
                text = data_resp.get("message", {}).get("content", "") or data_resp.get("response", "")
            except Exception as e:
                # On timeout or error, try splitting chunk if larger than 1
                if bs > 1:
                    mid = len(chunk)//2
                    return process_chunk(chunk[:mid], max(1, bs//2)) + process_chunk(chunk[mid:], max(1, bs//2))
                raise RuntimeError(f"Falha na chamada Ollama: {e}")

        # Robust JSON parsing with repair
        try:
            data = extract_json_from_text(text)
        except Exception:
            data = repair_json_text(text)
        r = data.get("reviewed_findings") or []
        if not isinstance(r, list):
            raise ValueError("Campo 'reviewed_findings' ausente ou inválido no JSON do LLM.")
        return r

    for chunk in batch(evidence, batch_size):
        try:
            rlist = process_chunk(chunk, batch_size)
            reviewed_all.extend(rlist)
        except Exception:
            # Fallback: keep all in this chunk as risks if parsing failed repeatedly
            for ev in chunk:
                reviewed_all.append({
                    "classification": "Risco Provável",
                    "justification": "fallback after parse/timeout",
                    "evidence": ev,
                })

    return {"reviewed_findings": reviewed_all}


def main():
    ap = argparse.ArgumentParser(description="Revisão por LLM local (Transformers) para filtrar falsos positivos")
    ap.add_argument("facts", help="Arquivo fatos.json do scanner")
    ap.add_argument("--model", dest="model_id", default="openai/gpt-oss-20b", help="Model id (ex.: openai/gpt-oss-20b)")
    ap.add_argument("--threshold", type=float, default=0.0, help="(Opcional) não aplicado diretamente, mantido p/ compatibilidade")
    ap.add_argument("--out", default=None, help="Saída do review (JSON). Padrão: <facts_dir>/ai_review_llm.json")
    ap.add_argument("--filtered-facts", default=None, help="Opcional: escreve fatos filtrados pelo LLM")
    ap.add_argument("--batch-size", type=int, default=8, help="Evidências por chamada ao modelo")
    ap.add_argument("--max-new-tokens", type=int, default=256, help="Limite de tokens gerados por resposta")
    ap.add_argument("--device", choices=["auto", "cpu"], default="auto", help="Forçar CPU se faltar VRAM (transformers)")
    ap.add_argument("--dtype", choices=["auto", "float16", "bfloat16", "float32"], default="auto", help="Precisão para carregar o modelo (transformers)")
    ap.add_argument("--backend", choices=["transformers", "ollama"], default="transformers", help="Backend de inferência")
    ap.add_argument("--ollama-url", default="http://localhost:11434", help="URL do servidor Ollama se backend=ollama")
    ap.add_argument("--limit", type=int, default=200, help="Limite de evidências revisadas (controle de custo/desempenho)")
    args = ap.parse_args()

    facts_path = Path(args.facts)
    if not facts_path.exists():
        print(f"[LLM] Fatos não encontrados: {facts_path}")
        return 1

    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    evidence = facts.get("security_evidence", [])
    if args.limit:
        evidence = evidence[: args.limit]
    out_dir = facts_path.parent
    review_out = Path(args.out) if args.out else out_dir / "ai_review_llm.json"
    filtered_out = Path(args.filtered_facts) if args.filtered_facts else (out_dir / "fatos_filtrados_llm.json")

    try:
        reviewed = run_llm_review(
            args.model_id,
            evidence,
            max_new_tokens=args.max_new_tokens,
            batch_size=args.batch_size,
            device=args.device,
            dtype=args.dtype,
            backend=args.backend,
            ollama_url=args.ollama_url,
        )
    except Exception as e:
        print(f"[LLM] Erro na inferência: {e}")
        # Fallback: salva review vazio e não filtra
        reviewed = {"reviewed_findings": []}

    # Normaliza e filtra
    keep: List[Dict[str, Any]] = []
    out_items: List[Dict[str, Any]] = []
    for item in reviewed.get("reviewed_findings", []):
        cls = str(item.get("classification", "")).strip().lower()
        ev = item.get("evidence") or {}
        out_items.append(item)
        if "risco provável" in cls or "risco provavel" in cls or cls == "risco":
            keep.append(ev)

    review_doc = {
        "model": args.model_id,
        "used_llm": True,
        "reviewed_findings": out_items,
    }
    review_out.write_text(json.dumps(review_doc, indent=2, ensure_ascii=False), encoding="utf-8")

    filtered = {"scanner": facts.get("scanner", "regex"), "security_evidence": keep if keep else evidence}
    filtered_out.write_text(json.dumps(filtered, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[LLM] Review salvo: {review_out}")
    print(f"[LLM] Fatos filtrados: {filtered_out} ({len(keep) if keep else len(evidence)}/{len(evidence)} mantidos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

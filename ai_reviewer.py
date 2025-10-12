import argparse
import json
from pathlib import Path


def try_import_transformers():
    try:
        import torch  # noqa: F401
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        return AutoModelForSequenceClassification, AutoTokenizer
    except Exception:
        return None, None


def load_model(model_dir: Path):
    AutoModelForSequenceClassification, AutoTokenizer = try_import_transformers()
    if AutoModelForSequenceClassification is None:
        print("[AI] Transformers/torch não disponíveis. Pulando revisão por IA.")
        return None, None
    if not model_dir.exists():
        print(f"[AI] Modelo não encontrado em {model_dir}. Pulando revisão por IA.")
        return None, None
    try:
        tok = AutoTokenizer.from_pretrained(str(model_dir))
        mdl = AutoModelForSequenceClassification.from_pretrained(str(model_dir))
        mdl.eval()
        return tok, mdl
    except Exception as e:
        print(f"[AI] Falha ao carregar modelo local: {e}. Pulando IA.")
        return None, None


def read_context(ev: dict, window: int = 3) -> str:
    try:
        p = Path(ev.get("file", ""))
        if not p.exists():
            return ev.get("text", "")
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        ln = int(ev.get("line", 1))
        a = max(1, ln - window)
        b = min(len(lines), ln + window)
        ctx = "\n".join(lines[a - 1 : b])
        return f"FILE: {p}\nLINE: {ln}\nSNIPPET:\n{ctx}"
    except Exception:
        return ev.get("text", "")


def score_batch(tokenizer, model, texts: list[str], max_len: int = 256, batch_size: int = 32) -> list[float]:
    import torch

    scores: list[float] = []
    for i in range(0, len(texts), batch_size):
        chunk = texts[i : i + batch_size]
        enc = tokenizer(
            chunk,
            truncation=True,
            padding=True,
            max_length=max_len,
            return_tensors="pt",
        )
        with torch.no_grad():
            out = model(**enc)
            logits = out.logits
            if logits.shape[-1] == 1:
                probs = torch.sigmoid(logits.squeeze(-1))
            else:
                probs = torch.softmax(logits, dim=-1)[:, 1]
        scores.extend(probs.detach().cpu().tolist())
    return scores


def main():
    ap = argparse.ArgumentParser(description="Revisão por IA local (CodeBERT fine-tuned) para filtrar falsos positivos")
    ap.add_argument("facts", help="Arquivo fatos.json do scanner")
    ap.add_argument("--model-dir", default="models/codebert_vulnerability_detector", help="Diretório do modelo local")
    ap.add_argument("--threshold", type=float, default=0.8, help="Limite para classificar como risco (maior = mais precisão)")
    ap.add_argument("--out", default=None, help="Saída do review (JSON). Padrão: <facts_dir>/ai_review.json")
    ap.add_argument("--filtered-facts", default=None, help="Opcional: escreve fatos filtrados por IA")
    ap.add_argument("--batch-size", type=int, default=32, help="Tamanho do batch para inferência (reduza se faltar memória)")
    ap.add_argument("--limit", type=int, default=None, help="Limita a quantidade de evidências analisadas (debug)")
    args = ap.parse_args()

    facts_path = Path(args.facts)
    if not facts_path.exists():
        print(f"[AI] Fatos não encontrados: {facts_path}")
        return 0

    try:
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[AI] Falha ao ler fatos: {e}")
        return 0

    evidence = facts.get("security_evidence", [])
    if args.limit:
        evidence = evidence[: args.limit]
    out_dir = facts_path.parent
    review_out = Path(args.out) if args.out else out_dir / "ai_review.json"
    filtered_out = Path(args.filtered_facts) if args.filtered_facts else None

    tok, mdl = load_model(Path(args.model_dir))
    if tok is None or mdl is None:
        # Sem IA: salva review trivial e copia fatos se solicitado
        review = {
            "used_ai": False,
            "note": "Transformers/torch ausentes ou modelo não encontrado. Pass-through.",
            "threshold": args.threshold,
            "reviewed": [
                {"classification": "Indefinido", "score": None, "evidence": ev} for ev in evidence
            ],
        }
        review_out.write_text(json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8")
        if filtered_out:
            filtered = {"scanner": facts.get("scanner", "regex"), "security_evidence": evidence}
            filtered_out.write_text(json.dumps(filtered, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[AI] Review salvo (sem IA): {review_out}")
        return 0

    # IA disponível: pontuar contexto
    texts = [read_context(ev) for ev in evidence]
    scores = score_batch(tok, mdl, texts, batch_size=args.batch_size)
    reviewed = []
    filtered = []
    for ev, s in zip(evidence, scores):
        cls = "Risco Provável" if s >= args.threshold else "Provável Falso Positivo"
        reviewed.append({"classification": cls, "score": round(float(s), 4), "evidence": ev})
        if cls == "Risco Provável":
            filtered.append(ev)

    review = {"used_ai": True, "model_dir": args.model_dir, "threshold": args.threshold, "reviewed": reviewed}
    review_out.write_text(json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8")

    if filtered_out:
        out_facts = {"scanner": facts.get("scanner", "regex"), "security_evidence": filtered}
        filtered_out.write_text(json.dumps(out_facts, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[AI] Review salvo: {review_out}")
    if filtered_out:
        print(f"[AI] Fatos filtrados: {filtered_out} ({len(filtered)}/{len(evidence)} mantidos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

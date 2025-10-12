import os
import re
import json
import argparse

# --- Padrões de vulnerabilidades (regex heurísticas) ---
PATTERNS = {
    # === Injeções ===
    "sql_injection_risk": r"SELECT\s+.*(\+|\$\{)",  # SQL concatenado
    "nosql_injection": r"\{.*(\$where|\$regex|\$gt|\$lt).*:.*req\.",  # Mongo injection
    "code_injection": r"(eval|exec|Function|child_process\.exec|vm\.runIn)",  # Code injection
    "template_injection": r"(handlebars|mustache|ejs|pug|res\.render).*(req\.|user\.)",  # SSTI

    # === SSRF / Request forgery ===
    "ssrf_risk": r"(http\.get|axios\.get|fetch|request).*(req\.|user\.)",  # SSRF básico

    # === XSS ===
    "xss_risk_innerHTML": r"\.innerHTML\s*=",  # uso de innerHTML
    "xss_risk_document_write": r"document\.write\s*\(",  # document.write
    "xss_risk_jquery_html": r"\.html\s*\(",  # jQuery.html()

    # === Path Traversal / File Issues ===
    "path_traversal": r"(fs\.readFile|fs\.writeFile|path\.join).*(req\.|user\.)",
    "zip_slip": r"(adm-zip|unzipper).*extract",  # extração de arquivos sem validação
    "arbitrary_file_access": r"(fs\.readFileSync|fs\.writeFileSync).*(req\.|user\.)",

    # === Regex DoS ===
    "redos": r"new\s+RegExp\s*\(.*req\.",

    # === Criptografia / Autenticação ===
    "insecure_randomness": r"(Math\.random|crypto\.createHash\('md5'|'sha1'\)|md5\()",  # RNG fraco
    "hardcoded_secret": r"(api_key|secret|password)\s*=\s*['\"][A-Za-z0-9/+=]{8,}",  # Segredo hardcoded
    "jwt_usage": r"jwt\.(sign|verify|decode)",  # uso de JWT
    "weak_password_hash": r"(md5|sha1|bcrypt\.hashSync\(.*1\))",  # hash fraco ou bcrypt com custo baixo

    # === Web App Issues ===
    "csrf_missing": r"(express|fastify).*app\.use\(",  # se não houver csurf, levantar alerta
    "rate_limiting_missing": r"(express|fastify).*app\.use\(",  # idem (pode ser validado)
    "open_cors": r"Access-Control-Allow-Origin.*\*",  # CORS permissivo

    # === Prototype Pollution ===
    "prototype_pollution": r"(lodash\.merge|Object\.assign|JSON\.parse)\(.*req\.",

    # === Logging / Info Disclosure ===
    "sensitive_logging": r"(console\.log|logger\.).*(password|secret|token)",

    # === Redirecionamento inseguro ===
    "open_redirect": r"res\.redirect\s*\(.*req\.",

    # === Inclusão de código / scripts externos ===
    "untrusted_source_inclusion": r"<script.*src=.*http.*>",
}

# Diretórios e arquivos a ignorar para reduzir falsos positivos
DIR_SKIP = {"node_modules", "dist", "build", "out", "coverage", "__pycache__", ".git", ".venv", "venv"}
NAME_SKIP_PAT = re.compile(r"(\.min\.|\.spec\.|\.test\.|\.mock\.|\.snap\.|\.d\.ts$)", re.I)

# Compila os padrões com tolerância a erros
def _compile_patterns(raw: dict):
    compiled = []
    for key, pat in raw.items():
        try:
            compiled.append((key, re.compile(pat, re.IGNORECASE)))
        except re.error as e:
            print(f"[SCANNER] Aviso: padrão inválido '{key}': {e}")
            continue
    return compiled

COMPILED_PATTERNS = _compile_patterns(PATTERNS)

def scan_file(file_path: str):
    """
    Escaneia um arquivo em busca de padrões definidos em PATTERNS.
    Retorna lista de achados.
    """
    findings = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            for i, line in enumerate(lines, start=1):
                for key, cregex in COMPILED_PATTERNS:
                    try:
                        if cregex.search(line):
                            findings.append({
                                "key": key,
                                "file": file_path,
                                "line": i,
                                "text": line.strip()
                            })
                    except re.error:
                        # Ignora linhas problemáticas para o engine de regex
                        continue
    except Exception as e:
        print(f"[SCANNER] Erro ao ler {file_path}: {e}")
    return findings

def scan_directory(directory: str):
    """
    Escaneia recursivamente um diretório procurando vulnerabilidades.
    """
    all_findings = []
    for root, dirs, files in os.walk(directory):
        # Filtrar diretórios ruidosos
        dirs[:] = [d for d in dirs if d not in DIR_SKIP]
        for file in files:
            # Ignorar arquivos de teste/mocks/minificados
            if NAME_SKIP_PAT.search(file):
                continue
            if file.endswith((".js", ".ts", ".py", ".java", ".go")):  # linguagens alvo
                path = os.path.join(root, file)
                file_findings = scan_file(path)
                all_findings.extend(file_findings)
    return all_findings

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scanner de vulnerabilidades baseado em regex.")
    parser.add_argument("target", help="Diretório ou arquivo a ser escaneado.")
    parser.add_argument("--output", default="fatos.json", help="Arquivo de saída (JSON).")
    args = parser.parse_args()

    if os.path.isdir(args.target):
        findings = scan_directory(args.target)
    else:
        findings = scan_file(args.target)

    report = {
        "scanner": "RegexSec Scanner Turbo",
        "security_evidence": findings
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[SCANNER] Scan concluído. {len(findings)} evidências encontradas. Salvo em {args.output}")

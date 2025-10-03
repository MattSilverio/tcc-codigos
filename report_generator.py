import os
import re
import json
import argparse
import google.generativeai as genai
from dotenv import load_dotenv

# --- Helpers para lidar com respostas da IA ---
def extract_text(response):
    """
    Extrai o texto do objeto de resposta do Gemini.
    """
    if response.candidates and response.candidates[0].content.parts:
        return response.candidates[0].content.parts[0].text.strip()
    raise ValueError("Resposta da IA vazia ou malformada.")

def extract_json_from_text(text: str) -> dict:
    """
    Extrai e carrega apenas o JSON válido de uma resposta que pode conter explicações extras.
    """
    # Captura o primeiro bloco {...} válido no texto
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("Nenhum JSON encontrado na resposta da IA.")
    
    json_str = match.group(0)
    return json.loads(json_str)

def create_report_with_ai_review(input_path: str, output_path: str):
    """
    Orquestra um processo de 2 etapas com IA:
    1. A IA revisa os achados brutos para filtrar falsos positivos.
    2. A IA gera um relatório em Markdown com base nos achados validados.
    """
    # --- 1. Configuração da API do Gemini ---
    try:
        load_dotenv()
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        print("[GENERATOR] API do Gemini configurada com sucesso.")
    except Exception as e:
        print(f"[GENERATOR] ERRO: Falha ao configurar a API. Verifique a chave. Erro: {e}")
        return

    # --- 2. Carregar os Fatos Brutos do Scanner ---
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            static_analysis_data = json.load(f)
        print(f"[GENERATOR] Relatório de análise estática '{input_path}' carregado com {len(static_analysis_data['security_evidence'])} evidências.")
    except Exception as e:
        print(f"[GENERATOR] ERRO ao carregar o arquivo de fatos: {e}")
        return

    # --- 3. ETAPA DE REVISÃO PELA IA (Filtragem de Falsos Positivos) ---
    review_prompt = f"""
    **Função:** Você é um Analista de Segurança de Aplicações (AppSec) experiente e cético.
    **Tarefa:** Sua primeira tarefa é revisar uma lista de "evidências de segurança" encontradas por uma ferramenta automática. 
    A ferramenta usa regras simples e pode gerar muitos falsos positivos. 
    Você deve analisar cada evidência e decidir se ela representa um risco real ou se é provavelmente um falso positivo.

    **Lista de Evidências para Revisão:**
    ```json
    {json.dumps(static_analysis_data['security_evidence'], indent=2)}
    ```

    **Instruções:**
    1. Analise cada item. Considere o contexto, como nomes de arquivos (ex: `test`, `spec`, `mock`) e o conteúdo do código.
    2. Para cada item, classifique-o como "Risco Provável" ou "Provável Falso Positivo".
    3. Forneça uma justificativa curta para sua decisão. 
       Exemplo: uma `secret_in_code` em um arquivo de teste não é um risco de produção.

    **Formato de Saída Obrigatório (JSON):**
    Responda **apenas com um objeto JSON** contendo:
    - "reviewed_findings": lista de objetos
        - "classification": (String) "Risco Provável" ou "Provável Falso Positivo".
        - "justification": (String) Sua justificativa.
        - "evidence": (Object) O objeto de evidência original.
    """

    try:
        print("\n[GENERATOR] Iniciando Etapa 1: Revisão por IA para filtrar falsos positivos...")
        review_response = model.generate_content(review_prompt)
        raw_text = extract_text(review_response)

        reviewed_data = extract_json_from_text(raw_text)

        # Filtra apenas os riscos que a IA considerou prováveis
        true_positives = [
            item['evidence'] for item in reviewed_data['reviewed_findings'] 
            if item['classification'] == 'Risco Provável'
        ]
        
        num_initial = len(static_analysis_data['security_evidence'])
        num_filtered = len(true_positives)
        print(f"[GENERATOR] Revisão concluída. De {num_initial} evidências iniciais, a IA validou {num_filtered} como riscos prováveis.")

    except Exception as e:
        print(f"\n[GENERATOR] ERRO na etapa de revisão da IA. Detalhes: {e}")
        return

    # --- 4. ETAPA DE RELATÓRIO PELA IA (Criação dos Artefatos) ---
    final_analysis_data = static_analysis_data.copy()
    final_analysis_data['security_evidence'] = true_positives

    report_prompt = f"""
    **Função:** Você é um Arquiteto de Segurança de Software.
    **Tarefa:** Crie um relatório executivo em Markdown a partir de um JSON que contém fatos **já validados** sobre um projeto.

    **Relatório de Fatos Validados:**
    ```json
    {json.dumps(final_analysis_data, indent=2)}
    ```

    **Instruções para Geração do Relatório Markdown:**
    Crie um documento Markdown com as seguintes seções:

    1. **## 🏗️ Resumo da Arquitetura e Postura de Segurança**: 
       Um parágrafo analisando a arquitetura geral e a postura de segurança do projeto.
    
    2. **## 🛡️ Modelo de Ameaças STRIDE**: 
       Uma tabela Markdown. Para cada `security_evidence` validada, mapeie-a para a categoria STRIDE mais apropriada e descreva o risco. 
       Colunas: "Categoria STRIDE", "Descrição do Risco", "Evidência (Arquivo:Linha)".

    3. **## 🗺️ Diagrama de Fluxo de Ameaças (Mermaid)**: 
       Gere o código para um diagrama de fluxo `graph TD` em Mermaid. 
       O diagrama deve mostrar o fluxo de dados (`Usuário --> Endpoints --> Banco de Dados`) 
       e destacar com nós de vulnerabilidade (usando `classDef vuln`) os pontos onde os riscos validados foram encontrados.

    Responda **apenas com o conteúdo do arquivo Markdown**, começando com o título `# Relatório de Análise de Segurança`.
    """

    try:
        print("\n[GENERATOR] Iniciando Etapa 2: Geração do relatório final em Markdown com a IA...")
        report_response = model.generate_content(report_prompt)
        markdown_report_content = extract_text(report_response)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_report_content)
        
        print(f"\n[GENERATOR] Relatório final gerado com sucesso e salvo em '{output_path}'")

    except Exception as e:
        print(f"\n[GENERATOR] ERRO na etapa de geração do relatório. Detalhes: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gera um relatório de ameaças em Markdown com revisão de IA.")
    parser.add_argument("input_file", help="Caminho para o arquivo JSON gerado pelo scanner.py.")
    parser.add_argument("--output", default="AI_ANALYSIS_REPORT.md", help="Nome do arquivo Markdown de saída.")
    args = parser.parse_args()
    create_report_with_ai_review(args.input_file, args.output)

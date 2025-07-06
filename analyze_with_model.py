#!/usr/bin/env python3
"""
Script de Análise usando modelo CodeBERT já treinado
Executa análise do Juice Shop sem re-treinar
"""

import torch
from transformers import RobertaTokenizer, RobertaForSequenceClassification
import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import List, Dict
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

class CodeBERTAnalyzer:
    """Analisador usando modelo CodeBERT pré-treinado"""
    
    def __init__(self, model_path: str = "models/codebert_vulnerability_detector"):
        self.model_path = Path(model_path)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Verificar se modelo existe
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Modelo não encontrado em {model_path}!\n"
                f"Execute primeiro: python train_model.py"
            )
        
        print(f"🤖 Carregando modelo de: {self.model_path}")
        print(f"🔧 Device: {self.device}")
        
        # Carregar modelo e tokenizer
        self.tokenizer = RobertaTokenizer.from_pretrained(self.model_path)
        self.model = RobertaForSequenceClassification.from_pretrained(self.model_path)
        self.model.to(self.device)
        self.model.eval()
        
        # Carregar metadados
        metadata_path = self.model_path / "metadata.json"
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            print(f"✅ Modelo treinado em: {self.metadata.get('created_at', 'Unknown')}")
        else:
            self.metadata = {}
        
        # CodeQL ground truth
        self.codeql_results = [
            {"id": 61, "type": "Code injection", "file": "routes/showProductReviews.ts", "line": 36, "severity": "Critical"},
            {"id": 60, "type": "Code injection", "file": "routes/trackOrder.ts", "line": 18, "severity": "Critical"},
            {"id": 56, "type": "Template Object Injection", "file": "routes/dataErasure.ts", "line": 87, "severity": "Critical"},
            {"id": 55, "type": "Template Object Injection", "file": "routes/dataErasure.ts", "line": 72, "severity": "Critical"},
            {"id": 5, "type": "Client-side cross-site scripting", "file": "frontend/src/app/search-result/search-result.component.ts", "line": 159, "severity": "High"}
        ]
    
    def predict(self, code: str, threshold: float = 0.5) -> Dict:
        """Predição para um código"""
        
        # Tokenizar
        encoding = self.tokenizer(
            code, truncation=True, padding=True, max_length=256, return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        with torch.no_grad():
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
            probabilities = torch.softmax(outputs.logits, dim=-1)
            prob_vulnerable = probabilities[0][1].item()
            prob_safe = probabilities[0][0].item()
            
            # Usar threshold personalizado
            is_vulnerable = prob_vulnerable > threshold
        
        return {
            'code': code,
            'is_vulnerable': is_vulnerable,
            'prob_vulnerable': prob_vulnerable,
            'prob_safe': prob_safe,
            'confidence': max(prob_vulnerable, prob_safe)
        }
    
    def scan_juice_shop(self, juice_shop_path: str = None, 
                       threshold: float = 0.5) -> List[Dict]:
        """Escaneia todo o Juice Shop"""
        
        # Pedir caminho se não fornecido
        if juice_shop_path is None:
            juice_shop_path = input("📁 Digite o caminho para o Juice Shop (ou pressione Enter para 'data/juice-shop-source'): ").strip()
            if not juice_shop_path:
                juice_shop_path = "data/juice-shop-source"
        
        juice_shop_path = Path(juice_shop_path)
        
        if not juice_shop_path.exists():
            print(f"❌ Caminho não encontrado: {juice_shop_path}")
            print("💡 Verifique se o caminho está correto")
            
            # Tentar encontrar automaticamente
            possible_paths = [
                ".",
                "data/juice-shop-source",
                "../juice-shop",
                "juice-shop"
            ]
            
            print("🔍 Procurando automaticamente...")
            for path in possible_paths:
                test_path = Path(path)
                if test_path.exists() and any(test_path.rglob("*.js")):
                    print(f"✅ Encontrado em: {test_path.resolve()}")
                    choice = input(f"Usar este caminho? (S/n): ").strip().lower()
                    if choice != 'n':
                        juice_shop_path = test_path
                        break
            else:
                print("❌ Não foi possível encontrar o Juice Shop")
                return []
        
        print(f"📁 Analisando: {juice_shop_path.resolve()}")
        print(f"🎯 Threshold: {threshold}")
        
        # Encontrar arquivos
        file_extensions = ['.js', '.ts', '.jsx', '.tsx']
        all_files = []
        
        for ext in file_extensions:
            files = list(juice_shop_path.rglob(f'*{ext}'))
            all_files.extend(files)
        
        if not all_files:
            print("❌ Nenhum arquivo JavaScript/TypeScript encontrado!")
            print("💡 Verifique se o caminho aponta para o diretório correto do Juice Shop")
            return []
        
        # Filtrar arquivos
        exclude_patterns = [
            'node_modules', 'dist', 'build', '.git', 'coverage',
            'test', 'spec', 'mock', 'e2e', 'cypress',
            '.min.js', '.bundle.js', 'vendor', '__pycache__'
        ]
        
        filtered_files = []
        for file_path in all_files:
            if not any(pattern in str(file_path) for pattern in exclude_patterns):
                try:
                    if file_path.stat().st_size < 1024 * 1024:  # < 1MB
                        filtered_files.append(file_path)
                except:
                    continue
        
        print(f"📊 Estatísticas:")
        print(f"   Total de arquivos JS/TS: {len(all_files)}")
        print(f"   Arquivos filtrados: {len(filtered_files)}")
        print(f"   Arquivos excluídos: {len(all_files) - len(filtered_files)}")
        
        if not filtered_files:
            print("❌ Nenhum arquivo válido para análise!")
            return []
        
        # Analisar arquivos
        all_findings = []
        files_with_findings = 0
        
        for file_path in tqdm(filtered_files, desc="Escaneando"):
            try:
                relative_path = file_path.relative_to(juice_shop_path)
                findings = self._analyze_file(file_path, str(relative_path), threshold)
                
                if findings:
                    all_findings.extend(findings)
                    files_with_findings += 1
                    
            except Exception as e:
                continue
        
        print(f"✅ Escaneamento completo:")
        print(f"   📄 Arquivos analisados: {len(filtered_files)}")
        print(f"   🎯 Arquivos com achados: {files_with_findings}")
        print(f"   🔍 Total de achados: {len(all_findings)}")
        
        return all_findings
    
    def _analyze_file(self, file_path: Path, relative_path: str, threshold: float) -> List[Dict]:
        """Analisa um arquivo específico"""
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except:
            return []
        
        findings = []
        lines = content.split('\n')
        
        # Keywords que indicam código potencialmente suspeito
        suspicious_keywords = [
            'eval', 'function', 'innerhtml', 'outerhtml', 'merge', 'extend', 'assign',
            'document.write', 'settimeout', 'setinterval', 'req.body', 'req.query', 'req.params'
        ]
        
        for i, line in enumerate(lines, 1):
            line_clean = line.strip().lower()
            
            # Filtros básicos
            if (len(line_clean) < 10 or 
                line_clean.startswith('//') or 
                line_clean.startswith('*') or
                line_clean.startswith('import ') or
                line_clean.startswith('export ') or
                not any(char.isalpha() for char in line_clean)):
                continue
            
            # Verificar keywords suspeitas
            if any(keyword in line_clean for keyword in suspicious_keywords):
                # Extrair contexto
                start_idx = max(0, i - 3)
                end_idx = min(len(lines), i + 3)
                context_lines = lines[start_idx:end_idx]
                context = '\n'.join(context_lines).strip()
                
                # Analisar com modelo
                try:
                    result = self.predict(context, threshold)
                    
                    if result['is_vulnerable']:
                        finding = {
                            'file': relative_path,
                            'line': i,
                            'suspicious_line': lines[i-1].strip(),
                            'context': context[:300] + "..." if len(context) > 300 else context,
                            'prob_vulnerable': result['prob_vulnerable'],
                            'prob_safe': result['prob_safe'],
                            'confidence': result['confidence']
                        }
                        findings.append(finding)
                        
                except:
                    continue
        
        return findings
    
    def compare_with_codeql(self, findings: List[Dict]) -> Dict:
        """Compara achados com CodeQL"""
        
        print("📊 Comparando com CodeQL...")
        
        # Mapear locations do CodeQL
        codeql_locations = set()
        for result in self.codeql_results:
            file_normalized = result['file'].replace('\\', '/')
            codeql_locations.add((file_normalized, result['line']))
        
        # Analisar achados do CodeBERT
        true_positives = []
        false_positives = []
        
        for finding in findings:
            file_normalized = finding['file'].replace('\\', '/')
            
            # Verificar se é TP (margem de ±5 linhas)
            is_tp = False
            for codeql_file, codeql_line in codeql_locations:
                if (codeql_file == file_normalized and 
                    abs(codeql_line - finding['line']) <= 5):
                    is_tp = True
                    break
            
            if is_tp:
                true_positives.append(finding)
            else:
                false_positives.append(finding)
        
        # Calcular falsos negativos
        false_negatives = []
        for codeql_file, codeql_line in codeql_locations:
            found = False
            for finding in findings:
                if (finding['file'].replace('\\', '/') == codeql_file and 
                    abs(finding['line'] - codeql_line) <= 5):
                    found = True
                    break
            
            if not found:
                for codeql_result in self.codeql_results:
                    if (codeql_result['file'].replace('\\', '/') == codeql_file and 
                        codeql_result['line'] == codeql_line):
                        false_negatives.append(codeql_result)
                        break
        
        # Métricas
        tp = len(true_positives)
        fp = len(false_positives)
        fn = len(false_negatives)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        results = {
            'metrics': {
                'precision': precision,
                'recall': recall,
                'f1_score': f1_score,
                'true_positives': tp,
                'false_positives': fp,
                'false_negatives': fn
            },
            'true_positives': true_positives,
            'false_positives': false_positives,
            'false_negatives': false_negatives
        }
        
        print(f"📈 MÉTRICAS:")
        print(f"   Precisão: {precision:.3f}")
        print(f"   Recall: {recall:.3f}")
        print(f"   F1-Score: {f1_score:.3f}")
        print(f"   TP: {tp}, FP: {fp}, FN: {fn}")
        
        return results
    
    def save_results(self, findings: List[Dict], comparison: Dict, threshold: float):
        """Salva resultados da análise"""
        
        results_dir = Path("results")
        results_dir.mkdir(exist_ok=True)
        
        # Salvar dados completos
        full_results = {
            'model_info': {
                'model_path': str(self.model_path),
                'metadata': self.metadata,
                'threshold_used': threshold
            },
            'codeql_ground_truth': self.codeql_results,
            'codebert_findings': findings,
            'comparison': comparison,
            'summary': {
                'total_findings': len(findings),
                'high_confidence_findings': len([f for f in findings if f['confidence'] > 0.8]),
                'files_analyzed': len(set(f['file'] for f in findings)),
                'comparison_metrics': comparison['metrics']
            }
        }
        
        # JSON completo
        with open(results_dir / f"analysis_results_t{threshold}.json", 'w') as f:
            json.dump(full_results, f, indent=2)
        
        # CSV dos achados
        if findings:
            df_findings = pd.DataFrame([
                {
                    'file': f['file'],
                    'line': f['line'],
                    'prob_vulnerable': f['prob_vulnerable'],
                    'confidence': f['confidence'],
                    'suspicious_line': f['suspicious_line'][:100]
                }
                for f in findings
            ])
            df_findings.to_csv(results_dir / f"findings_t{threshold}.csv", index=False)
        
        print(f"💾 Resultados salvos em results/ (threshold {threshold})")
        
        return results_dir
    
    def create_visualization(self, findings: List[Dict], comparison: Dict, threshold: float):
        """Cria visualizações"""
        
        if not findings:
            print("📊 Nenhum achado para visualizar")
            return
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Análise CodeBERT vs CodeQL (threshold={threshold})', fontsize=16)
        
        # 1. Comparação com CodeQL
        metrics = comparison['metrics']
        categories = ['CodeQL\n(Ground Truth)', 'CodeBERT\n(Total)', 'True\nPositives']
        values = [len(self.codeql_results), len(findings), metrics['true_positives']]
        colors = ['#2E86AB', '#A23B72', '#F18F01']
        
        bars = ax1.bar(categories, values, color=colors, alpha=0.7)
        ax1.set_title('Comparação de Detecções')
        ax1.set_ylabel('Número de Vulnerabilidades')
        
        for bar, value in zip(bars, values):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(value), ha='center', va='bottom')
        
        # 2. Métricas de Performance
        metric_names = ['Precisão', 'Recall', 'F1-Score']
        metric_values = [metrics['precision'], metrics['recall'], metrics['f1_score']]
        
        bars = ax2.bar(metric_names, metric_values, color=['green', 'blue', 'orange'], alpha=0.7)
        ax2.set_title('Métricas de Performance')
        ax2.set_ylabel('Score')
        ax2.set_ylim(0, 1)
        
        for bar, value in zip(bars, metric_values):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                    f'{value:.3f}', ha='center', va='bottom')
        
        # 3. Distribuição de Confiança
        confidences = [f['prob_vulnerable'] for f in findings]
        ax3.hist(confidences, bins=20, alpha=0.7, color='purple', edgecolor='black')
        ax3.set_title('Distribuição de Probabilidades')
        ax3.set_xlabel('Probabilidade de Vulnerabilidade')
        ax3.set_ylabel('Frequência')
        ax3.axvline(x=threshold, color='red', linestyle='--', label=f'Threshold ({threshold})')
        ax3.legend()
        
        # 4. Top arquivos com achados
        file_counts = {}
        for finding in findings:
            file_name = finding['file'].split('/')[-1]  # Apenas nome do arquivo
            file_counts[file_name] = file_counts.get(file_name, 0) + 1
        
        if file_counts:
            # Top 10 arquivos
            sorted_files = sorted(file_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            files, counts = zip(*sorted_files)
            
            bars = ax4.barh(range(len(files)), counts, color='lightcoral', alpha=0.7)
            ax4.set_title('Top 10 Arquivos com Achados')
            ax4.set_xlabel('Número de Achados')
            ax4.set_yticks(range(len(files)))
            ax4.set_yticklabels(files)
            
            for i, (bar, count) in enumerate(zip(bars, counts)):
                ax4.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                        str(count), ha='left', va='center')
        
        plt.tight_layout()
        
        results_dir = Path("results")
        viz_path = results_dir / f"analysis_visualization_t{threshold}.png"
        plt.savefig(viz_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"📊 Visualização salva: {viz_path}")

def run_analysis_with_thresholds():
    """Executa análise com diferentes thresholds"""
    
    print("🔍 ANÁLISE COM MÚLTIPLOS THRESHOLDS")
    print("=" * 50)
    
    # Criar analisador
    try:
        analyzer = CodeBERTAnalyzer()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        return
    
    # Perguntar configurações
    print("\n📋 CONFIGURAÇÃO DA ANÁLISE:")
    
    # Caminho do Juice Shop
    juice_shop_path = input("📁 Caminho para o Juice Shop (Enter = 'data/juice-shop-source'): ").strip()
    if not juice_shop_path:
        juice_shop_path = "data/juice-shop-source"
    
    # Thresholds
    print("\n🎯 Thresholds disponíveis:")
    print("   0.3 - Mais sensível (mais achados, mais falsos positivos)")
    print("   0.5 - Balanceado (padrão)")
    print("   0.7 - Mais conservador (menos achados, mais precisos)")
    
    thresholds_input = input("Digite thresholds separados por vírgula (Enter = '0.3,0.5,0.7'): ").strip()
    
    if not thresholds_input:
        thresholds = [0.3, 0.5, 0.7]
    else:
        try:
            thresholds = [float(t.strip()) for t in thresholds_input.split(',')]
            thresholds = [t for t in thresholds if 0.0 <= t <= 1.0]  # Validar range
            if not thresholds:
                print("⚠️  Thresholds inválidos, usando padrão")
                thresholds = [0.3, 0.5, 0.7]
        except:
            print("⚠️  Formato inválido, usando padrão")
            thresholds = [0.3, 0.5, 0.7]
    
    print(f"✅ Usando thresholds: {thresholds}")
    
    # Verificar se caminho existe antes de começar
    test_path = Path(juice_shop_path)
    if not test_path.exists():
        print(f"❌ Caminho não existe: {test_path}")
        return
    
    results_by_threshold = {}
    
    for threshold in thresholds:
        print(f"\n{'='*60}")
        print(f"🎯 ANALISANDO COM THRESHOLD {threshold}")
        print(f"{'='*60}")
        
        # Escanear Juice Shop
        findings = analyzer.scan_juice_shop(juice_shop_path, threshold=threshold)
        
        if not findings:
            print(f"❌ Nenhum achado com threshold {threshold}")
            results_by_threshold[threshold] = {
                'findings': 0,
                'metrics': {'precision': 0, 'recall': 0, 'f1_score': 0}
            }
            continue
        
        # Comparar com CodeQL
        comparison = analyzer.compare_with_codeql(findings)
        
        # Salvar resultados
        analyzer.save_results(findings, comparison, threshold)
        
        # Criar visualização
        analyzer.create_visualization(findings, comparison, threshold)
        
        # Armazenar para comparação
        results_by_threshold[threshold] = {
            'findings': len(findings),
            'metrics': comparison['metrics']
        }
        
        # Mostrar top achados
        print(f"\n🔍 TOP 5 ACHADOS (threshold {threshold}):")
        top_findings = sorted(findings, key=lambda x: x['prob_vulnerable'], reverse=True)[:5]
        for i, finding in enumerate(top_findings, 1):
            print(f"   {i}. {finding['file']}:{finding['line']}")
            print(f"      Probabilidade: {finding['prob_vulnerable']:.3f}")
            print(f"      Linha: {finding['suspicious_line'][:60]}...")
    
    # Resumo comparativo
    print(f"\n📊 RESUMO COMPARATIVO:")
    print("=" * 60)
    
    for threshold, result in results_by_threshold.items():
        metrics = result['metrics']
        print(f"\n🎯 Threshold {threshold}:")
        print(f"   Achados: {result['findings']}")
        print(f"   Precisão: {metrics['precision']:.3f}")
        print(f"   Recall: {metrics['recall']:.3f}")
        print(f"   F1-Score: {metrics['f1_score']:.3f}")
    
    # Criar gráfico comparativo se temos resultados
    if any(r['findings'] > 0 for r in results_by_threshold.values()):
        create_threshold_comparison_chart(results_by_threshold)
    else:
        print("❌ Nenhum achado em nenhum threshold - não foi possível criar gráfico comparativo")

def create_threshold_comparison_chart(results_by_threshold: Dict):
    """Cria gráfico comparativo entre thresholds"""
    
    thresholds = list(results_by_threshold.keys())
    
    # Extrair métricas
    findings_counts = [results_by_threshold[t]['findings'] for t in thresholds]
    precisions = [results_by_threshold[t]['metrics']['precision'] for t in thresholds]
    recalls = [results_by_threshold[t]['metrics']['recall'] for t in thresholds]
    f1_scores = [results_by_threshold[t]['metrics']['f1_score'] for t in thresholds]
    
    # Criar gráfico
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Subplot 1: Número de achados
    ax1.bar([str(t) for t in thresholds], findings_counts, color='skyblue', alpha=0.7)
    ax1.set_title('Número de Achados por Threshold')
    ax1.set_xlabel('Threshold')
    ax1.set_ylabel('Número de Achados')
    
    for i, count in enumerate(findings_counts):
        ax1.text(i, count + max(findings_counts) * 0.01, str(count), ha='center', va='bottom')
    
    # Subplot 2: Métricas
    x = np.arange(len(thresholds))
    width = 0.25
    
    ax2.bar(x - width, precisions, width, label='Precisão', alpha=0.7)
    ax2.bar(x, recalls, width, label='Recall', alpha=0.7)
    ax2.bar(x + width, f1_scores, width, label='F1-Score', alpha=0.7)
    
    ax2.set_title('Métricas por Threshold')
    ax2.set_xlabel('Threshold')
    ax2.set_ylabel('Score')
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(t) for t in thresholds])
    ax2.legend()
    ax2.set_ylim(0, 1)
    
    plt.tight_layout()
    plt.savefig('results/threshold_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"📊 Comparação de thresholds salva: results/threshold_comparison.png")

def main():
    """Função principal"""
    
    print("🔍 ANÁLISE COM MODELO CODEBERT PRÉ-TREINADO")
    print("=" * 50)
    
    # Verificar se modelo existe
    model_path = Path("models/codebert_vulnerability_detector")
    if not model_path.exists():
        print("❌ Modelo não encontrado!")
        print("💡 Execute primeiro: python train_model.py")
        return
    
    # Executar análise com múltiplos thresholds
    run_analysis_with_thresholds()
    
    print(f"\n✅ ANÁLISE CONCLUÍDA!")
    print(f"📁 Todos os resultados estão em: results/")
    print(f"📊 Visualizações criadas para cada threshold")

if __name__ == "__main__":
    main()

            
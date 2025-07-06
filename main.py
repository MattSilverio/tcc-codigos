#!/usr/bin/env python3
"""
Script Principal da POC
Executa treinamento (se necessário) e análise
"""

import subprocess
import sys
from pathlib import Path

def check_model_exists():
    """Verifica se modelo já foi treinado"""
    model_path = Path("models/codebert_vulnerability_detector")
    return model_path.exists() and (model_path / "pytorch_model.bin").exists()

def run_training():
    """Executa treinamento do modelo"""
    print("🏋️ Iniciando treinamento do modelo...")
    result = subprocess.run([sys.executable, "train_model.py"], capture_output=False)
    return result.returncode == 0

def run_analysis():
    """Executa análise com modelo treinado"""
    print("🔍 Iniciando análise...")
    result = subprocess.run([sys.executable, "analyze_with_model.py"], capture_output=False)
    return result.returncode == 0

def main():
    """Função principal"""
    
    print("🚀 POC CODEBERT vs CODEQL")
    print("=" * 30)
    
    # Configuração inicial
    print("\n📋 CONFIGURAÇÃO:")
    
    # Verificar se modelo existe
    if check_model_exists():
        print("✅ Modelo já treinado encontrado")
        choice = input("🤔 Deseja re-treinar o modelo? (s/N): ").lower().strip()
        
        if choice in ['s', 'sim', 'y', 'yes']:
            if not run_training():
                print("❌ Falha no treinamento")
                return
        else:
            print("📋 Usando modelo existente")
    else:
        print("❌ Modelo não encontrado")
        print("🏋️ Treinamento necessário...")
        
        choice = input("Deseja treinar o modelo agora? (S/n): ").lower().strip()
        if choice == 'n':
            print("❌ Treinamento cancelado pelo usuário")
            return
        
        if not run_training():
            print("❌ Falha no treinamento")
            return
    
    # Executar análise
    print("\n" + "="*50)
    print("🔍 INICIANDO ANÁLISE")
    print("="*50)
    
    if not run_analysis():
        print("❌ Falha na análise")
        return
    
    print("\n🎉 POC CONCLUÍDA!")
    print("📁 Todos os resultados estão em: results/")
    print("📊 Verifique as visualizações geradas")
    
    # Mostrar arquivos gerados
    results_dir = Path("results")
    if results_dir.exists():
        print(f"\n📄 Arquivos gerados:")
        for file in sorted(results_dir.glob("*")):
            if file.is_file():
                print(f"   📄 {file.name}")

if __name__ == "__main__":
    main()
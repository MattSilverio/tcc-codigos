#!/usr/bin/env python3
"""
Script de Treinamento do CodeBERT
Executa uma vez para criar o modelo treinado
"""

import torch
import torch.nn as nn
from transformers import RobertaTokenizer, RobertaForSequenceClassification, AdamW
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import List, Dict
import joblib
from datetime import datetime

class CodeBERTTrainer:
    """Trainer para criar modelo CodeBERT para detecção de vulnerabilidades"""
    
    def __init__(self, model_dir: str = "models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"🤖 Device: {self.device}")
        
        # Carregar CodeBERT
        self.tokenizer = RobertaTokenizer.from_pretrained('microsoft/codebert-base')
        self.model = RobertaForSequenceClassification.from_pretrained(
            'microsoft/codebert-base', 
            num_labels=2
        )
        self.model.to(self.device)
        
    def create_comprehensive_dataset(self) -> tuple[List[str], List[int]]:
        """Cria dataset abrangente para treinamento"""
        
        print("📊 Criando dataset abrangente...")
        
        # VULNERABILIDADES - Padrões baseados em análises reais
        vulnerable_patterns = [
            # Code Injection - Diversos padrões
            "eval(userInput)", "eval(req.body.code)", "eval('(' + expression + ')')",
            "Function(userCode)()", "Function('return ' + userExpr)()",
            "setTimeout(userScript, 1000)", "setInterval(userCallback, 500)",
            "vm.runInThisContext(code)", "vm.createScript(userCode).runInThisContext()",
            "new Function(userFunction)()", "new Function('return ' + userReturn)()",
            
            # Template Object Injection - Padrões merge/extend
            "_.merge(config, userObject)", "_.merge(target, req.body)",
            "Object.assign(settings, userOptions)", "Object.assign(config, req.body.data)",
            "$.extend(true, defaults, userData)", "$.extend(true, config, req.body.options)",
            "angular.extend(scope, userInput)", "angular.extend(vm, req.body.viewModel)",
            "lodash.merge(baseConfig, userConfig)", "merge(destination, req.body.source)",
            "extend(originalObject, userInput)", "assign(target, req.body.properties)",
            
            # XSS - DOM manipulation
            "element.innerHTML = userInput", "element.innerHTML = req.query.content",
            "document.write(userContent)", "document.write(req.params.message)",
            "$(selector).html(userData)", "$(target).html(req.body.html)",
            "element.outerHTML = userHtml", "div.outerHTML = req.query.markup",
            "div.insertAdjacentHTML('beforeend', userContent)",
            "element.insertAdjacentHTML('afterbegin', req.body.content)",
            "this.sanitizer.bypassSecurityTrustHtml(userInput)",
            "document.getElementById('output').innerHTML = userText",
            
            # Server-side rendering vulnerabilities
            "res.send('<h1>' + req.params.name + '</h1>')",
            "res.write('<div>' + userMessage + '</div>')",
            "response.end('<script>' + userScript + '</script>')",
            "app.render('template', {content: req.body.content})",
            
            # Dynamic property access
            "object[userProperty] = userValue",
            "window[userFunction](userArgs)",
            "this[req.body.method](req.body.arguments)",
            
            # Prototype pollution
            "__proto__.isAdmin = true",
            "constructor.prototype.role = 'admin'",
            "Object.prototype.isAdmin = req.body.admin",
            
            # Command injection patterns (adapted for JS)
            "child_process.exec(userCommand)",
            "spawn(userExecutable, userArgs)",
            "execSync('ls ' + userPath)",
            
            # SQL-like injection in NoSQL
            "db.collection.find({$where: userFunction})",
            "collection.aggregate([{$match: userQuery}])",
            
            # Variações com diferentes request objects
            "eval(request.body.expression)", "_.merge(config, request.json)",
            "element.innerHTML = params.content", "Function(body.code)()",
            "Object.assign(settings, query.options)", "$(div).html(form.data)",
        ]
        
        # CÓDIGO SEGURO - Alternativas seguras
        safe_patterns = [
            # Safe alternatives to eval
            "JSON.parse(sanitizedInput)", "parseInt(userNumber, 10)",
            "parseFloat(userDecimal)", "Number(userValue)",
            "const allowedFunctions = ['sin', 'cos']; if (allowedFunctions.includes(func)) Math[func](value)",
            "const safeExpression = validator.escape(userInput)",
            
            # Safe object operations
            "const config = Object.freeze(defaultConfig)",
            "const result = {...baseObject, ...validatedInput}",
            "const merged = Object.assign({}, sanitizedData)",
            "const cloned = _.cloneDeep(userObject)",
            "const validated = schema.validate(userInput)",
            
            # Safe DOM manipulation
            "element.textContent = userInput", "element.setAttribute('data-value', userInput)",
            "document.createTextNode(userData)", "$(selector).text(userContent)",
            "element.innerText = userText", "element.value = sanitizedInput",
            "this.sanitizer.sanitize(SecurityContext.HTML, userInput)",
            "DOMPurify.sanitize(userContent)",
            
            # Safe server responses
            "res.json({message: validator.escape(userMessage)})",
            "res.render('template', {content: escapeHtml(userContent)})",
            "response.status(200).send('OK')",
            
            # Input validation
            "if (validator.isEmail(email)) processEmail(email)",
            "if (typeof userInput === 'string' && userInput.length < 100) process(userInput)",
            "const sanitized = validator.escape(validator.trim(userInput))",
            "if (schema.isValid(userData)) saveData(userData)",
            
            # Safe database operations
            "const query = 'SELECT * FROM users WHERE id = ?'",
            "db.query(query, [userId], callback)",
            "const result = await pool.query('SELECT * FROM products WHERE category = $1', [category])",
            "collection.findOne({_id: ObjectId(validatedId)})",
            
            # Configuration and constants
            "const PORT = process.env.PORT || 3000",
            "const config = require('./config.json')",
            "const VERSION = '1.0.0'",
            "app.listen(port, () => console.log('Server running'))",
            
            # Error handling
            "try { processData() } catch (e) { logger.error('Process failed', e) }",
            "if (error) return res.status(500).json({error: 'Internal server error'})",
            
            # Normal business logic
            "function calculateTotal(items) { return items.reduce((sum, item) => sum + item.price, 0) }",
            "const isLoggedIn = req.session && req.session.userId",
            "if (user.role === 'admin') return adminData",
            "const timestamp = new Date().toISOString()",
            "const hash = crypto.createHash('sha256').update(password).digest('hex')",
            
            # Array operations
            "const filtered = items.filter(item => item.active)",
            "const mapped = data.map(item => ({id: item.id, name: item.name}))",
            "const sorted = array.sort((a, b) => a.date - b.date)",
            
            # Type checking
            "if (Array.isArray(userInput)) processArray(userInput)",
            "if (userInput instanceof Date) formatDate(userInput)",
            "typeof userInput === 'object' && userInput !== null",
        ]
        
        # Combinar e embaralhar
        all_codes = vulnerable_patterns + safe_patterns
        all_labels = [1] * len(vulnerable_patterns) + [0] * len(safe_patterns)
        
        # Shuffle
        combined = list(zip(all_codes, all_labels))
        np.random.shuffle(combined)
        all_codes, all_labels = zip(*combined)
        
        print(f"✅ Dataset criado:")
        print(f"   Vulneráveis: {len(vulnerable_patterns)} exemplos")
        print(f"   Seguros: {len(safe_patterns)} exemplos")
        print(f"   Total: {len(all_codes)} exemplos")
        print(f"   Balanceamento: {(sum(all_labels)/len(all_labels))*100:.1f}% vulneráveis")
        
        return list(all_codes), list(all_labels)
    
    def train_model(self, codes: List[str], labels: List[int], epochs: int = 10):
        """Treina o modelo CodeBERT"""
        
        print(f"🎯 Treinando CodeBERT por {epochs} epochs...")
        
        # Dividir dados
        train_codes, val_codes, train_labels, val_labels = train_test_split(
            codes, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        print(f"📊 Train: {len(train_codes)}, Val: {len(val_codes)}")
        
        # Tokenizar
        print("🔤 Tokenizando dados...")
        train_encodings = self.tokenizer(
            train_codes, truncation=True, padding=True, max_length=256, return_tensors='pt'
        )
        val_encodings = self.tokenizer(
            val_codes, truncation=True, padding=True, max_length=256, return_tensors='pt'
        )
        
        # Otimizador
        optimizer = AdamW(self.model.parameters(), lr=2e-5, weight_decay=0.01)
        
        # Histórico de treinamento
        training_history = {
            'train_losses': [],
            'val_accuracies': [],
            'val_losses': []
        }
        
        # Loop de treinamento
        best_val_acc = 0
        patience = 3
        patience_counter = 0
        
        for epoch in range(epochs):
            print(f"\n📈 Epoch {epoch + 1}/{epochs}")
            
            # Training
            self.model.train()
            input_ids = train_encodings['input_ids'].to(self.device)
            attention_mask = train_encodings['attention_mask'].to(self.device)
            labels_tensor = torch.tensor(train_labels).to(self.device)
            
            optimizer.zero_grad()
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask, labels=labels_tensor)
            loss = outputs.loss
            
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            optimizer.step()
            
            train_loss = loss.item()
            training_history['train_losses'].append(train_loss)
            print(f"   Train Loss: {train_loss:.4f}")
            
            # Validation
            self.model.eval()
            with torch.no_grad():
                val_input_ids = val_encodings['input_ids'].to(self.device)
                val_attention_mask = val_encodings['attention_mask'].to(self.device)
                val_labels_tensor = torch.tensor(val_labels).to(self.device)
                
                val_outputs = self.model(input_ids=val_input_ids, attention_mask=val_attention_mask, labels=val_labels_tensor)
                val_loss = val_outputs.loss.item()
                val_preds = torch.argmax(val_outputs.logits, dim=-1)
                val_acc = accuracy_score(val_labels_tensor.cpu(), val_preds.cpu())
                
                training_history['val_losses'].append(val_loss)
                training_history['val_accuracies'].append(val_acc)
                
                print(f"   Val Loss: {val_loss:.4f}")
                print(f"   Val Accuracy: {val_acc:.4f}")
                
                # Early stopping
                if val_acc > best_val_acc:
                    best_val_acc = val_acc
                    patience_counter = 0
                    # Salvar melhor modelo
                    self.save_model("best_model")
                else:
                    patience_counter += 1
                
                if patience_counter >= patience:
                    print(f"   Early stopping - sem melhoria por {patience} epochs")
                    break
        
        print(f"\n✅ Treinamento concluído!")
        print(f"🏆 Melhor val accuracy: {best_val_acc:.4f}")
        
        # Teste final
        self._test_model_with_examples()
        
        return training_history
    
    def _test_model_with_examples(self):
        """Testa modelo com exemplos específicos"""
        
        print("\n🧪 TESTE FINAL COM EXEMPLOS:")
        
        test_examples = [
            ("eval(req.body.code)", True, "Code Injection"),
            ("_.merge(config, req.body)", True, "Template Object Injection"),
            ("element.innerHTML = userInput", True, "XSS"),
            ("element.textContent = userInput", False, "Safe DOM"),
            ("const x = 5", False, "Normal code"),
            ("console.log('test')", False, "Logging"),
        ]
        
        self.model.eval()
        correct = 0
        
        for code, expected_vulnerable, description in test_examples:
            encoding = self.tokenizer(
                code, truncation=True, padding=True, max_length=256, return_tensors='pt'
            )
            
            input_ids = encoding['input_ids'].to(self.device)
            attention_mask = encoding['attention_mask'].to(self.device)
            
            with torch.no_grad():
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
                probabilities = torch.softmax(outputs.logits, dim=-1)
                predicted_class = torch.argmax(outputs.logits, dim=-1).item()
                confidence = probabilities[0][predicted_class].item()
                prob_vulnerable = probabilities[0][1].item()
            
            is_correct = (predicted_class == 1) == expected_vulnerable
            if is_correct:
                correct += 1
            
            status = "✅" if is_correct else "❌"
            pred_label = "VULN" if predicted_class == 1 else "SAFE"
            exp_label = "VULN" if expected_vulnerable else "SAFE"
            
            print(f"   {status} {description}")
            print(f"      Code: {code}")
            print(f"      Pred: {pred_label} (conf: {confidence:.3f}, prob_vuln: {prob_vulnerable:.3f})")
            print(f"      Expected: {exp_label}")
        
        accuracy = correct / len(test_examples)
        print(f"\n📊 Accuracy nos exemplos: {accuracy:.3f} ({correct}/{len(test_examples)})")
    
    def save_model(self, model_name: str = "codebert_vulnerability_detector"):
        """Salva modelo treinado"""
        
        model_path = self.model_dir / f"{model_name}"
        
        # Salvar modelo e tokenizer do Hugging Face
        self.model.save_pretrained(model_path)
        self.tokenizer.save_pretrained(model_path)
        
        # Salvar metadados
        metadata = {
            'model_name': model_name,
            'created_at': datetime.now().isoformat(),
            'device_trained': str(self.device),
            'model_type': 'RobertaForSequenceClassification',
            'num_labels': 2,
            'max_length': 256,
            'labels': {0: 'SAFE', 1: 'VULNERABLE'}
        }
        
        with open(model_path / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Modelo salvo em: {model_path}")
        return model_path

def main():
    """Função principal de treinamento"""
    
    print("🏋️ TREINAMENTO DO CODEBERT PARA DETECÇÃO DE VULNERABILIDADES")
    print("=" * 70)
    
    # Verificar PyTorch
    print(f"🔧 PyTorch: {torch.__version__}")
    print(f"🔧 CUDA disponível: {torch.cuda.is_available()}")
    
    # Criar trainer
    trainer = CodeBERTTrainer()
    
    # Criar dataset
    codes, labels = trainer.create_comprehensive_dataset()
    
    # Treinar modelo
    print(f"\n🎯 Iniciando treinamento...")
    training_history = trainer.train_model(codes, labels, epochs=15)
    
    # Salvar modelo final
    model_path = trainer.save_model("codebert_vulnerability_detector")
    
    # Salvar histórico de treinamento
    history_path = trainer.model_dir / "training_history.json"
    with open(history_path, 'w') as f:
        json.dump(training_history, f, indent=2)
    
    print(f"\n🎉 TREINAMENTO CONCLUÍDO!")
    print(f"📁 Modelo salvo em: {model_path}")
    print(f"📊 Histórico em: {history_path}")
    print(f"\n💡 Para usar o modelo:")
    print(f"   python analyze_with_model.py")

if __name__ == "__main__":
    main()
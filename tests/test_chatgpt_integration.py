#!/usr/bin/env python3
"""
Script de teste para validar integração com IA (ChatGPT ou Gemini).
Execute: python test_chatgpt_integration.py
"""

import os
import sys
import json
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent))

def test_env_variable():
    """Testa se a API KEY da IA configurada está preenchida."""
    print("\n=== Teste 1: Verificar Chave de API ===")
    try:
        from src.config import AI_PROVIDER, OPENAI_API_KEY, GEMINI_API_KEY
        
        provider = AI_PROVIDER.lower().strip()
        print(f"📌 Provedor de IA configurado: {AI_PROVIDER}")
        
        if provider == "chatgpt":
            if OPENAI_API_KEY == "sua-chave-openai-aqui":
                print("❌ OPENAI_API_KEY não foi preenchida!")
                print("   Edite src/config.py e preencha:")
                print("   OPENAI_API_KEY = 'sk-proj-xxxxx...'")
                return False
            else:
                masked_key = OPENAI_API_KEY[-4:].rjust(len(OPENAI_API_KEY), '*')
                print(f"✅ OPENAI_API_KEY preenchida: {masked_key}")
                return True
        
        elif provider == "gemini":
            if GEMINI_API_KEY == "sua-chave-gemini-aqui":
                print("❌ GEMINI_API_KEY não foi preenchida!")
                print("   Edite src/config.py e preencha:")
                print("   GEMINI_API_KEY = 'AIzaSy-xxxxx...'")
                return False
            else:
                masked_key = GEMINI_API_KEY[-4:].rjust(len(GEMINI_API_KEY), '*')
                print(f"✅ GEMINI_API_KEY preenchida: {masked_key}")
                return True
        
        else:
            print(f"❌ AI_PROVIDER inválido: {AI_PROVIDER}")
            print("   Use 'chatgpt' ou 'gemini'")
            return False
    
    except ValueError as e:
        print(f"❌ Erro: {str(e)}")
        return False

def test_imports():
    """Testa se as dependências necessárias estão instaladas."""
    print("\n=== Teste 2: Verificar Importações ===")
    
    try:
        import requests
        print("✅ requests instalado")
    except ImportError:
        print("❌ requests não instalado. Execute: pip install requests")
        return False
    
    try:
        from src.config import AI_PROVIDER
        provider = AI_PROVIDER.lower().strip()
        
        if provider == "chatgpt":
            try:
                import openai
                print("✅ openai instalado")
            except ImportError:
                print("❌ openai não instalado. Execute: pip install openai")
                return False
            
            try:
                from src.tools.send_to_chatgpt import send_prompt_to_chatgpt
                print("✅ send_to_chatgpt importado com sucesso")
            except ImportError as e:
                print(f"❌ Erro ao importar send_to_chatgpt: {e}")
                return False
        
        elif provider == "gemini":
            try:
                import google.generativeai
                print("✅ google-generativeai instalado")
            except ImportError:
                print("❌ google-generativeai não instalado. Execute: pip install google-generativeai")
                return False
            
            try:
                from src.tools.send_to_gemini import send_prompt_to_gemini
                print("✅ send_to_gemini importado com sucesso")
            except ImportError as e:
                print(f"❌ Erro ao importar send_to_gemini: {e}")
                return False
        
        # Testar camada de abstração
        try:
            from src.tools.ai_provider import send_prompt_to_ai, save_ai_response
            print("✅ ai_provider importado com sucesso")
        except ImportError as e:
            print(f"❌ Erro ao importar ai_provider: {e}")
            return False
        
        return True
    
    except Exception as e:
        print(f"❌ Erro ao verificar importações: {e}")
        return False

def test_send_prompt():
    """Testa o envio de um prompt de teste para a IA configurada."""
    print("\n=== Teste 3: Enviar Prompt para IA ===")
    
    try:
        from src.config import AI_PROVIDER, OPENAI_API_KEY, GEMINI_API_KEY
        from src.tools.ai_provider import send_prompt_to_ai, save_ai_response, get_provider_name
        
        provider = AI_PROVIDER.lower().strip()
        ai_name = get_provider_name()
        
        # Verificar se a chave está configurada
        if provider == "chatgpt" and OPENAI_API_KEY == "sua-chave-openai-aqui":
            print("⚠️  OPENAI_API_KEY não preenchida, pulando teste...")
            return False
        elif provider == "gemini" and GEMINI_API_KEY == "sua-chave-gemini-aqui":
            print("⚠️  GEMINI_API_KEY não preenchida, pulando teste...")
            return False
        
        test_prompt = """Você é um especialista em análise de falhas de CI/CD.

Analise o seguinte erro de Docker:
"E: Version '1:2.47.2-0.2' for 'git' was not found"

Qual é a causa provável e como resolver? (Responda em até 100 palavras)"""
        
        print(f"📤 Enviando prompt de teste para {ai_name}...")
        result = send_prompt_to_ai(test_prompt, "test-exec-001")
        
        if result['status'] == 'success':
            print(f"✅ Resposta recebida com sucesso!")
            print(f"\n--- Resposta do {ai_name} ---")
            response_preview = result['response'][:300] + "..." if len(result['response']) > 300 else result['response']
            print(response_preview)
            
            tokens = result.get('tokens_used', {})
            if tokens:
                print(f"\n--- Uso de Tokens ---")
                print(f"   Entrada: {tokens.get('prompt_tokens', 0)}")
                print(f"   Saída: {tokens.get('completion_tokens', 0)}")
                print(f"   Total: {tokens.get('total_tokens', 0)}")
            
            # Salvar resposta
            import tempfile
            temp_dir = tempfile.gettempdir()
            response_file = save_ai_response("test-exec-001", result, temp_dir)
            print(f"\n✅ Resposta salva em: {response_file}")
            return True
        else:
            print(f"❌ Erro: {result['error']}")
            return False
    
    except Exception as e:
        print(f"❌ Erro ao enviar prompt: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_operations():
    """Testa se os diretórios podem ser criados."""
    print("\n=== Teste 4: Verificar Operações com Arquivos ===")
    
    try:
        import tempfile
        temp_dir = tempfile.gettempdir()
        from src.tools.ai_provider import save_ai_response
        
        # Testar criação de arquivo
        test_data = {
            'status': 'success',
            'response': 'Teste de resposta da IA',
            'error': None,
            'tokens_used': {'prompt_tokens': 10, 'completion_tokens': 20, 'total_tokens': 30}
        }
        
        file_path = save_ai_response("test-exec-002", test_data, temp_dir)
        
        if os.path.exists(file_path):
            print(f"✅ Arquivo de teste criado: {file_path}")
            os.remove(file_path)
            print("✅ Arquivo de teste removido")
            return True
        else:
            print("❌ Não foi possível criar arquivo de teste")
            return False
    
    except Exception as e:
        print(f"❌ Erro nas operações com arquivos: {e}")
        return False

def main():
    """Executa todos os testes."""
    print("=" * 60)
    print("TESTE DE INTEGRAÇÃO COM IA (ChatGPT/Gemini)")
    print("=" * 60)
    
    results = {
        'env_variable': test_env_variable(),
        'imports': test_imports(),
        'file_operations': test_file_operations(),
    }
    
    # Apenas testar envio se a chave estiver configurada
    if results['env_variable']:
        results['send_prompt'] = test_send_prompt()
    else:
        print("\n⚠️  Saltando teste de envio (API KEY não preenchida em config.py)")
        results['send_prompt'] = None
    
    # Resumo
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for test_name, result in results.items():
        if result is None:
            status = "⏭️  Pulado"
        elif result:
            status = "✅ Passou"
        else:
            status = "❌ Falhou"
        print(f"{test_name:20} {status}")
    
    all_passed = all(v for v in results.values() if v is not None)
    
    print("=" * 60)
    if all_passed:
        print("✅ Todos os testes passaram! Você está pronto para usar.")
    else:
        print("❌ Alguns testes falharam. Verifique os erros acima.")
        sys.exit(1)

if __name__ == '__main__':
    main()

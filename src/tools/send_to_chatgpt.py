import os
import requests
import json
from ..config import (
    OPENAI_API_KEY,
    OPENAI_API_ENDPOINT,
    OPENAI_MODEL,
    OPENAI_MAX_TOKENS,
    OPENAI_TEMPERATURE,
    OPENAI_TIMEOUT,
    AI_RESPONSE_DIR,
)

def send_prompt_to_chatgpt(prompt_content: str, exec_id: str) -> dict:
    """
    Envia o prompt gerado para o ChatGPT e retorna a resposta.
    
    Args:
        prompt_content (str): Conteúdo completo do prompt para enviar ao ChatGPT
        exec_id (str): ID da execução para rastreabilidade
    
    Returns:
        dict: Dicionário com 'status', 'response', e 'error' (se houver)
    """
    if not OPENAI_API_KEY:
        return {
            'status': 'error',
            'error': 'OPENAI_API_KEY not configured',
            'response': None
        }
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {OPENAI_API_KEY}'
    }
    
    # Construir payload para a API do ChatGPT
    payload = {
        'model': OPENAI_MODEL,
        'messages': [
            {
                'role': 'user',
                'content': prompt_content
            }
        ],
        'temperature': OPENAI_TEMPERATURE,
        'max_tokens': OPENAI_MAX_TOKENS
    }
    
    try:
        print(f"[Exec {exec_id}] Enviando prompt para ChatGPT...")
        response = requests.post(OPENAI_API_ENDPOINT, headers=headers, json=payload, timeout=OPENAI_TIMEOUT)
        response.raise_for_status()
        
        data = response.json()
        
        # Extrair a resposta do ChatGPT
        if 'choices' in data and len(data['choices']) > 0:
            chatgpt_response = data['choices'][0]['message']['content']
            return {
                'status': 'success',
                'response': chatgpt_response,
                'error': None,
                'tokens_used': data.get('usage', {})
            }
        else:
            return {
                'status': 'error',
                'error': 'Resposta inesperada do ChatGPT',
                'response': None
            }
    
    except requests.exceptions.Timeout:
        return {
            'status': 'error',
            'error': 'Timeout ao conectar com ChatGPT',
            'response': None
        }
    except requests.exceptions.RequestException as e:
        return {
            'status': 'error',
            'error': f'Erro na requisição: {str(e)}',
            'response': None
        }
    except json.JSONDecodeError as e:
        return {
            'status': 'error',
            'error': f'Erro ao decodificar resposta JSON: {str(e)}',
            'response': None
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': f'Erro inesperado: {str(e)}',
            'response': None
        }


def save_chatgpt_response(exec_id: str, response_data: dict, base_dir: str = None) -> str:
    """
    Salva a resposta do ChatGPT em um arquivo para rastreabilidade.
    
    Args:
        exec_id (str): ID da execução
        response_data (dict): Dicionário com os dados da resposta
        base_dir (str): Diretório base (default: ai_response/)
    
    Returns:
        str: Caminho do arquivo de resposta salvo
    """
    if base_dir is None:
        base_dir = str(AI_RESPONSE_DIR)
    
    os.makedirs(base_dir, exist_ok=True)
    
    response_file = os.path.join(base_dir, f"{exec_id}_chatgpt_response.txt")
    
    # Formatar o conteúdo do arquivo
    content = f"=== Resposta do ChatGPT ===\n"
    content += f"ID da Execução: {exec_id}\n"
    content += f"Status: {response_data.get('status', 'unknown')}\n"
    content += f"\n"
    
    if response_data.get('status') == 'success':
        content += f"--- Análise do ChatGPT ---\n"
        content += response_data.get('response', 'Sem resposta')
        if response_data.get('tokens_used'):
            content += f"\n\n--- Tokens Utilizados ---\n"
            content += f"Tokens de Entrada: {response_data['tokens_used'].get('prompt_tokens', 0)}\n"
            content += f"Tokens de Saída: {response_data['tokens_used'].get('completion_tokens', 0)}\n"
            content += f"Total: {response_data['tokens_used'].get('total_tokens', 0)}\n"
    else:
        content += f"--- Erro ---\n"
        content += response_data.get('error', 'Erro desconhecido')
    
    with open(response_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return response_file

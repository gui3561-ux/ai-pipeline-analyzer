"""
Camada de abstração para escolha entre diferentes provedores de IA.
Suporta ChatGPT (OpenAI) e Gemini (Google).
"""

from typing import Dict, Any
from ..config import AI_PROVIDER


def send_prompt_to_ai(prompt_content: str, exec_id: str) -> Dict[str, Any]:
    """
    Envia o prompt para o provedor de IA configurado.
    
    Args:
        prompt_content (str): Conteúdo do prompt
        exec_id (str): ID da execução
    
    Returns:
        dict: Resposta da IA com 'status', 'response', 'error', 'tokens_used'
    """
    provider = AI_PROVIDER.lower().strip()
    
    if provider == "chatgpt":
        from .send_to_chatgpt import send_prompt_to_chatgpt
        return send_prompt_to_chatgpt(prompt_content, exec_id)
    
    elif provider == "gemini":
        from .send_to_gemini import send_prompt_to_gemini
        return send_prompt_to_gemini(prompt_content, exec_id)
    
    else:
        return {
            'status': 'error',
            'error': f'Provedor de IA inválido: "{AI_PROVIDER}". Use "chatgpt" ou "gemini" em config.py',
            'response': None,
            'tokens_used': {}
        }


def save_ai_response(exec_id: str, response_data: Dict[str, Any], base_dir: str = None) -> str:
    """
    Salva a resposta da IA no arquivo apropriado.
    
    Args:
        exec_id (str): ID da execução
        response_data (dict): Dados da resposta
        base_dir (str): Diretório base (opcional)
    
    Returns:
        str: Caminho do arquivo salvo
    """
    provider = AI_PROVIDER.lower().strip()
    
    if provider == "chatgpt":
        from .send_to_chatgpt import save_chatgpt_response
        return save_chatgpt_response(exec_id, response_data, base_dir)
    
    elif provider == "gemini":
        from .send_to_gemini import save_gemini_response
        return save_gemini_response(exec_id, response_data, base_dir)
    
    else:
        # Fallback: salvar erro em arquivo genérico
        import os
        from ..config import AI_RESPONSE_DIR
        
        if base_dir is None:
            base_dir = str(AI_RESPONSE_DIR)
        
        os.makedirs(base_dir, exist_ok=True)
        error_file = os.path.join(base_dir, f"{exec_id}_error.txt")
        
        with open(error_file, 'w', encoding='utf-8') as f:
            f.write(f"=== ERRO DE CONFIGURAÇÃO ===\n")
            f.write(f"Provedor de IA inválido: {AI_PROVIDER}\n")
            f.write(f"Use 'chatgpt' ou 'gemini' em config.py\n")
        
        return error_file


def get_provider_name() -> str:
    """
    Retorna o nome legível do provedor de IA atual.
    
    Returns:
        str: Nome do provedor (ex: "ChatGPT", "Gemini AI")
    """
    provider = AI_PROVIDER.lower().strip()
    
    if provider == "chatgpt":
        return "ChatGPT"
    elif provider == "gemini":
        return "Gemini AI"
    else:
        return f"Unknown ({AI_PROVIDER})"

import os
import json
from typing import Dict, Any

try:
    import google.generativeai as genai
except ImportError:
    genai = None

from ..config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_MAX_TOKENS,
    GEMINI_TEMPERATURE,
    GEMINI_TIMEOUT,
    AI_RESPONSE_DIR,
)


def send_prompt_to_gemini(prompt_content: str, exec_id: str) -> Dict[str, Any]:
    if genai is None:
        return {
            "status": "error",
            "error": "google-generativeai library not installed. Run: pip install google-generativeai",
            "response": None,
            "tokens_used": {}
        }
    
    if not GEMINI_API_KEY:
        return {
            "status": "error",
            "error": "GEMINI_API_KEY not configured in .env file",
            "response": None,
            "tokens_used": {}
        }
    
    try:
        print(f"[Exec {exec_id}]  Configurando Gemini AI...")
        print(f"[Exec {exec_id}]  Model: {GEMINI_MODEL}")
        
        genai.configure(api_key=GEMINI_API_KEY)
        
        generation_config = {
            "temperature": GEMINI_TEMPERATURE,
            "max_output_tokens": GEMINI_MAX_TOKENS,
            "top_p": 1,
        }
        
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            generation_config=generation_config
        )
        
        print(f"[Exec {exec_id}]  Enviando prompt para Gemini AI...")
        
        response = model.generate_content(prompt_content)
        
        if response and response.text:
            gemini_response = response.text
            
            tokens_used = {}
            try:
                if hasattr(response, "usage_metadata"):
                    tokens_used = {
                        "prompt_tokens": getattr(response.usage_metadata, "prompt_token_count", 0),
                        "completion_tokens": getattr(response.usage_metadata, "candidates_token_count", 0),
                        "total_tokens": getattr(response.usage_metadata, "total_token_count", 0)
                    }
            except Exception:
                pass
            
            print(f"[Exec {exec_id}]  Resposta recebida do Gemini AI com sucesso!")
            
            return {
                "status": "success",
                "response": gemini_response,
                "error": None,
                "tokens_used": tokens_used,
                "model": GEMINI_MODEL
            }
        else:
            return {
                "status": "error",
                "error": "Resposta vazia do Gemini AI",
                "response": None,
                "tokens_used": {}
            }
    
    except Exception as e:
        error_msg = str(e)
        print(f"[Exec {exec_id}]  Erro: {error_msg}")
        
        return {
            "status": "error",
            "error": f"Erro ao conectar com Gemini AI: {error_msg}",
            "response": None,
            "tokens_used": {}
        }


def save_gemini_response(exec_id: str, response_data: Dict[str, Any], base_dir: str = None) -> str:
    if base_dir is None:
        base_dir = str(AI_RESPONSE_DIR)
    
    os.makedirs(base_dir, exist_ok=True)
    
    response_file = os.path.join(base_dir, f"{exec_id}_gemini_response.txt")
    
    content = f"=== Resposta do Gemini AI ===\n"
    content += f"ID da Execução: {exec_id}\n"
    content += f"Status: {response_data.get('status', 'unknown')}\n"
    content += f"Modelo: {GEMINI_MODEL}\n\n"
    
    if response_data.get("status") == "success":
        content += f"--- Análise do Gemini AI ---\n"
        content += response_data.get("response", "Sem resposta")
        
        tokens = response_data.get("tokens_used", {})
        if tokens:
            content += f"\n\n--- Tokens Utilizados ---\n"
            content += f"Tokens de Entrada: {tokens.get('prompt_tokens', 0)}\n"
            content += f"Tokens de Saída: {tokens.get('completion_tokens', 0)}\n"
            content += f"Total: {tokens.get('total_tokens', 0)}\n"
    else:
        content += f"--- Erro ---\n"
        content += response_data.get("error", "Erro desconhecido")
    
    with open(response_file, "w", encoding="utf-8") as f:
        f.write(content)
    
    return response_file

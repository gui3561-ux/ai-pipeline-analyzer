"""
Módulo para geração e gerenciamento de IDs de execução únicos.
"""
import os
import time


def generate_exec_id(control_file_path: str) -> str:
    """
    Gera um ID único de execução baseado em sequência + timestamp.
    
    Args:
        control_file_path: Caminho para o arquivo de controle de sequência
    
    Returns:
        str: ID no formato {sequencia}_{timestamp}
    """
    # Buscar último id usado em arquivo de controle
    if os.path.exists(control_file_path):
        with open(control_file_path, 'r', encoding='utf-8') as f:
            last_id = int(f.read().strip() or '0')
    else:
        last_id = 0
    
    new_seq = last_id + 1
    timestamp = int(time.time())
    exec_id = f"{new_seq}_{timestamp}"
    
    # Salvar novo sequencial
    with open(control_file_path, 'w', encoding='utf-8') as f:
        f.write(str(new_seq))
    
    return exec_id

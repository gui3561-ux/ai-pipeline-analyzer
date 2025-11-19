"""
Módulo para análise de arquivos solicitados pela IA (segunda etapa).
"""
import os
import re
from typing import List
from .logging_helper import log


def extract_requested_files(response_text: str) -> List[str]:
    """
    Extrai lista de arquivos solicitados da resposta da IA.
    
    Args:
        response_text: Texto da resposta da IA
    
    Returns:
        list: Lista de caminhos de arquivos solicitados
    """
    files_match = re.search(
        r'Lista de arquivos necessários:(.*?)(?:Motivo da solicitação:|$)', 
        response_text, 
        re.DOTALL | re.IGNORECASE
    )
    
    requested_files = []
    if files_match:
        files_text = files_match.group(1)
        # Extrair caminhos de arquivo (linhas que começam com -, *, ou contêm /)
        for line in files_text.split('\n'):
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('*') or '/' in line):
                # Limpar marcadores de lista e formatação markdown
                file_path = line.lstrip('-*• ').strip()
                # Remover crases, aspas e outros caracteres de formatação
                file_path = file_path.strip('`"\'')
                if file_path:
                    requested_files.append(file_path)
    
    return requested_files


def check_if_files_requested(response_text: str) -> bool:
    """
    Verifica se a IA solicitou análise de arquivos.
    
    Args:
        response_text: Texto da resposta da IA
    
    Returns:
        bool: True se arquivos foram solicitados
    """
    return ('Arquivos Necessários: true' in response_text or 
            'Arquivos Necessários: "true"' in response_text)


def read_local_file(exec_id: str, commit_id: str, file_path: str) -> str:
    """
    Lê o conteúdo de um arquivo salvo localmente no diretório azure_files/{exec_id}_{commit_id}/
    
    Args:
        exec_id: ID da execução
        commit_id: ID do commit
        file_path: Caminho relativo do arquivo (ex: package.json, devops/Dockerfile)
    
    Returns:
        Conteúdo do arquivo ou None se não encontrado
    """
    # Remover barra inicial se existir
    if file_path.startswith('/'):
        file_path = file_path[1:]
    
    # Construir caminho completo no formato {exec_id}_{commit_id}
    local_path = os.path.join('azure_files', f"{exec_id}_{commit_id}", file_path)
    
    if os.path.exists(local_path):
        try:
            with open(local_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            log(f"   ⚠️  Erro ao ler arquivo local {local_path}: {e}", level="ERROR")
            return None
    return None


def fetch_files_content(
    requested_files: List[str],
    exec_id: str,
    commit_id: str
) -> List[str]:
    """
    Busca conteúdo dos arquivos solicitados apenas do commit local.
    
    Args:
        requested_files: Lista de caminhos de arquivos
        exec_id: ID da execução
        commit_id: ID do commit
    
    Returns:
        list: Lista com conteúdo dos arquivos encontrados
    """
    log("\n📥 Buscando conteúdo dos arquivos solicitados...")
    log(f"   Arquivos: {', '.join(requested_files)}")
    
    commit_files_content = []
    
    for file_path in requested_files:
        # Ler apenas do diretório local (arquivos do commit empacotados)
        try:
            commit_content = read_local_file(exec_id, commit_id, file_path)
            if commit_content:
                commit_files_content.append(f"=== Arquivo: {file_path} ===\n{commit_content}\n")
                log(f"   ✅ {file_path} (encontrado no commit)")
            else:
                log(f"   ⚠️  {file_path} não encontrado no commit")
        except Exception as e:
            log(f"   ❌ Erro ao ler {file_path}: {e}", level="ERROR")
    
    return commit_files_content

"""Azure DevOps Items API integration: lista arquivos de uma branch."""

import requests
from .azure_auth import get_auth, get_base_url, API_VERSION
from ..tools.logging_helper import log

def list_branch_files(project: str, repo_id: str, branch_name: str, commit_id: str = None) -> list:
    """
    Lista todos os arquivos existentes na branch informada.
    Args:
        project: nome do projeto
        repo_id: id do repositório
        branch_name: nome da branch (ex: develop, main, feature/xyz)
        commit_id: commit SHA (opcional, usado como fallback se branch falhar)
    Returns:
        Lista de caminhos de arquivos
    """
    from urllib.parse import quote
    
    auth = get_auth()
    base_url = get_base_url()
    
    log(f"\n[DEBUG] Buscando arquivos da branch:")
    log(f"  Project: {project}")
    log(f"  Repo ID: {repo_id}")
    log(f"  Branch: {branch_name}")
    if commit_id:
        log(f"  Commit ID (fallback): {commit_id[:8]}...")
    
    # Tentar buscar pela branch primeiro
    # Nota: branch_name já deve estar sem o prefixo "refs/heads/"
    # A API aceita branch names com "/" (ex: feature/xyz) diretamente
    url = f"{base_url}/{project}/_apis/git/repositories/{repo_id}/items?scopePath=/&recursionLevel=full&versionDescriptor.version={quote(branch_name)}&versionDescriptor.versionType=branch&api-version={API_VERSION}"
    
    log(f"  Tentativa 1 - Por branch:")
    log(f"    URL: {url}")
    
    try:
        resp = requests.get(url, auth=auth, timeout=30)
        log(f"    Status Code: {resp.status_code}")

        if resp.status_code == 200:
            data = resp.json()
            items = data.get('value', [])
            
            log(f"    ✅ Total de items retornados: {len(items)}")
            
            # Filtrar apenas arquivos (blobs), não pastas (trees)
            files = [item.get('path') for item in items if item.get('gitObjectType') == 'blob']
            log(f"    ✅ Total de arquivos (blobs): {len(files)}")
            
            return files
        else:
            log(f"    ⚠️  Branch não encontrada (404). Response: {resp.text[:200]}")
            
            # Se falhou e temos commit_id, tentar buscar pelo commit
            if commit_id:
                log(f"  Tentativa 2 - Por commit ID:")
                commit_url = f"{base_url}/{project}/_apis/git/repositories/{repo_id}/items?scopePath=/&recursionLevel=full&versionDescriptor.version={commit_id}&versionDescriptor.versionType=commit&api-version={API_VERSION}"
                log(f"    URL: {commit_url}")
                
                resp2 = requests.get(commit_url, auth=auth, timeout=30)
                log(f"    Status Code: {resp2.status_code}")
                
                if resp2.status_code == 200:
                    data = resp2.json()
                    items = data.get('value', [])
                    log(f"    ✅ Total de items retornados: {len(items)}")
                    
                    files = [item.get('path') for item in items if item.get('gitObjectType') == 'blob']
                    log(f"    ✅ Total de arquivos (blobs): {len(files)}")
                    
                    return files
                else:
                    log(f"    ❌ Commit também falhou. Response: {resp2.text[:200]}")
                    return []
            else:
                return []
            
    except Exception as e:
        log(f"[ERRO] Erro ao buscar arquivos: {e}", level="ERROR")
        import traceback
        traceback.print_exc()
        return []


def get_file_content_from_branch(project: str, repo_id: str, branch_name: str, file_path: str) -> str:
    """
    Busca o conteúdo de um arquivo específico de uma branch.
    Args:
        project: nome do projeto
        repo_id: id do repositório
        branch_name: nome da branch (ex: develop, main, feature/xyz)
        file_path: caminho do arquivo (ex: /src/main.py)
    Returns:
        Conteúdo do arquivo como string, ou None se não encontrado
    """
    from urllib.parse import quote
    
    auth = get_auth()
    base_url = get_base_url()
    
    # Garantir que file_path começa com /
    if not file_path.startswith('/'):
        file_path = '/' + file_path
    
    url = f"{base_url}/{project}/_apis/git/repositories/{repo_id}/items?path={quote(file_path)}&versionDescriptor.version={quote(branch_name)}&versionDescriptor.versionType=branch&includeContent=true&api-version={API_VERSION}"
    
    try:
        resp = requests.get(url, auth=auth, timeout=30)
        
        if resp.status_code == 200:
            data = resp.json()
            content = data.get('content')
            return content
        else:
            log(f"    ⚠️  Arquivo {file_path} não encontrado na branch {branch_name} (status {resp.status_code})")
            return None
            
    except Exception as e:
        log(f"    ❌ Erro ao buscar arquivo {file_path}: {e}", level="ERROR")
        return None


def get_file_content_from_commit(project: str, repo_id: str, commit_id: str, file_path: str) -> str:
    """
    Busca o conteúdo de um arquivo específico de um commit.
    Args:
        project: nome do projeto
        repo_id: id do repositório
        commit_id: commit SHA
        file_path: caminho do arquivo (ex: /src/main.py)
    Returns:
        Conteúdo do arquivo como string, ou None se não encontrado
    """
    from urllib.parse import quote
    
    auth = get_auth()
    base_url = get_base_url()
    
    # Garantir que file_path começa com /
    if not file_path.startswith('/'):
        file_path = '/' + file_path
    
    url = f"{base_url}/{project}/_apis/git/repositories/{repo_id}/items?path={quote(file_path)}&versionDescriptor.version={commit_id}&versionDescriptor.versionType=commit&includeContent=true&api-version={API_VERSION}"
    
    try:
        resp = requests.get(url, auth=auth, timeout=30)
        
        if resp.status_code == 200:
            data = resp.json()
            content = data.get('content')
            return content
        else:
            log(f"    ⚠️  Arquivo {file_path} não encontrado no commit {commit_id[:8]}... (status {resp.status_code})")
            return None
            
    except Exception as e:
        log(f"    ❌ Erro ao buscar arquivo {file_path}: {e}", level="ERROR")
        return None

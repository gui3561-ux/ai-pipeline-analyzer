"""
Módulo para parsing e extração de dados do webhook do Azure DevOps.
"""
from typing import Dict, Any


def extract_webhook_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extrai informações relevantes do webhook do Azure DevOps.
    
    Args:
        data: JSON do webhook
    
    Returns:
        dict: Dados extraídos (build_id, project_name, repo_id, commit_id, branch_name, etc.)
    """
    resource_data = data.get('resource', {})
    
    # Extrair branch name e limpar prefixo refs/heads/
    source_branch = resource_data.get('sourceBranch', '')
    if source_branch and source_branch.startswith('refs/heads/'):
        branch_name = source_branch.replace('refs/heads/', '', 1)
    elif source_branch:
        branch_name = source_branch
    else:
        branch_name = 'main'
    
    return {
        'build_id': resource_data.get('id'),
        'build_number': resource_data.get('buildNumber'),
        'status': resource_data.get('status'),
        'result': resource_data.get('result'),
        'project_name': resource_data.get('project', {}).get('name'),
        'repo_id': resource_data.get('repository', {}).get('id'),
        'commit_id': resource_data.get('sourceVersion'),
        'branch_name': branch_name,
        'source_branch': source_branch,
    }


def is_failed_build(data: Dict[str, Any]) -> bool:
    """
    Verifica se o webhook é de um build que falhou.
    
    Args:
        data: JSON do webhook
    
    Returns:
        bool: True se for um build que falhou
    """
    return (data.get('eventType') == 'build.complete' and 
            data.get('resource', {}).get('status') == 'failed')

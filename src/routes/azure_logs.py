"""Azure DevOps Build Logs API integration."""

from typing import Optional, List

import requests

from .azure_auth import get_auth, get_base_url, API_VERSION
from ..tools.logging_helper import log


def get_build_logs_list(project: str, build_id: str) -> list:
    """
    Fetch the list of available logs for a build.
    
    Args:
        project: Azure DevOps project name/ID
        build_id: Build ID to fetch logs for
        
    Returns:
        List of log records, or empty list on error
    """
    auth = get_auth()
    base_url = get_base_url()
    
    logs_url = f"{base_url}/{project}/_apis/build/builds/{build_id}/logs?api-version={API_VERSION}"
    
    log(f"\n[AZURE API] get_build_logs_list")
    log(f"  URL: {logs_url}")
    
    try:
        resp = requests.get(logs_url, auth=auth, timeout=30)
        log(f"  Status: {resp.status_code}")
        resp.raise_for_status()
        data = resp.json()
        logs = data.get('logs', [])
        log(f"  Logs encontrados: {len(logs)}")
        return logs
    except Exception as e:
        log(f"  ❌ Erro: {e}", level="ERROR")
        return []


def get_log_content(log_url: str) -> str:
    """
    Fetch content from a specific log URL.
    
    Args:
        log_url: Direct URL to the log file
        
    Returns:
        Log content as string, or empty string on error
    """
    auth = get_auth()
    
    log(f"\n[AZURE API] get_log_content")
    log(f"  URL: {log_url}")
    
    try:
        resp = requests.get(log_url, auth=auth, timeout=30)
        log(f"  Status: {resp.status_code}")
        resp.raise_for_status()
        content = resp.text
        log(f"  Tamanho do conteúdo: {len(content)} caracteres")
        return content
    except Exception as e:
        log(f"  ❌ Erro: {e}", level="ERROR")
        return ""


def get_specific_log(project: str, build_id: str, log_id: int) -> str:
    """
    Fetch content of a specific log by ID.
    
    Args:
        project: Azure DevOps project name/ID
        build_id: Build ID
        log_id: Log ID
        
    Returns:
        Log content as string, or empty string on error
    """
    auth = get_auth()
    base_url = get_base_url()
    
    log_url = f"{base_url}/{project}/_apis/build/builds/{build_id}/logs/{log_id}?api-version={API_VERSION}"
    
    log(f"\n[AZURE API] get_specific_log")
    log(f"  URL: {log_url}")
    
    try:
        resp = requests.get(log_url, auth=auth, timeout=30)
        log(f"  Status: {resp.status_code}")
        resp.raise_for_status()
        content = resp.text
        log(f"  Tamanho do conteúdo: {len(content)} caracteres")
        return content
    except Exception as e:
        log(f"  ❌ Erro: {e}", level="ERROR")
        return ""


def fetch_all_logs_content(project: str, build_id: str) -> str:
    """
    Fetch and concatenate content from all available logs for a build.
    
    Args:
        project: Azure DevOps project name/ID
        build_id: Build ID
        
    Returns:
        Concatenated log content, or empty string if no logs found
    """
    logs_list = get_build_logs_list(project, build_id)
    
    if not logs_list:
        log(f"No logs found for build {build_id}")
        return ""
    
    all_content = []
    
    for log_record in logs_list:
        log_id = log_record.get('id')
        log_url = log_record.get('url')
        
        if not log_url:
            continue
        
        # Try fetching from the direct log URL first
        content = get_log_content(log_url)
        
        # If that didn't work, try the API endpoint
        if not content and log_id:
            content = get_specific_log(project, build_id, log_id)
        
        if content:
            all_content.append(content)
    
    return "\n".join(all_content) if all_content else ""

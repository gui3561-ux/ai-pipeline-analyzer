"""Azure DevOps Timeline API integration."""

import requests
from typing import Optional, List

from .azure_auth import get_auth, get_base_url, API_VERSION
from ..tools.logging_helper import log


def get_timeline_records(project: str, build_id: str) -> list:
    """
    Fetch timeline records for a build.
    
    Args:
        project: Azure DevOps project name/ID
        build_id: Build ID to fetch timeline for
        
    Returns:
        List of timeline records, or empty list on error
    """
    auth = get_auth()
    base_url = get_base_url()
    
    timeline_url = f"{base_url}/{project}/_apis/build/builds/{build_id}/timeline?api-version={API_VERSION}"
    
    log(f"\n[AZURE API] get_timeline_records")
    log(f"  URL: {timeline_url}")
    
    try:
        resp = requests.get(timeline_url, auth=auth, timeout=30)
        log(f"  Status: {resp.status_code}")
        resp.raise_for_status()
        data = resp.json()
        records = data.get('records', [])
        log(f"  Records encontrados: {len(records)}")
        
        # Contar tipos de records
        types_count = {}
        for rec in records:
            rec_type = rec.get('type', 'Unknown')
            types_count[rec_type] = types_count.get(rec_type, 0) + 1
        log(f"  Tipos: {types_count}")
        
        return records
    except Exception as e:
        log(f"  ❌ Erro: {e}", level="ERROR")
        return []


def find_failed_task(timeline_records: list) -> Optional[dict]:
    """
    Find the first failed task in timeline records.
    
    Args:
        timeline_records: List of timeline records from get_timeline_records()
        
    Returns:
        Failed task record or None if no failure found
    """
    for record in timeline_records:
        if record.get('type') == 'Task' and record.get('result') == 'failed':
            return record
    return None

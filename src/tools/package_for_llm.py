import os
import json
import time
import zipfile
from pathlib import Path
from urllib.parse import quote

import requests

from ..config import AZURE_ORGANIZATION, AZURE_PAT
from .logging_helper import log


API_VERSION = "7.0"


def package_commit_files(repo_id: str, commit_id: str, build_id: str, project: str, exec_id: str = None, build_number: str = None, out_base: str = "azure_files") -> str:
    """
    Fetch files changed in a commit from Azure DevOps, copy the saved build log and produce a zip.

    Returns path to generated zip file.
    """
    org_url = f"https://dev.azure.com/{AZURE_ORGANIZATION}"
    auth = ('', AZURE_PAT)

    # Criar diretório no formato {exec_id}_{commit_id}
    if exec_id:
        out_dir = Path(out_base) / f"{exec_id}_{commit_id}"
    else:
        out_dir = Path(out_base) / commit_id
    
    if out_dir.exists():
        # ensure unique output (append timestamp)
        out_dir = Path(out_base) / f"{exec_id or commit_id}_{commit_id}_{int(time.time())}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1) get list of changes for the commit
    changes_url = f"{org_url}/{project}/_apis/git/repositories/{repo_id}/commits/{commit_id}/changes?api-version={API_VERSION}"
    
    log(f"\n[AZURE API] package_commit_files - get changes")
    log(f"  URL: {changes_url}")
    
    resp = requests.get(changes_url, auth=auth, timeout=30)
    log(f"  Status: {resp.status_code}")
    resp.raise_for_status()
    changes = resp.json().get('changes', [])
    log(f"  Mudanças encontradas: {len(changes)}")

    paths = []
    for ch in changes:
        item = ch.get('item') or {}
        path = item.get('path')
        change_type = ch.get('changeType') or item.get('changeType')
        # skip deletions
        if path and (change_type or '').lower() != 'delete':
            paths.append(path)

    # 2) download each file at the specified commit
    log(f"\n[AZURE API] Baixando {len(paths)} arquivos do commit...")
    for path in paths:
        enc_path = quote(path, safe='')
        # include versionType=commit to ensure the API interprets the version correctly
        items_url = f"{org_url}/{project}/_apis/git/repositories/{repo_id}/items?path={enc_path}&versionDescriptor.version={commit_id}&versionDescriptor.versionType=commit&includeContent=true&api-version={API_VERSION}"

        log(f"  Arquivo: {path}")
        log(f"    URL: {items_url[:120]}...")
        
        # try primary request
        try:
            r = requests.get(items_url, auth=auth, timeout=30)
            log(f"    Status: {r.status_code}")
        except Exception as e:
            log(f"    ❌ Exception: {e}", level="ERROR")
            r = None

        # if primary failed, try download=true as fallback
        if not r or r.status_code != 200:
            alt_url = f"{org_url}/{project}/_apis/git/repositories/{repo_id}/items?path={enc_path}&versionDescriptor.version={commit_id}&versionDescriptor.versionType=commit&includeContent=true&download=true&api-version={API_VERSION}"
            try:
                r = requests.get(alt_url, auth=auth, timeout=30)
            except Exception as e:
                log(f"Exception fetching fallback {path} from {alt_url}: {e}", level="ERROR")
                r = None

        if not r or r.status_code != 200:
            status = r.status_code if r else 'no-response'
            body = ''
            try:
                body = r.text[:500]
            except Exception:
                body = '<binary or no body>'
            log(f"Failed to fetch {path} (status={status}). Tried URLs:\n  {items_url}\n  {alt_url}\nResponse snippet: {body}", level="ERROR")
            continue

        # Received a successful response; try to extract content
        content = None
        try:
            j = r.json()
            # Azure may return a JSON with 'content' field
            content = j.get('content')
            if content is None:
                # sometimes the API returns raw text but content is absent
                content = r.text
        except ValueError:
            # response is not JSON -> assume raw bytes
            content = r.content

        local_path = out_dir / path.lstrip('/')
        local_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if isinstance(content, (bytes, bytearray)):
                local_path.write_bytes(content)
            else:
                # ensure string
                text = content if content is not None else ''
                local_path.write_text(text, encoding='utf-8')
            log(f"Saved {local_path}")
        except Exception as e:
            log(f"Error saving {path}: {e}", level="ERROR")

    # 3) copy saved log file (choose latest matching build_id_*.txt)
    # log_piperros lives at the project root (one level above 'src'), so go up two parents from this file
    logs_dir = Path(__file__).resolve().parents[2] / 'log_piperros'
    if logs_dir.exists():
        matches = sorted(logs_dir.glob(f"{build_id}_*.txt"))
        if matches:
            for log_file in matches:
                dest = out_dir / log_file.name
                dest.write_bytes(log_file.read_bytes())
                log(f"Copied log {log_file} -> {dest}")
        else:
            log(f"No saved log file found for build_id {build_id} in {logs_dir}")
    else:
        log(f"Logs directory not found: {logs_dir}")

    # 4) write metadata json
    metadata = {
        'commit_id': commit_id,
        'build_id': build_id,
        'build_number': build_number,
        'project': project,
        'repo_id': repo_id,
        'generated_at': int(time.time()),
    }
    (out_dir / 'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')

    # 5) create zip
    zip_path = Path(out_base) / f"{commit_id}.zip"
    # ensure unique zip name if exists
    if zip_path.exists():
        zip_path = Path(out_base) / f"{commit_id}_{int(time.time())}.zip"

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for f in out_dir.rglob('*'):
            if f.is_file():
                zf.write(f, arcname=str(f.relative_to(out_dir)))

    log(f"Wrote package: {zip_path}")
    return str(zip_path)


if __name__ == '__main__':
    # quick manual test (requires env/config)
    print('Run package_commit_files from code; this is a library.')

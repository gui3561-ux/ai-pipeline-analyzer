from datetime import datetime
from typing import Optional

_current_exec_id: Optional[str] = None


def set_current_exec_id(exec_id: str) -> None:
    """Set the current execution id used to prefix log lines."""
    global _current_exec_id
    _current_exec_id = exec_id


def _now_ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(message: str, level: str = "INFO") -> None:
    """Print a log line prefixed with exec_id and timestamp.

    Format: [<exec_id> YYYY-MM-DD HH:MM:SS] [LEVEL] message
    If exec_id is not set, it will print without exec_id.
    """
    prefix = f"[{_current_exec_id} {_now_ts()}]" if _current_exec_id else f"[{_now_ts()}]"
    print(f"{prefix} [{level}] {message}")


def get_prefix() -> str:
    return f"[{_current_exec_id} {_now_ts()}]" if _current_exec_id else f"[{_now_ts()}]"
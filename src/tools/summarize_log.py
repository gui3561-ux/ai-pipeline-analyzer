import re
from pathlib import Path
from typing import List, Tuple


def extract_error_blocks(lines: List[str], keywords: List[str], context: int = 3) -> List[Tuple[int, int]]:
    """Return list of (start, end) line indices (inclusive start, exclusive end) for error blocks."""
    idxs = []
    lower_keywords = [k.lower() for k in keywords]
    for i, line in enumerate(lines):
        t = line.lower()
        if any(k in t for k in lower_keywords):
            start = max(0, i - context)
            end = min(len(lines), i + context + 1)
            idxs.append((start, end))

    # merge overlapping ranges
    if not idxs:
        return []
    idxs.sort()
    merged = [idxs[0]]
    for s, e in idxs[1:]:
        last_s, last_e = merged[-1]
        if s <= last_e:
            merged[-1] = (last_s, max(last_e, e))
        else:
            merged.append((s, e))
    return merged


def blocks_to_text(lines: List[str], blocks: List[Tuple[int, int]]) -> str:
    out = []
    for s, e in blocks:
        out.append(''.join(lines[s:e]).rstrip())
        out.append('\n' + ('-' * 60) + '\n')
    return '\n'.join(out).strip()


def summarize_log_file(input_path: str, output_path: str, *,
                       keywords: List[str] = None, context_lines: int = 3, max_chars: int = 8000) -> str:
    """
    Read a log file, extract error-related blocks and write a compact summary to output_path.

    Returns the path written (as string).
    """
    if keywords is None:
        keywords = ['error', 'exception', 'failed', 'traceback', 'fail', 'fatal', 'panic', 'stderr']

    p = Path(input_path)
    if not p.exists():
        raise FileNotFoundError(input_path)

    raw = p.read_text(encoding='utf-8', errors='replace')
    # normalize CRLF
    raw = raw.replace('\r\n', '\n')
    lines = raw.split('\n')

    blocks = extract_error_blocks(lines, keywords, context=context_lines)

    summary_parts = []
    if not blocks:
        # no explicit errors found; fall back to last N lines
        tail = '\n'.join(lines[-200:])
        summary_parts.append('No explicit error keywords found. Including last 200 lines as context:\n')
        summary_parts.append(tail)
    else:
        summary_parts.append(f'Found {len(blocks)} error block(s) (context={context_lines} lines).')
        summary_parts.append('\n')
        summary_text = blocks_to_text(lines, blocks)
        summary_parts.append(summary_text)

    summary = '\n\n'.join(summary_parts).strip()

    # If too long, keep most recent part(s)
    if len(summary) > max_chars:
        # Keep last max_chars characters
        truncated = summary[-max_chars:]
        # attempt to drop a partial first line to avoid cutting mid-line
        nl = truncated.find('\n')
        if nl >= 0:
            # keep content after the first newline (may be empty)
            candidate = truncated[nl+1:]
        else:
            candidate = truncated

        # if candidate is empty or consists only of separators/whitespace,
        # fall back to the raw truncated slice to avoid producing an empty summary
        if not candidate.strip() or set(candidate.strip()) <= set('-'):
            candidate = truncated

        summary = '[TRUNCATED] Most recent content:\n' + candidate

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(summary, encoding='utf-8')
    return str(out_p)


if __name__ == '__main__':
    # quick manual run example
    import sys
    if len(sys.argv) < 3:
        print('Usage: summarize_log.py <input_log> <output_summary>')
    else:
        inp = sys.argv[1]
        out = sys.argv[2]
        print('Writing summary to', summarize_log_file(inp, out))

"""
context.py — source code context handling
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class SourceContext:
    filename: str
    error_line: int
    lines: list
    total_lines: int


def get_source_context(filename: str, error_line: int, window: int = 10) -> Optional[SourceContext]:
    """
    Get source context around an error line in a file.
    window = number of lines to show above and below the error line
    """
    if window < 0 or error_line < 1:
        return None
    if not filename or not os.path.exists(filename):
        return None

    try:
        with open(filename, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
    except (IOError, OSError):
        return None

    total = len(all_lines)
    if error_line > total:
        return None
    start = max(0, error_line - window - 1)
    end = min(total, error_line + window)

    lines = []
    for i, code in enumerate(all_lines[start:end], start=start + 1):
        lines.append((i, code.rstrip(), i == error_line))

    return SourceContext(
        filename=filename,
        error_line=error_line,
        lines=lines,
        total_lines=total,
    )


def format_context_for_llm(context: Optional[SourceContext]) -> str:

    if not context:
        return "Source code unavailable."

    lines_text = []
    for line_num, code, is_error in context.lines:
        marker = ">>>" if is_error else "   "
        lines_text.append(f"{marker} {line_num:4d} | {code}")

    return (
        f"File: {context.filename}\n"
        f"Total lines: {context.total_lines}\n\n"
        + "\n".join(lines_text)
    )
"""
context.py — Error wali file ka source code padhta hai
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
    Error wali file kholo aur error line ke aas paas ki lines nikalo.
    window = kitni lines upar aur neeche dikhani hain
    """
    if not filename or not os.path.exists(filename):
        return None

    try:
        with open(filename, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
    except (IOError, OSError):
        return None

    total = len(all_lines)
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
    """SourceContext ko LLM ke liye readable string mein convert karo."""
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
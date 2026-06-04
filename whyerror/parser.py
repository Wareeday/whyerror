import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ParsedError:
    error_type: str
    error_message: str
    filename: Optional[str]
    line_number: Optional[int]
    function_name: Optional[str]
    full_traceback: str
    all_frames: list = field(default_factory=list)


def parse_traceback(raw: str) -> Optional["ParsedError"]:
    """
    Parse a Python traceback string into structured data.
    Returns None if no valid traceback found.
    """
    if not raw:
        return None
    has_error = any(kw in raw for kw in ["Traceback", "Error", "Exception", "SyntaxError"])
    if not has_error:
        return None

    # Extract all stack frames
    frame_pattern = re.compile(r'File "(.+?)", line (\d+)(?:, in (.+))?')
    frames = []
    for match in frame_pattern.finditer(raw):
        frames.append({
            "filename": match.group(1),
            "line_number": int(match.group(2)),
            "function_name": match.group(3) or "<module>",
        })

    last_frame = frames[-1] if frames else None

    # Extract error type and message from last non-empty line
    lines = raw.strip().splitlines()
    error_type = "UnknownError"
    error_message = ""

    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        match = re.match(
            r'^([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*'
            r'(?:Error|Exception|Warning|Interrupt|Exit|Stop|Break|fault|Kill))\s*:?\s*(.*)',
            line
        )
        if match:
            error_type = match.group(1)
            error_message = match.group(2).strip()
            break
        colon = re.match(r'^([A-Za-z][A-Za-z0-9_]*):\s*(.+)$', line)
        if colon and not line.startswith("File ") and not line.startswith("  "):
            error_type = colon.group(1)
            error_message = colon.group(2).strip()
            break

    # SyntaxError special case
    if "SyntaxError" in raw and not last_frame:
        m = re.search(r'File "(.+?)", line (\d+)', raw)
        if m:
            last_frame = {"filename": m.group(1), "line_number": int(m.group(2)), "function_name": "<module>"}

    return ParsedError(
        error_type=error_type,
        error_message=error_message,
        filename=last_frame["filename"] if last_frame else None,
        line_number=last_frame["line_number"] if last_frame else None,
        function_name=last_frame["function_name"] if last_frame else None,
        full_traceback=raw,
        all_frames=frames,
    )
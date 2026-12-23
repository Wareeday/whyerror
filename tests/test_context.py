"""
Tests for context.py
Run: python tests/test_context.py
"""

import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from whyerror.context import get_source_context, format_context_for_llm


def _make_temp_file(content: str) -> str:
    """Test ke liye temporary Python file banao."""
    f = tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False)
    f.write(content)
    f.close()
    return f.name


SAMPLE_CODE = """\
def get_user(data):
    name = data['name']
    age  = data['age']
    city = data['city']
    return name, age, city

def main():
    user = {"name": "Fatima", "age": 22}
    get_user(user)

if __name__ == "__main__":
    main()
"""


def test_basic_context():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        ctx = get_source_context(path, error_line=3)
        assert ctx is not None
        assert ctx.filename == path
        assert ctx.error_line == 3
        assert ctx.total_lines == 12
    finally:
        os.unlink(path)


def test_error_line_marked():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        ctx = get_source_context(path, error_line=3)
        error_lines = [(ln, code) for ln, code, is_err in ctx.lines if is_err]
        assert len(error_lines) == 1
        assert error_lines[0][0] == 3
        assert "data['age']" in error_lines[0][1]
    finally:
        os.unlink(path)


def test_window_size():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        # window=2 matlab sirf 2 lines upar aur neeche
        ctx = get_source_context(path, error_line=5, window=2)
        line_numbers = [ln for ln, _, _ in ctx.lines]
        assert min(line_numbers) >= 3
        assert max(line_numbers) <= 7
    finally:
        os.unlink(path)


def test_file_not_found():
    ctx = get_source_context("/nonexistent/path/file.py", error_line=10)
    assert ctx is None


def test_none_filename():
    ctx = get_source_context(None, error_line=5)
    assert ctx is None


def test_format_for_llm_contains_arrow():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        ctx = get_source_context(path, error_line=3)
        text = format_context_for_llm(ctx)
        assert ">>>" in text           # error line marker
        assert "File:" in text
        assert "Total lines:" in text
    finally:
        os.unlink(path)


def test_format_none_context():
    text = format_context_for_llm(None)
    assert "unavailable" in text.lower()


def test_first_line_error():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        ctx = get_source_context(path, error_line=1)
        assert ctx is not None
        line_numbers = [ln for ln, _, _ in ctx.lines]
        assert 1 in line_numbers
    finally:
        os.unlink(path)


def test_invalid_context_bounds():
    path = _make_temp_file("first\nsecond\n")
    try:
        for line, window in [(0, 1), (-1, 1), (3, 1), (1, -1)]:
            assert get_source_context(path, line, window) is None
        assert get_source_context(path, 2, 0).lines == [(2, "second", True)]
    finally:
        os.unlink(path)


def test_last_line_error():
    path = _make_temp_file(SAMPLE_CODE)
    try:
        ctx = get_source_context(path, error_line=12)
        assert ctx is not None
        line_numbers = [ln for ln, _, _ in ctx.lines]
        assert 12 in line_numbers
    finally:
        os.unlink(path)


if __name__ == "__main__":
    tests = [
        test_basic_context,
        test_error_line_marked,
        test_window_size,
        test_file_not_found,
        test_none_filename,
        test_format_for_llm_contains_arrow,
        test_format_none_context,
        test_first_line_error,
        test_invalid_context_bounds,
        test_last_line_error,
    ]

    passed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
        except Exception as e:
            print(f"  ERROR {t.__name__}: {e}")

    print(f"\n{passed}/{len(tests)} tests passed")
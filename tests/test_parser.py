"""
Tests for parser.py
Run: python -m pytest tests/
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from whyerror.parser import parse_traceback


KEYERROR_TRACEBACK = """Traceback (most recent call last):
  File "app.py", line 47, in get_user
    name = user['user_id']
KeyError: 'user_id'"""

TYPEERROR_TRACEBACK = """Traceback (most recent call last):
  File "calc.py", line 12, in add
    return a + b
TypeError: unsupported operand type(s) for +: 'int' and 'str'"""

IMPORT_ERROR = """Traceback (most recent call last):
  File "main.py", line 1, in <module>
    import pandas
ModuleNotFoundError: No module named 'pandas'"""


def test_keyerror_parsing():
    result = parse_traceback(KEYERROR_TRACEBACK)
    assert result is not None
    assert result.error_type == "KeyError"
    assert "user_id" in result.error_message
    assert result.filename == "app.py"
    assert result.line_number == 47


def test_typeerror_parsing():
    result = parse_traceback(TYPEERROR_TRACEBACK)
    assert result is not None
    assert result.error_type == "TypeError"
    assert result.filename == "calc.py"
    assert result.line_number == 12


def test_import_error():
    result = parse_traceback(IMPORT_ERROR)
    assert result is not None
    assert result.error_type == "ModuleNotFoundError"


def test_empty_input():
    assert parse_traceback("") is None
    assert parse_traceback("   ") is None


def test_no_traceback():
    assert parse_traceback("hello world normal output") is None


def test_frames_extracted():
    result = parse_traceback(KEYERROR_TRACEBACK)
    assert len(result.all_frames) == 1
    assert result.all_frames[0]["function_name"] == "get_user"
    assert result.all_frames[0]["line_number"] == 47


if __name__ == "__main__":
    tests = [
        test_keyerror_parsing,
        test_typeerror_parsing,
        test_import_error,
        test_empty_input,
        test_no_traceback,
        test_frames_extracted,
    ]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")

    print(f"\n{passed}/{len(tests)} tests passed")
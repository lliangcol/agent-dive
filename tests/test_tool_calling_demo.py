"""Unit tests for examples/tool-calling-demo/demo.py"""

from __future__ import annotations

import importlib.util
import runpy
import subprocess
import sys
import threading
from pathlib import Path

import pytest

_DEMO = Path(__file__).resolve().parents[1] / "examples" / "tool-calling-demo" / "demo.py"
_spec = importlib.util.spec_from_file_location("tool_calling_demo", _DEMO)
_mod = importlib.util.module_from_spec(_spec)
sys.modules["tool_calling_demo"] = _mod  # required for dataclasses to resolve __module__
_spec.loader.exec_module(_mod)

Param = _mod.Param
ToolSpec = _mod.ToolSpec
ToolRegistry = _mod.ToolRegistry
build_registry = _mod.build_registry
_validate_args = _mod._validate_args


# ---------------------------------------------------------------------------
# Registration and listing
# ---------------------------------------------------------------------------

def test_build_registry_has_expected_tools():
    reg = build_registry()
    assert set(reg.names()) == {"add", "multiply", "word_count", "truncate"}


def test_names_are_sorted():
    reg = build_registry()
    assert reg.names() == sorted(reg.names())


def test_register_custom_tool():
    reg = ToolRegistry()
    reg.register(ToolSpec(
        name="noop",
        description="Does nothing.",
        params=[],
        fn=lambda: None,
    ))
    assert "noop" in reg.names()


# ---------------------------------------------------------------------------
# Successful execution
# ---------------------------------------------------------------------------

def test_execute_add():
    reg = build_registry()
    r = reg.execute("add", {"a": 3, "b": 4})
    assert r["ok"] is True
    assert r["result"] == 7.0


def test_execute_multiply():
    reg = build_registry()
    r = reg.execute("multiply", {"a": 6, "b": 7})
    assert r["ok"] is True
    assert r["result"] == 42.0


def test_execute_word_count():
    reg = build_registry()
    r = reg.execute("word_count", {"text": "the quick brown fox"})
    assert r["ok"] is True
    assert r["result"] == 4


def test_execute_truncate_long():
    reg = build_registry()
    r = reg.execute("truncate", {"text": "Hello, world!", "max_chars": 5})
    assert r["ok"] is True
    assert r["result"] == "Hello..."


def test_execute_truncate_short():
    reg = build_registry()
    r = reg.execute("truncate", {"text": "Hi", "max_chars": 10})
    assert r["ok"] is True
    assert r["result"] == "Hi"


# ---------------------------------------------------------------------------
# Type coercion
# ---------------------------------------------------------------------------

def test_execute_coerces_string_to_float():
    reg = build_registry()
    r = reg.execute("add", {"a": "3", "b": "4"})
    assert r["ok"] is True
    assert r["result"] == 7.0


def test_execute_coerces_float_string_to_int_for_truncate():
    reg = build_registry()
    r = reg.execute("truncate", {"text": "Hello!", "max_chars": "3"})
    assert r["ok"] is True
    assert r["result"] == "Hel..."


# ---------------------------------------------------------------------------
# Error passback
# ---------------------------------------------------------------------------

def test_execute_unknown_tool_returns_error_passback():
    reg = build_registry()
    r = reg.execute("no_such_tool", {})
    assert r["ok"] is False
    assert "error" in r["result"]
    assert "unknown tool" in r["result"]["error"]


def test_execute_bad_type_returns_error_passback():
    reg = build_registry()
    r = reg.execute("add", {"a": "not_a_number", "b": 1})
    assert r["ok"] is False
    assert r["result"]["type"] == "TypeError"
    assert "param" in r["result"]["error"]


def test_execute_missing_required_param_returns_error_passback():
    reg = build_registry()
    r = reg.execute("add", {"a": 3})  # b missing
    assert r["ok"] is False
    assert "missing required param" in r["result"]["error"]


def test_execute_unexpected_param_returns_error_passback():
    reg = build_registry()
    r = reg.execute("add", {"a": 1, "b": 2, "ignored": 3})
    assert r["ok"] is False
    assert "unexpected params" in r["result"]["error"]


def test_execute_rejects_negative_truncate_length():
    reg = build_registry()
    r = reg.execute("truncate", {"text": "hello", "max_chars": -1})
    assert r["ok"] is False
    assert "non-negative" in r["result"]["error"]


@pytest.mark.parametrize(
    ("tool_name", "args"),
    [
        ("add", {"a": True, "b": 1}),
        ("truncate", {"text": "hello", "max_chars": 1.5}),
    ],
)
def test_execute_rejects_lossy_numeric_coercion(tool_name, args):
    record = build_registry().execute(tool_name, args)
    assert record["ok"] is False
    assert record["result"]["type"] == "TypeError"


def test_execute_non_dict_args_returns_error_and_is_logged():
    registry = build_registry()
    record = registry.execute("add", [1, 2])  # type: ignore[arg-type]
    assert record["ok"] is False
    assert "args must be a dict" in record["result"]["error"]
    assert registry.log()[0] == record


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

def test_log_accumulates_entries():
    reg = build_registry()
    reg.execute("add", {"a": 1, "b": 2})
    reg.execute("multiply", {"a": 2, "b": 3})
    assert len(reg.log()) == 2


def test_log_entry_has_latency():
    reg = build_registry()
    reg.execute("add", {"a": 1, "b": 2})
    entry = reg.log()[0]
    assert "latency_ms" in entry
    assert entry["latency_ms"] >= 0


def test_log_entry_contains_tool_name_and_args():
    reg = build_registry()
    reg.execute("word_count", {"text": "hello world"})
    entry = reg.log()[0]
    assert entry["tool"] == "word_count"
    assert entry["args"] == {"text": "hello world"}


def test_log_returns_copy_not_reference():
    reg = build_registry()
    reg.execute("add", {"a": 1, "b": 2})
    snapshot = reg.log()
    snapshot.append({"dummy": True})
    assert len(reg.log()) == 1  # internal log not modified


def test_log_returns_deep_copy_and_return_record_isolated():
    reg = build_registry()
    record = reg.execute("add", {"a": 1, "b": 2})
    record["args"]["a"] = 999
    snapshot = reg.log()
    snapshot[0]["args"]["b"] = 999
    assert reg.log()[0]["args"] == {"a": 1, "b": 2}


def test_log_handles_non_copyable_tool_result():
    reg = ToolRegistry()
    reg.register(ToolSpec(
        name="lock",
        description="Return a non-copyable object.",
        params=[],
        fn=threading.Lock,
    ))
    record = reg.execute("lock", {})
    assert record["ok"] is True
    assert isinstance(reg.log()[0]["result"], str)


def test_failed_call_still_logged():
    reg = build_registry()
    reg.execute("no_such_tool", {})
    assert len(reg.log()) == 1
    assert reg.log()[0]["ok"] is False


# ---------------------------------------------------------------------------
# _validate_args
# ---------------------------------------------------------------------------

def test_validate_optional_param_absent_is_allowed():
    spec = ToolSpec(
        name="test",
        description="",
        params=[Param("a", int), Param("b", int, required=False)],
        fn=lambda a: a,
    )
    validated = _validate_args(spec, {"a": 5})
    assert validated == {"a": 5}
    assert "b" not in validated


def test_validate_required_param_missing_raises():
    spec = ToolSpec(
        name="test",
        description="",
        params=[Param("x", str)],
        fn=lambda x: x,
    )
    with pytest.raises(TypeError, match="missing required param"):
        _validate_args(spec, {})


# ---------------------------------------------------------------------------
# main() entry point
# ---------------------------------------------------------------------------

def test_main_returns_zero():
    assert _mod.main() == 0


def test_main_output(capsys):
    _mod.main()
    captured = capsys.readouterr()
    assert "Registered tools:" in captured.out
    assert "calls logged" in captured.out
    assert "[ok ]" in captured.out
    assert "[err]" in captured.out


# ---------------------------------------------------------------------------
# __main__ subprocess + runpy
# ---------------------------------------------------------------------------

def test_runs_as_script():
    result = subprocess.run(
        [sys.executable, str(_DEMO)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Registered tools:" in result.stdout
    assert "calls logged" in result.stdout
    assert "[ok ]" in result.stdout
    assert "[err]" in result.stdout


def test_main_block_via_runpy():
    """Cover sys.exit(main()) on line 188 using runpy in-process."""
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(_DEMO), run_name="__main__")
    assert exc.value.code == 0

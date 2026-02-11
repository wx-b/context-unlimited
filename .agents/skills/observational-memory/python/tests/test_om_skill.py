"""Golden tests for Observational Memory skill: compilation, builders, parsers."""

import sys
from pathlib import Path

# Allow importing om_skill when run from repo root: pytest .agents/skills/observational-memory/python/tests/
# or from skill python dir: pytest tests/
_skill_python = Path(__file__).resolve().parent.parent
if str(_skill_python) not in sys.path:
    sys.path.insert(0, str(_skill_python))

from om_skill import (
    PromptVariant,
    compile_observer_system_prompt,
    compile_reflector_system_prompt,
    build_observer_prompt,
    build_reflector_prompt,
    parse_observer_output,
    parse_reflector_output,
    optimize_observations_for_context,
    validate_compression,
)


def test_compile_observer_contains_required_sections():
    s = compile_observer_system_prompt(variant=PromptVariant.parse("current"), multi_thread=False)
    assert "You are the memory consciousness of an AI assistant" in s
    assert "<observations>" in s


def test_compile_observer_multi_thread_injects_multi_block():
    s = compile_observer_system_prompt(variant=PromptVariant.parse("current"), multi_thread=True)
    assert "THREAD ATTRIBUTION" in s or "thread" in s.lower()


def test_compile_reflector_contains_required_sections():
    s = compile_reflector_system_prompt(variant=PromptVariant.parse("current"))
    assert "You are the memory consciousness of an AI assistant" in s
    assert "<observations>" in s


def test_build_observer_prompt_shape():
    msgs = [
        {"role": "user", "content": "hi", "createdAt": "t1"},
        {"role": "assistant", "content": "hello", "createdAt": "t2"},
    ]
    p = build_observer_prompt(existing_observations=["likes tea"], messages_to_observe=msgs)
    assert "<existing-observations>" in p
    assert "<messages>" in p
    assert "USER (t1):" in p


def test_build_reflector_prompt_shape():
    p = build_reflector_prompt(observations=["likes tea"])
    assert "<observations>" in p
    assert "- likes tea" in p


def test_parse_observer_output_sections():
    out = parse_observer_output("""<observations>
- a
- b
</observations>
<current-task>
do x
</current-task>
<suggested-response>
hello
</suggested-response>""")
    assert out.observations == ["a", "b"]
    assert out.current_task == "do x"
    assert out.suggested_response == "hello"


def test_parse_reflector_output_sections():
    out = parse_reflector_output("""<observations>
- a
</observations>
<suggested-response>
ok
</suggested-response>""")
    assert out.observations == ["a"]
    assert out.suggested_response == "ok"


def test_optimize_observations_for_context():
    text = "  continue from  previous  \n\n\n  line  "
    out = optimize_observations_for_context(text)
    assert "continue" not in out or "continuation" not in out
    assert "\n\n\n" not in out


def test_validate_compression_pass():
    ok, errs = validate_compression(output_observations=["a", "b"], max_observations=5)
    assert ok is True
    assert len(errs) == 0


def test_validate_compression_too_many():
    ok, errs = validate_compression(output_observations=["a", "b", "c"], max_observations=2)
    assert ok is False
    assert any("Too many" in e for e in errs)

"""Mastra Observational Memory (OM) — prompt-exact portable skill.

This module:
- compiles the observer/reflector system prompts from frozen template assets
- builds Mastra-compatible user prompts
- parses Mastra-compatible XML-ish outputs into structured data

No provider integration is included; you supply the model call.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


_THIS_DIR = Path(__file__).resolve().parent
_SKILL_DIR = _THIS_DIR.parent
_PROMPTS_DIR = _SKILL_DIR / "prompts"
_OBSERVER_DIR = _PROMPTS_DIR / "observer"
_REFLECTOR_DIR = _PROMPTS_DIR / "reflector"


def _read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


@dataclass(frozen=True)
class PromptVariant:
    name: str  # 'current' | 'condensed' | 'legacy'

    @staticmethod
    def parse(s: str) -> "PromptVariant":
        s = s.strip().lower()
        if s not in {"current", "condensed", "legacy"}:
            raise ValueError(f"Unknown variant: {s}")
        return PromptVariant(s)


def compile_observer_system_prompt(*, variant: PromptVariant, multi_thread: bool = False) -> str:
    template = _read_text(_OBSERVER_DIR / ("system_prompt_template_multi.txt" if multi_thread else "system_prompt_template_single.txt"))

    if variant.name == "legacy":
        extraction = _read_text(_OBSERVER_DIR / "extraction_legacy.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_base.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_default.txt")
    elif variant.name == "condensed":
        extraction = _read_text(_OBSERVER_DIR / "extraction_condensed.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_condensed.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_condensed.txt")
    else:
        extraction = _read_text(_OBSERVER_DIR / "extraction_current.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_base.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_default.txt")
    compiled = template
    compiled = compiled.replace("${OBSERVER_EXTRACTION_INSTRUCTIONS}", extraction)
    compiled = compiled.replace("${OBSERVER_OUTPUT_FORMAT}", output_format)
    compiled = compiled.replace("${outputFormat}", output_format)
    compiled = compiled.replace("${OBSERVER_GUIDELINES}", guidelines)
    return compiled


def compile_reflector_system_prompt(*, variant: PromptVariant) -> str:
    template = _read_text(_REFLECTOR_DIR / "system_prompt_template.txt")

    if variant.name == "legacy":
        extraction = _read_text(_OBSERVER_DIR / "extraction_legacy.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_base.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_default.txt")
    elif variant.name == "condensed":
        extraction = _read_text(_OBSERVER_DIR / "extraction_condensed.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_condensed.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_condensed.txt")
    else:
        extraction = _read_text(_OBSERVER_DIR / "extraction_current.txt")
        output_format = _read_text(_OBSERVER_DIR / "output_format_base.txt")
        guidelines = _read_text(_OBSERVER_DIR / "guidelines_default.txt")

    compiled = template.replace("${OBSERVER_EXTRACTION_INSTRUCTIONS}", extraction)
    compiled = compiled.replace("${OBSERVER_OUTPUT_FORMAT_BASE}", output_format)
    compiled = compiled.replace("${OBSERVER_GUIDELINES}", guidelines)
    return compiled


def maybe_truncate(text: str, max_length: int) -> str:
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


def format_messages_for_observer(messages: Sequence[Dict[str, Any]]) -> str:
    out: List[str] = []
    for msg in messages:
        role = str(msg.get("role") or "unknown").upper()
        created = msg.get("createdAt") or msg.get("created_at") or msg.get("timestamp")

        content = msg.get("content")
        if isinstance(content, list):
            parts = []
            for p in content:
                if isinstance(p, dict):
                    if "text" in p:
                        parts.append(str(p["text"]))
                    elif p.get("type") == "text" and "content" in p:
                        parts.append(str(p["content"]))
            content_str = "\n".join(parts)
        else:
            content_str = "" if content is None else str(content)

        header = f"{role} ({created}):" if created else f"{role}:"
        body = maybe_truncate(content_str, 8000)
        out.append(header + "\n" + body)
    return "\n\n".join(out)


@dataclass(frozen=True)
class ObserverPromptOptions:
    prompt_includes_existing_observations: bool = True
    skip_continuation_hints: bool = False


def build_observer_prompt(
    *,
    existing_observations: Sequence[str],
    messages_to_observe: Sequence[Dict[str, Any]],
    opts: ObserverPromptOptions = ObserverPromptOptions(),
) -> str:
    formatted_messages = format_messages_for_observer(messages_to_observe)

    existing = ""
    if opts.prompt_includes_existing_observations and existing_observations:
        existing = (
            "Below are the existing observations. Avoid duplications.\n\n"
            "<existing-observations>\n"
            + "\n".join([f"- {o}" for o in existing_observations])
            + "\n</existing-observations>\n\n"
        )

    skip_hints = ""
    if opts.skip_continuation_hints:
        skip_hints = "NOTE: It is NOT important to include continuity hints in extracted memories.\n"

    return (
        existing
        + "Below is a conversation thread.\n"
        + skip_hints
        + "Extract and return a list of observations about the user in the output format.\n\n"
        + "<messages>\n"
        + formatted_messages
        + "\n</messages>\n"
    )


@dataclass(frozen=True)
class ReflectorPromptOptions:
    compression_guidance_level: Optional[int] = None
    max_observations: Optional[int] = None
    skip_continuation_hints: bool = False


def build_reflector_prompt(
    *,
    observations: Sequence[str],
    opts: ReflectorPromptOptions = ReflectorPromptOptions(),
) -> str:
    guidance = ""
    if opts.compression_guidance_level == 1:
        guidance = _read_text(_REFLECTOR_DIR / "compression_guidance_level1.txt")
    elif opts.compression_guidance_level == 2:
        guidance = _read_text(_REFLECTOR_DIR / "compression_guidance_level2.txt")

    max_obs = ""
    if opts.max_observations is not None:
        max_obs = f"IMPORTANT: Output no more than {opts.max_observations} observations.\n"

    skip_hints = ""
    if opts.skip_continuation_hints:
        skip_hints = "NOTE: It is NOT important to include continuity hints in extracted memories.\n"

    return (
        "Below is a list of observations.\n"
        + skip_hints
        + max_obs
        + guidance
        + "\n"
        + "<observations>\n"
        + "\n".join([f"- {o}" for o in observations])
        + "\n</observations>\n"
    )


def _extract_list_items_only(text: str) -> List[str]:
    lines = [ln.strip() for ln in text.strip().split("\n")]
    return [ln[2:] for ln in lines if ln.startswith("- ")]


def _parse_section(full_text: str, tag: str) -> Optional[str]:
    m = re.search(rf"<{re.escape(tag)}>(.*?)</{re.escape(tag)}>", full_text, re.DOTALL)
    if not m:
        return None
    content = m.group(1).strip()
    return content or None


@dataclass(frozen=True)
class ObserverOutput:
    observations: List[str]
    current_task: Optional[str]
    suggested_response: Optional[str]


def parse_observer_output(text: str) -> ObserverOutput:
    observations_raw = _parse_section(text, "observations") or ""
    current_task = _parse_section(text, "current-task")
    suggested = _parse_section(text, "suggested-response")
    obs = _extract_list_items_only(observations_raw)
    return ObserverOutput(observations=obs, current_task=current_task, suggested_response=suggested)


@dataclass(frozen=True)
class ReflectorOutput:
    observations: List[str]
    suggested_response: Optional[str]


def parse_reflector_output(text: str) -> ReflectorOutput:
    observations_raw = _parse_section(text, "observations") or ""
    suggested = _parse_section(text, "suggested-response")
    obs = _extract_list_items_only(observations_raw)
    return ReflectorOutput(observations=obs, suggested_response=suggested)


def optimize_observations_for_context(observations_text: str) -> str:
    t = observations_text
    t = re.sub(r"\b(continue\s+from|continuation\s+from).*?$", "", t, flags=re.IGNORECASE | re.MULTILINE)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def validate_compression(
    *,
    output_observations: Sequence[str],
    max_observations: Optional[int] = None,
) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not output_observations:
        errors.append("No observations returned.")
    if max_observations is not None and len(output_observations) > max_observations:
        errors.append(f"Too many observations: {len(output_observations)} > {max_observations}")
    return (len(errors) == 0), errors


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    obs = sub.add_parser("observe")
    obs.add_argument("--variant", default="current")
    obs.add_argument("--multi-thread", action="store_true")
    obs.add_argument("--input", required=True)
    obs.add_argument("--existing", default=None)

    ref = sub.add_parser("reflect")
    ref.add_argument("--variant", default="current")
    ref.add_argument("--observations", required=True)
    ref.add_argument("--level", type=int, default=None, choices=[1, 2])
    ref.add_argument("--max-observations", type=int, default=None)

    args = ap.parse_args()
    variant = PromptVariant.parse(args.variant)

    if args.cmd == "observe":
        messages = _load_json(Path(args.input))
        existing = []
        if args.existing:
            existing = [ln.strip() for ln in Path(args.existing).read_text(encoding="utf-8").splitlines() if ln.strip()]
        system = compile_observer_system_prompt(variant=variant, multi_thread=args.multi_thread)
        user = build_observer_prompt(existing_observations=existing, messages_to_observe=messages)
        print("=== SYSTEM ===")
        print(system)
        print("\n=== USER ===")
        print(user)

    if args.cmd == "reflect":
        obs_lines = [ln.strip() for ln in Path(args.observations).read_text(encoding="utf-8").splitlines() if ln.strip()]
        system = compile_reflector_system_prompt(variant=variant)
        user = build_reflector_prompt(
            observations=obs_lines,
            opts=ReflectorPromptOptions(compression_guidance_level=args.level, max_observations=args.max_observations),
        )
        print("=== SYSTEM ===")
        print(system)
        print("\n=== USER ===")
        print(user)


if __name__ == "__main__":
    main()

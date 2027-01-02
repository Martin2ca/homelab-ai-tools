#!/usr/bin/env python3
"""A tiny, dependency-free AI-agent pattern you can run locally.

This is not a language model. It demonstrates the part of an agent that
surrounds a model, in a form that is easy to inspect and test:

    request -> plan -> allowlisted tool call -> observation -> answer

A deterministic router stands in for the model's tool choice, so the
example needs no API key, no network, and no downloads. In a real agent
you would replace ``route()`` with a model call, but keep the same
guardrails used here:

* only tools in an explicit allowlist can run;
* tool arguments are validated before execution;
* arithmetic is evaluated with a safe AST walker, never ``eval()``;
* the loop has a hard step limit, so it cannot run forever;
* every step is recorded in a JSON trace you can audit afterwards.

Examples:
    python3 agent.py "calculate 24 * 1.8 + 32"
    python3 agent.py "convert 1500 W to kW"
    python3 agent.py "convert 32 GB to GiB"
    python3 agent.py "word count for: local AI on home systems"
    python3 agent.py --json "calculate (8 + 4) / 3"
"""

from __future__ import annotations

import argparse
import ast
import json
import operator
import re
import sys
from dataclasses import asdict, dataclass, field

MAX_STEPS = 3


# ---------------------------------------------------------------- tools

_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 12:
            raise ValueError("exponent too large")
        return _BINARY_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError(f"unsupported expression element: {type(node).__name__}")


def tool_calculator(expression: str) -> dict:
    """Evaluate a plain arithmetic expression safely (no names/calls)."""
    if len(expression) > 200:
        raise ValueError("expression too long")
    tree = ast.parse(expression, mode="eval")
    result = _eval_node(tree)
    return {"expression": expression, "result": result}


# factor to a shared base unit, per dimension
_UNITS: dict[str, tuple[str, float]] = {
    "w": ("power", 1.0),
    "kw": ("power", 1_000.0),
    "gb": ("storage", 1_000_000_000.0),
    "gib": ("storage", 1_073_741_824.0),
    "mb": ("storage", 1_000_000.0),
    "mib": ("storage", 1_048_576.0),
}


def tool_unit_converter(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert power/storage units, plus Celsius <-> Fahrenheit."""
    src, dst = from_unit.lower(), to_unit.lower()
    if {src, dst} == {"c", "f"}:
        result = value * 9 / 5 + 32 if src == "c" else (value - 32) * 5 / 9
        return {"value": value, "from": from_unit, "to": to_unit, "result": result}
    if src not in _UNITS or dst not in _UNITS:
        raise ValueError(f"unsupported unit(s): {from_unit}, {to_unit}")
    src_dim, src_factor = _UNITS[src]
    dst_dim, dst_factor = _UNITS[dst]
    if src_dim != dst_dim:
        raise ValueError(f"cannot convert {src_dim} to {dst_dim}")
    return {
        "value": value,
        "from": from_unit,
        "to": to_unit,
        "result": value * src_factor / dst_factor,
    }


def tool_text_stats(text: str) -> dict:
    """Count words, characters, and sentences in a piece of text."""
    words = re.findall(r"\S+", text)
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    return {
        "characters": len(text),
        "words": len(words),
        "sentences": len(sentences),
        "average_word_length": round(
            sum(len(w) for w in words) / len(words), 2
        ) if words else 0.0,
    }


# The allowlist. The router can only ever name a tool that exists here,
# and each entry validates its own arguments before doing any work.
TOOLS = {
    "calculator": tool_calculator,
    "unit_converter": tool_unit_converter,
    "text_stats": tool_text_stats,
}


# ---------------------------------------------------------------- router

@dataclass
class ToolCall:
    tool: str
    arguments: dict


def route(request: str) -> ToolCall:
    """Pick a tool for a request.

    Deterministic stand-in for a model's tool choice. Raises ValueError
    when nothing matches, rather than guessing.
    """
    text = request.strip()

    match = re.fullmatch(
        r"(?:calculate|calc|compute)\s+(.+)", text, flags=re.IGNORECASE
    )
    if match:
        return ToolCall("calculator", {"expression": match.group(1).strip()})

    match = re.fullmatch(
        r"convert\s+(-?[\d.]+)\s*([A-Za-z]+)\s+(?:to|in)\s+([A-Za-z]+)",
        text,
        flags=re.IGNORECASE,
    )
    if match:
        return ToolCall(
            "unit_converter",
            {
                "value": float(match.group(1)),
                "from_unit": match.group(2),
                "to_unit": match.group(3),
            },
        )

    match = re.fullmatch(
        r"(?:word count|text stats)(?:\s+for)?\s*:?\s*(.+)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if match:
        return ToolCall("text_stats", {"text": match.group(1).strip()})

    raise ValueError(
        "no tool matches this request; try 'calculate ...', "
        "'convert <value> <unit> to <unit>', or 'word count for: ...'"
    )


# ---------------------------------------------------------------- agent

@dataclass
class Step:
    step: int
    tool: str
    arguments: dict
    observation: dict


@dataclass
class AgentResult:
    request: str
    answer: str
    steps: list[Step] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


def _format_answer(call: ToolCall, observation: dict) -> str:
    if call.tool == "calculator":
        return f"{observation['expression']} = {observation['result']:g}"
    if call.tool == "unit_converter":
        return (
            f"{observation['value']:g} {observation['from']} = "
            f"{observation['result']:g} {observation['to']}"
        )
    return (
        f"{observation['words']} words, {observation['characters']} characters, "
        f"{observation['sentences']} sentence(s), "
        f"average word length {observation['average_word_length']}"
    )


def run_agent(request: str, max_steps: int = MAX_STEPS) -> AgentResult:
    """Run the plan -> tool -> observation loop with a hard step limit."""
    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")
    result = AgentResult(request=request, answer="")
    call = route(request)  # planning step: choose one allowlisted tool
    for step_number in range(1, max_steps + 1):
        if call.tool not in TOOLS:  # defence in depth, router already limits this
            raise ValueError(f"tool not in allowlist: {call.tool}")
        observation = TOOLS[call.tool](**call.arguments)
        result.steps.append(
            Step(step_number, call.tool, call.arguments, observation)
        )
        # This example finishes in one tool call. A model-driven agent
        # would decide here whether another step is needed, still
        # bounded by max_steps.
        result.answer = _format_answer(call, observation)
        return result
    raise RuntimeError("step limit reached without an answer")  # pragma: no cover


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Tiny local agent: route a request to an allowlisted tool."
    )
    parser.add_argument("request", help="e.g. 'calculate 24 * 1.8 + 32'")
    parser.add_argument(
        "--json", action="store_true", help="print the full step trace as JSON"
    )
    args = parser.parse_args(argv)
    try:
        result = run_agent(args.request)
    except (ValueError, ZeroDivisionError, SyntaxError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(result.to_json() if args.json else result.answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

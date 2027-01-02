# Local Agent Tool Router

A tiny, dependency-free example of the loop that surrounds an AI agent:

```text
request -> plan -> allowlisted tool call -> observation -> answer
```

There is no language model and no API key here. A small deterministic
router stands in for the model's tool choice, so you can read, run, and
test the whole loop offline. In a real agent you would replace `route()`
with a model call — and keep the guardrails this example demonstrates:

- **Allowlist:** only tools registered in `TOOLS` can ever run.
- **Validated arguments:** each tool checks its inputs before doing work.
- **Safe arithmetic:** the calculator walks a parsed AST; it never uses
  `eval()`, and it rejects names, function calls, and huge exponents.
- **Hard step limit:** the loop cannot run forever (`MAX_STEPS`).
- **Auditable trace:** `--json` prints every step, its arguments, and
  the tool's observation.
- **Refuses to guess:** a request that matches no tool is an error,
  not a made-up answer.

## Run it

Requires Python 3.10+. No dependencies, no network.

```bash
python3 agent.py "calculate 24 * 1.8 + 32"
# 24 * 1.8 + 32 = 75.2

python3 agent.py "convert 1500 W to kW"
# 1500 W = 1.5 kW

python3 agent.py "convert 32 GB to GiB"
# 32 GB = 29.8023 GiB

python3 agent.py "word count for: local AI on home systems"
# 5 words, 24 characters, 1 sentence(s), average word length 4.0

python3 agent.py --json "calculate (8 + 4) / 3"
# full JSON trace: request, answer, and each tool step
```

Supported conversions: `W`/`kW`, `MB`/`MiB`/`GB`/`GiB`, and `C`/`F`.
Converting across dimensions (for example watts to gigabytes) is rejected.

## Test it

```bash
python3 -m unittest -v
```

## How to extend it

1. Write a function that validates its arguments and returns a `dict`.
2. Register it in `TOOLS` — that registration is the allowlist.
3. Add a routing rule in `route()`, or replace `route()` with a model
   that returns the same `ToolCall` shape.
4. Keep the step limit and the trace. They are what make an agent
   debuggable when a tool choice goes wrong.

## Honest limits

The router only understands the three phrasings shown above; it does not
understand natural language in general. That is deliberate: this folder
teaches the agent *loop and its safety rails*, not language understanding.

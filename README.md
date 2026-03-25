# FramePrompt

Local-first research, ruleset, and CLI tooling for auditing and optimizing AI video generation prompts across multiple platforms.

## What This Repo Contains

- cross-platform research on video prompt behavior
- a scoring rubric for prompt quality
- a machine-readable auditor/optimizer ruleset
- a Python CLI that can `audit`, `optimize`, and expose system `flow`

Current engine coverage:

- OpenAI Sora
- Google Veo
- Runway
- Adobe Firefly
- Luma Dream Machine
- Pippit.ai

Pippit note:

- `Pippit.ai` is modeled here as a platform/orchestration layer rather than a single rendering engine.
- The repo supports `pippit`, `pippit_sora2`, `pippit_veo31`, `pippit_lite`, and `pippit_agent`.
- This modeling is based on current official Pippit product pages and help-center material that expose `Sora 2`, `Veo 3.1`, `Lite mode`, `Agent mode`, product-link workflows, and metadata controls such as `target audience`, `promo details`, `avatar`, `voice`, and `language`.

## Repository Structure

- `video_prompt_system.py`
  CLI entry point for audit, optimize, and flow inspection
- `video-prompt-auditor-optimizer-ruleset.yaml`
  deterministic rules for scoring, penalties, rewrite strategy, engine adapters, Codex flow, and optional MCP usage
- `video-prompt-research.md`
  source research with `[FAKTA]` and `[INFERENSI]` separation
- `video-prompt-scoring-rubric.md`
  scoring model and thresholds
- `video-prompt-system-flow.md`
  concise architecture and actor flow
- `.github/workflows/python-tests.yml`
  GitHub Actions validation pipeline for syntax and unit tests
- `docs/pipeline.md`
  human-readable CI pipeline documentation and local parity commands
- `AGENT.md`
  operational guidance for Codex and other agents working in this repository

## Requirements

- Python `3.12+`
- `PyYAML`

Install:

```bash
python -m pip install -r requirements.txt
```

## Usage

Show the orchestration flow:

```bash
python video_prompt_system.py flow --engine runway
```

Audit a prompt:

```bash
python video_prompt_system.py audit --engine firefly --prompt "Wide shot of a boy, a girl, a dog, a robot, and an astronaut dancing in a park at sunset, cinematic, warm light."
```

Optimize a prompt:

```bash
python video_prompt_system.py optimize --engine veo --prompt "A wide shot of a lone courier running through a rain-soaked market at dusk, no crowds, seed 42."
```

Optimize a Pippit workflow prompt:

```bash
python video_prompt_system.py optimize --engine pippit --prompt "Create a product promo for a skincare serum glowing on a glass pedestal at dawn. Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. https://example.com/product"
```

Use a file as input:

```bash
python video_prompt_system.py audit --engine sora --prompt-file prompt.txt
```

## Output Shape

`audit` returns:

- `score`
- `status`
- `dimension_scores`
- `penalties`
- `bonuses`
- `priority_fixes`
- `rewrite_strategy`
- `slots`

`optimize` returns:

- `optimized_prompt`
- `params`
- `applied_rules`
- `warnings`
- `audit_before`
- `audit_after`

`flow` returns:

- actor roles, including `Codex`
- stage-by-stage orchestration
- optional `MCP` integration points
- engine adapter summary

## Verification

Run the same checks used by CI:

```bash
python -m py_compile video_prompt_system.py tests/test_video_prompt_system.py
python -m unittest discover -s tests -v
```

## CI Pipeline

The validation workflow lives at `.github/workflows/python-tests.yml`.

It runs on:

- `push`
- `pull_request`
- `workflow_dispatch`

Current CI behavior:

- tests Python `3.12` and `3.13`
- installs dependencies from `requirements.txt`
- compiles the main module and test module with `py_compile`
- runs the unit suite with `unittest`

Pipeline details and local parity guidance are documented in [docs/pipeline.md](docs/pipeline.md).

## Notes

- This repository is deterministic first. It is not a rendering client.
- `MCP` is modeled as an optional integration layer. The local CLI works without MCP.
- Engine behavior can change over time, so the ruleset should be refreshed against primary docs when platform capabilities change.

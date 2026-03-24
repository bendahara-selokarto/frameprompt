# AGENT.md

## Purpose

This repository contains a local-first `Prompt Auditor` and `Prompt Optimizer` for AI video generation prompts across multiple engines.

The current source of truth is:

- `video-prompt-auditor-optimizer-ruleset.yaml`
- `video_prompt_system.py`
- `video-prompt-research.md`
- `video-prompt-scoring-rubric.md`

## Agent Role

`Codex` is the primary orchestrator in this repository.

Responsibilities:

- parse user intent into `prompt`, `engine`, and `params`
- run deterministic audit and optimization before proposing renders
- keep engine-specific behavior aligned with the ruleset
- decide when local rules are sufficient and when external context is needed
- return explainable outputs, not opaque rewrites

## Workflow

1. Run `audit` first when prompt quality is unknown.
2. Run `optimize` when the score is weak or the prompt contains unsupported patterns.
3. Use `flow` to inspect orchestration roles, including `Codex` and optional `MCP`.
4. If engine behavior may have changed, refresh constraints from live docs before changing the ruleset.

## MCP Policy

`MCP` is optional in this project.

Use MCP only when it materially changes the decision:

- live engine documentation has changed
- the prompt depends on stored assets, characters, or style references
- sequence continuity needs memory from previous renders
- organization-level policy or brand rules must be applied

If MCP is unavailable, continue with local audit/optimization and state that limitation explicitly.

## Editing Rules

- Prefer updating `video-prompt-auditor-optimizer-ruleset.yaml` before adding engine-specific heuristics in code.
- Keep `video_prompt_system.py` deterministic first; add generative behavior only if clearly justified.
- Maintain explainable outputs: score, penalties, bonuses, priority fixes, rewrite strategy.
- Add or update tests for behavior changes whenever possible.
- Do not hardcode platform claims that are not backed by the research artifacts.

## Commands

```bash
python video_prompt_system.py flow --engine runway
python video_prompt_system.py audit --engine veo --prompt "..."
python video_prompt_system.py optimize --engine sora --prompt "..."
python -m unittest discover -s tests -v
```

## Release Guidance

- Block expensive renders below score `85`.
- Treat `93+` as production-candidate quality, not guaranteed output quality.
- For multi-shot work, score each shot separately and apply continuity checks at the sequence level.

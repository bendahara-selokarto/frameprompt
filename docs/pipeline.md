# CI Pipeline

This repository uses a single validation pipeline defined in `.github/workflows/python-tests.yml`.

## Purpose

The pipeline is a validation gate, not a deployment pipeline. It checks that the CLI and regression suite still run cleanly after a change.

## Triggers

- `push`
- `pull_request`
- `workflow_dispatch`

## Runtime Matrix

The workflow runs on `ubuntu-latest` against:

- Python `3.12`
- Python `3.13`

## Steps

1. Check out the repository.
2. Install Python with pip caching enabled.
3. Install dependencies from `requirements.txt`.
4. Compile `video_prompt_system.py`, `tests/test_video_prompt_system.py`, `tests/test_cli_output.py`, and `tests/test_cli_compose.py` with `python -m py_compile`.
5. Run the unit suite with `python -m unittest discover -s tests -v`.

## Local Equivalent

Use the same commands locally before opening a PR:

```bash
python -m pip install -r requirements.txt
python -m py_compile video_prompt_system.py tests/test_video_prompt_system.py tests/test_cli_output.py tests/test_cli_compose.py
python -m unittest discover -s tests -v
```

## Failure Interpretation

- Dependency install failures usually mean `requirements.txt` changed or the runner environment needs a compatible package version.
- Compile failures usually indicate syntax errors or imports that no longer parse.
- Test failures usually indicate a regression in scoring, parsing, optimization, compose flows, or CLI behavior.

## Extending The Pipeline

If the repo grows, add new validation steps in this order:

1. Fast static checks.
2. Unit tests.
3. Slower integration or snapshot tests.

Keep local commands and CI commands aligned so contributors can reproduce failures without guessing.

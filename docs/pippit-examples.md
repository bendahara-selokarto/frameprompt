# Pippit Usage Examples

This document shows practical CLI examples for using FramePrompt with Pippit-oriented workflows.

## When To Use `pippit`

Use the Pippit engines when the prompt is part of a marketing or product workflow and you want the CLI to separate:

- the visual prompt body
- audience and promo metadata
- avatar, voice, and language controls
- source links or product URLs

## Core Pattern

Use one visual sentence for the scene, then append structured platform controls in plain prose:

```bash
python video_prompt_system.py optimize --engine pippit --prompt "Create a close-up product promo of a skincare serum bottle rotating on a glass pedestal at dawn, sunlit. Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. https://example.com/product" --output pippit-example-1.txt
```

`optimize` prints only the prompt text by default. Add `--output` when you want a ready-to-paste prompt saved as `.txt`.

Use `--format json` when you want to inspect the externalized Pippit controls in `params`.

Typical result shape:

- `optimized_prompt` keeps the visual core
- `params` stores product URL, audience, promo details, avatar, voice, and language
- `warnings` tells you what is still weak, for example missing camera framing or lighting precision

## Example 1: Standard Pippit Product Link Workflow

```bash
python video_prompt_system.py optimize --engine pippit --prompt "Create a close-up product promo of a skincare serum bottle rotating on a glass pedestal at dawn, sunlit. Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. https://example.com/product" --output pippit-example-1.txt
```

What to expect:

- `pippit-example-1.txt` contains the optimized visual prompt only
- product URL moves into `params.source_urls`
- `target_audience`, `promo_details`, `avatar`, `voice`, and `language` move into `params`
- the prompt body becomes a compact visual instruction

If you need the structured metadata as JSON for inspection, rerun the same prompt with `--format json` instead of `--output pippit-example-1.txt`.

## Example 2: Pippit Sora 2 Mode

```bash
python video_prompt_system.py optimize --engine pippit_sora2 --format json --prompt "Create a close-up fashion promo of a cream blazer turning on a mannequin in a sunlit studio, editorial. Target audience: urban professionals. Promo details: limited drop this week. Voice: calm female voice. Language: English. https://example.com/blazer"
```

What to expect:

- `params.platform_mode` is set to `sora_2`
- the optimized prompt stays visual-first
- fashion or premium product promos usually work better when the visual body already includes shot, subject, action, and style

## Example 3: Pippit Veo 3.1 Mode

```bash
python video_prompt_system.py optimize --engine pippit_veo31 --format json --prompt "Create a wide shot travel ad of a couple walking along a cliffside resort above turquoise water at sunrise, warm light. Target audience: honeymoon travelers. Promo details: 3-night opening offer. Avatar: male host. Language: English. https://example.com/resort"
```

What to expect:

- `params.platform_mode` is set to `veo_3_1`
- scene motion stays in the prose body
- platform metadata remains outside the prompt body in `params`

## Example 4: Pippit Lite Mode

```bash
python video_prompt_system.py optimize --engine pippit_lite --format json --prompt "Create a medium shot product promo of a coffee bottle sliding across a wooden table in a bright kitchen, commercial, soft light. Target audience: busy office workers. Promo details: ready-to-drink launch. Language: English."
```

What to expect:

- `params.platform_mode` is set to `lite`
- the prompt stays compact around one dominant subject and one action
- this mode benefits from shorter, simpler prompts than the richer orchestration modes

## Example 5: Pippit Agent Mode

```bash
python video_prompt_system.py optimize --engine pippit_agent --format json --prompt "Create a close-up tech promo of a wireless earbud case opening on a matte black table at night, locked-off camera, rim light. Target audience: gadget enthusiasts. Promo details: preorder now. Avatar: female host. Voice: confident female voice. Language: English. https://example.com/earbuds"
```

What to expect:

- `params.platform_mode` is set to `agent`
- richer metadata remains available in `params`
- useful when the downstream workflow can use extra audience, voice, or asset context

## Auditing Before Optimization

If you want to inspect quality before rewriting:

```bash
python video_prompt_system.py audit --engine pippit --prompt "Create a close-up product promo of a skincare serum bottle rotating on a glass pedestal at dawn, sunlit. Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. https://example.com/product"
```

Use `audit` when you want:

- the current score and status
- penalty reasons
- rewrite strategy before running `optimize`

## Prompt Writing Tips For Pippit In This CLI

- Put the visual scene first.
- Keep marketing metadata explicit with labels like `Target audience:` and `Promo details:`.
- Include `Avatar:`, `Voice:`, and `Language:` only when they matter to the workflow.
- Include a source URL only when the workflow is actually product-link driven.
- Prefer one main subject and one main action in the visual prompt body.
- Add shot type, action, and lighting directly if you want stronger audit scores.

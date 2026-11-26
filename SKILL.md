---
name: agnes-ai-generation
version: 1.3.0
description: Call Agnes AI / Sapiens AI generation APIs for text, image, and video. Use when the user asks to use Agnes models, Agnes Image, Agnes Video, Agnes 3.0 Flash, Agnes 2.5 Flash, Agnes video 2.5, apihub.agnes-ai.com, or to generate text, images, edit images, create videos, animate images, create keyframe videos, or test Agnes API calls.
---

# Agnes AI Generation

Use this skill to call Agnes text, image, and video generation APIs through `https://apihub.agnes-ai.com`.

## Quick Start

1. Read `references/api.md` when endpoint details, parameters, or response fields are needed.
2. Use `scripts/agnes_api.py` for real API calls instead of rewriting curl by hand.
3. **Credentials**: store `AGNES_API_KEY` (or `AGNES_API_TOKEN` / `APIHUB_AGNES_API_KEY`) in `~/.agents/skills/agnes-ai-generation-skill/.env`. `agnes_api.py` loads it with `python-dotenv` without overriding matching shell variables. Without `python-dotenv`, set the key in the shell; the standalone doc checker reads shell credentials only. Never print the key.
4. Run `python scripts/agnes_api.py check` to verify local model rules against the official `/v1/models` endpoint.
5. For light live verification, run `smoke-test`; it avoids video creation by default. Add `--include-image-edit` for image-to-image, and add `--video-case <case>` explicitly for video modes. Treat the skill as fully tested only when basic text, text streaming, text tool calling, text-to-image, image-to-image, text-to-video, image-to-video, multi-image video, keyframe video, and video retrieval return successful responses.

## Commands

Text generation:

```bash
python scripts/agnes_api.py text --prompt "Write a concise product tagline for an AI assistant."
```

Streaming text:

```bash
python scripts/agnes_api.py text --prompt "Write a short product intro." --stream
```

Streaming output is normalized and includes aggregated `content`, `events`, `done`, and a short `raw_prefix`.

Image generation:

```bash
python scripts/agnes_api.py image --prompt "A luminous floating city above a misty canyon at sunrise, cinematic realism" --size 1024x768
```

Image-to-image:

```bash
python scripts/agnes_api.py image --prompt "Turn the scene into a rainy cyberpunk night while preserving composition" --image https://example.com/input.png --size 1024x768
```

Text-to-video with polling (default model `agnes-video-2.5-flash`, limited-time free, 720P):

```bash
python scripts/agnes_api.py video --prompt "A cinematic shot of a cat walking on the beach at sunset" --poll
```

Reference-image video (mode auto-set to `reference`):

```bash
python scripts/agnes_api.py video --prompt "<Picture 1> Animate subtle camera movement and natural lighting" --image https://example.com/image.png --poll
```

Keyframe video (mode auto-set to `keyframe`):

```bash
python scripts/agnes_api.py video --prompt "Create a smooth cinematic transition between the two keyframes" --first-frame https://example.com/a.png --last-frame https://example.com/b.png --poll
```

Paid higher resolution (bills real money per output second — only when the user explicitly agrees):

```bash
python scripts/agnes_api.py video --prompt "..." --model agnes-video-2.5 --size 1080P --poll
```

Retrieve a video task:

```bash
python scripts/agnes_api.py video-get video_123456
```

Run the official-doc sync check:

```bash
python scripts/agnes_api.py check
```

Force refresh the cache:

```bash
python scripts/agnes_api.py check --force-refresh
```

Attach a non-blocking check to any generation command:

```bash
python scripts/agnes_api.py text --prompt "hi" --check-docs
python scripts/agnes_api.py image --prompt "hello" --check-docs
python scripts/agnes_api.py video --prompt "test" --check-docs
```

Light live smoke test:

```bash
python scripts/agnes_api.py smoke-test
```

Image edit smoke test:

```bash
python scripts/agnes_api.py smoke-test --include-image-edit
```

Single video smoke test:

```bash
python scripts/agnes_api.py smoke-test --video-case text-to-video
```

## Workflow

- Default to `agnes-3.0-flash` for text chat/completions (free). [Agnes 2.5 Flash](https://wiki.agnes-ai.com/en/docs/agnes-25-flash.md) (`agnes-2.5-flash`) retires on **2026-11-30**; migrate to `agnes-3.0-flash` before then rather than using 2.5 Flash as a fallback.
- Official text releases include `agnes-3.0-pro` (released, not coming soon), `agnes-2.5-pro` (commercial stable version of 2.5 Pro Beta), and `agnes-2.5-pro-theta`. These models are paid. The hosted `agnes-2.5-pro-alpha` is officially deprecated even though the checked account still lists it; migrate Alpha integrations to `agnes-2.5-pro`.
- `agnes-sys1-1.0` is officially generally available and uses the dedicated `POST /v1/systemone` decision endpoint, not chat/completions. It is listed for the checked account but is not a generation path in this CLI.
- Do not use Agnes Responses API multi-turn function calling for autonomous tool workflows. Live testing showed the provider can return `function_call` with overall `status=completed`, and submitting `function_call_output` with `previous_response_id` may fail. Use this skill's chat completions path for text generation and treat tool-calling as best-effort request-shape compatibility only.
- Prefer `agnes-image-2.5-flash` for text-to-image, image-to-image, and high-information-density image generation (free; officially exceeds 2.1-flash). `2.0-flash` / `2.1-flash` remain free equivalents. High-density generation is prompt-driven; include subject hierarchy, environment, secondary details, lighting, composition, and quality requirements.
- Prefer `agnes-video-2.5-flash` (limited-time free, 720P only) for text-to-video, reference-image video, and keyframe animation; it is the default `video` model. `agnes-video-2.5` is the paid sibling and bills per output second (720P $0.025/s, 1080P/1K $0.040/s, 2K $0.055/s) — never pick it by default. The flash queue can saturate (`video_queue_full`); retry later and treat as best-effort.
- Video uses the 2.5 parameter schema: `mode` (auto-set: `text` by default, `reference` when `--image` given, `keyframe` when `--first-frame`/`--last-frame` given), `seconds` `"4"`–`"12"`, `size` `720P`/`1080P`/`1K`/`2K` (flash accepts 720P only), `aspect_ratio`, `first_frame`/`last_frame`, `images` (flash ≤5, paid ≤8). The script refuses v2.0-era fields (`num_frames`, `width`, `height`, `fps`) — the provider returns `400 forbidden field` for them.
- In reference mode, use `<Picture N>` placeholders in the prompt to address the Nth `--image`; `videos[]`/`audios[]` reference inputs exist only on paid 2.5.
- Completed video URLs live in the retrieved task's `metadata.url` (the extractor also covers `video_url`/`url`/`remixed_from_video_id`).
- For image and video generation, convert any non-English user prompt to a fluent English generation prompt before calling the image/video API. English prompts are more stable for Agnes video generation. Preserve concrete visual details, style, lighting, composition, motion, camera instructions, and constraints during translation.
- The video API is asynchronous: create a task first, then poll or retrieve by `video_id` when the create response includes it. The script falls back to legacy `task_id` lookup only when `video_id` is absent.
- Warn the user before costly or long-running live video generation unless they explicitly asked to test or generate video. Paid models (video 2.5 per-second, text 2.5-pro*) bill real money — never pick them by default.
- Test video capabilities one at a time with `smoke-test --video-case <case>` to avoid creating many tasks at once. Supported cases are `text-to-video`, `image-to-video`, `multi-image`, and `keyframes`.

## Self-Update Guard

This skill checks itself against the official Agnes API state. The check uses two layers:

- **API layer**: `GET /v1/models` on `https://apihub.agnes-ai.com` checks which model IDs are listed for the configured key. A baseline model missing from this account's list is flagged CRITICAL for investigation, not as proof of global retirement. A listed ID does not prove generation access.
- **Doc layer**: fetches the per-model markdown doc pages under `https://wiki.agnes-ai.com/en/docs` and `https://wiki.agnes-ai.com/zh-Hans/docs` (slug = model ID without dots, `.md` suffix) as a secondary signal. If a doc page 404s or stops mentioning its model ID, the skill reports WARNING/INFO issues. Removed models keep historical slug pages (e.g. `agnes-20-flash.md` is an official Deprecated historical page).

Use the public [`llms.txt` index](https://wiki.agnes-ai.com/llms.txt) and [pricing page](https://wiki.agnes-ai.com/en/docs/pricing.md) to verify official release and retirement status. `templates/known_rules.json` keeps the checked account's model-list snapshot separate from official status. Check your own key's catalog before relying on a model, and confirm any disappearance against the docs before changing the baseline.

`agnes_api.py check` and `check_official_docs.py` exit non-zero on WARNING or CRITICAL by default; `--fail-on critical` makes warnings non-blocking. `--check-docs` on a generation command remains advisory.

## Current Validation Notes

- Confirmed locally: skill metadata validation and Python syntax.
- Confirmed by read-only API (2026-11-26): `/v1/models` returned all 13 IDs in the snapshot for the checked account, including `agnes-3.0-pro`, `agnes-2.5-pro`, `agnes-2.5-pro-theta`, and `agnes-sys1-1.0`. No generation access was tested during this sync.
- Confirmed by live API (2026-09-21 pass, still relevant): basic text on `agnes-3.0-flash` / `agnes-2.5-flash`, text-to-image on `agnes-image-2.1-flash` / `agnes-image-2.5-flash`, and 2.5-series parameter validation (schema errors reproduce as documented).
- Confirmed by live API (earlier passes): streaming text, tool-calling request shape, image-to-image, high-information-density text-to-image, Chinese prompt translation for image/video, completed text-to-video and image-to-video URL retrieval on v2.0.
- Caveat: Agnes may accept tool-calling request parameters without consistently returning `tool_calls`; use `smoke-test --strict-tools` when strict tool-call validation is required.
- Caveat: Agnes Responses API multi-turn function calling is not reliable for agent tool loops; do not rely on it for Codex/Claude-style automatic tool continuation.
- Not yet re-confirmed end-to-end after this upgrade: a completed 2.5-flash video task through the new `video` command path (keyframe/reference retrieval requires `model_name`, which the script now passes by default). The free queue has a history of `video_queue_full` congestion — run `smoke-test --video-case text-to-video --poll-video` when the queue is calm.

## Output Handling

- Return generated image/video URLs directly by default. Do not download, save, open, or inspect generated media unless the user explicitly asks for a local file or visual inspection.
- For image responses, expect URL-style results when `extra_body.response_format` is `url`.
- For video responses, extract URLs from `metadata.url`, `video_url`, `url`, or `remixed_from_video_id` when `status` is `completed`.
- For video retrieval, prefer `GET /agnesapi?video_id=...&model_name=agnes-video-2.5-flash`; legacy `GET /v1/videos/{task_id}` remains a fallback.
- If a request fails, report HTTP status and provider error body without exposing the API key.

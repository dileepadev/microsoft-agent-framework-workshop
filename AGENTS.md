# AGENTS.md

Canonical instructions for AI coding agents working in this repository.

> This file is the **single source of truth**. `CLAUDE.md` and
> `.github/copilot-instructions.md` intentionally contain only tool-specific notes and point
> back here. Add shared rules **here only** — duplicating them causes drift and contradictory
> guidance.

## What this is

A 60-minute beginner workshop teaching one idea:

> **One agent core. Swap the model, swap the surface, swap the host.**

It exists because GitHub Models was retired on 30 July 2026 and took the previous edition with
it — v1.0 had a single provider welded into the agent, so the shipped workshop cannot be run at
all today. Losing a provider overnight should be a config change, not a rewrite.

The demo agent is **OpsAgent**, an operations assistant. Session format is demo-driven: explain
the concept, show the finished project, walk the build steps. No live coding.

[TODO.md](TODO.md) holds the v2.0 plan and is the place to check what is built and what is not.

## Layout

| Path | Status |
| --- | --- |
| `app/` | **Built.** The demo OpsAgent project — its own `uv` project, with tests |
| `lab/` | **Built.** Practice exercises mirroring `app/`'s capabilities — its own `uv` project, no tests |
| `website/` | **Built.** Astro Starlight site and the slides in `public/slides/` — its own npm project |
| `client/` | **Built.** `streamlit/` (`uv`) and `web/` (npm), both for `app/api.py` |
| `deploy/` | **Built.** Host files and the hosting guide. `deploy/build.py` copies the agent into the Azure folders; never edit `deploy/build/` |
| `docs/` | **Built.** Plain files for the person presenting |

Each project folder owns its environment. `app/`, `lab/` and `client/streamlit/` are
separate `uv` projects; `website/` and `client/web/` are separate npm projects. They share
nothing — install in whichever one you're editing.

## Toolchain

- Python 3.12, managed with `uv`, from `app/` — `cd app && uv sync`, then `uv run <cmd>`.
  Never `pip install`.
- Optional providers are extras: `uv sync --extra anthropic`, or `--all-extras` for the lot.
- Run the API with the **FastAPI CLI**, not `uvicorn` directly:
  `uv run fastapi dev api.py` while developing, `uv run fastapi run api.py` to serve.
- Node + npm for the site, from `website/` — `cd website && npm install`, `npm run build`.
  It has its own lockfile and shares nothing with the repo root, which has no npm project.

## Coding standards

- Match the style already in the file you're editing.
- Comments explain *why*, not *what*.
- Configuration is four variables — `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`.
  Resist adding a fifth; see [app/config.py](app/config.py). `ALLOWED_ORIGINS` belongs to the HTTP
  API and not to the model.
- **Fail loud, naming the fix.** An unknown provider prints the supported list, a missing
  variable is named alongside what it wants, a missing package prints the `uv sync` command.
- **Never hardcode a default model name.** Provider catalogues churn and a stale default rots
  into an unexplained 404 months later. A test enforces this.
- Only [app/providers.py](app/providers.py) may name a vendor. Nothing in `agent.py`, `tools.py`
  or anything downstream should know which provider is configured.

## Testing

- `cd app && uv run pytest` — offline, no API keys, no network. Run before calling a change done.
- Keep new tests offline. `app/tests/conftest.py` blocks `socket.connect` outright and clears
  every provider variable, so a key in your own `.env` cannot change a result.
- A provider whose package isn't installed skips with the `uv sync --extra` that enables it.
  Green on base dependencies and on `--all-extras` are both valid.

- The clients have their own tests: `uv run pytest` in `client/streamlit/`, `npm test` in
  `client/web/`.

## Docs

- Update [app/README.md](app/README.md) alongside any change to the provider contract.
- Teaching content is `website/src/content/docs/` (`.mdx`), in the order set by the sidebar in
  `website/astro.config.mjs`. Root `docs/` is for the person presenting, not for participants.
- Show code from the repository with `<Source file="app/agent.py" name="create_ops_agent" />`
  instead of pasting it. It is read at build time, so renaming a function fails the build.
- `npm run build` in `website/` fails on a broken internal link or heading.
- Slides carry their own time budget in `data-minutes`, and together they must stay at 60. Moving a
  slide means updating the times on the agenda slide and in `docs/run-of-show.md`.
- State what was tested and what was not. Do not write that a deployment works unless it was done.
- The site deploys to GitHub Pages from `website/` via `.github/workflows/docs.yml`. Moving or
  renaming anything under `website/` means checking that workflow.

## Git workflow

- Branches: [BRANCH_NAMING_GUIDELINES.md](BRANCH_NAMING_GUIDELINES.md)
- Commits: [COMMIT_MESSAGE_GUIDELINES.md](COMMIT_MESSAGE_GUIDELINES.md) — if the work traces to a
  GitHub issue, reference it (`fixes #12`, `refs #12`); don't invent an issue number if none was
  given. v2.0 work traces to `refs #1`.
- PRs: [PULL_REQUEST_GUIDELINES.md](PULL_REQUEST_GUIDELINES.md)
- Versioning: [VERSIONING.md](VERSIONING.md) — two-part at repo scope, three-part inside modules.

## Secrets

- Real values live in `app/.env` (gitignored) — never in `app/.env.example` or committed
  anywhere.
- Participants bring their own key for whichever provider they pick. Don't add a shared or
  fallback key anywhere.

## Anti-hallucination

Package and module names in this ecosystem are not what the documentation implies. These were
confirmed against the installed packages:

- Gemini is **`agent-framework-gemini`** / `agent_framework.gemini`. There is no usable
  `agent-framework-google` — that name is a placeholder on PyPI, and `agent_framework.google`
  holds the Anthropic-on-Vertex client instead.
- Bedrock is **`agent_framework.amazon`**, not `agent_framework.bedrock`.
- Importing a provider namespace **succeeds without its package installed** — core registers a
  lazy stub that only raises when a class is read off it. Any availability check must reach the
  class, not the module.
- MCP tools need the **`mcp`** package, which core lists only under its `all` extra. Never name a
  module `mcp.py` in a flat project: it hides that package and every connection fails.
- The `agent-framework` meta-package resolves to `agent-framework-core[all]` and pulls every
  integration Microsoft ships. `app/` depends on core plus named providers instead.

Unsure whether a package, class, or model name is real? Check it against the installed package
or the Microsoft Learn MCP server, and say so rather than guessing.

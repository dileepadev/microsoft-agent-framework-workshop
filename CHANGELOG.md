# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [v2.2] - 2027-01-02

A security update for the Streamlit client. The workshop, the slides and the steps are the same as in v2.1.

### Fixed - v2.2

- `client/streamlit/` 1.0.1: update Pillow to 13.1.0. The old version had known security problems.

## [v2.1] - 2027-01-01

Security updates for the locked Python packages. The workshop, the slides and the steps are the same as in v2.0.

### Changed - v2.1

- `app/` 1.0.1 and `lab/` 1.0.1: update aiohttp to 3.14.5, certifi to 2026.11.20, multidict to 7.3.0, pyasn1 to 0.6.5, PyJWT to 2.15.1 and urllib3 to 2.8.1. `lab/` also gets opentelemetry-api 1.46.2. The old versions had known security advisories.

### Fixed - v2.1

- The checklist links in the pull request template open from a pull request.

## [v2.0] - 2026-12-31

A new workshop, not an upgrade. GitHub Models was retired on 30 July 2026, and v1.0 depended on it
for everything, so v1.0 can no longer be run. In this edition the model, the user interface and the
host can each change without changing the agent.

Known limits:

- The hosting files were run on a local machine. No cloud deployment has been made from this repository.
- The complete agent was tested with a local Ollama model. The other providers are covered by offline tests only.
- The API has no sign-in, and conversations are saved in files.

### Added - v2.0

- `app/`: OpsAgent with nine model providers, chosen with four settings in `.env`. A missing or wrong setting stops the program and names the fix.
- Tools, Microsoft Learn search over MCP, saved conversations, memory, a triage workflow and a Harness agent.
- An HTTP API (`app/api.py`) with answers in one piece or streamed, and a triage route.
- `client/streamlit/` and `client/web/` (React): two pages that use the same API.
- `lab/`: seven practice exercises, each with a solution.
- `deploy/`: files and guides for FastAPI Cloud, Render, Azure Container Apps, Azure Functions and Foundry Hosted Agents, and a workflow that deploys to FastAPI Cloud by hand.
- `docs/`: run of show, session brief, prerequisites, preparation and free-tier notes for the person presenting.
- A 60-minute slide deck with speaker notes and a timer that shows when to leave each slide.
- CI for the agent, lab, clients, hosting files, website, Markdown and links.

### Changed - v2.0

- The website is rebuilt on Astro Starlight, with Learn, Build, Stack, Deploy and Presentation sections. Its code samples are read from the repository. Old addresses redirect to the new pages.
- `lab/` now holds only the exercises. The finished project is in `app/`.
- Each folder is its own project with its own locked dependencies.

### Fixed - v2.0

- The slide counter counts the slides. In v1.0 it always said 17, and there were 22.
- The Azure Functions host imports the agent. In v1.0 it had its own copy of the tools, which had become different.

### Removed - v2.0

- GitHub Models, the Chainlit client and the Durable Functions sample.

## [v1.0] - 2026-08-15

The first edition of the workshop: ten modules that build OpsAgent on GitHub Models, with four
chat interfaces and an Azure Functions hosting sample to run locally.

### Added - v1.0

- Initial public release of the *microsoft-agent-framework-workshop* repository.
- A 10-module, hands-on workshop that builds **OpsAgent**, an AI-powered operations and engineering assistant, from a first agent through to a hosted HTTP endpoint.
- GitHub Models-backed chat completions as the workshop's LLM provider, configured via a simple `.env` (`GITHUB_TOKEN`, `GITHUB_MODEL`).
- Tool calling with custom Python functions for Azure-oriented operational tasks (health checks, deployment helpers).
- Microsoft Learn live documentation access through an MCP server integration (`lab/app/shared/mcp.py`).
- Multi-turn conversations and persistent session memory.
- A triage workflow pipeline for orchestrated multi-agent runs (`lab/app/shared/workflow.py`).
- Four runnable chat interfaces over the same agent core: CLI, Chainlit, Streamlit, and FastAPI (with a demo client).
- An Azure Functions (Durable) hosting sample (`lab/app/hosting/`) that exposes the agent as a hosted HTTP endpoint.
- Module-by-module smoke-test/demo scripts (`lab/test_*.py`) for each core concept, runnable independently.
- The workshop website built with Astro and Tailwind CSS, published to GitHub Pages, covering all 10 modules plus an OpsAgent overview and a presentation deck page.
- QR code assets for sharing the live workshop URL, plus a custom 404 page.
- Repository scaffolding: MIT license, README with quick start and module table, and Astro docs site deployment via GitHub Actions.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v2.2 -->
<!-- v2.1 -->
<!-- v2.0 -->
<!-- v1.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/microsoft-agent-framework-workshop/branches
[v1.0]: https://github.com/dileepadev/microsoft-agent-framework-workshop/releases/tag/v1.0
[v2.0]: https://github.com/dileepadev/microsoft-agent-framework-workshop/releases/tag/v2.0
[v2.1]: https://github.com/dileepadev/microsoft-agent-framework-workshop/releases/tag/v2.1
[v2.2]: https://github.com/dileepadev/microsoft-agent-framework-workshop/releases/tag/v2.2

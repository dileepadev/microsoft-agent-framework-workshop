# Prerequisites for participants

Nothing is needed to watch the session. Send this to people who want to build it, during the session
or afterwards.

## Install

- [ ] [Git](https://git-scm.com/)
- [ ] [uv](https://docs.astral.sh/uv/getting-started/installation/). It also installs Python
- [ ] A code editor
- [ ] [Node.js](https://nodejs.org/) 22 or newer, only for the React page

## Choose a model

One of these is enough:

- [ ] A free key from [Google AI Studio](https://aistudio.google.com/apikey)
- [ ] [Ollama](https://ollama.com/download), and a model:

  ```bash
  ollama pull llama3.2
  ```

  The download is about 2 GB, so do it at home.

## Check

```bash
git clone https://github.com/dileepadev/microsoft-agent-framework-workshop.git
cd microsoft-agent-framework-workshop/app
uv sync
cp .env.example .env
```

Add your model settings to `.env`, then:

```bash
uv run python -m agent "What can you do?"
```

If you get an answer, you are ready. If not, see
[Troubleshooting](https://dileepadev.github.io/microsoft-agent-framework-workshop/deploy/troubleshooting/).

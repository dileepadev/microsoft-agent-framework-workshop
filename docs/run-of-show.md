# Run of show

60 minutes. Each slide's time budget is in the deck, and the timer (`T`) shows when to
leave the slide you are on. It turns red when you are late.

| Start | Section | Minutes | Slides | Demo |
| --- | --- | --- | --- | --- |
| 0:00 | Why this workshop was rebuilt | 7 | 1–5 | |
| 0:07 | One agent | 8 | 6–9 | 1. Ask a question |
| 0:15 | Swap the model | 10.5 | 10–14 | 2. Change the provider |
| 0:25 | Give it more to do | 12 | 15–20 | |
| 0:37 | Swap the surface | 6 | 21–23 | 3. Two pages, one agent |
| 0:43 | Swap the host | 10 | 24–28 | 4. A deployed agent |
| 0:53 | Wrap up and questions | 6.5 | 29–31 | |

## What to cut, in this order

Decide now, not on stage. Cut from the top until you are on time again.

| Order | Cut | Saves | Say instead |
| --- | --- | --- | --- |
| 1 | Harness (slide 20) | 2.5 min | "The Harness is an agent that plans its own steps." |
| 2 | Second page in demo 3 | 2 min | "The React page does the same, from the same API." |
| 3 | The host file (slide 26) | 2 min | Nothing. The table before it is enough |
| 4 | MCP (slide 17) | 1 min | "It can also search Microsoft Learn." |
| 5 | What is new (slide 30) | 2 min | "The site has a page about it." |

**Never cut** the opening story, demo 2 or the section on hosts. They are the promise in the title.

## Two checkpoints

- **0:25, starting section 3.** More than three minutes late? Cut the Harness.
- **0:43, starting section 5.** More than three minutes late? Also cut the host file slide, and show
  demo 4 without explaining the command.

## Demos

### 1. Ask a question

```bash
cd app
uv run python -m agent "What should I check before deploying a Container App?"
```

Point at: the provider's name on the first line, then the checklist.

### 2. Change the provider

```bash
cp ~/demo/groq.env app/.env
```

Run demo 1 again from `app/`. Point at: the new name on the first line. Say that no Python file was
opened.

### 3. Two pages, one agent

Already running: the API, Streamlit on port 8501, and React on port 5173. The API reads `.env` when it
starts, so restart it if you want it to use the provider from demo 2.

1. "My name is Sam. Diagnose error 429 on Cosmos DB."
2. "What is my name?"

Point at: the line that names the tool.

### 4. A deployed agent

Open the deployed `/health`, then ask one question from the deployed page. Show the deploy command on
the slide and do not run it.

## Questions people ask

**Is this only for Azure?** No. Everything here runs without Azure. Two of the providers and three of
the hosts are Azure or Foundry.

**Does every model behave the same?** No. Changing the model is easy, but test your prompts again.
Small models are worse at using tools.

**Why not call the model's API directly?** For one question, do that. The framework helps once you
need tools, conversations, streaming and more than one provider.

**Is this ready for real users?** Not as it is. Add sign-in, a database for conversations, and limits
on use.

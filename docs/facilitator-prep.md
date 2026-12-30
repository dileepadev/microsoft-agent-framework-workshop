# Facilitator prep

## A week before

- [ ] Send [the prerequisites](prerequisites-checklist.md).
- [ ] Run steps 1 to 7 of the [build guide](https://dileepadev.github.io/microsoft-agent-framework-workshop/build/)
  on the laptop you will use.
- [ ] Deploy the agent and the React page to one host, and set a spending limit at the provider.
- [ ] Read the deck aloud once, with the timer (`T`). It shows when to leave each slide.

## The day before

- [ ] Check the facts that change: [free plans](free-tier-notes.md), model names, and the "What is
  new" slide.
- [ ] Prepare two working settings files outside the editor, for example `~/demo/gemini.env` and
  `~/demo/groq.env`. Test both.
- [ ] Download the Ollama model and answer one question with it, so it works without internet.
- [ ] Open the deployed agent's `/health`.
- [ ] Record demos 1, 2 and 3 as short videos, in case something fails.
- [ ] Save the slides as a PDF (`P`).

## An hour before

- [ ] Turn off notifications. Set the terminal font to 20 points or more.
- [ ] Close every file that contains a key.
- [ ] Delete old conversations, so that the memory demo starts clean:

  ```bash
  rm -rf app/.sessions
  ```

- [ ] Open three terminals: the agent in `app/`, the API, and Streamlit. Open the React page too.
- [ ] Open the deployed `/health` again, because a free host may be asleep.
- [ ] Open the slides, go full screen, and check that the arrow keys or your clicker work.

## If something breaks

| Problem | Do this |
| --- | --- |
| No internet | Use the Ollama settings file. Microsoft Learn search will not work, and the API says so in `/health` |
| Error 429 | Copy the other settings file over `app/.env` |
| The model is slow | Talk through the slide's notes while it works |
| The deployed agent is down | Show the Docker image on your laptop |
| A demo fails twice | Play the recording and move on |

## Never show a key

Demo 2 changes `.env`. Copy a prepared file over it and do not open it on the projector:

```bash
cp ~/demo/groq.env app/.env
```

To show what changed without the key:

```bash
grep -v KEY app/.env
```

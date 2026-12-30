# Free-tier notes

For planning a room. The page for participants is
[Free models](https://dileepadev.github.io/microsoft-agent-framework-workshop/stack/free-models/).

Checked on 30 December 2026. **Check again the day before**, because these change without notice.

| Provider | Free plan | In a workshop |
| --- | --- | --- |
| [Google AI Studio](https://aistudio.google.com/) | Yes. Limits depend on the model and apply to each project | The default. One key per person |
| [Groq](https://console.groq.com/docs/rate-limits) | Yes, with limits per organisation | Good for the swap demo |
| [OpenRouter](https://openrouter.ai/docs/api/reference/limits) | Models ending in `:free`, 50 requests a day | A backup only |
| [Ollama](https://ollama.com/) | No limits, on your own machine | The plan for no internet |
| [Cerebras](https://inference-docs.cerebras.ai/) | No. $5 of credit for 30 days, needs a payment method | Do not recommend |
| [Mistral](https://docs.mistral.ai/) | We could not confirm it | Look first |

## Plan for this

- **Never share one key.** Limits apply to the key's project, so 30 people on one key stop after a
  few questions.
- **Count requests, not questions.** Each tool call adds one more request. Expect two to four for
  each question.
- **The room shares one internet connection.** Ask people to install and download before they come.
- **Say it aloud:** Google uses free-tier content to improve its products. Nobody should paste work
  data.

## Free hosts

- **Render:** the free service sleeps after 15 minutes and takes about a minute to wake. Open it
  before your demo.
- **Azure:** new resources can cost money. Delete the resource group after the session.
- **Foundry Hosted Agents:** not free.

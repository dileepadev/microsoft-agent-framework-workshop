# deploy — hosting the agent

Pick a host the same way you pick a provider. The agent in [app/](../app/) is the same on all of
them. Only the files in this folder change.

| Host | Good for | What it uses |
| --- | --- | --- |
| [FastAPI Cloud](#fastapi-cloud) | The fewest steps | `app/` as it is |
| [Render](#render) | A free web service | [render.yaml](render.yaml), [Dockerfile](../app/Dockerfile) |
| [Azure Container Apps](#azure-container-apps) | Containers on Azure | [Dockerfile](../app/Dockerfile) |
| [Azure Functions](#azure-functions) | An Azure plan you already use | [azure-functions/](azure-functions/) |
| [Foundry Hosted Agents](#foundry-hosted-agents) | Microsoft running the agent for you | [foundry-hosted-agent/](foundry-hosted-agent/) |

The client is separate. See [Deploy the client](#deploy-the-client).

## What was tested

Checked on 30 December 2026. **None of these was deployed to its cloud from this repository.** The
deployment commands come from each host's documentation. What ran on a local machine:

| Host | Tested locally | Not tested |
| --- | --- | --- |
| Docker image | Built, started, `/health` answered | — |
| FastAPI Cloud | `fastapi run`, which it also uses | `fastapi deploy`, the workflow |
| Render | The image; `render.yaml` against Render's schema | The deployment |
| Azure Container Apps | The image | Every `az` command |
| Azure Functions | A real question through the Functions Python adapter | The Functions host, every `az` and `func` command |
| Foundry Hosted Agents | A real question through the hosting server; `azure.yaml` against its schema | Every `azd` command, the Foundry model client |

The real questions used a local Ollama model. CI starts the image and both Azure folders on every
pull request.

## Before you deploy

- **Set a spending limit** at your model provider. The API has no sign-in, so anyone who finds the
  address can use your quota.
- **Never commit a `.env`.** Set values on the host.
- **Conversations may not last.** They are files on the server. A restart or a new deployment can
  remove them, and two servers do not share them. Keep one instance, or replace the two factories
  in [memory.py](../app/memory.py).

### Environment variables

| Variable | Value | Secret |
| --- | --- | --- |
| `LLM_PROVIDER` | For example `google` | No |
| `LLM_API_KEY` | Your provider's key | **Yes** |
| `LLM_MODEL` | For example `gemini-flash-latest` | No |
| `LLM_BASE_URL` | Only for the providers that need it | No |
| `ALLOWED_ORIGINS` | Your client's address, with no slash at the end | No |

They are the same on every host except Foundry Hosted Agents, which can use its own model instead.

Some providers do not work on a remote host:

- `ollama` and `foundry-local` run on your own machine.
- `foundry` signs in with `az login`, which a server does not have. Use `azure-openai` with a key.
- `anthropic` and `bedrock` are extras. For Docker, build with
  `--build-arg EXTRAS="--extra anthropic"`. The other hosts here install the base providers only.

After every deployment, open `/health`. It names the provider and the model, never the key.

## Docker

```bash
docker build -t opsagent app
docker run --rm -p 8000:8000 --env-file app/.env opsagent
```

Docker passes the value exactly as written in `.env`, so do not put quotes or a comment after it.

## FastAPI Cloud

```bash
cd app
uv run fastapi login
uv run fastapi deploy
```

The first deployment asks you to create or choose an app. It has no model settings yet, so it cannot
start. Add them, one command each:

```bash
uv run fastapi cloud env set --no-redeploy LLM_PROVIDER google
uv run fastapi cloud env set --no-redeploy LLM_MODEL gemini-flash-latest
uv run fastapi cloud env set --secret --value-stdin LLM_API_KEY
```

The last command reads the key from what you type, which keeps it out of your shell history. It then
deploys again. The tool does not upload `.env`.

To deploy from GitHub, add the secrets `FASTAPI_CLOUD_TOKEN` and `FASTAPI_CLOUD_APP_ID` to your fork
and run [Deploy agent to FastAPI Cloud](../.github/workflows/deploy-agent.yml) from the Actions tab.

## Render

1. Fork this repository.
2. In the [Render dashboard](https://dashboard.render.com), choose **New > Blueprint** and your fork.
3. Set the Blueprint path to `deploy/render.yaml`.
4. Enter `LLM_API_KEY` and `ALLOWED_ORIGINS` when Render asks.

A free service stops after 15 minutes without traffic, and the next request waits about a minute. It
also loses its files each time, so conversations do not last. Open `/health` before a demo.

## Azure Container Apps

You need the [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) and a
subscription. This creates resources that can cost money.

```bash
az login
az group create --name opsagent-rg --location eastus
az containerapp up --name opsagent --resource-group opsagent-rg --source app --ingress external --target-port 8000 --env-vars LLM_PROVIDER=google LLM_MODEL=gemini-flash-latest
```

The app cannot start until it has a key. Store it as a secret, then point the variable at it:

```bash
az containerapp secret set --name opsagent --resource-group opsagent-rg --secrets llm-api-key=<your-key>
az containerapp update --name opsagent --resource-group opsagent-rg --max-replicas 1 --set-env-vars LLM_API_KEY=secretref:llm-api-key
```

One replica at most, because each one keeps its own conversations.

Delete everything when you finish: `az group delete --name opsagent-rg`.

## Azure Functions

You need the Azure CLI and
[Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local).
[function_app.py](azure-functions/function_app.py) serves the same API as a function.

```bash
python deploy/build.py azure-functions
```

Create the function app. The storage name must be unique across Azure:

```bash
az group create --name opsagent-rg --location eastus
az storage account create --name <storage-name> --resource-group opsagent-rg --location eastus --sku Standard_LRS --allow-blob-public-access false
az functionapp create --resource-group opsagent-rg --name <app-name> --storage-account <storage-name> --flexconsumption-location eastus --runtime python --runtime-version 3.13
az functionapp config appsettings set --resource-group opsagent-rg --name <app-name> --settings LLM_PROVIDER=google LLM_MODEL=gemini-flash-latest LLM_API_KEY=<your-key>
```

Then publish the folder:

```bash
cd deploy/build/azure-functions
func azure functionapp publish <app-name>
```

The Functions adapter collects a whole response before it sends it. `/chat/stream` still works, but
the text arrives all at once.

## Foundry Hosted Agents

Foundry runs the agent, keeps its conversations and gives it an identity. It uses its own protocol
instead of our HTTP API, so **the two clients in `client/` do not work with it**.
[main.py](foundry-hosted-agent/src/opsagent/main.py) connects that protocol to the same agent.

You need the
[Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd)
and the Foundry Project Manager role on the project.

```bash
azd ext install azure.ai.agents
azd auth login
python deploy/build.py foundry-hosted-agent
cd deploy/build/foundry-hosted-agent
azd provision
azd ai agent run
```

In another terminal, in the same folder:

```bash
azd ai agent invoke --local "What should I check before deploying a Container App?"
azd deploy
```

`azd provision` creates a Foundry project and a model deployment, which cost money. Check that your
region has quota for the model in [azure.yaml](foundry-hosted-agent/azure.yaml) first. `azd down`
removes them.

You can try the server without Azure. Set `LLM_PROVIDER` and the other model variables, install
`requirements.txt` into a new environment, and run `python main.py`. It listens on port 8088:

```bash
curl localhost:8088/responses -H "Content-Type: application/json" -d '{"input": "Diagnose error 429 on Cosmos DB"}'
```

This host installs its own package versions. Its hosting package is a release candidate that needs a
newer Agent Framework than `app/` uses.

## Deploy the client

Deploy the agent first, because the client needs its address.

### Vercel

1. Import your fork at [vercel.com/new](https://vercel.com/new).
2. Set **Root Directory** to `client/web`.
3. Add the environment variable `VITE_API_BASE_URL` with your agent's address.
4. Deploy, then set `ALLOWED_ORIGINS` on the agent to the address Vercel gives you.

### GitHub Pages

The [Pages workflow](../.github/workflows/docs.yml) builds the client into `/demo/`, next to the
workshop site.

1. In your fork, open **Settings > Pages** and choose **GitHub Actions** as the source.
2. In **Settings > Secrets and variables > Actions > Variables**, add `VITE_API_BASE_URL`.
3. Run the workflow from the Actions tab.
4. Set `ALLOWED_ORIGINS` on the agent to `https://<your-user>.github.io`, without the path.

`VITE_API_BASE_URL` becomes part of the public page. Never put a key in it.

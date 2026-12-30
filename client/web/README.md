# client/web — Vite + React client

A chat page for OpsAgent that builds to static files. It is its own npm project and talks to
[`app/api.py`](../../app/api.py) over HTTP.

## Run

Start the API first (`cd app && uv run fastapi dev api.py`), then:

```bash
cd client/web
npm install
npm run dev
```

Open <http://localhost:5173>.

## Configuration

| Variable | Meaning | Default |
| --- | --- | --- |
| `VITE_API_BASE_URL` | Where the API is | `http://localhost:8000` |

Copy `.env.example` to `.env`, or set it on your host. Vite writes it into the built files, so it
is public. **Never put a key here.** The model key stays on the API.

You can also change the address on the page: open the connection line next to the title. The
browser remembers it.

## When the page cannot reach the API

The browser only allows this page to call the API if the API lists its address. The default covers
<http://localhost:5173>. For any other address, set `ALLOWED_ORIGINS` on the API:

```bash
ALLOWED_ORIGINS=https://your-client.vercel.app
```

A page served over `https` also cannot call an API on plain `http`, except on `localhost`.

## Files

| File | What it does |
| --- | --- |
| [src/api.ts](src/api.ts) | HTTP and server-sent events |
| [src/useChat.ts](src/useChat.ts) | The conversation: send, stop, start again |
| [src/App.tsx](src/App.tsx) | The page |

## Test and build

```bash
npm test
npm run build
```

`dist/` is what you deploy. To publish it under a path, pass the path to the build:
`npm run build -- --base=/some/path/`. The steps for Vercel and GitHub Pages are in
[deploy/](../../deploy/README.md#deploy-the-client).

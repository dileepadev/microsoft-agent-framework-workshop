import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import Markdown from "react-markdown";
import { getHealth, loadBaseUrl, saveBaseUrl, type Health } from "./api";
import { useChat } from "./useChat";

const EXAMPLES = [
  "What should I check before deploying a Container App?",
  "Our API is returning 429 from Cosmos DB. What now?",
  "Is App Service healthy in West Europe?",
];

export function App() {
  const [baseUrl, setBaseUrl] = useState(loadBaseUrl);
  const { messages, busy, send, stop, reset } = useChat(baseUrl);
  const [draft, setDraft] = useState("");
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [messages]);

  function submit(event?: FormEvent) {
    event?.preventDefault();
    const text = draft.trim();
    if (!text || busy) return;
    setDraft("");
    void send(text);
  }

  function onKeyDown(event: KeyboardEvent) {
    // isComposing: Enter also confirms a word in Japanese or Chinese input.
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      submit();
    }
  }

  return (
    <div className="page">
      <header>
        <h1>OpsAgent</h1>
        <Connection key={baseUrl} baseUrl={baseUrl} onChange={setBaseUrl} />
        <button type="button" onClick={reset} disabled={messages.length === 0}>
          New conversation
        </button>
      </header>

      <main aria-live="polite" aria-busy={busy}>
        {messages.length === 0 && (
          <div className="empty">
            <p>Ask about a service, an error or a deployment.</p>
            {EXAMPLES.map((example) => (
              <button type="button" key={example} onClick={() => void send(example)}>
                {example}
              </button>
            ))}
          </div>
        )}
        {messages.map((message, i) => (
          <article key={i} className={message.role}>
            {message.tools.length > 0 && <p className="tools">Used {message.tools.join(", ")}</p>}
            {message.role === "user" ? <p>{message.text}</p> : <Markdown>{message.text}</Markdown>}
            {busy && i === messages.length - 1 && !message.text && <p className="wait">Thinking…</p>}
            {message.error && (
              <p className="error" role="alert">
                {message.error}
              </p>
            )}
          </article>
        ))}
        <div ref={end} />
      </main>

      <form className="composer" onSubmit={submit}>
        <textarea
          aria-label="Message"
          placeholder="Message OpsAgent"
          rows={2}
          maxLength={8000}
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={onKeyDown}
        />
        {busy ? (
          <button type="button" onClick={stop}>
            Stop
          </button>
        ) : (
          <button type="submit" className="primary" disabled={!draft.trim()}>
            Send
          </button>
        )}
      </form>
    </div>
  );
}

function Connection(props: { baseUrl: string; onChange: (url: string) => void }) {
  const { baseUrl, onChange } = props;
  const [health, setHealth] = useState<Health | null>(null);
  const [failed, setFailed] = useState(false);
  const [draft, setDraft] = useState(baseUrl);
  const [invalid, setInvalid] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    getHealth(baseUrl, controller.signal)
      .then(setHealth)
      .catch(() => !controller.signal.aborted && setFailed(true));
    return () => controller.abort();
  }, [baseUrl]);

  function save(event: FormEvent) {
    event.preventDefault();
    const url = saveBaseUrl(draft);
    setInvalid(url === null);
    if (url) onChange(url);
  }

  const status = health
    ? `${health.provider} · ${health.model}`
    : failed
      ? "API not reachable"
      : "Connecting…";

  return (
    <details className="connection">
      <summary data-state={health ? "ok" : failed ? "failed" : "waiting"}>{status}</summary>
      <form onSubmit={save}>
        <label>
          API address
          <input value={draft} onChange={(event) => setDraft(event.target.value)} />
        </label>
        <button type="submit">Connect</button>
        {invalid && <p className="error">Enter an address that starts with http:// or https://</p>}
        {health && !health.docs_search && <p>Microsoft Learn search is off.</p>}
      </form>
    </details>
  );
}

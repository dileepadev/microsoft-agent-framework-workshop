// Everything that knows about HTTP. The components only see these functions.

export interface Health {
  ok: boolean;
  provider: string;
  model: string;
  docs_search: boolean;
}

export type ChatEvent =
  | { event: "session"; session_id: string }
  | { event: "tool"; name: string }
  | { event: "delta"; text: string }
  | { event: "done" }
  | { event: "error"; message: string };

const STORAGE_KEY = "opsagent.api";
const DEFAULT_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function loadBaseUrl(): string {
  try {
    return localStorage.getItem(STORAGE_KEY) || DEFAULT_URL;
  } catch {
    return DEFAULT_URL; // private browsing
  }
}

/** Returns the cleaned address, or null if it is not an http(s) address. */
export function saveBaseUrl(value: string): string | null {
  let url: URL;
  try {
    url = new URL(value.trim());
  } catch {
    return null;
  }
  if (url.protocol !== "http:" && url.protocol !== "https:") return null;
  const clean = (url.origin + url.pathname).replace(/\/+$/, "");
  try {
    localStorage.setItem(STORAGE_KEY, clean);
  } catch {
    // It still works until the page is closed.
  }
  return clean;
}

export async function getHealth(baseUrl: string, signal: AbortSignal): Promise<Health> {
  const response = await fetch(`${baseUrl}/health`, { signal });
  if (!response.ok) throw new Error(`The API answered ${response.status}.`);
  return response.json();
}

/** Splits a server-sent event stream. Network chunks can end anywhere. */
export async function* parseEvents(chunks: AsyncIterable<string>): AsyncGenerator<ChatEvent> {
  let buffer = "";
  for await (const chunk of chunks) {
    buffer += chunk;
    let end: number;
    while ((end = buffer.indexOf("\n\n")) >= 0) {
      const block = buffer.slice(0, end);
      buffer = buffer.slice(end + 2);
      const event = /^event: (.*)$/m.exec(block)?.[1];
      const data = /^data: (.*)$/m.exec(block)?.[1];
      if (event && data) yield { event, ...JSON.parse(data) } as ChatEvent;
    }
  }
}

async function* decode(body: ReadableStream<Uint8Array>): AsyncGenerator<string> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) return;
      yield decoder.decode(value, { stream: true });
    }
  } finally {
    reader.releaseLock();
  }
}

/** Sends one turn. Throws with a message that can be shown to the user. */
export async function* streamChat(
  baseUrl: string,
  message: string,
  sessionId: string | null,
  signal: AbortSignal,
): AsyncGenerator<ChatEvent> {
  const response = await fetch(`${baseUrl}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, session_id: sessionId }),
    signal,
  });
  if (!response.ok || !response.body) throw new Error(`The API answered ${response.status}.`);

  for await (const event of parseEvents(decode(response.body))) {
    if (event.event === "error") throw new Error(event.message);
    yield event;
    if (event.event === "done") return;
  }
  throw new Error("The answer stopped before it was complete.");
}

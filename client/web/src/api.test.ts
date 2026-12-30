import { afterEach, expect, test, vi } from "vitest";
import { parseEvents, saveBaseUrl, streamChat, type ChatEvent } from "./api";

async function* from(...chunks: string[]) {
  yield* chunks;
}

async function collect(events: AsyncIterable<ChatEvent>) {
  const out: ChatEvent[] = [];
  for await (const event of events) out.push(event);
  return out;
}

const respond = (body: string, status = 200) =>
  vi.stubGlobal("fetch", async () => new Response(body, { status }));

const send = () => collect(streamChat("http://api", "hi", null, new AbortController().signal));

afterEach(() => vi.unstubAllGlobals());

test("an event split across chunks is put back together", async () => {
  const text = 'event: delta\ndata: {"text":"a\\nb"}\n\nevent: done\ndata: {}\n\n';
  const chunks = [...text]; // the worst case: one character at a time
  expect(await collect(parseEvents(from(...chunks)))).toEqual([
    { event: "delta", text: "a\nb" },
    { event: "done" },
  ]);
});

test("text outside ASCII survives a chunk boundary", async () => {
  const bytes = new TextEncoder().encode('event: delta\ndata: {"text":"→"}\n\nevent: done\ndata: {}\n\n');
  const body = new ReadableStream({
    start(c) {
      for (const byte of bytes) c.enqueue(new Uint8Array([byte]));
      c.close();
    },
  });
  vi.stubGlobal("fetch", async () => new Response(body));
  expect((await send())[0]).toEqual({ event: "delta", text: "→" });
});

test("a failure reported by the API is thrown", async () => {
  respond('event: error\ndata: {"message":"provider down"}\n\n');
  await expect(send()).rejects.toThrow("provider down");
});

test("a stream that ends early is not mistaken for an answer", async () => {
  respond('event: delta\ndata: {"text":"half"}\n\n');
  await expect(send()).rejects.toThrow("before it was complete");
});

test("an HTTP error is thrown", async () => {
  respond("", 503);
  await expect(send()).rejects.toThrow("503");
});

test("only http addresses are accepted", () => {
  expect(saveBaseUrl(" https://api.example/ ")).toBe("https://api.example");
  expect(saveBaseUrl("javascript:alert(1)")).toBeNull();
  expect(saveBaseUrl("localhost")).toBeNull();
});

import { useCallback, useEffect, useRef, useState } from "react";
import { streamChat } from "./api";

export interface Message {
  role: "user" | "assistant";
  text: string;
  tools: string[];
  error?: string;
}

export function useChat(baseUrl: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const session = useRef<string | null>(null);
  const running = useRef<AbortController | null>(null);

  const stop = useCallback(() => running.current?.abort(), []);

  const reset = useCallback(() => {
    running.current?.abort();
    running.current = null;
    session.current = null;
    setMessages([]);
    setBusy(false);
  }, []);

  // A conversation lives on one server, so another address means a new one.
  useEffect(() => reset, [baseUrl, reset]);

  const send = useCallback(
    async (text: string) => {
      if (running.current) return;
      const controller = new AbortController();
      running.current = controller;
      setBusy(true);
      setMessages((all) => [
        ...all,
        { role: "user", text, tools: [] },
        { role: "assistant", text: "", tools: [] },
      ]);

      // After a reset this turn is no longer on screen, so it must not write.
      const update = (change: (last: Message) => Message) => {
        if (running.current !== controller) return;
        setMessages((all) => all.map((m, i) => (i === all.length - 1 ? change(m) : m)));
      };

      try {
        for await (const e of streamChat(baseUrl, text, session.current, controller.signal)) {
          if (running.current !== controller) return;
          if (e.event === "session") session.current = e.session_id;
          if (e.event === "tool") update((m) => ({ ...m, tools: [...m.tools, e.name] }));
          if (e.event === "delta") update((m) => ({ ...m, text: m.text + e.text }));
        }
      } catch (error) {
        const message = controller.signal.aborted
          ? "Stopped."
          : error instanceof TypeError
            ? `Cannot reach ${baseUrl}.` // what fetch throws, also when CORS refuses
            : (error as Error).message;
        update((m) => ({ ...m, error: message }));
      } finally {
        if (running.current === controller) {
          running.current = null;
          setBusy(false);
        }
      }
    },
    [baseUrl],
  );

  return { messages, busy, send, stop, reset };
}

"use client";

import { useEffect, useRef, useState } from "react";

type ChatMessage = { id: string; role: "user" | "assistant"; content: string };

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export default function Home() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const loaderRef = useRef<NodeJS.Timeout | null>(null);
  const [loaderDots, setLoaderDots] = useState(".");
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [messages, loading, loaderDots]);

  useEffect(() => {
    if (loading) {
      loaderRef.current = setInterval(() => {
        setLoaderDots((d) => (d === "." ? ".." : d === ".." ? "..." : "."));
      }, 500);
    } else if (loaderRef.current) {
      clearInterval(loaderRef.current);
      loaderRef.current = null;
      setLoaderDots(".");
    }
    return () => {
      if (loaderRef.current) clearInterval(loaderRef.current);
    };
  }, [loading]);

  async function sendMessage() {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    const userMsg: ChatMessage = { id: crypto.randomUUID(), role: "user", content: text };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const assistantText = typeof data === "string" ? data : data.response ?? "";
      const botMsg: ChatMessage = { id: crypto.randomUUID(), role: "assistant", content: assistantText };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err: any) {
      const botErr: ChatMessage = { id: crypto.randomUUID(), role: "assistant", content: `Error: ${err?.message || "Failed to fetch"}` };
      setMessages((prev) => [...prev, botErr]);
    } finally {
      setLoading(false);
    }
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter") {
      e.preventDefault();
      sendMessage();
    }
  }

  return (
    <div className="chat-shell">
      <main className="chat-main">
        <div className="chat-messages" ref={listRef}>
          {messages.map((m) => (
            <div key={m.id} className={m.role === "user" ? "msg msg-user" : "msg msg-assistant"}>
              <div className="msg-bubble">
                <p>{m.content}</p>
              </div>
            </div>
          ))}
          {loading && (
            <div className="msg msg-assistant">
              <div className="msg-bubble"><p>{loaderDots}</p></div>
            </div>
          )}
        </div>
      </main>
      <footer className="chat-input-bar">
        <div className="chat-input-wrap">
          <input
            className="chat-input"
            type="text"
            placeholder="Message the assistant..."
            aria-label="Chat input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
          />
          <button className="chat-send" aria-label="Send message" onClick={sendMessage}>
            ➤
          </button>
        </div>
      </footer>
    </div>
  );
}

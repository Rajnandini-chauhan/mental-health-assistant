import React, { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble.jsx";
import "./ChatPanel.css";

export default function ChatPanel({ messages, isTyping, draft, setDraft, onSend }) {
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isTyping]);

  function handleSubmit(e) {
    e.preventDefault();
    if (!draft.trim() || isTyping) return;
    onSend(draft.trim());
  }

  return (
    <div className="chat-panel">
      <div className="chat-scroll" ref={scrollRef}>
        {messages.length === 0 && (
          <div className="chat-empty">
            <p className="chat-empty-title">How are you doing today?</p>
            <p className="chat-empty-sub">
              Whatever it is, you can start typing below — or pick something from the left.
            </p>
          </div>
        )}

        {messages.map((m, i) => (
          <MessageBubble
            key={i}
            role={m.role}
            content={m.content}
            emotion={m.emotion}
            sources={m.sources}
            createdAt={m.created_at}
          />
        ))}

        {isTyping && (
          <div className="msg-row msg-row-assistant">
            <div className="msg-bubble msg-bubble-assistant typing-bubble">
              <span className="dot" />
              <span className="dot" />
              <span className="dot" />
            </div>
          </div>
        )}
      </div>

      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type how you're feeling…"
          rows={1}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(e);
            }
          }}
        />
        <button type="submit" disabled={!draft.trim() || isTyping}>
          Send
        </button>
      </form>
    </div>
  );
}

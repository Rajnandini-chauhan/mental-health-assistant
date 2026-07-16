import React from "react";
import { metaFor } from "../emotionMeta.js";
import "./MessageBubble.css";

function formatTime(ts) {
  if (!ts) return "";
  const d = new Date(ts * 1000);
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function MessageBubble({ role, content, emotion, sources, createdAt }) {
  const isUser = role === "user";
  const meta = emotion ? metaFor(emotion) : null;

  return (
    <div className={`msg-row ${isUser ? "msg-row-user" : "msg-row-assistant"}`}>
      <span className="msg-time">{formatTime(createdAt)}</span>
      <div
        className={`msg-bubble ${isUser ? "msg-bubble-user" : "msg-bubble-assistant"}`}
        style={!isUser && meta ? { borderLeftColor: meta.color } : undefined}
      >
        <p className="msg-text">{content}</p>
        {!isUser && sources && sources.length > 0 && (
          <div className="msg-sources">
            drawn from: {sources.map((s) => s.heading).join(", ")}
          </div>
        )}
      </div>
    </div>
  );
}

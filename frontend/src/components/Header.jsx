import React from "react";
import { metaFor } from "../emotionMeta.js";
import "./Header.css";

export default function Header({ emotion, onClear }) {
  const meta = metaFor(emotion);

  return (
    <header className="header">
      <div className="header-brand">
        <span
          className="orb"
          style={{ "--orb-color": meta.color, "--orb-soft": meta.soft }}
          aria-hidden="true"
        >
          <span className="orb-core" />
        </span>
        <div className="header-titles">
          <h1>Companion</h1>
          <p>a quiet place to check in</p>
        </div>
      </div>

      <div className="header-status">
        <span className="header-status-label">reading as</span>
        <span className="header-status-value" style={{ color: meta.color }}>
          {meta.label}
        </span>
        <button className="clear-btn" onClick={onClear} type="button">
          New session
        </button>
      </div>
    </header>
  );
}

import React from "react";
import "./Sidebar.css";

const STARTERS = [
  "I've been feeling anxious about work",
  "I'm having trouble sleeping",
  "I feel kind of low today",
  "I'm stressed and can't switch off",
];

export default function Sidebar({ resources, onStarterClick }) {
  return (
    <aside className="sidebar">
      <section className="sidebar-section">
        <h2>Not sure where to start?</h2>
        <div className="starter-list">
          {STARTERS.map((s) => (
            <button key={s} className="starter" onClick={() => onStarterClick(s)} type="button">
              {s}
            </button>
          ))}
        </div>
      </section>

      <section className="sidebar-section">
        <h2>Suggested for you</h2>
        {resources && resources.length > 0 ? (
          <ul className="resource-list">
            {resources.map((r) => (
              <li key={r.name}>
                <span className="resource-name">{r.name}</span>
                <span className="resource-contact">{r.contact}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="sidebar-empty">Resources will show up here as we talk.</p>
        )}
      </section>

      <section className="sidebar-section crisis-block">
        <h2>If things feel urgent</h2>
        <p className="crisis-line">
          <strong>US: 988</strong> — call or text, 24/7
        </p>
        <p className="crisis-line">
          <strong>Text HOME to 741741</strong> — Crisis Text Line
        </p>
        <p className="crisis-line">
          <a href="https://findahelpline.com" target="_blank" rel="noreferrer">
            findahelpline.com
          </a>{" "}
          — outside the US
        </p>
      </section>

      <p className="sidebar-disclaimer">
        Companion offers supportive conversation, not therapy or medical advice. It can't
        diagnose, prescribe, or replace a licensed professional.
      </p>
    </aside>
  );
}

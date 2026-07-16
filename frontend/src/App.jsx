import React, { useEffect, useState } from "react";
import Header from "./components/Header.jsx";
import Sidebar from "./components/Sidebar.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import { sendMessage, fetchHistory, clearSession } from "./api.js";
import "./App.css";

function getOrCreateSessionId() {
  let id = localStorage.getItem("mha_session_id");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("mha_session_id", id);
  }
  return id;
}

export default function App() {
  const [sessionId, setSessionId] = useState(getOrCreateSessionId);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [lastEmotion, setLastEmotion] = useState("neutral");
  const [resources, setResources] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchHistory(sessionId)
      .then((data) => {
        setMessages(data.messages);
        const lastAssistant = [...data.messages].reverse().find((m) => m.role === "assistant");
        if (lastAssistant?.emotion) setLastEmotion(lastAssistant.emotion);
      })
      .catch(() => {
        /* fresh session, no history yet — fine to ignore */
      });
  }, [sessionId]);

  async function handleSend(text) {
    setError(null);
    setMessages((prev) => [...prev, { role: "user", content: text, created_at: Date.now() / 1000 }]);
    setDraft("");
    setIsTyping(true);

    try {
      const result = await sendMessage(sessionId, text);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: result.response,
          emotion: result.emotion,
          sources: result.sources,
          created_at: Date.now() / 1000,
        },
      ]);
      setLastEmotion(result.emotion);
      setResources(result.resources || []);
    } catch (err) {
      setError("Companion is having trouble connecting to the backend. Is the API running on port 8000?");
    } finally {
      setIsTyping(false);
    }
  }

  async function handleClear() {
    await clearSession(sessionId).catch(() => {});
    const newId = crypto.randomUUID();
    localStorage.setItem("mha_session_id", newId);
    setSessionId(newId);
    setMessages([]);
    setLastEmotion("neutral");
    setResources([]);
  }

  return (
    <div className="app-shell">
      <Header emotion={lastEmotion} onClear={handleClear} />
      <div className="app-body">
        <Sidebar resources={resources} onStarterClick={handleSend} />
        <ChatPanel
          messages={messages}
          isTyping={isTyping}
          draft={draft}
          setDraft={setDraft}
          onSend={handleSend}
        />
      </div>
      {error && <div className="app-error">{error}</div>}
    </div>
  );
}

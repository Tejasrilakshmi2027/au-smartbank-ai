
import { useState } from "react";
import {
  ArrowUp,
  Bot,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  FileText,
  Globe2,
  Landmark,
  Loader2,
  Plus,
  ShieldCheck,
  Sparkles,
  User,
} from "lucide-react";
import "./App.css";

type Source = {
  document: string;
  page: number | string;
};

type Message = {
  id: number;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
};

const API_URL = "http://127.0.0.1:8000";

const suggestions = [
  "What are the charges for a resident savings account?",
  "What are the processing charges for an education loan?",
  "What documents are required to open an account?",
];

const translations = {
  English: {
    subtitle: "Your intelligent banking companion",
    welcome: "Banking information, made simpler.",
    description:
      "Ask questions about AU Bank products, services and charges. Get answers grounded in official documents.",
    placeholder: "Ask anything about AU Bank...",
    send: "Send message",
    sources: "Verified sources",
    newChat: "New conversation",
    thinking: "Checking AU Bank documents...",
    suggestions: "Try asking",
    disclaimer:
      "AI-generated information based on available documents. Verify important details through official AU Bank channels.",
  },
  తెలుగు: {
    subtitle: "మీ తెలివైన బ్యాంకింగ్ సహాయకుడు",
    welcome: "బ్యాంకింగ్ సమాచారం ఇప్పుడు సులభం.",
    description:
      "AU Bank ఉత్పత్తులు, సేవలు మరియు ఛార్జీల గురించి ప్రశ్నలు అడగండి.",
    placeholder: "AU Bank గురించి ఏదైనా అడగండి...",
    send: "పంపండి",
    sources: "ధృవీకరించిన ఆధారాలు",
    newChat: "కొత్త సంభాషణ",
    thinking: "AU Bank పత్రాలను పరిశీలిస్తోంది...",
    suggestions: "ఇలా అడగండి",
    disclaimer:
      "అందుబాటులో ఉన్న పత్రాల ఆధారంగా రూపొందించిన AI సమాచారం. ముఖ్యమైన వివరాలను అధికారిక AU Bank మార్గాల ద్వారా ధృవీకరించండి.",
  },
  हिंदी: {
    subtitle: "आपका स्मार्ट बैंकिंग सहायक",
    welcome: "बैंकिंग जानकारी अब आसान।",
    description:
      "AU Bank के उत्पादों, सेवाओं और शुल्क के बारे में प्रश्न पूछें।",
    placeholder: "AU Bank के बारे में कुछ भी पूछें...",
    send: "भेजें",
    sources: "सत्यापित स्रोत",
    newChat: "नई बातचीत",
    thinking: "AU Bank के दस्तावेज़ देख रहे हैं...",
    suggestions: "यह पूछकर देखें",
    disclaimer:
      "उपलब्ध दस्तावेज़ों पर आधारित AI जानकारी। महत्वपूर्ण विवरण आधिकारिक AU Bank माध्यमों से सत्यापित करें।",
  },
};

type Language = keyof typeof translations;

function App() {
  const [language, setLanguage] = useState<Language>("English");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const t = translations[language];

  async function sendMessage(value?: string) {
    const text = (value ?? question).trim();

    if (!text || loading) return;

    const userMessage: Message = {
      id: Date.now(),
      role: "user",
      content: text,
    };

    setMessages((previous) => [...previous, userMessage]);
    setQuestion("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: text }),
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();

      const assistantMessage: Message = {
        id: Date.now() + 1,
        role: "assistant",
        content: data.answer,
        sources: data.sources ?? [],
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      console.error(err);
      setError(
        "Unable to connect to AU SmartBank AI. Please check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  function startNewChat() {
    setMessages([]);
    setQuestion("");
    setError("");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Landmark size={23} />
          </div>
          <div>
            <h2>AU SmartBank</h2>
            <span>AI ASSISTANT</span>
          </div>
        </div>

        <button className="new-chat" onClick={startNewChat}>
          <Plus size={18} />
          {t.newChat}
        </button>

        <div className="sidebar-section">
          <span className="section-label">YOUR ASSISTANT</span>
          <div className="sidebar-item active">
            <Sparkles size={17} />
            Banking assistant
          </div>
          <div className="sidebar-item">
            <ShieldCheck size={17} />
            Verified information
          </div>
          <div className="sidebar-item">
            <FileText size={17} />
            Public bank documents
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="security-card">
            <ShieldCheck size={20} />
            <div>
              <strong>Security first</strong>
              <p>Never share your PIN, OTP or password.</p>
            </div>
          </div>
          <span className="sidebar-footer">
            Independent AI project · Not an official AU Bank service
          </span>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="mobile-brand">
            <Landmark size={21} />
            <strong>AU SmartBank AI</strong>
          </div>

          <div className="topbar-status">
            <span className="status-dot" />
            Knowledge assistant
          </div>

          <label className="language-select">
            <Globe2 size={17} />
            <select
              value={language}
              onChange={(event) =>
                setLanguage(event.target.value as Language)
              }
              aria-label="Interface language"
            >
              <option value="English">English</option>
              <option value="తెలుగు">తెలుగు</option>
              <option value="हिंदी">हिंदी</option>
            </select>
            <ChevronDown size={14} />
          </label>
        </header>

        <section className="chat-area">
          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">
                <Bot size={30} />
                <span className="sparkle">
                  <Sparkles size={14} />
                </span>
              </div>

              <div className="eyebrow">
                <span className="status-dot" />
                YOUR BANKING KNOWLEDGE ASSISTANT
              </div>

              <h1>{t.welcome}</h1>
              <p className="welcome-description">{t.description}</p>

              <div className="suggestion-heading">
                <Sparkles size={16} />
                {t.suggestions}
              </div>

              <div className="suggestion-list">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    className="suggestion"
                    onClick={() => sendMessage(suggestion)}
                    disabled={loading}
                  >
                    <span>{suggestion}</span>
                    <ArrowUp size={16} className="suggestion-arrow" />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="messages">
              {messages.map((message) => (
                <article
                  key={message.id}
                  className={`message ${message.role}`}
                >
                  <div className="avatar">
                    {message.role === "assistant" ? (
                      <Bot size={19} />
                    ) : (
                      <User size={19} />
                    )}
                  </div>

                  <div className="message-content">
                    <div className="message-name">
                      {message.role === "assistant"
                        ? "AU SmartBank AI"
                        : "You"}
                    </div>
                    <p>{message.content}</p>

                    {message.sources && message.sources.length > 0 && (
                      <div className="sources">
                        <div className="sources-title">
                          <CheckCircle2 size={15} />
                          {t.sources}
                        </div>

                        {message.sources.map((source, index) => (
                          <div
                            className="source-item"
                            key={`${source.document}-${source.page}-${index}`}
                          >
                            <FileText size={16} />
                            <div>
                              <strong>{source.document}</strong>
                              <span>Page {source.page}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </article>
              ))}

              {loading && (
                <div className="message assistant">
                  <div className="avatar">
                    <Bot size={19} />
                  </div>
                  <div className="message-content loading-message">
                    <Loader2 size={17} className="spinner" />
                    {t.thinking}
                  </div>
                </div>
              )}

              <div id="chat-bottom" />
            </div>
          )}
        </section>

        <div className="composer-area">
          {error && <div className="error-message">{error}</div>}

          <form
            className="composer"
            onSubmit={(event) => {
              event.preventDefault();
              sendMessage();
            }}
          >
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  sendMessage();
                }
              }}
              placeholder={t.placeholder}
              rows={2}
              maxLength={1000}
              disabled={loading}
            />

            <div className="composer-footer">
              <span>
                <ShieldCheck size={14} />
                Evidence-based answers
              </span>
              <button
                className="send-button"
                type="submit"
                disabled={!question.trim() || loading}
                aria-label={t.send}
              >
                <ArrowUp size={19} />
              </button>
            </div>
          </form>

          <p className="disclaimer">{t.disclaimer}</p>
        </div>
      </main>
    </div>
  );
}

export default App;

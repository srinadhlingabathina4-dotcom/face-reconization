import { Bot, Send, Trash2, User } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import VoiceRecorder from "../components/VoiceRecorder";
import { chatApi, getApiErrorMessage, predictionApi } from "../services/api";

const LANGUAGES = [
  { value: "auto", label: "Detect automatically" },
  { value: "en", label: "English" },
  { value: "hi", label: "Hindi" },
  { value: "te", label: "Telugu" },
];

export default function ChatAssistant() {
  const [language, setLanguage] = useState("auto");
  const [message, setMessage] = useState("");
  const [inputType, setInputType] = useState("text");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    chatApi.history()
      .then((history) => setMessages(history.items))
      .catch((requestError) => setError(getApiErrorMessage(requestError)))
      .finally(() => setLoadingHistory(false));
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const send = async (event) => {
    event?.preventDefault();
    const text = message.trim();
    if (!text || loading) return;

    setError("");
    setLoading(true);
    setMessages((current) => [
      ...current,
      {
        id: `local-user-${Date.now()}`,
        role: "user",
        content: text,
        input_type: inputType,
        language: language === "auto" ? null : language,
      },
    ]);
    setMessage("");

    try {
      const assistant = await chatApi.send(text, inputType, language);
      setMessages((current) => [...current, assistant]);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
      setInputType("text");
    }
  };

  const transcribeFile = async (file) => {
    setError("");
    setLoading(true);
    try {
      const result = await predictionApi.transcribe(file, language);
      setMessage(result.text);
      setInputType("voice");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  };

  const clear = async () => {
    setError("");
    setLoading(true);
    try {
      await chatApi.clear();
      setMessages([]);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-enter mx-auto max-w-5xl">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="eyebrow">OpenAI agricultural assistant</p>
          <h1 className="section-title mt-2">Ask an agricultural question</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            Chat in English, Hindi, or Telugu. This assistant is separate from the field-text classifier.
          </p>
        </div>
        <button
          type="button"
          className="button-secondary"
          onClick={clear}
          disabled={loading || !messages.length}
        >
          <Trash2 size={16} /> Clear chat
        </button>
      </div>

      <div className="surface-card mt-7 overflow-hidden">
        <div className="flex items-center justify-between border-b border-ink/10 px-5 py-4">
          <p className="text-sm font-semibold text-forest">Conversation</p>
          <label className="flex items-center gap-2 text-xs text-slate-500">
            Language
            <select
              className="field-input !w-auto !px-3 !py-2"
              value={language}
              onChange={(event) => setLanguage(event.target.value)}
              disabled={loading}
            >
              {LANGUAGES.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </label>
        </div>

        <div className="h-[430px] overflow-y-auto bg-white/60 px-4 py-5 sm:px-6">
          {loadingHistory && <p className="text-sm text-slate-500">Loading conversation...</p>}
          {!loadingHistory && !messages.length && (
            <div className="mx-auto mt-28 max-w-md text-center">
              <Bot className="mx-auto text-leaf" size={30} />
              <p className="mt-3 font-semibold text-forest">What would you like to know?</p>
              <p className="mt-2 text-sm leading-6 text-slate-500">
                Ask about crop diseases, fertilizer, soil, irrigation, pests, weather, or crop management.
              </p>
            </div>
          )}
          {messages.map((item) => (
            <div
              key={item.id}
              className={`mb-4 flex gap-3 ${item.role === "user" ? "justify-end" : "justify-start"}`}
            >
              {item.role === "assistant" && (
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-[#edf4eb] text-leaf">
                  <Bot size={18} />
                </span>
              )}
              <div
                className={`max-w-[82%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-6 ${
                  item.role === "user"
                    ? "rounded-br-md bg-forest text-white"
                    : "rounded-bl-md border border-ink/10 bg-white text-slate-700"
                }`}
              >
                {item.content}
              </div>
              {item.role === "user" && (
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-cream text-forest">
                  <User size={18} />
                </span>
              )}
            </div>
          ))}
          {loading && (
            <div className="mb-4 flex gap-3">
              <span className="grid h-9 w-9 place-items-center rounded-full bg-[#edf4eb] text-leaf"><Bot size={18} /></span>
              <div className="rounded-2xl rounded-bl-md border border-ink/10 bg-white px-4 py-3 text-sm text-slate-500">
                Thinking...
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {error && <div className="alert-error mx-5 mb-3" role="alert">{error}</div>}

        <div className="border-t border-ink/10 p-4">
          <VoiceRecorder
            language={language}
            disabled={loading}
            onTranscript={(value) => {
              setMessage(value);
              setInputType("voice");
            }}
            onAudioFallback={transcribeFile}
            onError={setError}
          />
          <form className="mt-3 flex gap-3" onSubmit={send}>
            <textarea
              className="field-input min-h-14 resize-none"
              placeholder="Ask an agricultural question..."
              value={message}
              onChange={(event) => {
                setMessage(event.target.value);
                setInputType("text");
              }}
              maxLength={4000}
              disabled={loading}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) send(event);
              }}
            />
            <button
              type="submit"
              className="button-primary shrink-0"
              disabled={loading || !message.trim()}
            >
              <Send size={17} /> Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

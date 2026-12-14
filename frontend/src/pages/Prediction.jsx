import { Eraser, Leaf, Send } from "lucide-react";
import { useState } from "react";

import LoadingSpinner from "../components/LoadingSpinner";
import PredictionCard from "../components/PredictionCard";
import { getApiErrorMessage, predictionApi } from "../services/api";

const exampleText = "Yellow spots are spreading across the lower leaves of my tomato plants.";

export default function Prediction() {
  const [text, setText] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setPrediction(null);
    setLoading(true);
    try {
      setPrediction(await predictionApi.predict(text));
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  };

  const clear = () => {
    setText("");
    setPrediction(null);
    setError("");
  };

  return (
    <div className="page-enter mx-auto max-w-4xl">
      <div>
        <p className="eyebrow">Machine learning</p>
        <h1 className="section-title mt-2">Classify agricultural text</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
          Describe a crop observation or agricultural question. The model analyzes
          word, character, and statistical signals to estimate its category.
        </p>
      </div>

      <form className="surface-card mt-7 p-5 sm:p-7" onSubmit={submit}>
        <div className="flex items-center justify-between gap-4">
          <label htmlFor="agricultural-text" className="font-semibold text-forest">
            Your text
          </label>
          <button type="button" className="text-xs font-semibold text-leaf hover:underline" onClick={() => setText(exampleText)}>
            Use example
          </button>
        </div>
        <textarea
          id="agricultural-text"
          className="field-input mt-3 min-h-40 resize-y leading-6"
          placeholder="For example: My tomato leaves have dark spots and are turning yellow..."
          maxLength={5000}
          value={text}
          onChange={(event) => setText(event.target.value)}
          required
        />
        <div className="mt-2 flex items-center justify-between text-xs text-slate-400">
          <span>Maximum 5,000 characters</span>
          <span>{text.length} / 5000</span>
        </div>
        {error && <div className="alert-error mt-4" role="alert">{error}</div>}
        <div className="mt-5 flex flex-wrap gap-3">
          <button type="submit" className="button-primary" disabled={loading || !text.trim()}>
            <Send size={16} /> {loading ? "Analyzing..." : "Predict category"}
          </button>
          <button type="button" className="button-secondary" onClick={clear} disabled={loading}>
            <Eraser size={16} /> Clear
          </button>
        </div>
      </form>

      {loading && <LoadingSpinner label="Extracting features and evaluating the text..." />}
      {prediction && <div className="mt-7"><PredictionCard prediction={prediction} /></div>}

      {!prediction && !loading && (
        <div className="mt-6 flex items-start gap-3 rounded-2xl border border-leaf/15 bg-[#edf4eb]/70 p-4 text-sm text-slate-600">
          <Leaf size={18} className="mt-0.5 shrink-0 text-leaf" />
          <p className="leading-6">
            Predictions are estimates from a compact demonstration dataset. They are
            not diagnoses or a substitute for expert agricultural guidance.
          </p>
        </div>
      )}
    </div>
  );
}

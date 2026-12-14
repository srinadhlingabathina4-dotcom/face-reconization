import { Eraser, Languages, Leaf, Send } from "lucide-react";
import { useState } from "react";

import AudioUploader from "../components/AudioUploader";
import LoadingSpinner from "../components/LoadingSpinner";
import PredictionCard from "../components/PredictionCard";
import VoiceRecorder from "../components/VoiceRecorder";
import { getApiErrorMessage, predictionApi } from "../services/api";

const LANGUAGES = [
  { value: "auto", label: "Detect automatically" },
  { value: "en", label: "English" },
  { value: "hi", label: "Hindi" },
  { value: "te", label: "Telugu" },
];

export default function VoiceClassification() {
  const [language, setLanguage] = useState("auto");
  const [transcript, setTranscript] = useState("");
  const [transcriptionLanguage, setTranscriptionLanguage] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [processing, setProcessing] = useState(false);

  const transcribeFile = async (file) => {
    setError("");
    setStatus(`Transcribing ${file.name}...`);
    setPrediction(null);
    setProcessing(true);
    try {
      const result = await predictionApi.transcribe(file, language);
      setTranscript(result.text);
      setTranscriptionLanguage(result.language);
      setStatus(`Transcribed audio · detected language: ${result.language}`);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
      setStatus("");
    } finally {
      setProcessing(false);
    }
  };

  const classify = async (event) => {
    event.preventDefault();
    setError("");
    setStatus("");
    setPrediction(null);
    setProcessing(true);
    try {
      setPrediction(await predictionApi.predictVoice(transcript));
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setProcessing(false);
    }
  };

  const clear = () => {
    setTranscript("");
    setTranscriptionLanguage("");
    setPrediction(null);
    setError("");
    setStatus("");
  };

  return (
    <div className="page-enter mx-auto max-w-4xl">
      <div>
        <p className="eyebrow">Voice-enabled machine learning</p>
        <h1 className="section-title mt-2">Classify an agricultural question by voice</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
          Record in a supported browser or upload an audio clip. Review and edit the transcript before classification.
        </p>
      </div>

      <div className="mt-7 space-y-4">
        <div className="surface-card flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            <Languages size={19} className="mt-0.5 shrink-0 text-leaf" />
            <div>
              <label htmlFor="voice-language" className="font-semibold text-forest">Recognition language</label>
              <p className="mt-1 text-xs text-slate-500">Whisper supports automatic detection; browser support depends on your browser.</p>
            </div>
          </div>
          <select
            id="voice-language"
            className="field-input sm:max-w-xs"
            value={language}
            onChange={(event) => setLanguage(event.target.value)}
            disabled={processing}
          >
            {LANGUAGES.map((option) => (
              <option key={option.value} value={option.value}>{option.label}</option>
            ))}
          </select>
        </div>

        <VoiceRecorder
          language={language}
          disabled={processing}
          onTranscript={(value) => {
            setTranscript(value);
            setPrediction(null);
            setStatus("Live browser transcript. Review it before classifying.");
          }}
          onAudioFallback={transcribeFile}
          onError={setError}
        />
        <AudioUploader onFile={transcribeFile} disabled={processing} />

        {error && <div className="alert-error" role="alert">{error}</div>}
        {status && <p className="text-sm text-slate-600" role="status">{status}</p>}

        <form className="surface-card p-5 sm:p-7" onSubmit={classify}>
          <div className="flex items-center justify-between gap-4">
            <label htmlFor="voice-transcript" className="font-semibold text-forest">Recognized text — editable</label>
            <span className="text-xs tabular-nums text-slate-400">{transcript.length} / 5000</span>
          </div>
          <textarea
            id="voice-transcript"
            className="field-input mt-3 min-h-40 resize-y leading-6"
            placeholder="Your recognized speech will appear here. You can also type or correct it."
            maxLength={5000}
            value={transcript}
            onChange={(event) => {
              setTranscript(event.target.value);
              setPrediction(null);
            }}
          />
          {transcriptionLanguage && (
            <p className="mt-2 text-xs text-slate-500">Whisper language code: {transcriptionLanguage}</p>
          )}
          <div className="mt-5 flex flex-wrap gap-3">
            <button type="submit" className="button-primary" disabled={processing || !transcript.trim()}>
              <Send size={16} /> {processing ? "Processing..." : "Classify transcript"}
            </button>
            <button type="button" className="button-secondary" onClick={clear} disabled={processing}>
              <Eraser size={16} /> Clear
            </button>
          </div>
        </form>
      </div>

      {processing && <LoadingSpinner label={status || "Classifying your transcript..."} />}
      {prediction && (
        <div className="mt-7">
          <PredictionCard prediction={prediction} />
        </div>
      )}

      <div className="mt-6 flex items-start gap-3 rounded-2xl border border-leaf/15 bg-[#edf4eb]/70 p-4 text-sm text-slate-600">
        <Leaf size={18} className="mt-0.5 shrink-0 text-leaf" />
        <p className="leading-6">
          Browser speech recognition availability varies by browser and language. Uploaded recordings are transcribed locally by the configured Whisper model; audio files are temporary and are not saved to prediction history. The classifier training examples are English, so non-English transcripts may be classified less reliably.
        </p>
      </div>
    </div>
  );
}

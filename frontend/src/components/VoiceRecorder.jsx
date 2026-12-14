import { Mic, Square } from "lucide-react";
import { useRef, useState } from "react";

const BROWSER_LANGUAGES = {
  en: "en-US",
  hi: "hi-IN",
  te: "te-IN",
  auto: "en-US",
};

function getRecordingError(error) {
  if (error?.name === "NotAllowedError" || error?.name === "SecurityError") {
    return "Microphone access was denied. Allow microphone access in your browser and try again.";
  }
  if (error?.name === "NotFoundError") {
    return "No microphone was found. Connect a microphone or upload an audio file.";
  }
  return error?.message || "Could not start microphone recording.";
}

export default function VoiceRecorder({
  language,
  onTranscript,
  onAudioFallback,
  onError,
  disabled = false,
}) {
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const recorderRef = useRef(null);
  const recognitionRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const transcriptRef = useRef("");
  const timerRef = useRef(null);
  const startedAtRef = useRef(0);

  const stopTracks = () => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
  };

  const stop = () => {
    recognitionRef.current?.stop();
    if (recorderRef.current?.state === "recording") {
      recorderRef.current.stop();
    } else {
      stopTracks();
      setRecording(false);
    }
    window.clearInterval(timerRef.current);
  };

  const start = async () => {
    onError("");
    transcriptRef.current = "";
    chunksRef.current = [];
    setSeconds(0);
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error("Microphone recording is not available in this browser.");
      }
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const canRecordAudio = typeof window.MediaRecorder !== "undefined";
      if (!Recognition && !canRecordAudio) {
        throw new Error("This browser supports neither speech recognition nor audio recording.");
      }

      if (canRecordAudio) {
        const preferredTypes = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus"];
        const mimeType = preferredTypes.find((type) =>
          window.MediaRecorder.isTypeSupported(type),
        );
        const recorder = new window.MediaRecorder(
          stream,
          mimeType ? { mimeType } : undefined,
        );
        recorder.ondataavailable = (event) => {
          if (event.data.size) chunksRef.current.push(event.data);
        };
        recorder.onstop = () => {
          const blob = new Blob(chunksRef.current, {
            type: recorder.mimeType || "audio/webm",
          });
          stopTracks();
          setRecording(false);
          if (!transcriptRef.current.trim() && blob.size) {
            const extension = blob.type.includes("ogg") ? "ogg" : "webm";
            const file = new File([blob], `agricultural-recording.${extension}`, {
              type: blob.type,
            });
            onAudioFallback(file);
          }
        };
        recorderRef.current = recorder;
        recorder.start(500);
      }

      if (Recognition) {
        const recognition = new Recognition();
        recognition.lang = BROWSER_LANGUAGES[language] || BROWSER_LANGUAGES.en;
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.onresult = (event) => {
          const transcript = Array.from(event.results)
            .map((result) => result[0]?.transcript || "")
            .join(" ")
            .trim();
          transcriptRef.current = transcript;
          onTranscript(transcript);
        };
        recognition.onerror = (event) => {
          if (event.error !== "no-speech" && event.error !== "aborted") {
            onError(
              event.error === "not-allowed"
                ? "Browser speech recognition was denied. Allow microphone access or use the audio-upload transcription fallback."
                : `Browser speech recognition failed: ${event.error}. Stop recording to try the audio fallback.`,
            );
          }
        };
        recognitionRef.current = recognition;
        recognition.start();
      }

      startedAtRef.current = Date.now();
      setRecording(true);
      timerRef.current = window.setInterval(() => {
        const elapsed = Math.floor((Date.now() - startedAtRef.current) / 1000);
        setSeconds(elapsed);
        if (elapsed >= 120) stop();
      }, 250);
    } catch (error) {
      stopTracks();
      if (recorderRef.current?.state === "recording") recorderRef.current.stop();
      onError(getRecordingError(error));
    }
  };

  const formatSeconds = (value) =>
    `${Math.floor(value / 60).toString().padStart(2, "0")}:${(value % 60).toString().padStart(2, "0")}`;

  return (
    <div className="surface-card flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <p className="font-semibold text-forest">Speak your agricultural question</p>
        <p className="mt-1 text-xs text-slate-500">
          Browser speech support varies. If no transcript is captured, the recording is sent to the local Whisper service.
        </p>
      </div>
      <div className="flex items-center gap-3">
        {recording && (
          <span className="inline-flex items-center gap-2 text-sm tabular-nums text-slate-600" aria-live="polite">
            <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
            Recording {formatSeconds(seconds)}
          </span>
        )}
        {recording ? (
          <button type="button" className="button-secondary" onClick={stop}>
            <Square size={16} /> Stop
          </button>
        ) : (
          <button type="button" className="button-primary" onClick={start} disabled={disabled}>
            <Mic size={17} /> Start recording
          </button>
        )}
      </div>
    </div>
  );
}

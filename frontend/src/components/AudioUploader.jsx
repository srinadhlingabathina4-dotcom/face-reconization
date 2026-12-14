import { FileAudio, Upload } from "lucide-react";

const ACCEPTED_AUDIO = ".wav,.mp3,.m4a,.ogg,.flac,.webm,audio/*";

export default function AudioUploader({ onFile, disabled = false }) {
  const handleChange = (event) => {
    const file = event.target.files?.[0];
    if (file) onFile(file);
    event.target.value = "";
  };

  return (
    <label className={`surface-card flex cursor-pointer items-center gap-4 p-5 transition hover:border-leaf/40 ${disabled ? "pointer-events-none opacity-60" : ""}`}>
      <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-[#edf4eb] text-leaf">
        <FileAudio size={20} />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block font-semibold text-forest">Upload an audio recording</span>
        <span className="mt-1 block text-xs text-slate-500">WAV, MP3, M4A, OGG, FLAC, or WebM · up to 15 MB · 2 minutes</span>
      </span>
      <span className="button-secondary shrink-0 !px-3 !py-2">
        <Upload size={15} /> Choose file
      </span>
      <input
        className="sr-only"
        type="file"
        accept={ACCEPTED_AUDIO}
        disabled={disabled}
        onChange={handleChange}
      />
    </label>
  );
}

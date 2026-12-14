export default function LoadingSpinner({ label = "Loading", compact = false }) {
  return (
    <div className={`flex items-center justify-center gap-3 text-leaf ${compact ? "py-4" : "py-12"}`} role="status">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-leaf/20 border-t-leaf" />
      <span className="text-sm font-medium">{label}</span>
    </div>
  );
}

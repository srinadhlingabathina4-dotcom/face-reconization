export default function Footer({ compact = false }) {
  return (
    <footer className={`border-t border-ink/10 text-sm text-slate-500 ${compact ? "py-5" : "py-8"}`}>
      <div className="mx-auto flex max-w-7xl flex-col justify-between gap-2 px-5 sm:flex-row sm:px-8">
        <span>Fieldwise · Agricultural Text Classification</span>
        <span>Educational demonstration — verify agronomic decisions with an expert.</span>
      </div>
    </footer>
  );
}

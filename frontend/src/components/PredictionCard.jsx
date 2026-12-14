import { ArrowUpRight, CheckCircle2 } from "lucide-react";

import CategoryChart from "./CategoryChart";

const featureLabels = {
  word: "Word patterns",
  character: "Character patterns",
  statistics: "Text statistics",
};

export default function PredictionCard({ prediction }) {
  const entries = Object.entries(prediction.feature_weights || {});

  return (
    <section className="surface-card overflow-hidden">
      <div className="flex items-start justify-between gap-4 border-b border-ink/10 p-6 sm:p-8">
        <div>
          <p className="eyebrow">Classification result</p>
          <h2 className="mt-2 text-2xl font-bold text-forest">
            {prediction.predicted_category}
          </h2>
          <p className="mt-2 max-w-xl text-sm leading-6 text-slate-600">
            The model matched your text with this agricultural category.
          </p>
          <p className="mt-2 text-xs font-medium uppercase tracking-wide text-slate-400">
            Input: {prediction.input_type || "text"}
          </p>
        </div>
        <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-[#edf4eb] text-leaf">
          <CheckCircle2 size={22} />
        </span>
      </div>
      <div className="grid gap-6 p-6 sm:grid-cols-[180px_1fr] sm:p-8">
        <div className="rounded-2xl bg-cream p-5">
          <p className="eyebrow">Confidence</p>
          <p className="mt-2 text-3xl font-bold text-forest">
            {(prediction.confidence_score * 100).toFixed(1)}%
          </p>
          <p className="mt-2 text-xs leading-5 text-slate-500">
            Estimated probability for the predicted class.
          </p>
        </div>
        <div>
          <div className="flex items-center justify-between gap-3">
            <div>
              <h3 className="font-semibold text-ink">Dynamic feature weights</h3>
              <p className="mt-1 text-xs text-slate-500">
                These weights are adjusted for this input.
              </p>
            </div>
            <span className="hidden items-center gap-1 text-xs text-leaf sm:flex">
              <ArrowUpRight size={14} /> Per prediction
            </span>
          </div>
          <div className="mt-4 space-y-3">
            {entries.map(([key, weight]) => (
              <div key={key}>
                <div className="mb-1.5 flex justify-between text-xs">
                  <span className="font-medium text-slate-700">{featureLabels[key] || key}</span>
                  <span className="tabular-nums text-slate-500">{(weight * 100).toFixed(1)}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-leaf transition-all"
                    style={{ width: `${Math.min(100, Math.max(0, weight * 100))}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      {prediction.probability_distribution && (
        <div className="border-t border-ink/10 px-6 py-5 sm:px-8">
          <h3 className="font-semibold text-ink">Probability by category</h3>
          <CategoryChart distribution={prediction.probability_distribution} />
        </div>
      )}
      <p className="border-t border-ink/10 px-6 py-3 text-xs text-slate-500 sm:px-8">
        Model: {prediction.model_name} · Confidence is not a guarantee of correctness.
      </p>
    </section>
  );
}

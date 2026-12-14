import { CalendarDays, ChevronLeft, ChevronRight, Search } from "lucide-react";
import { useEffect, useState } from "react";

import LoadingSpinner from "../components/LoadingSpinner";
import { getApiErrorMessage, predictionApi } from "../services/api";

const CATEGORIES = [
  "Crop Disease",
  "Fertilizer",
  "Crop Management",
  "Weather",
  "Soil",
  "Irrigation",
  "Pest Management",
];
const PAGE_SIZE = 10;

function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export default function History() {
  const [filters, setFilters] = useState({ category: "", search: "" });
  const [draft, setDraft] = useState({ category: "", search: "" });
  const [page, setPage] = useState(0);
  const [result, setResult] = useState({ items: [], total: 0 });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    predictionApi
      .history({
        limit: PAGE_SIZE,
        offset: page * PAGE_SIZE,
        ...(filters.category ? { category: filters.category } : {}),
        ...(filters.search ? { search: filters.search } : {}),
      })
      .then((data) => {
        if (active) setResult(data);
      })
      .catch((requestError) => {
        if (active) setError(getApiErrorMessage(requestError));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [filters, page]);

  const submitFilters = (event) => {
    event.preventDefault();
    setPage(0);
    setFilters({ category: draft.category, search: draft.search.trim() });
  };
  const totalPages = Math.ceil(result.total / PAGE_SIZE);

  return (
    <div className="page-enter">
      <div>
        <p className="eyebrow">Saved activity</p>
        <h1 className="section-title mt-2">Prediction history</h1>
        <p className="mt-2 text-sm text-slate-600">Search and filter the predictions saved to your account.</p>
      </div>

      <form className="surface-card mt-7 grid gap-3 p-4 sm:grid-cols-[1fr_220px_auto]" onSubmit={submitFilters}>
        <label className="relative">
          <span className="sr-only">Search prediction text</span>
          <Search size={17} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            className="field-input !pl-10"
            placeholder="Search text..."
            maxLength={500}
            value={draft.search}
            onChange={(event) => setDraft({ ...draft, search: event.target.value })}
          />
        </label>
        <label>
          <span className="sr-only">Filter by category</span>
          <select
            className="field-input"
            value={draft.category}
            onChange={(event) => setDraft({ ...draft, category: event.target.value })}
          >
            <option value="">All categories</option>
            {CATEGORIES.map((category) => <option key={category}>{category}</option>)}
          </select>
        </label>
        <button type="submit" className="button-primary"><Search size={16} /> Apply filters</button>
      </form>

      {error && <div className="alert-error mt-5" role="alert">{error}</div>}
      <section className="surface-card mt-5 overflow-hidden">
        {loading ? (
          <LoadingSpinner label="Loading prediction history..." />
        ) : result.items.length ? (
          <>
            <div className="overflow-x-auto">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Input text</th>
                    <th>Input type</th>
                    <th>Category</th>
                    <th>Confidence</th>
                    <th>Created</th>
                  </tr>
                </thead>
                <tbody>
                  {result.items.map((item) => (
                    <tr key={item.id}>
                      <td className="max-w-[420px]">
                        <p className="line-clamp-2 text-sm text-slate-700">{item.input_text}</p>
                        <p className="mt-1 text-xs text-slate-400">{item.model_name}</p>
                      </td>
                      <td><span className="category-pill capitalize">{item.input_type || "text"}</span></td>
                      <td><span className="category-pill">{item.predicted_category}</span></td>
                      <td className="font-semibold tabular-nums text-forest">{(item.confidence_score * 100).toFixed(1)}%</td>
                      <td className="whitespace-nowrap text-xs text-slate-500">
                        <span className="inline-flex items-center gap-1.5"><CalendarDays size={14} /> {formatDate(item.created_at)}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex items-center justify-between border-t border-ink/10 px-4 py-4 sm:px-6">
              <p className="text-xs text-slate-500">
                Showing {page * PAGE_SIZE + 1}–{Math.min((page + 1) * PAGE_SIZE, result.total)} of {result.total}
              </p>
              <div className="flex gap-2">
                <button className="icon-button" disabled={page === 0} onClick={() => setPage((value) => value - 1)} aria-label="Previous page">
                  <ChevronLeft size={17} />
                </button>
                <button className="icon-button" disabled={page + 1 >= totalPages} onClick={() => setPage((value) => value + 1)} aria-label="Next page">
                  <ChevronRight size={17} />
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="empty-state min-h-64">
            <CalendarDays size={24} />
            <p>No matching predictions</p>
            <span>Try another search or create a new classification.</span>
          </div>
        )}
      </section>
    </div>
  );
}

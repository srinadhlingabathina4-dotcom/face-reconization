import {
  ArrowUpRight,
  BarChart3,
  Bug,
  CloudSun,
  FileText,
  Leaf,
  Mic,
  Sprout,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Link } from "react-router-dom";

import LoadingSpinner from "../components/LoadingSpinner";
import { getApiErrorMessage, predictionApi } from "../services/api";

const CATEGORY_COLORS = ["#397958", "#8caf68", "#d0a75c", "#608da1", "#8773a5", "#ce825e", "#6a9c8b"];
function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [performance, setPerformance] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      predictionApi.dashboard().then((data) => {
        if (active) setStats(data);
      }),
      predictionApi.performance().then((data) => {
        if (active) setPerformance(data);
      }),
    ])
      .catch((requestError) => {
        if (active) setError(getApiErrorMessage(requestError));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const chartData = useMemo(
    () =>
      Object.entries(stats?.category_counts || {}).map(([name, value], index) => ({
        name,
        value,
        fill: CATEGORY_COLORS[index % CATEGORY_COLORS.length],
      })),
    [stats],
  );
  const totalByCategory = chartData.reduce((sum, item) => sum + item.value, 0);
  const performanceData = useMemo(() => {
    const groups = new Map();
    for (const result of performance) {
      const groupName = result.model.split(" — ")[0];
      const group = groups.get(groupName) || { name: groupName, count: 0, accuracy: 0, f1: 0 };
      group.count += 1;
      group.accuracy += result.accuracy * 100;
      group.f1 += result.f1_macro * 100;
      groups.set(groupName, group);
    }
    return Array.from(groups.values()).map((group) => ({
      name: group.name,
      accuracy: group.accuracy / group.count,
      f1: group.f1 / group.count,
    }));
  }, [performance]);
  const cards = stats
    ? [
        { label: "Total predictions", value: stats.total_predictions, icon: Leaf, color: "bg-[#edf4eb] text-leaf" },
        { label: "Text predictions", value: stats.text_predictions, icon: FileText, color: "bg-sky-50 text-sky-700" },
        { label: "Voice predictions", value: stats.voice_predictions, icon: Mic, color: "bg-violet-50 text-violet-700" },
        { label: "Crop Disease", value: stats.category_counts["Crop Disease"] || 0, icon: Bug, color: "bg-rose-50 text-rose-700" },
        { label: "Fertilizer", value: stats.category_counts.Fertilizer || 0, icon: Sprout, color: "bg-amber-50 text-amber-700" },
        { label: "Weather", value: stats.category_counts.Weather || 0, icon: CloudSun, color: "bg-sky-50 text-sky-700" },
        {
          label: "Other categories",
          value: Math.max(0, stats.total_predictions - (stats.category_counts["Crop Disease"] || 0) - (stats.category_counts.Fertilizer || 0) - (stats.category_counts.Weather || 0)),
          icon: BarChart3,
          color: "bg-violet-50 text-violet-700",
        },
      ]
    : [];

  return (
    <div className="page-enter">
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow">Your workspace</p>
          <h1 className="section-title mt-2">Overview</h1>
          <p className="mt-2 text-sm text-slate-600">A live view of your saved agricultural text predictions.</p>
        </div>
        <Link to="/app/predict" className="button-primary">
          New classification <ArrowUpRight size={17} />
        </Link>
      </div>

      {error && <div className="alert-error mt-7" role="alert">{error}</div>}
      {loading ? (
        <LoadingSpinner label="Loading your dashboard..." />
      ) : stats ? (
        <>
          <section className="mt-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {cards.map(({ label, value, icon: Icon, color }) => (
              <article className="surface-card p-5" key={label}>
                <div className="flex items-center justify-between">
                  <span className={`grid h-10 w-10 place-items-center rounded-xl ${color}`}>
                    <Icon size={19} />
                  </span>
                  <ArrowUpRight size={16} className="text-slate-300" />
                </div>
                <p className="mt-5 text-2xl font-bold tabular-nums text-forest">{value.toLocaleString()}</p>
                <p className="mt-1 text-xs font-medium text-slate-500">{label}</p>
              </article>
            ))}
          </section>

          <section className="mt-6 grid gap-6 xl:grid-cols-[0.85fr_1.15fr]">
            <article className="surface-card p-5 sm:p-7">
              <div>
                <p className="eyebrow">Your activity</p>
                <h2 className="mt-1 text-lg font-bold text-forest">Category distribution</h2>
              </div>
              {totalByCategory > 0 ? (
                <div className="mt-3 grid items-center gap-2 sm:grid-cols-[1fr_0.9fr]">
                  <div className="h-64 min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={chartData.filter((item) => item.value > 0)}
                          dataKey="value"
                          nameKey="name"
                          innerRadius={66}
                          outerRadius={96}
                          paddingAngle={3}
                        >
                          {chartData.filter((item) => item.value > 0).map((item) => (
                            <Cell key={item.name} fill={item.fill} stroke="white" strokeWidth={3} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="space-y-2.5">
                    {chartData.map((item) => (
                      <div className="flex items-center justify-between gap-2 text-xs" key={item.name}>
                        <span className="flex min-w-0 items-center gap-2 text-slate-600">
                          <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: item.fill }} />
                          <span className="truncate">{item.name}</span>
                        </span>
                        <span className="font-semibold tabular-nums text-ink">{item.value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="empty-state mt-5 min-h-64">
                  <Leaf size={24} />
                  <p>No predictions yet</p>
                  <span>Classify text to see your category distribution.</span>
                </div>
              )}
            </article>

            <article className="surface-card p-5 sm:p-7">
              <p className="eyebrow">Recent activity</p>
              <h2 className="mt-1 text-lg font-bold text-forest">Latest predictions</h2>
              {stats.recent_predictions.length ? (
                <>
                  <div className="mt-5 h-52 min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={chartData} margin={{ top: 8, right: 6, left: -20, bottom: 8 }}>
                        <CartesianGrid stroke="#e9eee8" vertical={false} />
                        <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-20} textAnchor="end" height={55} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                          {chartData.map((item) => <Cell key={item.name} fill={item.fill} />)}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-3 divide-y divide-ink/10">
                    {stats.recent_predictions.slice(0, 3).map((item) => (
                      <div className="flex items-center justify-between gap-4 py-3" key={item.id}>
                        <div className="min-w-0">
                          <p className="truncate text-sm font-semibold text-ink">{item.predicted_category}</p>
                          <p className="mt-1 truncate text-xs text-slate-500">{item.input_text}</p>
                          <p className="mt-1 text-[11px] text-slate-400">{formatDate(item.created_at)}</p>
                        </div>
                        <span className="shrink-0 text-xs tabular-nums text-slate-500">{(item.confidence_score * 100).toFixed(0)}%</span>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <div className="empty-state mt-5 min-h-64">
                  <BarChart3 size={24} />
                  <p>Nothing to show just yet</p>
                  <span>Your saved prediction activity will appear here.</span>
                </div>
              )}
              {stats.recent_predictions.length > 0 && (
                <Link to="/app/history" className="mt-3 inline-flex items-center gap-1 text-sm font-semibold text-leaf hover:underline">
                  View all history <ArrowUpRight size={15} />
                </Link>
              )}
            </article>
          </section>

          <section className="surface-card mt-6 p-5 sm:p-7">
            <p className="eyebrow">Measured held-out evaluation</p>
            <h2 className="mt-1 text-lg font-bold text-forest">Model and feature strategy comparison</h2>
            <p className="mt-1 text-xs text-slate-500">
              Mean accuracy and macro F1 across the evaluated classifiers. These scores describe the small synthetic test split, not field performance.
            </p>
            {performanceData.length ? (
              <div className="mt-4 h-80 min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={performanceData} margin={{ top: 8, right: 12, left: -12, bottom: 8 }}>
                    <CartesianGrid stroke="#e9eee8" vertical={false} />
                    <XAxis dataKey="name" tick={{ fontSize: 10 }} angle={-15} textAnchor="end" height={55} />
                    <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(value) => `${Number(value).toFixed(1)}%`} />
                    <Bar dataKey="accuracy" name="Accuracy" fill="#397958" radius={[5, 5, 0, 0]} />
                    <Bar dataKey="f1" name="Macro F1" fill="#d0a75c" radius={[5, 5, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-500">Evaluation report is not available yet. Train the model with `python run_project.py`.</p>
            )}
          </section>
        </>
      ) : null}
    </div>
  );
}

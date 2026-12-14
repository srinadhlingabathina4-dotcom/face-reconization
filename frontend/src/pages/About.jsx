import {
  BarChart3,
  Braces,
  Database,
  Fingerprint,
  Mic,
  Search,
} from "lucide-react";
import { Link } from "react-router-dom";

import Footer from "../components/Footer";
import Navbar from "../components/Navbar";
import { useAuth } from "../context/AuthContext";

const methods = [
  {
    icon: Search,
    title: "Multi-feature extraction",
    text: "Word unigrams and bigrams capture terms and phrases. Character n-grams help represent word fragments and spelling variants. Statistical features summarize length and vocabulary.",
  },
  {
    icon: BarChart3,
    title: "Dynamic feature fusion",
    text: "Cross-validation on training data establishes base reliability weights. For each new sentence, a feature block's weight is scaled by its highest class probability, then normalized before the class probabilities are combined.",
  },
  {
    icon: BarChart3,
    title: "Model comparison",
    text: "Logistic Regression, calibrated SVM, Random Forest, and Multinomial Naive Bayes are compared against individual feature baselines. Selection uses validation data; final metrics use a held-out test split.",
  },
  {
    icon: Mic,
    title: "Voice transcription",
    text: "Use browser speech recognition where supported or upload a short recording for local multilingual faster-whisper transcription. Review and edit the transcript before classification.",
  },
];

const stack = [
  ["Frontend", "React, Vite, Tailwind CSS, Axios, Recharts"],
  ["Backend", "FastAPI, Pydantic, SQLAlchemy, JWT"],
  ["Machine learning and speech", "scikit-learn, SciPy, NumPy, joblib, faster-whisper"],
  ["Database", "PostgreSQL and Alembic migrations"],
];

export default function About({ embedded = false }) {
  const { isAuthenticated } = useAuth();

  return (
    <div className={embedded ? "page-enter mx-auto max-w-5xl" : "min-h-screen bg-cream"}>
      {!embedded && <Navbar />}
      <main className={embedded ? "" : "mx-auto max-w-7xl px-5 py-14 sm:px-8 sm:py-20"}>
        <div className="max-w-3xl">
          <p className="eyebrow">Project notes</p>
          <h1 className="section-title mt-2">A transparent path from text to category.</h1>
          <p className="mt-4 leading-7 text-slate-600">
            This project demonstrates how multiple text representations and
            supervised machine-learning models can organize agricultural
            observations into seven topic categories.
          </p>
        </div>

        <section className="mt-10 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {methods.map(({ icon: Icon, title, text }) => (
            <article className="surface-card p-6" key={title}>
              <span className="grid h-11 w-11 place-items-center rounded-2xl bg-[#edf4eb] text-leaf"><Icon size={21} /></span>
              <h2 className="mt-5 text-lg font-bold text-forest">{title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
            </article>
          ))}
        </section>

        <section className="mt-6 grid gap-6 lg:grid-cols-[1fr_0.9fr]">
          <article className="surface-card p-6 sm:p-8">
            <div className="flex items-center gap-2 text-leaf">
              <Database size={18} />
              <p className="eyebrow">Dataset and evaluation</p>
            </div>
            <h2 className="mt-3 text-xl font-bold text-forest">An honest demonstration</h2>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              The bundled CSV contains 98 curated demonstration sentences (14 per
              category). It is synthetic/educational rather than a field-collected
              or expert-reviewed corpus. Metrics depend on the reproducible split
              and should not be generalized to real farming conditions.
            </p>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              Confidence values are model probabilities, not guarantees. Consult a
              qualified agricultural advisor before making treatment decisions.
            </p>
          </article>
          <article className="surface-card p-6 sm:p-8">
            <div className="flex items-center gap-2 text-leaf">
              <Braces size={18} />
              <p className="eyebrow">Technology</p>
            </div>
            <div className="mt-4 divide-y divide-ink/10">
              {stack.map(([label, technologies]) => (
                <div className="py-3 first:pt-0 last:pb-0" key={label}>
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
                  <p className="mt-1 text-sm leading-6 text-ink">{technologies}</p>
                </div>
              ))}
            </div>
          </article>
        </section>

        <div className="mt-7 flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-forest p-5 text-white sm:p-6">
          <div className="flex items-center gap-3">
            <Fingerprint className="shrink-0 text-lime" size={21} />
            <p className="text-sm leading-6 text-white/80">Accounts use Argon2 password hashing and expiring JWT access tokens.</p>
          </div>
          <Link to={isAuthenticated ? "/app/voice" : "/register"} className="button-lime !py-2.5">
            Try voice classification
          </Link>
        </div>
      </main>
      {!embedded && <Footer />}
    </div>
  );
}

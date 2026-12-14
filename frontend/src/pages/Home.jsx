import {
  ArrowRight,
  BarChart3,
  Check,
  CircleDot,
  FlaskConical,
  Leaf,
  Mic,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { Link } from "react-router-dom";

import Footer from "../components/Footer";
import Navbar from "../components/Navbar";
import { useAuth } from "../context/AuthContext";

const capabilities = [
  {
    icon: CircleDot,
    title: "Three complementary signals",
    text: "Word patterns, character patterns, and sentence statistics each contribute a different view.",
  },
  {
    icon: Sparkles,
    title: "Input-aware fusion",
    text: "Feature blocks are weighted using training validation and each block's confidence for the current text.",
  },
  {
    icon: BarChart3,
    title: "Measured, not assumed",
    text: "Model comparisons, class reports, and confusion matrices are generated from held-out data.",
  },
];

export default function Home() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main>
        <section className="relative overflow-hidden bg-forest text-white">
          <div className="absolute -right-32 -top-32 h-[440px] w-[440px] rounded-full border border-white/10" />
          <div className="absolute -right-14 -top-14 h-[300px] w-[300px] rounded-full border border-white/10" />
          <div className="relative mx-auto grid max-w-7xl items-center gap-12 px-5 py-20 sm:px-8 sm:py-28 lg:grid-cols-[1.08fr_0.92fr]">
            <div className="max-w-2xl">
              <span className="inline-flex items-center gap-2 rounded-full border border-lime/30 bg-lime/10 px-3 py-1.5 text-xs font-medium text-lime">
                <Leaf size={14} /> Practical AI for agricultural text
              </span>
              <h1 className="mt-7 text-4xl font-semibold leading-[1.08] tracking-tight sm:text-6xl">
                Make sense of
                <span className="block text-lime">what the field is saying.</span>
              </h1>
              <p className="mt-6 max-w-xl text-base leading-7 text-white/70 sm:text-lg">
                Explore an explainable text classification workflow that organizes
                agricultural observations into useful topic categories.
              </p>
              <div className="mt-8 flex flex-wrap gap-3">
                <Link
                  to={isAuthenticated ? "/app" : "/register"}
                  className="button-lime"
                >
                  Get started <ArrowRight size={17} />
                </Link>
                <Link to="/about" className="button-outline-light">
                  Explore the project
                </Link>
              </div>
              <Link
                to={isAuthenticated ? "/app/voice" : "/register"}
                className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-lime hover:underline"
              >
                <Mic size={16} /> Try voice classification
              </Link>
              <div className="mt-9 flex flex-wrap gap-x-6 gap-y-3 text-xs text-white/65">
                <span className="inline-flex items-center gap-2"><Check size={14} className="text-lime" /> Seven agricultural categories</span>
                <span className="inline-flex items-center gap-2"><Check size={14} className="text-lime" /> Confidence-aware fusion</span>
              </div>
            </div>
            <div className="relative mx-auto w-full max-w-md">
              <div className="absolute -inset-4 rounded-[32px] bg-lime/10 blur-2xl" />
              <div className="relative rounded-[26px] border border-white/15 bg-white p-6 text-ink shadow-2xl sm:p-8">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="eyebrow">Classification workflow</p>
                    <h2 className="mt-2 text-xl font-bold text-forest">A clearer view of text</h2>
                  </div>
                  <span className="grid h-11 w-11 place-items-center rounded-2xl bg-[#edf4eb] text-leaf">
                    <FlaskConical size={21} />
                  </span>
                </div>
                <div className="mt-6 rounded-2xl bg-cream p-4">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Example input</p>
                  <p className="mt-2 text-sm leading-6 text-slate-700">
                    “Yellow spots are spreading across the lower leaves of my tomato plants.”
                  </p>
                </div>
                <div className="mt-5 space-y-3">
                  {[
                    ["Word-level TF-IDF", "Meaningful terms and phrases"],
                    ["Character-level TF-IDF", "Spelling patterns and word fragments"],
                    ["Statistical features", "Length and vocabulary signals"],
                  ].map(([title, detail], index) => (
                    <div className="flex items-center gap-3" key={title}>
                      <span className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-[#edf4eb] text-xs font-bold text-leaf">
                        0{index + 1}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-forest">{title}</p>
                        <p className="text-xs text-slate-500">{detail}</p>
                      </div>
                    </div>
                  ))}
                </div>
                <p className="mt-5 border-t border-ink/10 pt-4 text-xs leading-5 text-slate-500">
                  Illustrative example only. Predictions are estimates, not diagnoses.
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-5 py-20 sm:px-8 sm:py-24">
          <div className="max-w-2xl">
            <p className="eyebrow">Designed for clarity</p>
            <h2 className="section-title mt-3">One sentence. Multiple useful signals.</h2>
            <p className="mt-4 leading-7 text-slate-600">
              The project compares individual feature views with dynamic fusion,
              then records measured predictions and model confidence.
            </p>
          </div>
          <div className="mt-10 grid gap-5 md:grid-cols-3">
            {capabilities.map(({ icon: Icon, title, text }) => (
              <article className="surface-card p-6 sm:p-7" key={title}>
                <span className="grid h-11 w-11 place-items-center rounded-2xl bg-[#edf4eb] text-leaf">
                  <Icon size={21} />
                </span>
                <h3 className="mt-5 text-lg font-bold text-forest">{title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
              </article>
            ))}
          </div>
          <div className="mt-10 flex flex-col items-start justify-between gap-5 rounded-3xl bg-cream p-7 sm:flex-row sm:items-center sm:p-9">
            <div>
              <div className="flex items-center gap-2 text-leaf">
                <ShieldCheck size={18} />
                <span className="text-xs font-semibold uppercase tracking-wide">Responsible use</span>
              </div>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
                This is an educational prototype trained on a compact curated
                demonstration dataset. Verify crop and treatment decisions with a
                qualified agricultural advisor.
              </p>
            </div>
            <Link to="/about" className="button-secondary shrink-0">
              About the project <ArrowRight size={16} />
            </Link>
          </div>
        </section>
      </main>
      <Footer />
    </div>
  );
}

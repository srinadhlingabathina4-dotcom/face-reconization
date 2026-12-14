import { ArrowRight, Leaf, LockKeyhole } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import { getApiErrorMessage } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (isAuthenticated) return <Navigate to="/app" replace />;

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(form);
      navigate("/app", { replace: true });
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="grid min-h-screen bg-cream lg:grid-cols-2">
      <section className="hidden bg-forest p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <Link to="/" className="flex items-center gap-2.5 text-xl font-bold">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-white/10 text-lime"><Leaf size={21} /></span>
          fieldwise<span className="text-lime">.</span>
        </Link>
        <div className="max-w-lg pb-16">
          <p className="eyebrow !text-lime">Welcome back</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight">
            Your field insights, all in one place.
          </h1>
          <p className="mt-5 leading-7 text-white/70">
            Sign in to classify a new observation, review saved predictions, and
            explore your live dashboard.
          </p>
        </div>
        <p className="text-xs text-white/50">Agricultural Text Classification · Educational project</p>
      </section>
      <section className="flex items-center justify-center px-5 py-12">
        <div className="w-full max-w-md">
          <Link to="/" className="mb-10 flex items-center gap-2.5 text-lg font-bold text-forest lg:hidden">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-forest text-lime"><Leaf size={19} /></span>
            fieldwise<span className="text-leaf">.</span>
          </Link>
          <span className="grid h-12 w-12 place-items-center rounded-2xl bg-[#edf4eb] text-leaf">
            <LockKeyhole size={22} />
          </span>
          <p className="eyebrow mt-6">Account access</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-forest">Sign in</h2>
          <p className="mt-2 text-sm text-slate-600">Continue to your agricultural intelligence workspace.</p>

          <form onSubmit={submit} className="mt-8 space-y-5">
            {error && <div className="alert-error" role="alert">{error}</div>}
            <label className="field-label">
              Email address
              <input
                className="field-input"
                type="email"
                autoComplete="email"
                value={form.email}
                onChange={(event) => setForm({ ...form, email: event.target.value })}
                required
              />
            </label>
            <label className="field-label">
              Password
              <input
                className="field-input"
                type="password"
                autoComplete="current-password"
                value={form.password}
                onChange={(event) => setForm({ ...form, password: event.target.value })}
                required
              />
            </label>
            <button type="submit" className="button-primary w-full" disabled={loading}>
              {loading ? "Signing in..." : "Sign in"}
              {!loading && <ArrowRight size={17} />}
            </button>
          </form>
          <p className="mt-6 text-center text-sm text-slate-600">
            New to Fieldwise? <Link to="/register" className="font-semibold text-leaf hover:underline">Create an account</Link>
          </p>
        </div>
      </section>
    </main>
  );
}

import { ArrowRight, Leaf, UserPlus } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import { getApiErrorMessage } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    confirm_password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (isAuthenticated) return <Navigate to="/app" replace />;

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    if (form.password !== form.confirm_password) {
      setError("Passwords do not match.");
      return;
    }
    setLoading(true);
    try {
      await register(form);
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
          <p className="eyebrow !text-lime">Start exploring</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight">
            Turn agricultural observations into organized insight.
          </h1>
          <p className="mt-5 leading-7 text-white/70">
            Create an account to save your predictions and see how your
            classification history develops.
          </p>
        </div>
        <p className="text-xs text-white/50">Your password is securely hashed by the API.</p>
      </section>
      <section className="flex items-center justify-center px-5 py-12">
        <div className="w-full max-w-md">
          <Link to="/" className="mb-8 flex items-center gap-2.5 text-lg font-bold text-forest lg:hidden">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-forest text-lime"><Leaf size={19} /></span>
            fieldwise<span className="text-leaf">.</span>
          </Link>
          <span className="grid h-12 w-12 place-items-center rounded-2xl bg-[#edf4eb] text-leaf">
            <UserPlus size={22} />
          </span>
          <p className="eyebrow mt-6">Create your workspace</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-forest">Create account</h2>
          <p className="mt-2 text-sm text-slate-600">Set up an account to save and review predictions.</p>

          <form onSubmit={submit} className="mt-7 space-y-4">
            {error && <div className="alert-error" role="alert">{error}</div>}
            <label className="field-label">
              Name
              <input
                className="field-input"
                autoComplete="name"
                minLength={2}
                maxLength={120}
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                required
              />
            </label>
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
              Password <span className="font-normal text-slate-400">(at least 8 characters)</span>
              <input
                className="field-input"
                type="password"
                autoComplete="new-password"
                minLength={8}
                maxLength={128}
                value={form.password}
                onChange={(event) => setForm({ ...form, password: event.target.value })}
                required
              />
            </label>
            <label className="field-label">
              Confirm password
              <input
                className="field-input"
                type="password"
                autoComplete="new-password"
                minLength={8}
                maxLength={128}
                value={form.confirm_password}
                onChange={(event) => setForm({ ...form, confirm_password: event.target.value })}
                required
              />
            </label>
            <button type="submit" className="button-primary w-full" disabled={loading}>
              {loading ? "Creating account..." : "Create account"}
              {!loading && <ArrowRight size={17} />}
            </button>
          </form>
          <p className="mt-5 text-center text-sm text-slate-600">
            Already registered? <Link to="/login" className="font-semibold text-leaf hover:underline">Sign in</Link>
          </p>
        </div>
      </section>
    </main>
  );
}

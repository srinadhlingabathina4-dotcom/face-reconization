import {
  Activity,
  BarChart3,
  BookOpenText,
  ClipboardList,
  Leaf,
  MessageCircle,
  Mic,
  Sprout,
} from "lucide-react";
import { NavLink } from "react-router-dom";

const links = [
  { to: "/app", label: "Overview", icon: BarChart3, end: true },
  { to: "/app/predict", label: "Classify text", icon: Sprout },
  { to: "/app/voice", label: "Classify by voice", icon: Mic },
  { to: "/app/chat", label: "AI assistant", icon: MessageCircle },
  { to: "/app/history", label: "Prediction history", icon: ClipboardList },
  { to: "/app/about", label: "About the model", icon: BookOpenText },
];

export default function Sidebar({ open = false, onNavigate }) {
  return (
    <>
      {open && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-20 bg-ink/30 lg:hidden"
          onClick={onNavigate}
        />
      )}
      <aside className={`fixed bottom-0 left-0 top-[72px] z-20 w-64 border-r border-ink/10 bg-white px-4 py-6 transition-transform lg:sticky lg:top-[72px] lg:z-0 lg:h-[calc(100vh-72px)] lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-full"}`}>
        <div className="mb-7 px-3">
          <p className="eyebrow">Workspace</p>
          <p className="mt-1 text-xs text-slate-500">Agricultural intelligence</p>
        </div>
        <nav className="space-y-1">
          {links.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={onNavigate}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                  isActive
                    ? "bg-[#edf4eb] text-forest"
                    : "text-slate-600 hover:bg-cream hover:text-forest"
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="absolute bottom-6 left-4 right-4 rounded-2xl bg-forest p-4 text-white">
          <div className="mb-2 flex items-center gap-2 text-lime">
            <Activity size={17} />
            <span className="text-xs font-semibold uppercase tracking-wide">Model note</span>
          </div>
          <p className="text-xs leading-relaxed text-white/75">
            Predictions are estimates from a compact educational dataset, not agronomic advice.
          </p>
          <div className="mt-3 flex items-center gap-1.5 text-xs text-lime">
            <Leaf size={13} />
            <span>Use with care</span>
          </div>
        </div>
      </aside>
    </>
  );
}

import { Leaf, LogOut, Menu, X } from "lucide-react";
import { Link } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Navbar({ onMenuClick, menuOpen = false }) {
  const { user, isAuthenticated, logout } = useAuth();

  return (
    <header className="sticky top-0 z-30 border-b border-ink/10 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <div className="flex items-center gap-3">
          {isAuthenticated && onMenuClick && (
            <button
              className="icon-button lg:hidden"
              onClick={onMenuClick}
              aria-label={menuOpen ? "Close navigation" : "Open navigation"}
            >
              {menuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          )}
          <Link to={isAuthenticated ? "/app" : "/"} className="flex items-center gap-2.5">
            <span className="grid h-10 w-10 place-items-center rounded-xl bg-forest text-lime">
              <Leaf size={21} strokeWidth={2.2} />
            </span>
            <span className="text-lg font-bold tracking-tight text-forest">
              fieldwise<span className="text-leaf">.</span>
            </span>
          </Link>
        </div>
        {isAuthenticated ? (
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-600 sm:inline">
              Hello, <span className="font-semibold text-ink">{user?.name}</span>
            </span>
            <button className="button-secondary !px-3 !py-2" onClick={logout}>
              <LogOut size={16} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        ) : (
          <nav className="flex items-center gap-2">
            <Link to="/login" className="button-ghost">Sign in</Link>
            <Link to="/register" className="button-primary !py-2.5">Create account</Link>
          </nav>
        )}
      </div>
    </header>
  );
}

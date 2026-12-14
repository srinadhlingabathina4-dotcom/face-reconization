import { Outlet, useLocation } from "react-router-dom";
import { useState } from "react";

import Footer from "./Footer";
import Navbar from "./Navbar";
import Sidebar from "./Sidebar";

export default function AppShell() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  return (
    <div className="min-h-screen bg-cream">
      <Navbar
        menuOpen={sidebarOpen}
        onMenuClick={() => setSidebarOpen((open) => !open)}
      />
      <div className="mx-auto flex max-w-[1600px]">
        <Sidebar open={sidebarOpen} onNavigate={() => setSidebarOpen(false)} />
        <main className="min-w-0 flex-1">
          <div key={location.pathname} className="min-h-[calc(100vh-160px)] px-5 py-8 sm:px-8 lg:px-10">
            <Outlet />
          </div>
          <Footer compact />
        </main>
      </div>
    </div>
  );
}

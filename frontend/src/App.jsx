import { BrowserRouter, Link, Navigate, Outlet, Route, Routes } from "react-router-dom";

import AppShell from "./components/AppShell";
import { AuthProvider, useAuth } from "./context/AuthContext";
import About from "./pages/About";
import Dashboard from "./pages/Dashboard";
import History from "./pages/History";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Prediction from "./pages/Prediction";
import Register from "./pages/Register";
import VoiceClassification from "./pages/VoiceClassification";
import ChatAssistant from "./pages/ChatAssistant";

function ProtectedRoute() {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Outlet /> : <Navigate to="/login" replace />;
}

function NotFound() {
  return (
    <main className="grid min-h-screen place-items-center bg-cream px-5 text-center">
      <div>
        <p className="eyebrow">Page not found</p>
        <h1 className="mt-2 text-3xl font-bold text-forest">This field path ends here.</h1>
        <Link to="/" className="button-primary mt-6">Back to home</Link>
      </div>
    </main>
  );
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/about" element={<About />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/app" element={<AppShell />}>
          <Route index element={<Dashboard />} />
          <Route path="predict" element={<Prediction />} />
          <Route path="voice" element={<VoiceClassification />} />
          <Route path="chat" element={<ChatAssistant />} />
          <Route path="history" element={<History />} />
          <Route path="about" element={<About embedded />} />
        </Route>
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

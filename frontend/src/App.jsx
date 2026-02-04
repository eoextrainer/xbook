import React from "react";
import { Routes, Route, Link, Navigate } from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import MakerPage from "./pages/MakerPage";
import ViewerRedirect from "./pages/ViewerRedirect";
import BookDrivePage from "./pages/BookDrivePage";
import KioskPage from "./pages/KioskPage";
import TemplateEditorPage from "./pages/TemplateEditorPage";

function isAuthed() {
  return Boolean(localStorage.getItem("eoex_token"));
}

export default function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <Link to="/" className="brand">EOEX Publishing</Link>
        <nav>
          <Link to="/maker">Maker</Link>
          <Link to="/kiosk">Kiosk</Link>
          <Link to="/viewer">Viewer</Link>
        </nav>
      </header>
      <main className="app-main">
        <Routes>
          <Route path="/" element={<Navigate to={isAuthed() ? "/maker" : "/login"} replace />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/maker" element={<MakerPage />} />
          <Route path="/maker/:magazineId" element={<TemplateEditorPage />} />
          <Route path="/viewer" element={<ViewerRedirect />} />
          <Route path="/viewer/:flipbookId" element={<BookDrivePage />} />
          <Route path="/kiosk" element={<KioskPage />} />
        </Routes>
      </main>
    </div>
  );
}

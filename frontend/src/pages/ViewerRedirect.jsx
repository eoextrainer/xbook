import React, { useEffect, useState } from "react";
import { Navigate } from "react-router-dom";
import { apiFetch } from "../api/client";

export default function ViewerRedirect() {
  const [targetId, setTargetId] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const items = await apiFetch("/kiosk/flipbooks");
        if (items.length > 0) {
          setTargetId(items[0].id);
          return;
        }
        setError("No flipbooks available.");
      } catch (err) {
        setError(err.message || "Unable to load flipbooks.");
      }
    }
    load();
  }, []);

  if (error) {
    return <div className="page viewer"><div className="alert error">{error}</div></div>;
  }

  if (!targetId) {
    return <div className="page">Loading…</div>;
  }

  return <Navigate to={`/viewer/${targetId}`} replace />;
}

import React, { useEffect, useState } from "react";
import { apiFetch, resolveMediaUrl } from "../api/client";

export default function KioskPage() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch("/kiosk/flipbooks");
        setItems(data);
      } catch (err) {
        setError(err.message);
      }
    }
    load();
  }, []);

  return (
    <div className="page">
      <h1>EOEX Kiosk</h1>
      {error && <div className="alert error">{error}</div>}
      <div className="grid">
        {items.map((item) => (
          <a key={item.id} href={`/viewer/${item.id}`} className="card">
            {item.coverImageUrl ? (
              <img className="card-cover" src={resolveMediaUrl(item.coverImageUrl)} alt={item.title} />
            ) : (
              <div className="card-cover placeholder">{item.title?.[0] || "E"}</div>
            )}
            <div className="card-title">{item.title}</div>
            <div className="muted">Flipbook #{item.id}</div>
          </a>
        ))}
      </div>
    </div>
  );
}

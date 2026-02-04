import React, { useEffect, useMemo, useState } from "react";
import { apiFetch, resolveMediaUrl } from "../api/client";

const FEATURED_HINTS = ["feature", "showcase", "flagship", "special", "edition"];

export default function KioskPage() {
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All");
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch("/kiosk/flipbooks");
        setItems(data);
        setError("");
      } catch (err) {
        setError(err.message || "Unable to load kiosk catalog.");
      }
    }
    load();
  }, []);

  const categories = useMemo(() => {
    const unique = new Set(
      items
        .map((item) => item.category)
        .filter(Boolean)
    );
    return ["All", ...Array.from(unique).sort()];
  }, [items]);

  const filteredItems = useMemo(() => {
    const term = query.trim().toLowerCase();
    return items.filter((item) => {
      const matchesCategory = category === "All" || item.category === category;
      if (!matchesCategory) return false;
      if (!term) return true;
      return (
        (item.title || "").toLowerCase().includes(term) ||
        (item.description || "").toLowerCase().includes(term)
      );
    });
  }, [items, query, category]);

  const featuredItems = useMemo(() => {
    const matches = items.filter((item) => {
      const title = (item.title || "").toLowerCase();
      return FEATURED_HINTS.some((hint) => title.includes(hint));
    });
    if (matches.length >= 4) return matches.slice(0, 4);
    return [...matches, ...items.filter((item) => !matches.includes(item))].slice(0, 4);
  }, [items]);

  const newestItems = useMemo(() => {
    return [...items]
      .sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0))
      .slice(0, 6);
  }, [items]);

  const trendingItems = useMemo(() => {
    return [...items]
      .sort((a, b) => (b.pageCount || 0) - (a.pageCount || 0))
      .slice(0, 6);
  }, [items]);

  const showSections = query.trim().length === 0 && category === "All";

  return (
    <div className="page kiosk">
      <header className="kiosk-hero">
        <div>
          <h1>EOEX Kiosk</h1>
          <p className="muted">Browse curated flipbooks, search by topic, and jump right in.</p>
        </div>
        <div className="kiosk-search">
          <input
            type="search"
            placeholder="Search magazines, catalogs, brochures"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>
      </header>

      <div className="kiosk-filters">
        {categories.map((item) => (
          <button
            key={item}
            type="button"
            className={`kiosk-chip ${item === category ? "active" : ""}`}
            onClick={() => setCategory(item)}
          >
            {item}
          </button>
        ))}
      </div>

      {error && <div className="alert error">{error}</div>}

      {showSections && (
        <section className="kiosk-section">
          <div className="kiosk-section-header">
            <h2>Featured</h2>
            <span className="muted">Flagship launches and editor picks</span>
          </div>
          <div className="grid">
            {featuredItems.map((item) => (
              <KioskCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}

      {showSections && (
        <section className="kiosk-section">
          <div className="kiosk-section-header">
            <h2>Trending now</h2>
            <span className="muted">Most page-rich catalogs this week</span>
          </div>
          <div className="grid">
            {trendingItems.map((item) => (
              <KioskCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}

      {showSections && (
        <section className="kiosk-section">
          <div className="kiosk-section-header">
            <h2>New arrivals</h2>
            <span className="muted">Freshly published in the last few days</span>
          </div>
          <div className="grid">
            {newestItems.map((item) => (
              <KioskCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}

      {!showSections && (
        <section className="kiosk-section">
          <div className="kiosk-section-header">
            <h2>Results</h2>
            <span className="muted">{filteredItems.length} matches</span>
          </div>
          <div className="grid">
            {filteredItems.map((item) => (
              <KioskCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

function KioskCard({ item }) {
  return (
    <a key={item.id} href={`/viewer/${item.id}`} className="card kiosk-card">
      {item.coverImageUrl ? (
        <img className="card-cover" src={resolveMediaUrl(item.coverImageUrl)} alt={item.title} />
      ) : (
        <div className="card-cover placeholder">{item.title?.[0] || "E"}</div>
      )}
      <div className="card-title">{item.title}</div>
      <div className="kiosk-meta">
        {item.category && <span className="kiosk-tag">{item.category}</span>}
        {item.pageCount ? <span className="muted">{item.pageCount} pages</span> : null}
      </div>
    </a>
  );
}

import React, { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { apiFetch, resolveMediaUrl } from "../api/client";

export default function BookDrivePage() {
  const { flipbookId } = useParams();
  const [manifest, setManifest] = useState(null);
  const [error, setError] = useState("");
  const [current, setCurrent] = useState(0);
  const [isGrid, setIsGrid] = useState(false);
  const stageRef = useRef(null);

  const targetId = flipbookId || "9";

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch(`/kiosk/flipbooks/${targetId}`);
        setManifest(data);
        setCurrent(0);
        setError("");
      } catch (err) {
        setError(err.message || "Unable to load flipbook.");
      }
    }
    load();
  }, [targetId]);

  const pages = manifest?.pages || [];
  const totalPages = pages.length || 1;
  const page = pages[current];
  const nextPage = pages[current + 1];

  const spread = useMemo(
    () => ({ left: page, right: nextPage || null }),
    [page, nextPage]
  );

  const canPrev = current > 0;
  const canNext = current < totalPages - 1;

  const handlePrev = () => {
    if (!canPrev) return;
    setCurrent((prev) => Math.max(prev - 1, 0));
  };

  const handleNext = () => {
    if (!canNext) return;
    setCurrent((prev) => Math.min(prev + 1, totalPages - 1));
  };

  if (error) {
    return (
      <div className="page bookdrive">
        <div className="alert error">{error}</div>
      </div>
    );
  }

  return (
    <div className="bookdrive">
      <header className="bookdrive-topbar">
        <div className="bookdrive-brand">
          <span className="bookdrive-logo">EOEX</span>
          <span>Viewer</span>
        </div>
        <div className="bookdrive-search">
          <input placeholder="Search pages" />
        </div>
        <div className="bookdrive-actions">
          <button onClick={() => setIsGrid((prev) => !prev)}>
            {isGrid ? "Reader" : "Grid"}
          </button>
          <button disabled={!canPrev} onClick={handlePrev}>
            ◀
          </button>
          <button disabled={!canNext} onClick={handleNext}>
            ▶
          </button>
          <span className="bookdrive-count">
            {current + 1}/{totalPages}
          </span>
        </div>
      </header>

      <div className="bookdrive-body">
        <aside className="bookdrive-sidebar">
          <div className="bookdrive-section-title">Library</div>
          <button className="bookdrive-sidebar-item active">Current Book</button>
          <button className="bookdrive-sidebar-item">Recent</button>
          <button className="bookdrive-sidebar-item">Favorites</button>
          <button className="bookdrive-sidebar-item">Shared</button>
        </aside>

        <main className="bookdrive-stage" ref={stageRef}>
          {!manifest && <div className="muted">Loading…</div>}
          {manifest && !isGrid && page && (
            <div className="bookdrive-reader">
              <div className="bookdrive-spread">
                <div className="bookdrive-page">
                  <img src={resolveMediaUrl(spread.left.imageUrl)} alt={`Page ${current + 1}`} />
                </div>
                <div className="bookdrive-page">
                  {spread.right ? (
                    <img src={resolveMediaUrl(spread.right.imageUrl)} alt={`Page ${current + 2}`} />
                  ) : (
                    <div className="page-blank">End</div>
                  )}
                </div>
              </div>
            </div>
          )}
          {manifest && isGrid && (
            <div className="bookdrive-grid">
              {pages.map((p) => (
                <button
                  key={p.index}
                  className={`bookdrive-grid-card ${p.index === current ? "active" : ""}`}
                  onClick={() => {
                    setCurrent(p.index);
                    setIsGrid(false);
                  }}
                >
                  <img src={resolveMediaUrl(p.imageUrl)} alt={`Page ${p.index + 1}`} />
                  <span>Page {p.index + 1}</span>
                </button>
              ))}
            </div>
          )}
        </main>

        <aside className="bookdrive-panel">
          <div className="bookdrive-section-title">Details</div>
          <div className="bookdrive-detail">
            <div className="bookdrive-detail-label">Title</div>
            <div className="bookdrive-detail-value">{manifest?.title || "—"}</div>
          </div>
          <div className="bookdrive-detail">
            <div className="bookdrive-detail-label">Pages</div>
            <div className="bookdrive-detail-value">{totalPages}</div>
          </div>
          <div className="bookdrive-detail">
            <div className="bookdrive-detail-label">Current</div>
            <div className="bookdrive-detail-value">{current + 1}</div>
          </div>
        </aside>
      </div>
    </div>
  );
}

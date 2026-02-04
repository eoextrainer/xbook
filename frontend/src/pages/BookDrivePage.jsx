import React, { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { apiFetch, resolveMediaUrl } from "../api/client";

export default function BookDrivePage() {
  const { flipbookId } = useParams();
  const [manifest, setManifest] = useState(null);
  const [error, setError] = useState("");
  const [current, setCurrent] = useState(0);
  const [isGrid, setIsGrid] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const stageRef = useRef(null);
  const touchStartRef = useRef(null);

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

  useEffect(() => {
    if (!manifest || !("caches" in window)) return;
    let cancelled = false;

    const pageUrls = new Set();
    manifest.pages?.forEach((p) => {
      if (p?.imageUrl) pageUrls.add(resolveMediaUrl(p.imageUrl));
      (p?.mediaRegions || []).forEach((region) => {
        if (region.type === "image" || region.type === "video-file") {
          if (region.src) pageUrls.add(resolveMediaUrl(region.src));
        }
      });
    });

    const apiOrigin = (() => {
      try {
        return new URL(resolveMediaUrl("/api/"), window.location.origin).origin;
      } catch (err) {
        return window.location.origin;
      }
    })();

    const allowedOrigins = new Set([window.location.origin, apiOrigin]);
    const cacheable = Array.from(pageUrls).filter((url) => {
      try {
        const parsed = new URL(url, window.location.origin);
        return allowedOrigins.has(parsed.origin);
      } catch (err) {
        return false;
      }
    });

    const cacheName = "eoex-flipbook-pages";

    const warmCache = async () => {
      for (const url of cacheable) {
        if (cancelled) return;
        try {
          const response = await fetch(url, { cache: "reload" });
          if (!response.ok) continue;
          const cache = await caches.open(cacheName);
          await cache.put(url, response.clone());
        } catch (err) {
          // ignore cache errors for individual assets
        }
      }
    };

    void warmCache();
    return () => {
      cancelled = true;
    };
  }, [manifest]);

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

  const handleShare = async () => {
    const url = window.location.href;
    if (navigator.share) {
      try {
        await navigator.share({ title: manifest?.title || "EOEX Viewer", url });
        return;
      } catch (err) {
        // fall through to clipboard
      }
    }
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(url);
      alert("Link copied to clipboard");
    }
  };

  const toggleFullscreen = async () => {
    if (!stageRef.current) return;
    if (!document.fullscreenElement) {
      await stageRef.current.requestFullscreen();
      setIsFullscreen(true);
    } else {
      await document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(Boolean(document.fullscreenElement));
    };
    document.addEventListener("fullscreenchange", handleFullscreenChange);
    return () => document.removeEventListener("fullscreenchange", handleFullscreenChange);
  }, []);

  const onTouchStart = (e) => {
    if (!e.touches?.length) return;
    touchStartRef.current = e.touches[0].clientX;
  };

  const onTouchEnd = (e) => {
    if (touchStartRef.current === null) return;
    const endX = e.changedTouches?.[0]?.clientX ?? touchStartRef.current;
    const delta = endX - touchStartRef.current;
    touchStartRef.current = null;
    if (Math.abs(delta) < 60) return;
    if (delta < 0) {
      handleNext();
    } else {
      handlePrev();
    }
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
          <button onClick={handleShare}>Share</button>
          <button onClick={toggleFullscreen}>{isFullscreen ? "Exit" : "Full"}</button>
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

        <main
          className={`bookdrive-stage ${isFullscreen ? "fullscreen" : ""}`}
          ref={stageRef}
          onTouchStart={onTouchStart}
          onTouchEnd={onTouchEnd}
        >
          {!manifest && <div className="muted">Loading…</div>}
          {manifest && !isGrid && page && (
            <div className="bookdrive-reader">
              <div
                className="bookdrive-spread"
                style={{ "--zoom": zoom }}
              >
                <div className="bookdrive-page">
                  <img src={resolveMediaUrl(spread.left.imageUrl)} alt={`Page ${current + 1}`} />
                  <div className="bookdrive-overlays">
                    {(spread.left.mediaRegions || []).map((region) => (
                      <MediaRegion key={region.id} region={region} />
                    ))}
                  </div>
                </div>
                <div className="bookdrive-page">
                  {spread.right ? (
                    <>
                      <img src={resolveMediaUrl(spread.right.imageUrl)} alt={`Page ${current + 2}`} />
                      <div className="bookdrive-overlays">
                        {(spread.right.mediaRegions || []).map((region) => (
                          <MediaRegion key={region.id} region={region} />
                        ))}
                      </div>
                    </>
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
            <div className="bookdrive-detail-label">Zoom</div>
            <input
              type="range"
              min="0.7"
              max="1.4"
              step="0.05"
              value={zoom}
              onChange={(e) => setZoom(parseFloat(e.target.value))}
            />
          </div>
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

function MediaRegion({ region }) {
  const style = {
    left: `${region.x * 100}%`,
    top: `${region.y * 100}%`,
    width: `${region.width * 100}%`,
    height: `${region.height * 100}%`,
  };

  if (region.type === "image") {
    return (
      <div className="bookdrive-region" style={style}>
        <img src={resolveMediaUrl(region.src)} alt="" />
      </div>
    );
  }

  if (region.type === "video-file") {
    return (
      <div className="bookdrive-region" style={style}>
        <video
          src={resolveMediaUrl(region.src)}
          controls
          playsInline
          muted={region.muted}
          loop={region.loop}
        />
      </div>
    );
  }

  if (region.type === "video-embed") {
    return (
      <div className="bookdrive-region" style={style}>
        <iframe
          src={region.src}
          title="Embedded media"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
        />
      </div>
    );
  }

  return null;
}

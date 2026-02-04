import React, { useEffect, useMemo, useState } from "react";
import { apiFetch, resolveMediaUrl } from "../api/client";
import { FlagshipTemplate } from "../templates/flagshipTemplate";

export default function MakerPage() {
  const [magazines, setMagazines] = useState([]);
  const [title, setTitle] = useState("");
  const [importTitle, setImportTitle] = useState("");
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [plans, setPlans] = useState([]);
  const [selectedMagazine, setSelectedMagazine] = useState(null);
  const [selectedPageIndex, setSelectedPageIndex] = useState(0);
  const [pageForm, setPageForm] = useState({});
  const [structureTab, setStructureTab] = useState("overview");
  const [isCreating, setIsCreating] = useState(false);
  const [isImporting, setIsImporting] = useState(false);
  const [magazineView, setMagazineView] = useState("list");

  async function loadMagazines() {
    try {
      const data = await apiFetch("/magazines");
      setMagazines(data);
    } catch (err) {
      setError(err.message);
    }
  }

  async function loadPlans() {
    try {
      const data = await apiFetch("/subscriptions/plans");
      setPlans(data);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadPlans();
    loadMagazines();
  }, []);

  async function loadMagazineDetail(magazineId) {
    try {
      const detail = await apiFetch(`/magazines/${magazineId}`);
      setSelectedMagazine(detail);
      setSelectedPageIndex(0);
      hydratePageForm(detail.pages?.[0]);
    } catch (err) {
      setError(err.message);
    }
  }

  function hydratePageForm(page) {
    if (!page) {
      setPageForm({});
      return;
    }
    const values = {};
    page.fieldValues?.forEach((fv) => {
      values[fv.fieldId] = { kind: fv.kind, value: fv.value };
    });
    setPageForm(values);
  }

  async function handleCreate(e) {
    e.preventDefault();
    setError("");
    if (!title.trim()) {
      setError("Please provide a magazine title.");
      return;
    }
    if (isCreating) return;
    setIsCreating(true);
    try {
      const created = await apiFetch("/magazines", {
        method: "POST",
        body: JSON.stringify({
          templateId: "eoex-flagship-v1",
          title: title.trim(),
        }),
      });
      setTitle("");
      await loadMagazines();
      if (created?.id) {
        await loadMagazineDetail(created.id);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsCreating(false);
    }
  }

  async function handleImport(e) {
    e.preventDefault();
    setError("");
    if (isImporting) return;
    if (!file) {
      setError("Please select a PDF file before uploading.");
      return;
    }
    if (file.type && file.type !== "application/pdf") {
      setError("Please select a valid PDF file.");
      return;
    }
    const formData = new FormData();
    formData.append("pdf", file);
    formData.append("title", importTitle.trim() || "Imported Magazine");
    setIsImporting(true);
    try {
      const created = await apiFetch("/magazines/import-pdf", {
        method: "POST",
        body: formData,
      });
      setFile(null);
      setImportTitle("");
      await loadMagazines();
      if (created?.flipbookId) {
        window.location.href = `/viewer/${created.flipbookId}`;
        return;
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsImporting(false);
    }
  }

  async function handlePublish(magazineId) {
    try {
      const res = await apiFetch(`/magazines/${magazineId}/publish`, { method: "POST" });
      await loadMagazines();
      if (res.flipbookId) {
        window.location.href = `/viewer/${res.flipbookId}`;
        return;
      }
      alert("Publishing started.");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleSubscribe() {
    if (!plans.length) return;
    try {
      await apiFetch("/subscriptions", {
        method: "POST",
        body: JSON.stringify({ planId: plans[0].id, paymentMethodId: "demo" }),
      });
      await loadMagazines();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(magazineId) {
    const confirmed = window.confirm("Remove this magazine and its flipbook?");
    if (!confirmed) return;
    try {
      await apiFetch(`/magazines/${magazineId}`, { method: "DELETE" });
      if (selectedMagazine?.id === magazineId) {
        setSelectedMagazine(null);
      }
      await loadMagazines();
    } catch (err) {
      setError(err.message);
    }
  }

  async function uploadAsset(file, type) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("type", type);
    const res = await apiFetch("/assets/upload", { method: "POST", body: formData });
    return `asset:${res.assetId}`;
  }

  async function handleFieldChange(field, value) {
    setPageForm((prev) => ({
      ...prev,
      [field.id]: { kind: field.kind, value },
    }));
  }

  async function handleFileField(field, file) {
    if (!file) return;
    const assetType = field.kind === "video-file" ? "video" : "image";
    const assetValue = await uploadAsset(file, assetType);
    setPageForm((prev) => ({
      ...prev,
      [field.id]: { kind: field.kind, value: assetValue },
    }));
  }

  async function savePage() {
    if (!selectedMagazine) return;
    const page = selectedMagazine.pages?.[selectedPageIndex];
    if (!page) return;
    const payload = {
      fieldValues: Object.entries(pageForm).map(([fieldId, fieldValue]) => ({
        fieldId,
        kind: fieldValue.kind,
        value: fieldValue.value,
      })),
    };
    try {
      await apiFetch(`/magazines/${selectedMagazine.id}/pages/${page.pageIndex}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      await loadMagazineDetail(selectedMagazine.id);
    } catch (err) {
      setError(err.message);
    }
  }

  const selectedPage = useMemo(() => {
    return selectedMagazine?.pages?.[selectedPageIndex] || null;
  }, [selectedMagazine, selectedPageIndex]);

  const selectedTemplate = useMemo(() => {
    if (!selectedPage) return null;
    return FlagshipTemplate.pages.find((p) => p.templateId === selectedPage.templateId) || null;
  }, [selectedPage]);

  const structureTabs = [
    {
      id: "overview",
      label: "Overview",
      content: (
        <div className="structure-content">
          <ol className="toc-list">
            <li>
              <span className="toc-title">Front cover</span>
              <span className="toc-dots" />
              <span className="toc-note">Cover</span>
            </li>
            <li>
              <span className="toc-title">Season’s showcase</span>
              <span className="toc-dots" />
              <span className="toc-note">Latest trends</span>
            </li>
            <li>
              <span className="toc-title">Edito</span>
              <span className="toc-dots" />
              <span className="toc-note">Conservative + Creative</span>
            </li>
            <li>
              <span className="toc-title">TOC</span>
              <span className="toc-dots" />
              <span className="toc-note">SHOWCASE/EVENTS + DESIGNS/PORTFOLIO</span>
            </li>
            <li>
              <span className="toc-title">Section covers</span>
              <span className="toc-dots" />
              <span className="toc-note">SHOWCASE · EVENTS · DESIGNS · PORTFOLIO</span>
            </li>
            <li>
              <span className="toc-title">Collaborations</span>
              <span className="toc-dots" />
              <span className="toc-note">Sponsors · Kiosk · Store (4 rows)</span>
            </li>
            <li>
              <span className="toc-title">Editor letter</span>
              <span className="toc-dots" />
              <span className="toc-note">Coming‑up‑next teaser</span>
            </li>
            <li>
              <span className="toc-title">Back cover</span>
              <span className="toc-dots" />
              <span className="toc-note">Closer</span>
            </li>
          </ol>
        </div>
      ),
    },
    {
      id: "sections",
      label: "Sections",
      content: (
        <div className="structure-content">
          <ol className="structure-list">
            <li>Front cover</li>
            <li>Inner opener</li>
            <li>Edito</li>
            <li>TOC</li>
            <li>Section covers</li>
            <li>Collaborations</li>
            <li>Sponsors</li>
            <li>Kiosk</li>
            <li>Store</li>
            <li>Editor letter + teaser</li>
            <li>Back cover</li>
          </ol>
        </div>
      ),
    },
    {
      id: "breakdown",
      label: "Breakdown",
      content: (
        <div className="structure-content">
          <div className="structure-grid">
            <div>
              <h4>Openers</h4>
              <ul>
                <li>Front cover</li>
                <li>Season’s showcase + Latest trends</li>
                <li>Edito</li>
              </ul>
            </div>
            <div>
              <h4>Core</h4>
              <ul>
                <li>TOC</li>
                <li>Section covers</li>
                <li>Collaborations</li>
                <li>Sponsors</li>
              </ul>
            </div>
            <div>
              <h4>Commerce</h4>
              <ul>
                <li>Kiosk</li>
                <li>Store</li>
                <li>Editor letter + teaser</li>
                <li>Back cover</li>
              </ul>
            </div>
          </div>
        </div>
      ),
    },
  ];

  return (
    <div className="page">
      <h1>Flipbook Maker</h1>
      {error && <div className="alert error">{error}</div>}

      <section className="panel">
        <h2>Your Magazines</h2>
        <div className="magazine-view-toggle">
          <button
            type="button"
            className={magazineView === "list" ? "active" : ""}
            onClick={() => setMagazineView("list")}
          >
            List
          </button>
          <button
            type="button"
            className={magazineView === "grid" ? "active" : ""}
            onClick={() => setMagazineView("grid")}
          >
            Grid
          </button>
        </div>
        {magazineView === "list" ? (
          <div className="magazine-list">
            {magazines.map((mag) => (
              <div key={mag.id} className="magazine-row">
                <div className="magazine-row-cover">
                  {mag.coverImageUrl ? (
                    <img src={resolveMediaUrl(mag.coverImageUrl)} alt={mag.title} />
                  ) : (
                    <div className="placeholder">{mag.title?.[0] || "E"}</div>
                  )}
                </div>
                <div className="magazine-row-main">
                  <div className="card-title">{mag.title}</div>
                  <div className="muted">{mag.status}</div>
                </div>
                <div className="magazine-row-actions">
                  <button onClick={() => loadMagazineDetail(mag.id)}>Edit</button>
                  <button onClick={() => handlePublish(mag.id)}>Publish</button>
                  {mag.flipbookId && (
                    <a className="link" href={`/viewer/${mag.flipbookId}`}>View</a>
                  )}
                  <button className="secondary" onClick={() => handleDelete(mag.id)}>Remove</button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="grid">
            {magazines.map((mag) => (
              <div key={mag.id} className="card magazine-card">
                {mag.coverImageUrl ? (
                  <img className="card-cover" src={resolveMediaUrl(mag.coverImageUrl)} alt={mag.title} />
                ) : (
                  <div className="card-cover placeholder">{mag.title?.[0] || "E"}</div>
                )}
                <div className="card-title">{mag.title}</div>
                <div className="muted">{mag.status}</div>
                <div className="card-actions">
                  <button onClick={() => loadMagazineDetail(mag.id)}>Edit</button>
                  <button onClick={() => handlePublish(mag.id)}>Publish</button>
                  {mag.flipbookId && (
                    <a className="link" href={`/viewer/${mag.flipbookId}`}>View</a>
                  )}
                  <button className="secondary" onClick={() => handleDelete(mag.id)}>Remove</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h2>Create Magazine (Template‑First)</h2>
        <div className="structure-tabs">
          {structureTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`structure-tab ${structureTab === tab.id ? "active" : ""}`}
              onClick={() => setStructureTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <div className="structure-panel">
          {structureTabs.find((tab) => tab.id === structureTab)?.content}
        </div>
        <form onSubmit={handleCreate} className="form">
          <input
            placeholder="Magazine title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
          <button type="submit" className="cta-compact" disabled={isCreating}>
            {isCreating ? "Creating…" : "Create Magazine"}
          </button>
        </form>
      </section>

      <section className="panel">
        <h2>Import PDF (PDF‑First)</h2>
        <form onSubmit={handleImport} className="form">
          <input
            placeholder="Magazine title"
            value={importTitle}
            onChange={(e) => setImportTitle(e.target.value)}
          />
          <input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <button type="submit" className="cta-compact" disabled={isImporting}>
            {isImporting ? "Uploading…" : "Upload"}
          </button>
        </form>
      </section>

      {selectedMagazine && selectedTemplate && (
        <section className="panel">
          <h2>Template‑First Editor</h2>
          <div className="editor-grid">
            <aside className="editor-sidebar">
              {selectedMagazine.pages.map((page, idx) => (
                <button
                  key={page.pageIndex}
                  className={idx === selectedPageIndex ? "active" : ""}
                  onClick={() => {
                    setSelectedPageIndex(idx);
                    hydratePageForm(page);
                  }}
                >
                  {page.templateId}
                </button>
              ))}
            </aside>
            <div className="editor-form">
              <h3>{selectedTemplate.name}</h3>
              {selectedTemplate.fields.map((field) => (
                <div key={field.id} className="form-field">
                  <label>{field.label}</label>
                  {field.kind === "text" && (
                    <textarea
                      value={pageForm[field.id]?.value || ""}
                      onChange={(e) => handleFieldChange(field, e.target.value)}
                    />
                  )}
                  {(field.kind === "image" || field.kind === "video-file") && (
                    <input
                      type="file"
                      accept={field.kind === "video-file" ? "video/*" : "image/*"}
                      onChange={(e) => handleFileField(field, e.target.files?.[0])}
                    />
                  )}
                  {field.kind === "video-embed" && (
                    <input
                      type="url"
                      placeholder="Paste embed URL"
                      value={pageForm[field.id]?.value || ""}
                      onChange={(e) => handleFieldChange(field, e.target.value)}
                    />
                  )}
                  {pageForm[field.id]?.value && (
                    <div className="muted">Saved value: {pageForm[field.id]?.value}</div>
                  )}
                </div>
              ))}
              <button onClick={savePage}>Save Page</button>
            </div>
          </div>
        </section>
      )}

      <section className="panel">
        <h2>Subscription</h2>
        <p>Activate a subscription to unlock publishing workflows.</p>
        <button onClick={handleSubscribe}>Activate Plan</button>
      </section>
    </div>
  );
}

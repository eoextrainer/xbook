import React, { useEffect, useMemo, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { apiFetch } from "../api/client";
import { FlagshipTemplate } from "../templates/flagshipTemplate";

const FIELD_TYPES = ["text", "image", "video-file", "video-embed"];

export default function TemplateEditorPage() {
  const { magazineId } = useParams();
  const [magazine, setMagazine] = useState(null);
  const [activePage, setActivePage] = useState(0);
  const [error, setError] = useState("");

  const templateMap = useMemo(() => {
    const map = new Map();
    FlagshipTemplate.pages.forEach((page) => map.set(page.templateId, page));
    return map;
  }, []);

  async function load() {
    try {
      const data = await apiFetch(`/magazines/${magazineId}`);
      setMagazine(data);
      setActivePage(0);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
  }, [magazineId]);

  if (!magazine) {
    return <div className="page">Loading…</div>;
  }

  const page = magazine.pages[activePage];
  const template = templateMap.get(page.templateId);
  const fieldValues = new Map(page.fieldValues.map((fv) => [fv.fieldId, fv]));

  async function handleUpdate(fieldId, kind, value) {
    const updated = page.fieldValues.filter((fv) => fv.fieldId !== fieldId);
    updated.push({ fieldId, kind, value });
    await apiFetch(`/magazines/${magazineId}/pages/${page.pageIndex}`, {
      method: "PUT",
      body: JSON.stringify({ fieldValues: updated })
    });
    await load();
  }

  async function handleUpload(fieldId, kind, file) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("type", kind === "video-file" ? "video" : "image");
    const result = await apiFetch("/assets/upload", { method: "POST", body: formData });
    await handleUpdate(fieldId, kind, `asset:${result.assetId}`);
  }

  return (
    <div className="page">
      <div className="editor-header">
        <Link to="/maker" className="muted">← Back to Maker</Link>
        <h1>{magazine.title}</h1>
        <p className="muted">Template‑first editor (Flagship)</p>
      </div>
      {error && <div className="alert error">{error}</div>}

      <div className="editor-body">
        <aside className="editor-sidebar">
          {magazine.pages.map((p, idx) => (
            <button
              key={p.pageIndex}
              className={idx === activePage ? "sidebar-item active" : "sidebar-item"}
              onClick={() => setActivePage(idx)}
            >
              {idx + 1}. {templateMap.get(p.templateId)?.name || p.templateId}
            </button>
          ))}
        </aside>
        <section className="editor-form">
          <h2>{template?.name || page.templateId}</h2>
          {!template && (
            <p className="muted">No template found for this page. You can still add fields manually.</p>
          )}
          <div className="form">
            {(template?.fields || []).map((field) => {
              const current = fieldValues.get(field.id);
              const kind = current?.kind || field.kind;
              const value = current?.value || "";
              return (
                <div key={field.id} className="field-block">
                  <label>{field.label}</label>
                  <div className="field-row">
                    <select
                      value={kind}
                      onChange={(e) => handleUpdate(field.id, e.target.value, value)}
                    >
                      {FIELD_TYPES.map((type) => (
                        <option key={type} value={type}>{type}</option>
                      ))}
                    </select>
                    <input
                      value={value}
                      onChange={(e) => handleUpdate(field.id, kind, e.target.value)}
                      placeholder={kind === "text" ? "Enter text" : "Enter URL or asset ID"}
                    />
                    {(kind === "image" || kind === "video-file") && (
                      <input
                        type="file"
                        accept={kind === "image" ? "image/*" : "video/*"}
                        onChange={(e) => {
                          const file = e.target.files?.[0];
                          if (file) handleUpload(field.id, kind, file);
                        }}
                      />
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </div>
    </div>
  );
}

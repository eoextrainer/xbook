import React, { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { apiFetch, resolveMediaUrl } from "../api/client";

export default function ViewerPage() {
  const { flipbookId } = useParams();
  const [manifest, setManifest] = useState(null);
  const [error, setError] = useState("");
  const [current, setCurrent] = useState(0);
  const canvasRef = useRef(null);
  const glRef = useRef(null);
  const texturesRef = useRef({ left: null, right: null });
  const programRef = useRef(null);
  const animationRef = useRef(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch(`/kiosk/flipbooks/${flipbookId}`);
        setManifest(data);
        setCurrent(0);
        setError("");
      } catch (err) {
        setError(err.message || "Unable to load flipbook.");
      }
    }
    load();
  }, [flipbookId]);

  if (error) {
    return (
      <div className="page viewer">
        <div className="alert error">{error}</div>
      </div>
    );
  }

  if (!manifest) return <div className="page">Loading…</div>;

  const pages = manifest.pages || [];
  const totalPages = pages.length || 1;
  const page = pages[current];
  const nextPage = pages[current + 1];

  const spread = useMemo(
    () => ({ left: page, right: nextPage || null }),
    [page, nextPage]
  );

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const gl = canvas.getContext("webgl", { antialias: true, premultipliedAlpha: false });
    if (!gl) {
      setError("WebGL is not available in this browser.");
      return;
    }
    glRef.current = gl;

    const vertexSrc = `
      attribute vec2 position;
      attribute vec2 uv;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position, 0.0, 1.0);
      }
    `;

    const fragmentSrc = `
      precision mediump float;
      uniform sampler2D tex;
      varying vec2 vUv;
      void main() {
        gl_FragColor = texture2D(tex, vUv);
      }
    `;

    const compile = (type, source) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      return shader;
    };

    const program = gl.createProgram();
    gl.attachShader(program, compile(gl.VERTEX_SHADER, vertexSrc));
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, fragmentSrc));
    gl.linkProgram(program);
    gl.useProgram(program);
    programRef.current = program;

    const positionLoc = gl.getAttribLocation(program, "position");
    const uvLoc = gl.getAttribLocation(program, "uv");

    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([
        // left quad
        -1, -1, 0, 0,
        0, -1, 1, 0,
        -1, 1, 0, 1,
        0, 1, 1, 1,
        // right quad
        0, -1, 0, 0,
        1, -1, 1, 0,
        0, 1, 0, 1,
        1, 1, 1, 1,
      ]),
      gl.STATIC_DRAW
    );

    const stride = 4 * Float32Array.BYTES_PER_ELEMENT;
    gl.enableVertexAttribArray(positionLoc);
    gl.vertexAttribPointer(positionLoc, 2, gl.FLOAT, false, stride, 0);
    gl.enableVertexAttribArray(uvLoc);
    gl.vertexAttribPointer(uvLoc, 2, gl.FLOAT, false, stride, 2 * Float32Array.BYTES_PER_ELEMENT);

    const resize = () => {
      canvas.width = canvas.clientWidth * window.devicePixelRatio;
      canvas.height = canvas.clientHeight * window.devicePixelRatio;
      gl.viewport(0, 0, canvas.width, canvas.height);
    };

    resize();
    window.addEventListener("resize", resize);

    const render = () => {
      gl.clearColor(0.2, 0.14, 0.09, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT);

      const { left, right } = texturesRef.current;
      if (left) {
        gl.bindTexture(gl.TEXTURE_2D, left);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
      if (right) {
        gl.bindTexture(gl.TEXTURE_2D, right);
        gl.drawArrays(gl.TRIANGLE_STRIP, 4, 4);
      }

      animationRef.current = requestAnimationFrame(render);
    };

    render();

    return () => {
      window.removeEventListener("resize", resize);
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    };
  }, []);

  useEffect(() => {
    const gl = glRef.current;
    if (!gl || !spread.left) return;

    const loadTexture = (url, existing) =>
      new Promise((resolve) => {
        const img = new Image();
        img.onload = () => {
          const texture = existing || gl.createTexture();
          gl.bindTexture(gl.TEXTURE_2D, texture);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
          resolve(texture);
        };
        img.crossOrigin = "anonymous";
        img.src = resolveMediaUrl(url);
      });

    Promise.all([
      loadTexture(spread.left.imageUrl, texturesRef.current.left),
      spread.right ? loadTexture(spread.right.imageUrl, texturesRef.current.right) : Promise.resolve(null),
    ]).then(([leftTex, rightTex]) => {
      texturesRef.current.left = leftTex;
      texturesRef.current.right = rightTex;
    });
  }, [spread]);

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

  return (
    <div className="viewer-shell">
      <header className="viewer-topbar">
        <div className="viewer-brand">EOEX Viewer</div>
        <div className="viewer-title">{manifest.title}</div>
        <div className="viewer-actions">
          <button disabled={!canPrev} onClick={handlePrev}>
            ◀
          </button>
          <span className="viewer-pagecount">
            {current + 1}/{totalPages}
          </span>
          <button disabled={!canNext} onClick={handleNext}>
            ▶
          </button>
        </div>
      </header>

      <div className="viewer-body">
        <aside className="viewer-rail">
          <div className="viewer-rail-title">Pages</div>
          <div className="viewer-rail-list">
            {pages.map((p) => (
              <button
                key={p.index}
                className={`viewer-thumb ${p.index === current ? "active" : ""}`}
                onClick={() => setCurrent(p.index)}
                title={`Page ${p.index + 1}`}
              >
                <img src={resolveMediaUrl(p.imageUrl)} alt={`Page ${p.index + 1}`} />
                <span>{p.index + 1}</span>
              </button>
            ))}
          </div>
        </aside>

        <main className="viewer-stage viewer-stage-webgl">
          {page ? (
            <canvas ref={canvasRef} className="viewer-webgl-canvas" />
          ) : (
            <div className="muted">No pages yet. Import a PDF to render pages.</div>
          )}
        </main>

        <aside className="viewer-tools">
          <div className="viewer-tools-title">Tools</div>
          <div className="viewer-tools-group">
            <button>Zoom +</button>
            <button>Zoom -</button>
            <button>Fit</button>
            <button>Full</button>
          </div>
          <div className="viewer-tools-group">
            <button>Thumbnails</button>
            <button>Share</button>
            <button>Download</button>
          </div>
        </aside>
      </div>
    </div>
  );
}

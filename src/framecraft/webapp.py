"""Self-contained Obsidian Dark Interactive Local Studio Web Editor (0 external CDNs)."""

from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from framecraft.core import (
    export_adobe_result,
    generate_sample_result,
    get_status,
    plan_edit_result,
    render_result,
    validate_safe_zones_result,
)
from framecraft.skills import discover_skills, get_skill


STUDIO_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>FrameCraft Studio — Local AI Video Editor</title>
<style>
  :root {
    --bg: #050505;
    --surface: #0b0b0e;
    --surface-2: #121218;
    --border: #1e1e26;
    --text: #f4f4f6;
    --muted: #8e8e9c;
    --accent: #a78bfa;
    --accent-soft: rgba(167, 139, 250, 0.14);
    --green: #76b900;
    --cyan: #38bdf8;
    --red: #ef4444;
    --amber: #f59e0b;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
    line-height: 1.45;
  }
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 20px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    gap: 12px;
    flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .dot {
    width: 10px; height: 10px; border-radius: 50%;
    background: var(--accent); box-shadow: 0 0 12px var(--accent);
  }
  .brand-title { font-weight: 700; font-size: 15px; letter-spacing: -0.01em; }
  .badge {
    font-size: 11px; padding: 3px 8px; border-radius: 999px;
    border: 1px solid rgba(167, 139, 250, 0.35);
    background: var(--accent-soft); color: #c4b5fd; font-weight: 500;
  }
  .badge.green { border-color: rgba(118,185,0,0.4); background: rgba(118,185,0,0.14); color: #a3e635; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  button, select {
    background: var(--surface-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 7px;
    padding: 7px 12px; font-size: 12px; font-weight: 600; cursor: pointer;
  }
  button:hover { border-color: var(--accent); }
  button.primary { background: var(--accent); color: #050505; border-color: var(--accent); }
  button.primary:hover { background: #c4b5fd; }
  button.active { border-color: var(--accent); background: var(--accent-soft); color: #c4b5fd; }
  main {
    display: grid;
    grid-template-columns: 270px 1fr 330px;
    gap: 12px;
    padding: 12px;
    min-height: calc(100vh - 58px);
  }
  @media (max-width: 1120px) {
    main { grid-template-columns: 1fr; }
  }
  .panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .panel-hdr {
    padding: 10px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-weight: 600;
    font-size: 12px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--muted);
  }
  .panel-body { padding: 12px; overflow: auto; flex: 1; }
  .skill-item {
    border: 1px solid var(--border);
    background: var(--surface-2);
    border-radius: 8px;
    padding: 10px;
    margin-bottom: 8px;
    cursor: pointer;
  }
  .skill-item:hover, .skill-item.selected { border-color: var(--accent); }
  .skill-name { font-weight: 700; color: var(--text); margin-bottom: 3px; }
  .skill-desc { font-size: 11px; color: var(--muted); }
  .pill-row { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px; }
  .pill {
    font-size: 10px; padding: 2px 6px; border-radius: 5px;
    background: #181822; border: 1px solid #262635; color: #c4b5fd;
  }
  .stage-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 14px;
    background: #07070a;
    border-bottom: 1px solid var(--border);
    min-height: 360px;
  }
  .canvas-frame {
    position: relative;
    background: #050505;
    border: 1px solid #2a2a38;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 18px 48px rgba(0, 0, 0, 0.75);
  }
  .canvas-frame.aspect-16x9 { width: 100%; max-width: 640px; aspect-ratio: 16 / 9; }
  .canvas-frame.aspect-9x16 { height: 390px; aspect-ratio: 9 / 16; }
  .canvas-frame video { width: 100%; height: 100%; object-fit: cover; display: block; }
  .safe-overlay {
    position: absolute; inset: 0; pointer-events: none; display: none;
  }
  .safe-overlay.visible { display: block; }
  .sz-top {
    position: absolute; left: 0; right: 0; top: 0; height: 13.02%;
    background: rgba(239, 68, 68, 0.24); border-bottom: 1px dashed var(--red);
    font-size: 10px; color: #fca5a5; padding: 3px 6px;
  }
  .sz-bottom {
    position: absolute; left: 0; right: 0; bottom: 0; height: 19.79%;
    background: rgba(239, 68, 68, 0.28); border-top: 1px dashed var(--red);
    font-size: 10px; color: #fca5a5; padding: 3px 6px;
  }
  .sz-right {
    position: absolute; top: 13.02%; bottom: 19.79%; right: 0; width: 12.96%;
    background: rgba(245, 158, 11, 0.24); border-left: 1px dashed var(--amber);
    font-size: 9px; color: #fcd34d; padding: 4px 2px; writing-mode: vertical-rl;
  }
  .sz-safe-16x9 {
    position: absolute; left: 5%; right: 5%; top: 5%; bottom: 10%;
    border: 1px dashed var(--green);
  }
  .timeline-panel { padding: 12px 14px; }
  .scrubber-bar {
    display: flex; align-items: center; gap: 10px; margin-bottom: 10px;
  }
  .scrubber-bar input[type="range"] { flex: 1; accent-color: var(--accent); }
  .track-row {
    display: grid;
    grid-template-columns: 125px 1fr;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }
  .track-label {
    font-size: 11px; font-weight: 600; color: var(--muted);
    background: #101016; border: 1px solid var(--border);
    border-radius: 5px; padding: 5px 8px;
  }
  .track-lane {
    position: relative;
    height: 30px;
    background: #09090d;
    border: 1px solid var(--border);
    border-radius: 5px;
    overflow: hidden;
  }
  .clip-block {
    position: absolute; top: 3px; bottom: 3px;
    border-radius: 4px;
    padding: 0 6px;
    font-size: 10px; font-weight: 600;
    display: flex; align-items: center;
    overflow: hidden; white-space: nowrap; text-overflow: ellipsis;
  }
  .clip-v1 { background: rgba(167,139,250,0.28); border: 1px solid #a78bfa; color: #f5f3ff; }
  .clip-v2 { background: rgba(56,189,248,0.24); border: 1px solid #38bdf8; color: #e0f2fe; }
  .clip-v3 { background: rgba(245,158,11,0.22); border: 1px solid #f59e0b; color: #fef3c7; }
  .clip-a1 { background: rgba(118,185,0,0.24); border: 1px solid #76b900; color: #ecfccb; }
  .clip-a2 { background: rgba(161,161,170,0.20); border: 1px solid #71717a; color: #e4e4e7; }
  .playhead {
    position: absolute; top: 0; bottom: 0; width: 2px;
    background: var(--accent); pointer-events: none; z-index: 4;
  }
  pre {
    margin: 0;
    background: #07070b;
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 10px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    color: #c4b5fd;
    overflow: auto;
    max-height: 340px;
    white-space: pre-wrap;
  }
  .log-bar {
    margin-top: 8px; padding: 8px 10px; border-radius: 6px;
    background: #0d0d13; border: 1px solid var(--border);
    font-family: ui-monospace, monospace; font-size: 11px; color: #a1a1aa;
  }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span class="dot"></span>
    <span class="brand-title">FrameCraft Studio</span>
    <span class="badge">Dell RTX PRO 5000 · Local PPLX 27B</span>
    <span id="safeBadge" class="badge green">Safe Zones: Checking...</span>
  </div>
  <div class="actions">
    <select id="captionPreset">
      <option value="hormozi-bold">Captions: hormozi-bold</option>
      <option value="apple-keynote">Captions: apple-keynote</option>
      <option value="tech-minimal">Captions: tech-minimal</option>
    </select>
    <button id="btnAspect16" class="active">16:9 YouTube</button>
    <button id="btnAspect9">9:16 Reels</button>
    <button id="btnSafeToggle">Safe-Zone Overlay</button>
    <button id="btnPlan">Plan Sample Edit</button>
    <button id="btnAdobe">Export Adobe XML/JSX</button>
    <button id="btnRender" class="primary">Render Local MP4</button>
  </div>
</header>

<main>
  <!-- Left: Modular Design Skill Library Browser -->
  <section class="panel">
    <div class="panel-hdr">
      <span>Design Skill Library</span>
      <span id="skillCount">0</span>
    </div>
    <div class="panel-body">
      <div id="skillsList"></div>
      <div id="skillDetail" style="margin-top:10px;"></div>
    </div>
  </section>

  <!-- Center: Canvas Preview + Multi-Track Timeline -->
  <section class="panel">
    <div class="panel-hdr">
      <span id="stageLabel">Preview Stage · 16:9 YouTube (1920×1080)</span>
      <span id="encoderLabel">0 Cloud Credits</span>
    </div>
    <div class="stage-wrap">
      <div id="canvasFrame" class="canvas-frame aspect-16x9">
        <video id="videoPlayer" controls playsinline muted></video>
        <div id="safeOverlay9" class="safe-overlay">
          <div class="sz-top">IG Top Chrome (250px)</div>
          <div class="sz-right">IG Action Rail (140px)</div>
          <div class="sz-bottom">IG Bottom Caption &amp; CTA Chrome (380px)</div>
        </div>
        <div id="safeOverlay16" class="safe-overlay">
          <div class="sz-safe-16x9"></div>
        </div>
      </div>
    </div>

    <div class="timeline-panel">
      <div class="scrubber-bar">
        <strong style="font-size:11px; color:#c4b5fd;">TIMELINE</strong>
        <input id="playheadSlider" type="range" min="0" max="1000" value="0" />
        <span id="timeReadout" style="font-family:monospace; font-size:11px; color:#f4f4f6;">0.00s / 0.00s</span>
      </div>
      <div id="tracksContainer"></div>
      <div id="actionLog" class="log-bar">Ready. Select an aspect ratio or click Render Local MP4.</div>
    </div>
  </section>

  <!-- Right: Live motion_spec.json & Safe-Zone Telemetry -->
  <section class="panel">
    <div class="panel-hdr">
      <span>Live motion_spec.json</span>
      <button id="btnValidate" style="padding:3px 8px; font-size:10px;">Validate Safe Zones</button>
    </div>
    <div class="panel-body">
      <pre id="specPreview">Loading workspace...</pre>
    </div>
  </section>
</main>

<script>
  let currentAspect = "16:9";
  let showSafeZones = true;
  let currentSpec = null;

  const logEl = document.getElementById("actionLog");
  const specEl = document.getElementById("specPreview");
  const videoEl = document.getElementById("videoPlayer");
  const sliderEl = document.getElementById("playheadSlider");
  const timeEl = document.getElementById("timeReadout");

  function setLog(msg) { logEl.textContent = msg; }

  async function loadSkills() {
    const res = await fetch("/api/skills");
    const data = await res.json();
    document.getElementById("skillCount").textContent = `${data.skills.length} skills`;
    const list = document.getElementById("skillsList");
    list.innerHTML = "";
    data.skills.forEach((s) => {
      const div = document.createElement("div");
      div.className = "skill-item";
      div.innerHTML = `
        <div class="skill-name">${s.name}</div>
        <div class="skill-desc">${s.description}</div>
        <div class="pill-row">${(s.presets || []).map(p => `<span class="pill">${p}</span>`).join("")}</div>
      `;
      div.onclick = async () => {
        document.querySelectorAll(".skill-item").forEach(el => el.classList.remove("selected"));
        div.classList.add("selected");
        const r = await fetch(`/api/skills/${encodeURIComponent(s.slug)}`);
        const d = await r.json();
        document.getElementById("skillDetail").innerHTML = `<pre>${(d.markdown || "").slice(0, 900)}</pre>`;
      };
      list.appendChild(div);
    });
  }

  function updateSafeOverlays() {
    const o9 = document.getElementById("safeOverlay9");
    const o16 = document.getElementById("safeOverlay16");
    o9.classList.toggle("visible", showSafeZones && currentAspect === "9:16");
    o16.classList.toggle("visible", showSafeZones && currentAspect === "16:9");
    document.getElementById("btnSafeToggle").classList.toggle("active", showSafeZones);
  }

  function renderTracks(spec) {
    const container = document.getElementById("tracksContainer");
    container.innerHTML = "";
    if (!spec || !spec.canvas) return;
    const dur = Math.max(0.5, Number(spec.canvas.duration_s || 6.0));
    const pct = (t) => `${Math.max(0, Math.min(100, (t / dur) * 100)).toFixed(2)}%`;

    const lanes = [
      {
        label: "V1 A-Roll", cls: "clip-v1",
        items: (spec.cuts || []).map(c => ({ start: c.timeline_start, end: c.timeline_end, name: c.id }))
      },
      {
        label: "V2 B-Roll", cls: "clip-v2",
        items: [{ start: dur * 0.34, end: Math.min(dur, dur * 0.62), name: "Proof Cutaway Slot" }]
      },
      {
        label: "V3 Motion GFX", cls: "clip-v3",
        items: (spec.overlays || []).filter(o => o.type !== "sfx_cue").map(o => ({ start: o.start, end: o.end, name: o.type }))
      },
      {
        label: "A1 Dialogue", cls: "clip-a1",
        items: (spec.cuts || []).map(c => ({ start: c.timeline_start, end: c.timeline_end, name: "-14 LUFS Speech" }))
      },
      {
        label: "A2 Music", cls: "clip-a2",
        items: spec.music_path ? [{ start: 0, end: dur, name: "Sidechain Ducked (-18 dB)" }] : []
      }
    ];

    lanes.forEach((lane) => {
      const row = document.createElement("div");
      row.className = "track-row";
      const laneHtml = lane.items.map(it => {
        const left = (it.start / dur) * 100;
        const width = Math.max(4, ((it.end - it.start) / dur) * 100);
        return `<div class="clip-block ${lane.cls}" style="left:${left.toFixed(2)}%;width:${width.toFixed(2)}%;" title="${it.name} (${it.start}s - ${it.end}s)">${it.name}</div>`;
      }).join("");
      row.innerHTML = `
        <div class="track-label">${lane.label}</div>
        <div class="track-lane">${laneHtml}<div class="playhead" style="left:0%;"></div></div>
      `;
      container.appendChild(row);
    });
    timeEl.textContent = `0.00s / ${dur.toFixed(2)}s`;
  }

  async function refreshWorkspace() {
    const tag = currentAspect.replace(":", "x");
    const res = await fetch(`/api/workspace?aspect=${encodeURIComponent(currentAspect)}`);
    const data = await res.json();
    currentSpec = data.motion_spec;

    const frame = document.getElementById("canvasFrame");
    frame.className = `canvas-frame aspect-${tag}`;
    document.getElementById("stageLabel").textContent =
      currentAspect === "16:9"
        ? "Preview Stage · 16:9 YouTube (1920×1080)"
        : "Preview Stage · 9:16 Instagram Reels (1080×1920)";
    document.getElementById("btnAspect16").classList.toggle("active", currentAspect === "16:9");
    document.getElementById("btnAspect9").classList.toggle("active", currentAspect === "9:16");
    updateSafeOverlays();

    if (currentSpec) {
      specEl.textContent = JSON.stringify(currentSpec, null, 2);
      renderTracks(currentSpec);
    } else {
      specEl.textContent = "No motion_spec found yet. Click 'Plan Sample Edit' to generate.";
    }

    const badge = document.getElementById("safeBadge");
    if (data.safe_zone && data.safe_zone.passed) {
      badge.textContent = `Safe Zones (${currentAspect}): PASS`;
      badge.className = "badge green";
    } else if (data.safe_zone) {
      badge.textContent = `Safe Zones (${currentAspect}): ${data.safe_zone.violation_count} VIOLATIONS`;
      badge.className = "badge";
    }

    if (data.video_url) {
      videoEl.src = `${data.video_url}?t=${Date.now()}`;
    } else {
      videoEl.removeAttribute("src");
      videoEl.load();
    }
  }

  sliderEl.addEventListener("input", () => {
    const dur = currentSpec ? Number(currentSpec.canvas.duration_s || 6.0) : 6.0;
    const ratio = Number(sliderEl.value) / 1000;
    const t = ratio * dur;
    timeEl.textContent = `${t.toFixed(2)}s / ${dur.toFixed(2)}s`;
    document.querySelectorAll(".playhead").forEach(ph => { ph.style.left = `${(ratio * 100).toFixed(2)}%`; });
    if (videoEl.readyState >= 1) { videoEl.currentTime = Math.min(videoEl.duration || dur, t); }
  });

  videoEl.addEventListener("timeupdate", () => {
    const dur = currentSpec ? Number(currentSpec.canvas.duration_s || 6.0) : (videoEl.duration || 6.0);
    const ratio = Math.min(1, videoEl.currentTime / Math.max(0.1, dur));
    sliderEl.value = String(Math.round(ratio * 1000));
    timeEl.textContent = `${videoEl.currentTime.toFixed(2)}s / ${dur.toFixed(2)}s`;
    document.querySelectorAll(".playhead").forEach(ph => { ph.style.left = `${(ratio * 100).toFixed(2)}%`; });
  });

  document.getElementById("btnAspect16").onclick = () => { currentAspect = "16:9"; refreshWorkspace(); };
  document.getElementById("btnAspect9").onclick = () => { currentAspect = "9:16"; refreshWorkspace(); };
  document.getElementById("btnSafeToggle").onclick = () => { showSafeZones = !showSafeZones; updateSafeOverlays(); };

  document.getElementById("btnPlan").onclick = async () => {
    setLog("Generating sample A-roll, detecting silences, and planning OTIO + motion_spec...");
    const preset = document.getElementById("captionPreset").value;
    const res = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ caption_preset: preset })
    });
    const out = await res.json();
    setLog(out.summary || JSON.stringify(out));
    await refreshWorkspace();
  };

  document.getElementById("btnValidate").onclick = async () => {
    const res = await fetch("/api/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ aspect: currentAspect })
    });
    const out = await res.json();
    setLog(out.summary || JSON.stringify(out));
    await refreshWorkspace();
  };

  document.getElementById("btnAdobe").onclick = async () => {
    setLog("Exporting Adobe Premiere Pro FCP7 XML + After Effects ExtendScript JSX...");
    const res = await fetch("/api/export-adobe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ aspect: currentAspect })
    });
    const out = await res.json();
    setLog(`${out.summary} | XML: ${out.metrics?.premiere_xml || ""}`);
  };

  document.getElementById("btnRender").onclick = async () => {
    setLog(`Rendering ${currentAspect} MP4 locally via FFmpeg/NVENC...`);
    const res = await fetch("/api/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ aspect: currentAspect })
    });
    const out = await res.json();
    setLog(out.summary || JSON.stringify(out));
    await refreshWorkspace();
  };

  loadSkills();
  refreshWorkspace();
</script>
</body>
</html>
"""


def dispatch_request(
    method: str,
    raw_path: str,
    workspace_dir: Path,
    body: dict[str, Any] | None = None,
) -> tuple[int, str, bytes]:
    """Route a Studio Web Editor HTTP request without requiring a live socket.

    Returns ``(status_code, content_type, response_bytes)``.
    """
    parsed = urlparse(raw_path)
    path = parsed.path

    def _json_resp(payload: dict[str, Any], status: int = int(HTTPStatus.OK)) -> tuple[int, str, bytes]:
        return status, "application/json; charset=utf-8", json.dumps(payload, indent=2).encode("utf-8")

    if method == "GET":
        if path in ("/", "/index.html"):
            return int(HTTPStatus.OK), "text/html; charset=utf-8", STUDIO_HTML.encode("utf-8")

        if path == "/api/status":
            return _json_resp(get_status(mode="sim").to_dict())

        if path == "/api/skills":
            skills = [s.to_dict() for s in discover_skills()]
            return _json_resp({"skills": skills})

        if path.startswith("/api/skills/"):
            slug = path.split("/api/skills/", 1)[1].strip("/")
            skill = get_skill(slug)
            if not skill:
                return _json_resp({"error": f"Skill '{slug}' not found"}, status=int(HTTPStatus.NOT_FOUND))
            return _json_resp(skill)

        if path == "/api/workspace":
            aspect = "9:16" if "9%3A16" in parsed.query or "9:16" in parsed.query else "16:9"
            tag = aspect.replace(":", "x")
            spec_file = workspace_dir / f"motion_spec_{tag}.json"
            otio_file = workspace_dir / f"timeline_{tag}.otio.json"
            mp4_file = workspace_dir / "renders" / f"framecraft_{tag}.mp4"

            spec = json.loads(spec_file.read_text(encoding="utf-8")) if spec_file.exists() else None
            otio = json.loads(otio_file.read_text(encoding="utf-8")) if otio_file.exists() else None
            sz = validate_safe_zones_result(spec_file).metrics if spec_file.exists() else None
            return _json_resp(
                {
                    "workspace": str(workspace_dir),
                    "aspect": aspect,
                    "motion_spec": spec,
                    "timeline_otio": otio,
                    "safe_zone": sz,
                    "video_url": f"/media/renders/framecraft_{tag}.mp4" if mp4_file.exists() else None,
                }
            )

        if path == "/api/adobe/queue":
            queue_file = workspace_dir / "adobe" / "uxp_bridge_queue.json"
            if queue_file.exists():
                return _json_resp(json.loads(queue_file.read_text(encoding="utf-8")))
            return _json_resp({"schema_version": "framecraft.adobe_queue.v1", "jobs": []})

        if path.startswith("/media/"):
            rel = path[len("/media/") :]
            target = (workspace_dir / rel).resolve()
            if not str(target).startswith(str(workspace_dir.resolve())) or not target.exists():
                return _json_resp({"error": "Asset not found"}, status=int(HTTPStatus.NOT_FOUND))
            ctype, _ = mimetypes.guess_type(str(target))
            return int(HTTPStatus.OK), (ctype or "application/octet-stream"), target.read_bytes()

        return _json_resp({"error": "Not found"}, status=int(HTTPStatus.NOT_FOUND))

    if method == "POST":
        payload = body or {}
        aspect = str(payload.get("aspect", "16:9"))
        tag = aspect.replace(":", "x")

        if path == "/api/plan":
            sample_mp4 = workspace_dir / "sample_aroll.mp4"
            if not sample_mp4.exists():
                generate_sample_result(output_dir=workspace_dir)
            res = plan_edit_result(
                input_path=sample_mp4,
                output_dir=workspace_dir,
                aspect="both",
                caption_preset=str(payload.get("caption_preset", "hormozi-bold")),
                color_preset=str(payload.get("color_preset", "obsidian-tech")),
            )
            return _json_resp(res.to_dict())

        if path == "/api/validate":
            spec_file = workspace_dir / f"motion_spec_{tag}.json"
            if not spec_file.exists():
                return _json_resp({"status": "error", "summary": "Plan edit first."}, status=int(HTTPStatus.BAD_REQUEST))
            res = validate_safe_zones_result(spec_file, auto_fix=bool(payload.get("auto_fix", False)))
            return _json_resp(res.to_dict())

        if path == "/api/export-adobe":
            spec_file = workspace_dir / f"motion_spec_{tag}.json"
            otio_file = workspace_dir / f"timeline_{tag}.otio.json"
            if not spec_file.exists() or not otio_file.exists():
                return _json_resp({"status": "error", "summary": "Plan edit first."}, status=int(HTTPStatus.BAD_REQUEST))
            res = export_adobe_result(
                timeline_path=otio_file,
                spec_path=spec_file,
                output_dir=workspace_dir / "adobe",
            )
            return _json_resp(res.to_dict())

        if path == "/api/render":
            spec_file = workspace_dir / f"motion_spec_{tag}.json"
            if not spec_file.exists():
                return _json_resp({"status": "error", "summary": "Plan edit first."}, status=int(HTTPStatus.BAD_REQUEST))
            res = render_result(
                spec_path=spec_file,
                backend="open",
                mode="sim",
                output_dir=workspace_dir / "renders",
            )
            return _json_resp(res.to_dict())

    return _json_resp({"error": "Not found"}, status=int(HTTPStatus.NOT_FOUND))


def _create_handler(workspace_dir: Path) -> type[BaseHTTPRequestHandler]:
    """Create a request handler class bound to a specific FrameCraft workspace directory."""

    class StudioHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            # Keep server stdout tidy during tests and CLI usage
            return

        def _write(self, status: int, content_type: str, data: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*")
            if content_type.startswith("video/"):
                self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            self.wfile.write(data)

        def _read_body_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length <= 0:
                return {}
            raw = self.rfile.read(length).decode("utf-8")
            return json.loads(raw) if raw.strip() else {}

        def do_GET(self) -> None:  # noqa: N802
            status, ctype, data = dispatch_request("GET", self.path, workspace_dir)
            self._write(status, ctype, data)

        def do_POST(self) -> None:  # noqa: N802
            body = self._read_body_json()
            status, ctype, data = dispatch_request("POST", self.path, workspace_dir, body=body)
            self._write(status, ctype, data)

    return StudioHandler


def create_studio_server(
    host: str = "0.0.0.0",
    port: int = 8090,
    workspace: Path | str = "outputs/demo",
) -> ThreadingHTTPServer:
    """Create a configured FrameCraft Studio ``ThreadingHTTPServer`` instance."""
    ws = Path(workspace).expanduser().resolve()
    ws.mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer((host, port), _create_handler(ws))


def run_studio_server(
    host: str = "0.0.0.0",
    port: int = 8090,
    workspace: Path | str = "outputs/demo",
) -> None:
    """Start the interactive Obsidian Studio Web UI and block until interrupted."""
    server = create_studio_server(host=host, port=port, workspace=workspace)
    print(
        json.dumps(
            {
                "project": "framecraft",
                "command": "serve",
                "status": "ok",
                "url": f"http://{host}:{port}",
                "workspace": str(Path(workspace).expanduser().resolve()),
            },
            indent=2,
        ),
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

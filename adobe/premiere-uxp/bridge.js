/* FrameCraft Premiere Pro UXP Local Bridge Controller */
const BRIDGE_URL = "http://127.0.0.1:8090/api/adobe/queue";
let latestQueue = null;

function setStatus(text) {
  const el = document.getElementById("bridgeStatus");
  if (el) el.textContent = text;
}

function renderLog(payload) {
  const el = document.getElementById("queueOutput");
  if (el) el.textContent = typeof payload === "string" ? payload : JSON.stringify(payload, null, 2);
}

async function pollQueue() {
  setStatus("Connecting to 127.0.0.1:8090...");
  try {
    const resp = await fetch(BRIDGE_URL);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    latestQueue = await resp.json();
    const count = (latestQueue.jobs || []).length;
    setStatus(`Connected (${count} staged job${count === 1 ? "" : "s"})`);
    renderLog(latestQueue);
  } catch (err) {
    setStatus("Bridge Offline");
    renderLog(`Start local server first:\n  pixi run serve\n\nError: ${err.message}`);
  }
}

async function importLatestXml() {
  if (!latestQueue || !(latestQueue.jobs || []).length) {
    await pollQueue();
  }
  const job = latestQueue && latestQueue.jobs && latestQueue.jobs[0];
  if (!job || !job.premiere_xml) {
    setStatus("No XML staged yet");
    return;
  }
  try {
    const ppro = require("premierepro");
    const project = await ppro.Project.getActiveProject();
    if (!project) {
      setStatus("Open a Premiere Project first");
      return;
    }
    await project.importFiles([job.premiere_xml], true, await project.getRootItem(), false);
    setStatus(`Imported ${job.sequence_name}`);
  } catch (err) {
    setStatus("Manual XML Import Fallback");
    renderLog(
      `Premiere UXP DOM unavailable in preview host.\nImport manually via File -> Import:\n${job.premiere_xml}\n\nDetails: ${err.message}`
    );
  }
}

async function applyMarkers() {
  if (!latestQueue || !(latestQueue.jobs || []).length) {
    await pollQueue();
  }
  const job = latestQueue && latestQueue.jobs && latestQueue.jobs[0];
  if (!job) {
    setStatus("No staged motion job");
    return;
  }
  setStatus(`Markers embedded in ${job.sequence_name}`);
  renderLog({
    action: "apply_markers",
    sequence: job.sequence_name,
    premiere_xml: job.premiere_xml,
    after_effects_jsx: job.after_effects_jsx,
  });
}

document.getElementById("btnPoll")?.addEventListener("click", pollQueue);
document.getElementById("btnImportXml")?.addEventListener("click", importLatestXml);
document.getElementById("btnApplyMarkers")?.addEventListener("click", applyMarkers);

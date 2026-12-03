from __future__ import annotations

import json
import streamlit.components.v1 as components

KATEX_HEAD = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.css" crossorigin="anonymous">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.js" crossorigin="anonymous"></script>
"""

SHARED_STYLES = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Lexend:wght@400;500&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');
  :root {
    --font-display: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    --font-body: 'Lexend', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    --bg: #ffffff;
    --panel: #fff7f2;
    --card-row: #fffaf7;
    --border: #ffe2cf;
    --soft-border: #f3e4da;
    --text: #333333;
    --muted: #666666;
    --brand: #f77e23;
    --brand-soft: #fff1e8;
    --accent: #f77e23;
    --formula-bg: #fff4ec;
    --formula-border: #f77e23;
    --unclear-bg: #fef3c7;
    --unclear-text: #92400e;
  }
  body.dark {
    --bg: #121212;
    --panel: #1c1c1c;
    --card-row: #181818;
    --border: #2e2e2e;
    --soft-border: #2b2b2b;
    --text: #f8fafc;
    --muted: #a3a3a3;
    --brand: #ff9442;
    --brand-soft: #2e1d12;
    --accent: #ff9442;
    --formula-bg: #261910;
    --formula-border: #f77e23;
    --unclear-bg: #451a03;
    --unclear-text: #fde68a;
  }
  /* Never set font-family on universal * so .katex & .katex * math fonts stay 100% untouched */
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 2px 2px 8px; background: transparent; color: var(--text);
    font-family: var(--font-body); font-weight: 400; line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }
  h1, h2, h3, h4, .toolbar, .badge, .btn, select, .gloss-pop-term, .gloss-pop-close, .ll-toast {
    font-family: var(--font-display);
  }
  code:not(.katex):not(.katex *) { font-family: var(--font-mono); font-weight: 500; }
  .card {
    background: var(--bg);
    border: 1.5px solid var(--border);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 12px 30px rgba(51, 51, 51, 0.06);
  }
  .toolbar {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between;
    padding: 12px 18px; background: var(--panel); border-bottom: 1px solid var(--border);
  }
  .win-dots { display: none; }
  .badge {
    display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px;
    border-radius: 999px; font-size: 11.5px; font-weight: 600;
  }
  .badge-ok { background: #ecfdf5; color: #166534; border: 1px solid #bbf7d0; }
  .badge-warn { background: #fef3c7; color: #92400e; border: 1px solid #fde68a; }
  .badge-err { background: #f77e23; color: #ffffff; }
  .badge-brand { background: #fff1e8; color: #d9620f; border: 1px solid #ffd9c6; font-family: var(--font-mono); font-size: 11px; }
  body.dark .badge-ok { background: #052e16; color: #86efac; border-color: #166534; }
  body.dark .badge-brand { background: #2e1d12; color: #ff9442; border-color: #6b3410; }
  .btn {
    min-height: 38px; min-width: 38px; padding: 6px 14px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text);
    font-family: var(--font-display); font-size: 12.5px; font-weight: 600; letter-spacing: -0.01em;
    cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
    gap: 6px; transition: all 0.14s ease;
  }
  .btn:hover { border-color: var(--brand); color: var(--brand); transform: translateY(-1px); }
  .btn-primary { background: #f77e23; color: #ffffff; border: none; box-shadow: 0 6px 14px rgba(247, 126, 35, 0.25); }
  .btn-primary:hover { background: #e36a12; color: #ffffff; }
  .btn-green { background: #f77e23; color: #ffffff; border: none; }
  .btn-amber { background: #fef3c7; color: #92400e; border-color: #fde68a; }
  .btn-red { background: #333333; color: #ffffff; border: none; }
  .stream {
    height: 410px; overflow-y: auto; padding: 18px; display: flex; flex-direction: column;
    gap: 12px; scroll-behavior: smooth; font-family: var(--font-body); line-height: 1.6;
  }
  .cap-item {
    padding: 15px 17px; border-radius: 14px; background: var(--card-row);
    border: 1px solid var(--soft-border); font-family: var(--font-body); line-height: 1.62; font-weight: 400;
  }
  .cap-meta {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 11px; font-weight: 500; color: var(--muted); margin-bottom: 6px; font-family: var(--font-mono);
  }
  body.dyslexia {
    --bg: #fdfaf3;
    --panel: #f7efe0;
    --card-row: #fffdf7;
  }
  body.dark.dyslexia {
    --bg: #141820;
    --panel: #1c222d;
    --card-row: #181e28;
  }
  body.dyslexia .stream {
    letter-spacing: 0.045em;
    word-spacing: 0.14em;
  }
  body.dyslexia .cap-item {
    line-height: 1.95;
  }
  .glossary-chip {
    display: inline; padding: 2px 8px; border-radius: 7px;
    background: var(--brand-soft); border-bottom: 2px solid var(--brand); font-weight: 600;
    color: var(--brand); cursor: pointer; transition: background 0.14s ease, transform 0.12s ease;
  }
  .glossary-chip:hover { filter: brightness(0.96); }
  .formula-chip {
    display: inline-flex; flex-wrap: wrap; align-items: center; gap: 7px;
    padding: 4px 11px; margin: 3px 4px; border-radius: 10px;
    background: var(--formula-bg); border: 1.5px solid var(--formula-border);
    vertical-align: middle; cursor: pointer; transition: transform 0.12s ease, box-shadow 0.14s ease;
  }
  .formula-chip:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(247, 126, 35, 0.2); }
  .ll-toast {
    position: fixed; right: 16px; bottom: 16px; z-index: 99;
    padding: 8px 14px; border-radius: 10px; background: #222226; color: #ffffff;
    font-size: 12px; font-weight: 600; box-shadow: 0 8px 22px rgba(0, 0, 0, 0.24);
    opacity: 0; pointer-events: none; transform: translateY(8px);
    transition: opacity 0.18s ease, transform 0.18s ease;
  }
  .ll-toast.show { opacity: 1; transform: translateY(0); }
  .gloss-pop {
    display: none; padding: 11px 16px; background: var(--panel);
    border-top: 1.5px solid var(--brand); color: var(--text);
    font-size: 13px; line-height: 1.55;
    align-items: flex-start; justify-content: space-between; gap: 12px;
  }
  .gloss-pop.show { display: flex; }
  .gloss-pop-term { font-weight: 700; color: var(--brand); margin-bottom: 2px; font-size: 13.5px; }
  .gloss-pop-close {
    border: 1px solid var(--border); background: var(--bg); color: var(--muted);
    border-radius: 8px; padding: 3px 9px; font-size: 11.5px; font-weight: 600; cursor: pointer; flex-shrink: 0;
  }
  .formula-orig { font-size: 0.78em; font-style: italic; color: var(--muted); }
  .auto-tag {
    font-family: var(--font-mono);
    font-size: 0.65em; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em;
    padding: 2px 8px; border-radius: 999px; background: #f77e23; color: #ffffff;
  }
  .unclear-tag {
    display: inline-block; padding: 2px 8px; border-radius: 7px;
    background: var(--unclear-bg); color: var(--unclear-text);
    font-family: var(--font-mono); font-weight: 600; font-size: 0.82em;
  }
  .meter-wrap {
    height: 10px; border-radius: 999px; background: var(--panel); border: 1px solid var(--border); overflow: hidden; margin-top: 6px;
  }
  .meter-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #ff9642, #f77e23); transition: width 80ms; }
  .interim-box {
    padding: 12px 15px; border-radius: 14px; border: 1.5px dashed var(--brand);
    font-style: italic; color: var(--muted); background: var(--panel);
  }
  select, input[type="text"] {
    min-height: 40px; padding: 8px 14px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 13px; font-weight: 500;
  }
</style>
"""

SHARED_RENDER_JS = """
function escHtml(s) {
  return String(s || '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

function renderLatex(latex) {
  try {
    if (window.katex) {
      return window.katex.renderToString(latex, { throwOnError: false, strict: 'ignore' });
    }
  } catch (e) {}
  return '<code>' + escHtml(latex) + '</code>';
}

function renderSegmentsHtml(cap, autoLabel) {
  const segs = Array.isArray(cap.segments) && cap.segments.length
    ? cap.segments
    : [{ type: 'text', text: cap.processed_text || cap.raw_text || '' }];
  return segs.map(seg => {
    if (seg.type === 'text') return escHtml(seg.text);
    if (seg.type === 'glossary') {
      const term = seg.matched_term || seg.text || '';
      const tip = seg.was_corrected ? ' title="Matched from: ' + escHtml(seg.original) + ' (click for info)"' : ' title="Click for quick explanation"';
      return '<span class="glossary-chip" role="button" tabindex="0" data-term="' + escHtml(term) + '"' + tip + '>' + escHtml(term) + '</span>';
    }
    if (seg.type === 'unclear') {
      return '<span class="unclear-tag">[unclear]</span>';
    }
    if (seg.type === 'formula') {
      return '<span class="formula-chip" role="button" tabindex="0" data-latex="' + escHtml(seg.latex) + '" title="Click to copy LaTeX">'
        + '<span class="formula-orig">&ldquo;' + escHtml(seg.original_text) + '&rdquo;</span>'
        + '<span>&rarr;</span>'
        + '<span>' + renderLatex(seg.latex) + '</span>'
        + '<span class="auto-tag">' + escHtml(autoLabel) + '</span>'
        + '</span>';
    }
    return escHtml(seg.text || '');
  }).join('');
}

let __toastTimer = null;
function showMiniToast(msg) {
  let el = document.getElementById('llToast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'llToast';
    el.className = 'll-toast';
    document.body.appendChild(el);
  }
  el.textContent = msg;
  el.classList.add('show');
  if (__toastTimer) clearTimeout(__toastTimer);
  __toastTimer = setTimeout(() => el.classList.remove('show'), 1850);
}

async function copyTextSafe(txt) {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(txt);
      return true;
    }
  } catch (e) {}
  try {
    const ta = document.createElement('textarea');
    ta.value = txt;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    return true;
  } catch (e) { return false; }
}

function bindInteractiveChips(containerEl, defsMap, isId, popEl) {
  if (!containerEl) return;
  containerEl.addEventListener('click', async (ev) => {
    const fChip = ev.target.closest('.formula-chip');
    if (fChip) {
      const latex = fChip.getAttribute('data-latex') || '';
      if (latex) {
        await copyTextSafe(latex);
        showMiniToast(isId ? 'LaTeX disalin: ' + latex : 'LaTeX copied: ' + latex);
      }
      return;
    }
    const gChip = ev.target.closest('.glossary-chip');
    if (gChip && popEl) {
      const term = gChip.getAttribute('data-term') || '';
      const defn = (defsMap && defsMap[term.toLowerCase()]) || (
        isId
          ? 'Istilah glosarium mata kuliah yang ditandai otomatis pada sesi ini.'
          : 'Course glossary term highlighted automatically in this session.'
      );
      popEl.querySelector('.gloss-pop-term').textContent = term;
      popEl.querySelector('.gloss-pop-desc').textContent = defn;
      popEl.classList.add('show');
    }
  });
}

function initStudentWakeLock(badgeEl, isId) {
  let lock = null;
  async function req() {
    if (!('wakeLock' in navigator)) return;
    try {
      lock = await navigator.wakeLock.request('screen');
      if (badgeEl) {
        badgeEl.style.display = 'inline-flex';
        badgeEl.textContent = isId ? 'Layar Aktif' : 'Awake';
      }
      lock.addEventListener('release', () => {
        if (badgeEl) badgeEl.style.display = 'none';
      });
    } catch (e) {}
  }
  req();
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') req();
  });
}

function fmtTime(tsMs) {
  try {
    return new Date(tsMs).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  } catch (e) { return ''; }
}
"""


def render_host_live_console(
    session: dict,
    ws_base_url: str,
    http_base_url: str,
    ui_lang: str = "id",
) -> None:
    """
    Mobile-first live Host console embedded in Streamlit.
    Streams either:
      - 16kHz PCM16 audio frames over WebSockets to FastAPI -> Faster-Whisper + Silero VAD
      - Fast browser Web Speech text frames -> FastAPI -> Gemini Flash + Math Engine
      - Built-in Mock Lecture Simulator or manual test input
    """
    is_id = ui_lang == "id"
    cfg = {
        "sessionId": session["id"],
        "language": session["language"],
        "wsUrl": f"{ws_base_url}/ws/host/{session['id']}",
        "httpUrl": http_base_url,
        "autoLabel": "otomatis" if is_id else "automatic",
        "isId": is_id,
    }

    html = f"""<!doctype html>
<html><head><meta charset="utf-8">{KATEX_HEAD}{SHARED_STYLES}</head>
<body>
<div class="card">
  <div class="toolbar">
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
      <span id="connBadge" class="badge badge-warn">Menghubungkan...</span>
      <span id="statusBadge" class="badge badge-ok">{session['status'].upper()}</span>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <select id="engineSelect" aria-label="STT Engine">
        <option value="whisper_ws">{'Faster-Whisper + Silero VAD (Backend WS)' if is_id else 'Faster-Whisper + Silero VAD (Backend WS)'}</option>
        <option value="webspeech">{'Web Speech Cepat -> Gemini Backend' if is_id else 'Fast Web Speech -> Gemini Backend'}</option>
        <option value="mock">{'Simulasi Kuliah (Mock)' if is_id else 'Lecture Simulator (Mock)'}</option>
      </select>
      <select id="micSelect" aria-label="Microphone">
        <option value="">{'Mikrofon Bawaan' if is_id else 'Default Microphone'}</option>
      </select>
    </div>
  </div>

  <div style="padding:12px 14px;border-bottom:1px solid var(--border);background:var(--panel);">
    <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
      <button id="btnStart" class="btn btn-green" type="button">{'Mulai Transkripsi' if is_id else 'Start Captioning'}</button>
      <button id="btnPause" class="btn btn-amber" type="button" style="display:none;">{'Jeda' if is_id else 'Pause'}</button>
      <button id="btnResume" class="btn btn-green" type="button" style="display:none;">{'Lanjutkan' if is_id else 'Resume'}</button>
      <button id="btnDemoOne" class="btn" type="button">{'Kirim 1 Baris Demo' if is_id else 'Send 1 Demo Line'}</button>
      <button id="btnEnd" class="btn btn-red" type="button">{'Akhiri Sesi' if is_id else 'End Session'}</button>
    </div>
    <div style="margin-top:10px;display:flex;align-items:center;gap:10px;font-size:12px;color:var(--muted);">
      <span>{'Level Input Suara' if is_id else 'Input Level'}</span>
      <span id="levelPct" style="font-family:var(--font-mono);font-weight:600;">0%</span>
    </div>
    <div class="meter-wrap"><div id="meterFill" class="meter-fill"></div></div>
    <div id="errBox" style="display:none;margin-top:8px;padding:8px 12px;border-radius:10px;background:#ffe4e6;color:#881337;font-size:12px;font-weight:700;"></div>
  </div>

  <div id="stream" class="stream" aria-live="polite">
    <div id="emptyMsg" style="margin:auto;color:var(--muted);text-align:center;font-size:14px;">
      {'Tekan Mulai Transkripsi, kirim 1 baris demo, atau ketik kalimat uji di bawah.' if is_id else 'Press Start Captioning, send a demo line, or type a test utterance below.'}
    </div>
  </div>

  <form id="manualForm" style="display:flex;gap:8px;padding:12px 14px;border-top:1px solid var(--border);background:var(--panel);">
    <input id="manualInput" type="text" style="flex:1;"
      placeholder="{'Ketik kalimat uji (mis: integral dari nol sampai satu x kuadrat dx)...' if is_id else 'Type a test sentence (e.g. integral from zero to one of x squared dx)...'}" />
    <button class="btn btn-primary" type="submit">{'Kirim Uji' if is_id else 'Send Test'}</button>
  </form>
</div>

<script>
{SHARED_RENDER_JS}
const CFG = {json.dumps(cfg)};
const DEMO_LINES = CFG.isId ? [
  "Selamat pagi, hari ini kita bahas Integral Riemann dan Konvergensi deret.",
  "Perhatikan fungsi sederhana x kuadrat dan hitung integral dari nol sampai satu x kuadrat dx.",
  "Pada metode eiginvalue kita menjumpai akar dari x tambah satu sebelum Transformasi Fourier.",
  "Cek bagian papan sebelah kiri [unclear] lalu evaluasi limit x menuju nol dari sin x per x."
] : [
  "Good morning everyone, today we study Riemann Integral and Convergence.",
  "Consider x squared and evaluate the integral from zero to one of x squared dx.",
  "In eiginvalue decomposition we encounter square root of x plus one before Fourier Transform.",
  "Check the corner of the board [unclear] then compute limit as x approaches zero of sin x over x."
];

let ws = null;
let demoIdx = 0;
let captions = [];
let interimText = '';
let running = false;
let paused = false;
let mediaStream = null;
let audioCtx = null;
let procNode = null;
let recognition = null;
let mockTimer = null;

const connBadge = document.getElementById('connBadge');
const statusBadge = document.getElementById('statusBadge');
const streamEl = document.getElementById('stream');
const meterFill = document.getElementById('meterFill');
const levelPct = document.getElementById('levelPct');
const errBox = document.getElementById('errBox');
const micSelect = document.getElementById('micSelect');
const engineSelect = document.getElementById('engineSelect');

function showError(msg) {{
  if (!msg) {{ errBox.style.display = 'none'; return; }}
  errBox.textContent = msg;
  errBox.style.display = 'block';
}}

function setMeter(pct) {{
  const v = Math.max(0, Math.min(100, Math.round(pct)));
  meterFill.style.width = v + '%';
  levelPct.textContent = v + '%';
}}

async function refreshMics() {{
  if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) return;
  try {{
    const devs = await navigator.mediaDevices.enumerateDevices();
    const inputs = devs.filter(d => d.kind === 'audioinput');
    const prev = micSelect.value;
    micSelect.innerHTML = '<option value="">' + (CFG.isId ? 'Mikrofon Bawaan' : 'Default Microphone') + '</option>';
    inputs.forEach((d, idx) => {{
      const opt = document.createElement('option');
      opt.value = d.deviceId;
      opt.textContent = d.label || ('Microphone ' + (idx + 1));
      micSelect.appendChild(opt);
    }});
    if (prev) micSelect.value = prev;
  }} catch (e) {{}}
}}
refreshMics();

function renderStream() {{
  if (!captions.length && !interimText) {{
    streamEl.innerHTML = '<div style="margin:auto;color:var(--muted);text-align:center;font-size:14px;">'
      + (CFG.isId ? 'Belum ada transkrip. Mulai berbicara atau kirim baris uji.' : 'No captions yet. Start speaking or send a test line.')
      + '</div>';
    return;
  }}
  let html = captions.map(cap =>
    '<div class="cap-item">'
    + '<div class="cap-meta"><span>#' + cap.seq + ' &middot; ' + escHtml(cap.refined_by || 'rules') + '</span><span>' + fmtTime(cap.timestamp_ms) + '</span></div>'
    + '<div>' + renderSegmentsHtml(cap, CFG.autoLabel) + '</div>'
    + '</div>'
  ).join('');
  if (interimText) {{
    html += '<div class="interim-box">' + escHtml(interimText) + '</div>';
  }}
  streamEl.innerHTML = html;
  streamEl.scrollTop = streamEl.scrollHeight;
}}

function connectWs() {{
  ws = new WebSocket(CFG.wsUrl);
  ws.onopen = () => {{
    connBadge.className = 'badge badge-ok';
    connBadge.textContent = CFG.isId ? 'WebSocket Terhubung' : 'WebSocket Connected';
  }};
  ws.onmessage = (ev) => {{
    if (ev.data === 'pong') return;
    try {{
      const msg = JSON.parse(ev.data);
      if (msg.type === 'snapshot') {{
        captions = msg.captions || [];
        if (msg.session) statusBadge.textContent = (msg.session.status || 'live').toUpperCase();
        renderStream();
      }} else if (msg.type === 'caption' && msg.caption) {{
        const idx = captions.findIndex(c => c.seq === msg.caption.seq);
        if (idx >= 0) captions[idx] = msg.caption; else captions.push(msg.caption);
        interimText = '';
        renderStream();
      }} else if (msg.type === 'caption_deleted' && typeof msg.seq === 'number') {{
        captions = captions.filter(c => c.seq !== msg.seq);
        renderStream();
      }} else if (msg.type === 'interim') {{
        interimText = msg.text || '';
        renderStream();
      }} else if (msg.type === 'session_update' && msg.session) {{
        statusBadge.textContent = (msg.session.status || 'live').toUpperCase();
      }} else if (msg.type === 'stt_error') {{
        showError('Faster-Whisper: ' + msg.message);
      }}
    }} catch (e) {{}}
  }};
  ws.onclose = () => {{
    connBadge.className = 'badge badge-warn';
    connBadge.textContent = CFG.isId ? 'Menghubungkan ulang...' : 'Reconnecting...';
    setTimeout(connectWs, 2000);
  }};
}}
connectWs();
setInterval(() => {{ if (ws && ws.readyState === 1) ws.send('ping'); }}, 18000);

function downsampleToInt16(floatArr, inRate) {{
  const ratio = inRate / 16000;
  const outLen = Math.max(1, Math.round(floatArr.length / ratio));
  const out = new Int16Array(outLen);
  for (let i = 0; i < outLen; i++) {{
    const s = Math.max(-1, Math.min(1, floatArr[Math.min(floatArr.length - 1, Math.round(i * ratio))]));
    out[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
  }}
  return out;
}}

function stopCapture() {{
  running = false;
  if (mockTimer) {{ clearInterval(mockTimer); mockTimer = null; }}
  if (recognition) {{ try {{ recognition.onend = null; recognition.abort(); }} catch (e) {{}} recognition = null; }}
  if (procNode) {{ procNode.disconnect(); procNode = null; }}
  if (audioCtx) {{ audioCtx.close().catch(() => {{}}); audioCtx = null; }}
  if (mediaStream) {{ mediaStream.getTracks().forEach(t => t.stop()); mediaStream = null; }}
  setMeter(0);
}}

async function startWhisperWsMic() {{
  showError('');
  const devId = micSelect.value;
  mediaStream = await navigator.mediaDevices.getUserMedia({{
    audio: devId ? {{ deviceId: {{ exact: devId }} }} : true, video: false
  }});
  await refreshMics();
  const AC = window.AudioContext || window.webkitAudioContext;
  audioCtx = new AC();
  const src = audioCtx.createMediaStreamSource(mediaStream);
  procNode = audioCtx.createScriptProcessor(4096, 1, 1);
  let chunks = [];
  let collected = 0;
  let peakRms = 0;
  const targetSamples = Math.round(audioCtx.sampleRate * 4.5);

  procNode.onaudioprocess = (ev) => {{
    if (!running || paused) return;
    const data = ev.inputBuffer.getChannelData(0);
    let sq = 0;
    for (let i = 0; i < data.length; i++) sq += data[i] * data[i];
    const rms = Math.sqrt(sq / data.length);
    if (rms > peakRms) peakRms = rms;
    setMeter(rms * 280);
    chunks.push(new Float32Array(data));
    collected += data.length;
    if (collected >= targetSamples) {{
      const merged = new Float32Array(collected);
      let off = 0;
      for (const c of chunks) {{ merged.set(c, off); off += c.length; }}
      chunks = []; collected = 0;
      const hadVoice = peakRms >= 0.012;
      peakRms = 0;
      if (hadVoice && ws && ws.readyState === 1) {{
        const pcm16 = downsampleToInt16(merged, audioCtx.sampleRate);
        ws.send(pcm16.buffer);
      }}
    }}
  }};
  src.connect(procNode);
  procNode.connect(audioCtx.destination);
}}

function startWebSpeech() {{
  showError('');
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {{
    showError(CFG.isId ? 'Web Speech tidak didukung browser ini. Pilih Faster-Whisper atau Mock.' : 'Web Speech unsupported here. Switch to Faster-Whisper or Mock.');
    return;
  }}
  const isMobile = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
  let pendingInterim = '';
  const launch = () => {{
    if (!running || paused) return;
    const rec = new SR();
    rec.lang = CFG.language;
    rec.continuous = !isMobile;
    rec.interimResults = true;
    rec.onresult = (ev) => {{
      let inter = '';
      for (let i = ev.resultIndex; i < ev.results.length; i++) {{
        const r = ev.results[i];
        const alt = r[0];
        if (!alt) continue;
        if (r.isFinal) {{
          pendingInterim = '';
          const txt = alt.transcript.trim();
          if (txt && ws && ws.readyState === 1) {{
            setMeter(70);
            ws.send(JSON.stringify({{ type: 'final', text: txt, confidence: alt.confidence || 0.92 }}));
            setTimeout(() => setMeter(18), 400);
          }}
        }} else {{
          inter += alt.transcript;
        }}
      }}
      if (inter.trim()) {{
        pendingInterim = inter.trim();
        setMeter(45);
        if (ws && ws.readyState === 1) ws.send(JSON.stringify({{ type: 'interim', text: pendingInterim }}));
      }}
    }};
    rec.onerror = (ev) => {{
      if (ev.error !== 'no-speech') showError('Web Speech (' + ev.error + ')');
    }};
    rec.onend = () => {{
      if (pendingInterim && ws && ws.readyState === 1) {{
        ws.send(JSON.stringify({{ type: 'final', text: pendingInterim, confidence: 0.85 }}));
        pendingInterim = '';
      }}
      if (running && !paused) setTimeout(launch, 250);
    }};
    recognition = rec;
    try {{ rec.start(); }} catch (e) {{}}
  }};
  launch();
}}

function startMock() {{
  showError('');
  const emit = () => {{
    if (!running || paused || !ws || ws.readyState !== 1) return;
    const line = DEMO_LINES[demoIdx % DEMO_LINES.length];
    demoIdx++;
    setMeter(58);
    ws.send(JSON.stringify({{ type: 'final', text: line, confidence: 0.94 }}));
    setTimeout(() => setMeter(15), 600);
  }};
  emit();
  mockTimer = setInterval(emit, 3500);
}}

const btnStart = document.getElementById('btnStart');
const btnPause = document.getElementById('btnPause');
const btnResume = document.getElementById('btnResume');

btnStart.onclick = async () => {{
  stopCapture();
  running = true; paused = false;
  btnStart.style.display = 'none';
  btnPause.style.display = 'inline-flex';
  btnResume.style.display = 'none';
  if (ws && ws.readyState === 1) ws.send(JSON.stringify({{ type: 'status', status: 'live' }}));
  const mode = engineSelect.value;
  try {{
    if (mode === 'whisper_ws') await startWhisperWsMic();
    else if (mode === 'webspeech') startWebSpeech();
    else startMock();
  }} catch (err) {{
    showError(String(err));
    stopCapture();
    btnStart.style.display = 'inline-flex';
    btnPause.style.display = 'none';
  }}
}};

btnPause.onclick = () => {{
  paused = true;
  btnPause.style.display = 'none';
  btnResume.style.display = 'inline-flex';
  if (recognition) {{ try {{ recognition.abort(); }} catch (e) {{}} }}
  setMeter(0);
  if (ws && ws.readyState === 1) ws.send(JSON.stringify({{ type: 'status', status: 'paused' }}));
}};

btnResume.onclick = () => {{
  paused = false;
  btnResume.style.display = 'none';
  btnPause.style.display = 'inline-flex';
  if (ws && ws.readyState === 1) ws.send(JSON.stringify({{ type: 'status', status: 'live' }}));
  if (engineSelect.value === 'webspeech') startWebSpeech();
}};

document.getElementById('btnDemoOne').onclick = () => {{
  const line = DEMO_LINES[demoIdx % DEMO_LINES.length];
  demoIdx++;
  if (ws && ws.readyState === 1) {{
    ws.send(JSON.stringify({{ type: 'final', text: line, confidence: 0.94 }}));
  }}
}};

document.getElementById('btnEnd').onclick = () => {{
  if (!confirm(CFG.isId ? 'Akhiri sesi kuliah ini?' : 'End this lecture session?')) return;
  stopCapture();
  btnStart.style.display = 'inline-flex';
  btnPause.style.display = 'none';
  btnResume.style.display = 'none';
  if (ws && ws.readyState === 1) ws.send(JSON.stringify({{ type: 'status', status: 'ended' }}));
}};

document.getElementById('manualForm').onsubmit = (e) => {{
  e.preventDefault();
  const inp = document.getElementById('manualInput');
  const txt = inp.value.trim();
  if (!txt || !ws || ws.readyState !== 1) return;
  ws.send(JSON.stringify({{ type: 'final', text: txt, confidence: 0.96 }}));
  inp.value = '';
}};
</script>
</body></html>
"""
    components.html(html, height=670, scrolling=False)


def render_student_live_console(
    session: dict,
    ws_base_url: str,
    http_base_url: str,
    student_id: str,
    ui_lang: str = "id",
    glossary_defs: dict[str, str] | None = None,
    force_dark: bool | None = None,
    tall_mode: bool = False,
) -> None:
    """
    High-contrast, zero-flicker mobile-first Student Caption Screen powered by
    FastAPI WebSockets + KaTeX, with Wake Lock, wide reading spacing, tap-to-copy LaTeX,
    tap-to-explain glossary popovers, and paused unread badge.
    """
    is_id = ui_lang == "id"
    stream_h = 620 if tall_mode else 460
    comp_h = 740 if tall_mode else 585
    cfg = {
        "sessionId": session["id"],
        "studentId": student_id,
        "wsUrl": f"{ws_base_url}/ws/student/{session['id']}?client_id={student_id}",
        "autoLabel": "otomatis" if is_id else "automatic",
        "isId": is_id,
        "courseTitle": session["course_title"],
        "topic": session["topic"],
        "glossaryDefs": glossary_defs or {},
        "forceDark": force_dark,
    }

    html = f"""<!doctype html>
<html><head><meta charset="utf-8">{KATEX_HEAD}{SHARED_STYLES}</head>
<body>
<div class="card">
  <div class="toolbar">
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
      <span id="liveBadge" class="badge badge-err">LIVE</span>
      <span id="connBadge" class="badge badge-warn">{'Menghubungkan...' if is_id else 'Connecting...'}</span>
      <span id="wakeBadge" class="badge badge-ok" style="display:none;">{'Layar Aktif' if is_id else 'Awake'}</span>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <button id="btnFontDec" class="btn" type="button" aria-label="Decrease font">A-</button>
      <span id="fontLabel" style="font-size:12px;font-weight:700;min-width:26px;text-align:center;color:var(--text);">M</span>
      <button id="btnFontInc" class="btn" type="button" aria-label="Increase font">A+</button>
      <button id="btnSpace" class="btn" type="button" title="Wide dyslexia-friendly spacing">{'Spasi Lebar' if is_id else 'Wide Spacing'}</button>
      <button id="btnScroll" class="btn" type="button">{'Jeda Gulir' if is_id else 'Pause Scroll'}</button>
      <button id="btnTheme" class="btn" type="button">{'Gelap' if is_id else 'Dark'}</button>
    </div>
  </div>

  <div id="lostBanner" style="display:none;padding:10px 14px;background:#ffe4e6;color:#881337;font-size:13px;font-weight:700;align-items:center;justify-content:space-between;gap:8px;">
    <span>{'Koneksi terputus — mencoba menghubungkan ulang...' if is_id else 'Connection lost — attempting to reconnect...'}</span>
    <button id="btnRetry" class="btn btn-red" type="button">{'Coba Lagi' if is_id else 'Retry'}</button>
  </div>

  <div id="endedPanel" style="display:none;padding:48px 24px;text-align:center;">
    <h2 style="margin:10px 0 6px;">{'Sesi Telah Berakhir' if is_id else 'Session Ended'}</h2>
    <p style="color:var(--muted);max-width:460px;margin:0 auto;font-size:14px;">
      {'Dosen telah mengakhiri sesi kuliah langsung ini. Buka tab Transkrip di atas untuk melihat Study Guide rapi, ringkasan Gemini, dan ekspor .docx / .pdf.' if is_id else 'The lecturer ended this live session. Switch to the Transcript tab above to view your Study Guide, Gemini summary, and .docx / .pdf exports.'}
    </p>
  </div>

  <div style="position:relative;">
    <div id="stream" class="stream" style="height:{stream_h}px;font-size:21px;" role="log" aria-live="polite"></div>
    <button id="jumpBtn" class="btn btn-primary" type="button"
      style="display:none;position:absolute;right:16px;bottom:16px;border-radius:999px;box-shadow:0 6px 18px rgba(0,0,0,0.2);">
      {'Ke teks terbaru' if is_id else 'Jump to latest'}
    </button>
  </div>

  <div id="glossPop" class="gloss-pop">
    <div>
      <div class="gloss-pop-term"></div>
      <div class="gloss-pop-desc"></div>
    </div>
    <button id="glossClose" class="gloss-pop-close" type="button">{'Tutup' if is_id else 'Close'}</button>
  </div>
</div>

<script>
{SHARED_RENDER_JS}
const CFG = {json.dumps(cfg)};
const SIZES = [
  {{ label: 'S', px: 17 }},
  {{ label: 'M', px: 21 }},
  {{ label: 'L', px: 26 }},
  {{ label: 'XL', px: 32 }}
];

let fontIdx = Number(localStorage.getItem('ll_py_font') || 1);
if (isNaN(fontIdx) || fontIdx < 0 || fontIdx >= SIZES.length) fontIdx = 1;
let dark = CFG.forceDark !== null ? Boolean(CFG.forceDark) : (localStorage.getItem('ll_py_dark') === '1');
let wideSpace = localStorage.getItem('ll_py_wide') === '1';
let autoScroll = true;
let unreadCount = 0;
let captions = [];
let interimText = '';
let ws = null;

const streamEl = document.getElementById('stream');
const connBadge = document.getElementById('connBadge');
const liveBadge = document.getElementById('liveBadge');
const wakeBadge = document.getElementById('wakeBadge');
const lostBanner = document.getElementById('lostBanner');
const endedPanel = document.getElementById('endedPanel');
const jumpBtn = document.getElementById('jumpBtn');
const btnScroll = document.getElementById('btnScroll');
const btnTheme = document.getElementById('btnTheme');
const btnSpace = document.getElementById('btnSpace');
const fontLabel = document.getElementById('fontLabel');
const glossPop = document.getElementById('glossPop');

document.getElementById('glossClose').onclick = () => glossPop.classList.remove('show');
bindInteractiveChips(streamEl, CFG.glossaryDefs || {{}}, CFG.isId, glossPop);
initStudentWakeLock(wakeBadge, CFG.isId);

function applyPrefs() {{
  document.body.classList.toggle('dark', dark);
  document.body.classList.toggle('dyslexia', wideSpace);
  btnTheme.textContent = dark
    ? (CFG.isId ? 'Terang' : 'Light')
    : (CFG.isId ? 'Gelap' : 'Dark');
  btnSpace.classList.toggle('btn-primary', wideSpace);
  streamEl.style.fontSize = SIZES[fontIdx].px + 'px';
  fontLabel.textContent = SIZES[fontIdx].label;
  localStorage.setItem('ll_py_font', String(fontIdx));
  localStorage.setItem('ll_py_dark', dark ? '1' : '0');
  localStorage.setItem('ll_py_wide', wideSpace ? '1' : '0');
}}
applyPrefs();

document.getElementById('btnFontDec').onclick = () => {{ if (fontIdx > 0) {{ fontIdx--; applyPrefs(); }} }};
document.getElementById('btnFontInc').onclick = () => {{ if (fontIdx < SIZES.length - 1) {{ fontIdx++; applyPrefs(); }} }};
btnTheme.onclick = () => {{ dark = !dark; applyPrefs(); }};
btnSpace.onclick = () => {{ wideSpace = !wideSpace; applyPrefs(); }};

function updateScrollUi() {{
  btnScroll.textContent = autoScroll
    ? (CFG.isId ? 'Jeda Gulir' : 'Pause Scroll')
    : (CFG.isId ? 'Lanjut Gulir' : 'Resume Scroll');
  if (autoScroll) {{
    unreadCount = 0;
    jumpBtn.style.display = 'none';
  }} else {{
    jumpBtn.textContent = unreadCount > 0
      ? (CFG.isId ? unreadCount + ' baris baru ↓' : unreadCount + ' new lines ↓')
      : (CFG.isId ? 'Ke teks terbaru ↓' : 'Jump to latest ↓');
    jumpBtn.style.display = 'inline-flex';
  }}
}}

btnScroll.onclick = () => {{
  autoScroll = !autoScroll;
  updateScrollUi();
  if (autoScroll) streamEl.scrollTop = streamEl.scrollHeight;
}};
jumpBtn.onclick = () => {{
  autoScroll = true;
  updateScrollUi();
  streamEl.scrollTop = streamEl.scrollHeight;
}};
streamEl.addEventListener('scroll', () => {{
  const dist = streamEl.scrollHeight - streamEl.scrollTop - streamEl.clientHeight;
  if (dist > 80 && autoScroll) {{ autoScroll = false; updateScrollUi(); }}
}});

function renderStream() {{
  if (!captions.length && !interimText) {{
    streamEl.innerHTML = '<div style="margin:auto;color:var(--muted);text-align:center;font-size:16px;">'
      + (CFG.isId ? 'Terhubung! Menunggu dosen mulai berbicara...' : 'Connected! Waiting for the lecturer to begin...')
      + '</div>';
    return;
  }}
  let html = '<div style="margin-top:auto;display:flex;flex-direction:column;gap:14px;">';
  html += captions.map(cap =>
    '<div class="cap-item">'
      + '<div class="cap-meta">'
      + '<span>#' + cap.seq + ' &middot; ' + fmtTime(cap.timestamp_ms) + '</span>'
      + '<span>' + escHtml(cap.refined_by || 'rules') + '</span>'
      + '</div>'
      + '<div>' + renderSegmentsHtml(cap, CFG.autoLabel) + '</div>'
      + '</div>'
  ).join('');
  if (interimText) {{
    html += '<div class="interim-box">' + escHtml(interimText) + '</div>';
  }}
  html += '</div>';
  streamEl.innerHTML = html;
  if (autoScroll) streamEl.scrollTop = streamEl.scrollHeight;
}}

function applySessionStatus(st) {{
  if (st === 'ended') {{
    liveBadge.className = 'badge badge-ok';
    liveBadge.textContent = CFG.isId ? 'SELESAI' : 'ENDED';
    streamEl.style.display = 'none';
    endedPanel.style.display = 'block';
  }} else if (st === 'paused') {{
    liveBadge.className = 'badge badge-warn';
    liveBadge.textContent = CFG.isId ? 'DIJEDA' : 'PAUSED';
    streamEl.style.display = 'flex';
    endedPanel.style.display = 'none';
  }} else {{
    liveBadge.className = 'badge badge-err';
    liveBadge.textContent = CFG.isId ? 'LANGSUNG' : 'LIVE';
    streamEl.style.display = 'flex';
    endedPanel.style.display = 'none';
  }}
}}

function connectWs() {{
  if (ws) {{ try {{ ws.close(); }} catch (e) {{}} }}
  ws = new WebSocket(CFG.wsUrl);
  ws.onopen = () => {{
    connBadge.className = 'badge badge-ok';
    connBadge.textContent = CFG.isId ? 'Terhubung' : 'Connected';
    lostBanner.style.display = 'none';
  }};
  ws.onmessage = (ev) => {{
    if (ev.data === 'pong') return;
    try {{
      const msg = JSON.parse(ev.data);
      if (msg.type === 'snapshot') {{
        captions = msg.captions || [];
        if (msg.session) applySessionStatus(msg.session.status);
        renderStream();
      }} else if (msg.type === 'caption' && msg.caption) {{
        const idx = captions.findIndex(c => c.seq === msg.caption.seq);
        if (idx >= 0) {{
          captions[idx] = msg.caption;
        }} else {{
          captions.push(msg.caption);
          if (!autoScroll) {{ unreadCount += 1; updateScrollUi(); }}
        }}
        interimText = '';
        renderStream();
      }} else if (msg.type === 'caption_deleted' && typeof msg.seq === 'number') {{
        captions = captions.filter(c => c.seq !== msg.seq);
        renderStream();
      }} else if (msg.type === 'interim') {{
        interimText = msg.text || '';
        renderStream();
      }} else if (msg.type === 'session_update' && msg.session) {{
        applySessionStatus(msg.session.status);
      }}
    }} catch (e) {{}}
  }};
  ws.onclose = () => {{
    connBadge.className = 'badge badge-err';
    connBadge.textContent = CFG.isId ? 'Terputus' : 'Disconnected';
    lostBanner.style.display = 'flex';
    setTimeout(connectWs, 2500);
  }};
}}
document.getElementById('btnRetry').onclick = connectWs;
connectWs();
setInterval(() => {{ if (ws && ws.readyState === 1) ws.send('ping'); }}, 18000);
</script>
</body></html>
"""
    components.html(html, height=comp_h, scrolling=False)


def render_katex_transcript_list(
    captions: list[dict],
    ui_lang: str = "id",
    student_mode: bool = False,
    glossary_defs: dict[str, str] | None = None,
    force_dark: bool | None = None,
    tall_mode: bool = False,
) -> None:
    """
    Renders transcript rows with KaTeX formulas (tap to copy LaTeX), interactive
    glossary highlights (tap for quick definition), and [unclear] pills.
    When `student_mode=True`, adds high-contrast Font Size (A-/A+), Wide Spacing,
    Light/Dark toggle, Screen Wake Lock, and auto-scroll.
    """
    auto_label = "otomatis" if ui_lang == "id" else "automatic"
    is_id = ui_lang == "id"
    payload = {
        "captions": captions,
        "autoLabel": auto_label,
        "studentMode": student_mode,
        "isId": is_id,
        "glossaryDefs": glossary_defs or {},
        "forceDark": force_dark,
    }
    base_h = 660 if (student_mode and tall_mode) else (535 if student_mode else max(250, min(640, 102 * max(1, len(captions)))))
    stream_h = (570 if tall_mode else 445) if student_mode else (base_h - 40)
    controls_html = (
        f"""
        <div class="toolbar">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="badge badge-brand">{len(captions)} {'baris teks' if is_id else 'caption lines'}</span>
            <span id="wakeBadge" class="badge badge-ok" style="display:none;">{'Layar Aktif' if is_id else 'Awake'}</span>
          </div>
          <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
            <button id="fDec" class="btn" type="button" aria-label="Decrease font">A-</button>
            <span id="fLbl" style="font-size:12px;font-weight:700;min-width:26px;text-align:center;color:var(--text);">M</span>
            <button id="fInc" class="btn" type="button" aria-label="Increase font">A+</button>
            <button id="sBtn" class="btn" type="button" aria-label="Wide spacing">{'Spasi Lebar' if is_id else 'Wide Spacing'}</button>
            <button id="tBtn" class="btn" type="button" aria-label="Toggle theme">{'Gelap' if is_id else 'Dark'}</button>
          </div>
        </div>
        """
        if student_mode
        else ""
    )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8">{KATEX_HEAD}{SHARED_STYLES}</head>
<body>
<div class="card">
  {controls_html}
  <div id="list" class="stream" style="height:{stream_h}px;"></div>
  <div id="glossPop" class="gloss-pop">
    <div>
      <div class="gloss-pop-term"></div>
      <div class="gloss-pop-desc"></div>
    </div>
    <button id="glossClose" class="gloss-pop-close" type="button">{'Tutup' if is_id else 'Close'}</button>
  </div>
</div>
<script>
{SHARED_RENDER_JS}
const DATA = {json.dumps(payload)};
const root = document.getElementById('list');
const glossPop = document.getElementById('glossPop');
const wakeBadge = document.getElementById('wakeBadge');

document.getElementById('glossClose').onclick = () => glossPop.classList.remove('show');
bindInteractiveChips(root, DATA.glossaryDefs || {{}}, DATA.isId, glossPop);
if (DATA.studentMode) initStudentWakeLock(wakeBadge, DATA.isId);

const SIZES = [
  {{ label: 'S', px: 16 }},
  {{ label: 'M', px: 20 }},
  {{ label: 'L', px: 25 }},
  {{ label: 'XL', px: 31 }}
];
let fIdx = Number(localStorage.getItem('ll_stu_font') || 1);
if (isNaN(fIdx) || fIdx < 0 || fIdx >= SIZES.length) fIdx = 1;
let dark = DATA.forceDark !== null ? Boolean(DATA.forceDark) : (localStorage.getItem('ll_stu_dark') === '1');
let wideSpace = localStorage.getItem('ll_stu_wide') === '1';

function applyVisuals() {{
  document.body.classList.toggle('dark', dark);
  document.body.classList.toggle('dyslexia', DATA.studentMode && wideSpace);
  if (!DATA.studentMode) {{
    root.style.fontSize = '15.5px';
    return;
  }}
  root.style.fontSize = SIZES[fIdx].px + 'px';
  const lbl = document.getElementById('fLbl');
  const tBtn = document.getElementById('tBtn');
  const sBtn = document.getElementById('sBtn');
  if (lbl) lbl.textContent = SIZES[fIdx].label;
  if (tBtn) tBtn.textContent = dark
    ? (DATA.isId ? 'Terang' : 'Light')
    : (DATA.isId ? 'Gelap' : 'Dark');
  if (sBtn) sBtn.classList.toggle('btn-primary', wideSpace);
  localStorage.setItem('ll_stu_font', String(fIdx));
  localStorage.setItem('ll_stu_dark', dark ? '1' : '0');
  localStorage.setItem('ll_stu_wide', wideSpace ? '1' : '0');
}}

if (DATA.studentMode) {{
  document.getElementById('fDec').onclick = () => {{ if (fIdx > 0) {{ fIdx--; applyVisuals(); }} }};
  document.getElementById('fInc').onclick = () => {{ if (fIdx < SIZES.length - 1) {{ fIdx++; applyVisuals(); }} }};
  document.getElementById('tBtn').onclick = () => {{ dark = !dark; applyVisuals(); }};
  document.getElementById('sBtn').onclick = () => {{ wideSpace = !wideSpace; applyVisuals(); }};
}}
applyVisuals();

root.innerHTML = '<div style="margin-top:auto;display:flex;flex-direction:column;gap:12px;">'
  + DATA.captions.map((cap, idx) => {{
      const newest = idx === DATA.captions.length - 1 ? 'border-color: var(--brand);' : '';
      return '<div class="cap-item" style="' + newest + '">'
        + '<div class="cap-meta"><span>#' + cap.seq + ' &middot; ' + fmtTime(cap.timestamp_ms) + '</span><span>' + escHtml(cap.refined_by || 'rules') + '</span></div>'
        + '<div>' + renderSegmentsHtml(cap, DATA.autoLabel) + '</div>'
        + '</div>';
    }}).join('')
  + '</div>';
root.scrollTop = root.scrollHeight;
</script>
</body></html>
"""
    components.html(html, height=base_h, scrolling=False)


def render_copy_button(
    text_to_copy: str,
    label: str,
    copied_label: str = "Copied!",
    key_id: str = "copy_btn",
) -> None:
    """Clean one-click clipboard button styled in the LectureLens EdTech theme."""
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700&display=swap');
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 0; background: transparent; }}
  button {{
    width: 100%; min-height: 44px; padding: 8px 14px; border-radius: 10px;
    border: 1px solid #ffe0cc; background: #ffffff; color: #f77e23;
    font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    font-size: 13px; font-weight: 600; letter-spacing: -0.01em; cursor: pointer;
    box-shadow: 0 6px 18px rgba(51, 51, 51, 0.06);
    transition: all 0.14s ease;
  }}
  button:hover {{ background: #fff7f2; border-color: #f77e23; }}
  button.done {{ background: #ecfdf5; border-color: #16a34a; color: #166534; }}
</style></head>
<body>
<button id="b_{key_id}" type="button">{label}</button>
<script>
const TXT = {json.dumps(text_to_copy)};
const btn = document.getElementById('b_{key_id}');
btn.onclick = async () => {{
  let ok = false;
  try {{
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      await navigator.clipboard.writeText(TXT);
      ok = true;
    }}
  }} catch (e) {{}}
  if (!ok) {{
    const ta = document.createElement('textarea');
    ta.value = TXT;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  }}
  btn.textContent = {json.dumps(copied_label)};
  btn.classList.add('done');
  setTimeout(() => {{
    btn.textContent = {json.dumps(label)};
    btn.classList.remove('done');
  }}, 1900);
}};
</script>
</body></html>"""
    components.html(html, height=48, scrolling=False)

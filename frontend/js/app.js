/**
 * NEXUS AI — Frontend Application Logic
 * Handles API calls, UI state, tabs, agent pipeline display,
 * history drawer, chat panel, and theme toggling.
 */

// ── Config ──────────────────────────────────────────────────────────────
const API_BASE = window.location.hostname === '127.0.0.1' || window.location.hostname === 'localhost'
  ? 'http://localhost:8000'
  : window.location.origin;  // Same-origin when deployed

// ── DOM refs ─────────────────────────────────────────────────────────────
const taskInput    = document.getElementById('taskInput');
const modelSelect  = document.getElementById('modelSelect');
const runBtn       = document.getElementById('runBtn');
const clearBtn     = document.getElementById('clearBtn');
const runBtnInner  = runBtn.querySelector('.run-btn-inner');
const runLoader    = runBtn.querySelector('.run-loader');
const resultsArea  = document.getElementById('resultsArea');
const finalOutput  = document.getElementById('finalOutput');
const researchOut  = document.getElementById('researchOutput');
const planOut      = document.getElementById('planOutput');
const executionOut = document.getElementById('executionOutput');
const logStream    = document.getElementById('logStream');
const sessionBadge = document.getElementById('sessionBadge');
const durationBadge= document.getElementById('durationBadge');
const copyBtn      = document.getElementById('copyBtn');
const errorBanner  = document.getElementById('errorBanner');
const errorMsg     = document.getElementById('errorMsg');
const statusDot    = document.getElementById('statusDot');
const statusText   = document.getElementById('statusText');

// Pipeline steps
const pipelineSteps = document.querySelectorAll('.pipeline-step');

// ── State ─────────────────────────────────────────────────────────────────
let currentResult = null;
let isRunning = false;

// ── Health check on load ──────────────────────────────────────────────────
async function checkHealth() {
  try {
    const resp = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(8000) });
    const data = await resp.json();
    if (data.ollama_reachable) {
      statusDot.className = 'status-dot online';
      statusText.textContent = 'Ollama Online';
    } else {
      statusDot.className = 'status-dot offline';
      statusText.textContent = 'Ollama Offline';
    }
  } catch {
    statusDot.className = 'status-dot offline';
    statusText.textContent = 'API Unreachable';
  }
}

// ── Load available models ─────────────────────────────────────────────────
async function loadModels() {
  try {
    const resp = await fetch(`${API_BASE}/models`, { signal: AbortSignal.timeout(5000) });
    const data = await resp.json();
    if (data.models && data.models.length > 0) {
      modelSelect.innerHTML = '';
      data.models.forEach(m => {
        const opt = document.createElement('option');
        opt.value = m;
        opt.textContent = m;
        modelSelect.appendChild(opt);
      });
    }
  } catch { /* keep defaults */ }
}

// ── Pipeline step state management ───────────────────────────────────────
const AGENT_ORDER = ['research_agent', 'planner_agent', 'execution_agent', 'reviewer_agent'];

function resetPipeline() {
  pipelineSteps.forEach(step => {
    step.classList.remove('active', 'done', 'error');
    step.querySelector('.pipeline-status').textContent = 'idle';
  });
}

function setStepActive(agentName) {
  pipelineSteps.forEach(step => {
    if (step.dataset.agent === agentName) {
      step.classList.add('active');
      step.querySelector('.pipeline-status').textContent = 'running…';
    }
  });
}

function setStepDone(agentName) {
  pipelineSteps.forEach(step => {
    if (step.dataset.agent === agentName) {
      step.classList.remove('active');
      step.classList.add('done');
      step.querySelector('.pipeline-status').textContent = 'done ✓';
    }
  });
}

function animatePipelineFromLogs(logs) {
  // Derive which agents ran from log entries
  const seen = new Set();
  logs.forEach(log => {
    const a = log.agent;
    if (AGENT_ORDER.includes(a) && !seen.has(a)) {
      seen.add(a);
      setStepDone(a);
    }
  });
}

// ── Run task ──────────────────────────────────────────────────────────────
runBtn.addEventListener('click', runTask);
taskInput.addEventListener('keydown', e => {
  if (e.ctrlKey && e.key === 'Enter') runTask();
});

async function runTask() {
  const task = taskInput.value.trim();
  if (!task) {
    showError('Please enter a task before running.');
    return;
  }
  if (isRunning) return;

  isRunning = true;
  setLoading(true);
  resetPipeline();
  hideError();
  resultsArea.classList.add('hidden');

  // Show agents activating one by one (optimistic UI)
  const pipelineSim = simulatePipeline();

  try {
    const resp = await fetch(`${API_BASE}/run-task`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task, model: modelSelect.value }),
    });

    clearInterval(pipelineSim);

    if (!resp.ok) {
      const err = await resp.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${resp.status}`);
    }

    const data = await resp.json();
    currentResult = data;
    renderResult(data);

  } catch (err) {
    clearInterval(pipelineSim);
    resetPipeline();
    showError(`Error: ${err.message}`);
  } finally {
    isRunning = false;
    setLoading(false);
  }
}

/** Sequentially activates pipeline steps during the wait so the UI looks alive. */
function simulatePipeline() {
  let idx = 0;
  const interval = setInterval(() => {
    if (idx < AGENT_ORDER.length) {
      if (idx > 0) setStepDone(AGENT_ORDER[idx - 1]);
      setStepActive(AGENT_ORDER[idx]);
      idx++;
    } else {
      clearInterval(interval);
    }
  }, 4000);
  return interval;
}

function setLoading(loading) {
  runBtn.disabled = loading;
  runBtnInner.classList.toggle('hidden', loading);
  runLoader.classList.toggle('hidden', !loading);
}

// ── Render result ─────────────────────────────────────────────────────────
function renderResult(data) {
  // Outputs
  finalOutput.textContent  = data.final_result     || '(no output)';
  researchOut.textContent  = data.agent_outputs?.research_agent  || '(not available)';
  planOut.textContent      = data.agent_outputs?.planner_agent   || '(not available)';
  executionOut.textContent = data.agent_outputs?.execution_agent || '(not available)';

  // Logs
  renderLogs(data.logs || []);

  // Meta
  sessionBadge.textContent  = `session ${data.session_id?.slice(0, 8)}…`;
  durationBadge.textContent = `⏱ ${data.duration}s`;

  // Pipeline
  animatePipelineFromLogs(data.logs || []);

  // Show result card
  resultsArea.classList.remove('hidden');
  activateTab('final');
  resultsArea.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderLogs(logs) {
  logStream.innerHTML = '';
  logs.forEach(log => {
    const entry = document.createElement('div');
    entry.className = `log-entry ${log.level || 'info'}`;

    const ts = new Date(log.timestamp * 1000);
    const time = ts.toLocaleTimeString('en-GB', { hour12: false });

    entry.innerHTML = `
      <span class="log-time">${time}</span>
      <span class="log-agent ${log.agent}">${log.agent}</span>
      <span class="log-msg">${escapeHtml(log.message)}</span>
    `;
    logStream.appendChild(entry);
  });
}

function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

// ── Tabs ──────────────────────────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => activateTab(tab.dataset.tab));
});

function activateTab(name) {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
  document.querySelectorAll('.tab-content').forEach(c => c.classList.toggle('active', c.id === `tab-${name}`));
}

// ── Copy result ───────────────────────────────────────────────────────────
copyBtn.addEventListener('click', () => {
  if (!currentResult) return;
  navigator.clipboard.writeText(currentResult.final_result || '').then(() => {
    copyBtn.textContent = '✓ Copied!';
    setTimeout(() => { copyBtn.textContent = '⎘ Copy result'; }, 2000);
  });
});

// ── Clear ─────────────────────────────────────────────────────────────────
clearBtn.addEventListener('click', () => {
  taskInput.value = '';
  resultsArea.classList.add('hidden');
  currentResult = null;
  resetPipeline();
  hideError();
});

// ── Error helpers ─────────────────────────────────────────────────────────
function showError(msg) {
  errorMsg.textContent = msg;
  errorBanner.classList.remove('hidden');
}
function hideError() {
  errorBanner.classList.add('hidden');
}

// ── Theme toggle ──────────────────────────────────────────────────────────
const themeBtn = document.getElementById('themeBtn');
let darkMode = true;
themeBtn.addEventListener('click', () => {
  darkMode = !darkMode;
  document.documentElement.setAttribute('data-theme', darkMode ? 'dark' : 'light');
});

// ── History drawer ────────────────────────────────────────────────────────
const historyBtn     = document.getElementById('historyBtn');
const historyDrawer  = document.getElementById('historyDrawer');
const closeDrawer    = document.getElementById('closeDrawer');
const drawerOverlay  = document.getElementById('drawerOverlay');
const historyList    = document.getElementById('historyList');

historyBtn.addEventListener('click', openHistory);
closeDrawer.addEventListener('click', closeHistoryDrawer);
drawerOverlay.addEventListener('click', closeHistoryDrawer);

function openHistory() {
  historyDrawer.classList.add('open');
  drawerOverlay.classList.remove('hidden');
  loadHistory();
}
function closeHistoryDrawer() {
  historyDrawer.classList.remove('open');
  drawerOverlay.classList.add('hidden');
}

async function loadHistory() {
  historyList.innerHTML = '<p class="empty-msg">Loading…</p>';
  try {
    const resp = await fetch(`${API_BASE}/sessions`);
    const data = await resp.json();
    const sessions = data.sessions || [];
    if (!sessions.length) {
      historyList.innerHTML = '<p class="empty-msg">No past sessions found.</p>';
      return;
    }
    historyList.innerHTML = '';
    sessions.forEach(s => {
      const item = document.createElement('div');
      item.className = 'history-item';
      const date = new Date(s.created_at * 1000).toLocaleString();
      item.innerHTML = `
        <div class="history-task">${escapeHtml(s.task)}</div>
        <div class="history-meta">${date} · ${s.agents_completed.join(', ') || 'incomplete'}</div>
      `;
      item.addEventListener('click', () => loadSession(s.id));
      historyList.appendChild(item);
    });
  } catch {
    historyList.innerHTML = '<p class="empty-msg">Could not load history.</p>';
  }
}

async function loadSession(sessionId) {
  try {
    const resp = await fetch(`${API_BASE}/sessions/${sessionId}`);
    const data = await resp.json();
    taskInput.value = data.task || '';
    currentResult = {
      session_id: data.id,
      task: data.task,
      agent_outputs: data.agent_outputs,
      final_result: data.final_result,
      logs: data.logs,
      duration: data.metadata?.duration || '–',
    };
    renderResult(currentResult);
    closeHistoryDrawer();
  } catch {
    showError('Could not load session.');
  }
}

// ── Chat panel ────────────────────────────────────────────────────────────
const chatFab      = document.getElementById('chatFab');
const chatPanel    = document.getElementById('chatPanel');
const chatToggle   = document.getElementById('chatToggle');
const chatInput    = document.getElementById('chatInput');
const chatSend     = document.getElementById('chatSend');
const chatMessages = document.getElementById('chatMessages');

chatFab.addEventListener('click', () => {
  chatPanel.classList.toggle('open');
  if (chatPanel.classList.contains('open')) chatInput.focus();
});
chatToggle.addEventListener('click', () => chatPanel.classList.remove('open'));

chatSend.addEventListener('click', sendChatMessage);
chatInput.addEventListener('keydown', e => { if (e.key === 'Enter') sendChatMessage(); });

function addChatMsg(text, role = 'assistant') {
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  div.textContent = text;
  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function sendChatMessage() {
  const text = chatInput.value.trim();
  if (!text) return;
  chatInput.value = '';
  addChatMsg(text, 'user');

  // Simple rule-based chat assistant
  const lower = text.toLowerCase();
  if (lower.includes('clear') || lower.includes('reset')) {
    clearBtn.click();
    addChatMsg('✓ Cleared the task and results.');
  } else if (lower.includes('history') || lower.includes('past')) {
    openHistory();
    addChatMsg('Opening your task history…');
  } else if (lower.includes('run') || lower.includes('start') || lower.includes('go')) {
    chatPanel.classList.remove('open');
    runTask();
    addChatMsg('Running the agent pipeline now!');
  } else if (lower.includes('model')) {
    addChatMsg(`Currently using: ${modelSelect.value}. Change it in the dropdown.`);
  } else if (lower.includes('copy')) {
    copyBtn.click();
    addChatMsg('Copied the final result to clipboard!');
  } else if (lower.includes('log')) {
    activateTab('logs');
    addChatMsg('Switched to the Agent Logs tab.');
  } else {
    // Pre-fill task box with the chat message
    taskInput.value = text;
    addChatMsg('✓ Pre-filled your task. Press "Run Agents" when ready!');
  }
}

// ── Init ──────────────────────────────────────────────────────────────────
(async () => {
  await checkHealth();
  await loadModels();
  setInterval(checkHealth, 30000); // re-check every 30s
})();

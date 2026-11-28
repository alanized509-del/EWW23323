/* ================================================================
   Discord Nuke Tool — Frontend JS
   Calls Flask backend API for all operations
   ================================================================ */

// ── State ──────────────────────────────────────────────────────────────
let isRunning = false;

// ── Screen navigation ──────────────────────────────────────────────────
function showScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}

function showModal(id)  { document.getElementById(id).classList.add('active'); }
function hideModal(id)  { document.getElementById(id).classList.remove('active'); }

document.querySelectorAll('.modal-overlay').forEach(el => {
  el.addEventListener('click', e => { if (e.target === el) el.classList.remove('active'); });
});

// ── Auth ───────────────────────────────────────────────────────────────
async function checkAuth() {
  const code = document.getElementById('auth-pass').value.trim();
  const res  = await fetch('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code }),
    credentials: 'include',
  });
  const data = await res.json();
  if (data.ok) {
    showScreen('token-screen');
  } else {
    setError('auth-error', '[!] ACCESS DENIED: INVALID CODE');
    document.getElementById('auth-pass').value = '';
  }
}

document.getElementById('auth-pass').addEventListener('keydown', e => {
  if (e.key === 'Enter') checkAuth();
});

// ── Bot connect ────────────────────────────────────────────────────────
async function initBot() {
  const token    = document.getElementById('bot-token').value.trim();
  const guild_id = document.getElementById('guild-id').value.trim();

  if (!token || !guild_id) {
    setError('token-error', '[!] أدخل التوكن وآيدي السيرفر');
    return;
  }

  showLoading('CONNECTING...');

  const res  = await fetch('/api/bot/connect', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token, guild_id }),
    credentials: 'include',
  });
  const data = await res.json();

  hideLoading();

  if (!data.ok) {
    setError('token-error', '[!] ' + data.error);
    return;
  }

  // Fill confirm screen
  const bot   = data.bot;
  const guild = data.guild;

  document.getElementById('conf-bot-name').textContent   = bot.username + '#' + (bot.discriminator || '0');
  document.getElementById('conf-bot-id').textContent     = 'ID: ' + bot.id;
  document.getElementById('conf-server-name').textContent = guild.name;
  document.getElementById('conf-server-id').textContent  = 'ID: ' + guild.id;
  document.getElementById('conf-members').textContent    = guild.members + ' أعضاء';

  if (bot.avatar) {
    const wrap = document.getElementById('bot-avatar');
    const img  = document.createElement('img');
    img.src    = `https://cdn.discordapp.com/avatars/${bot.id}/${bot.avatar}.png`;
    img.onerror = () => { wrap.textContent = '🤖'; };
    wrap.textContent = '';
    wrap.appendChild(img);
  }

  showScreen('confirm-screen');
}

document.getElementById('guild-id').addEventListener('keydown', e => {
  if (e.key === 'Enter') initBot();
});

function confirmTarget() {
  document.getElementById('header-server').textContent = document.getElementById('conf-server-name').textContent;
  document.getElementById('header-bot').textContent    = document.getElementById('conf-bot-name').textContent;
  showScreen('tool-screen');
  log('info', 'CONNECTED ► ' + document.getElementById('conf-server-name').textContent);
  log('ok',   'ALL SYSTEMS GO — TOOL READY');
}

function goBack() {
  showScreen('token-screen');
}

// ── Generic API caller ─────────────────────────────────────────────────
async function api(endpoint, label, body = {}) {
  if (isRunning) { log('warn', 'عملية شغالة — انتظر'); return null; }
  isRunning = true;
  setThreadsActive(8);
  setProgress(label, 0);
  log('warn', '▶ ' + label + '...');

  try {
    const res  = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      credentials: 'include',
    });
    const data = await res.json();

    if (data.ok) {
      const nums = Object.entries(data)
        .filter(([k]) => k !== 'ok' && k !== 'report')
        .map(([k, v]) => `${k}: ${v}`)
        .join(' | ');
      log('ok', '✅ ' + label + (nums ? ' — ' + nums : ''));

      if (data.report) {
        Object.entries(data.report).forEach(([k, v]) => log('ok', `  ${k}: ${v}`));
      }
    } else {
      log('err', '✗ ' + label + ' — ' + (data.error || 'خطأ'));
    }

    setProgress(label, 100);
    return data;
  } catch (e) {
    log('err', 'Network error: ' + e.message);
    return null;
  } finally {
    isRunning = false;
    setThreadsActive(0);
  }
}

// ── SPAM ACTIONS ──────────────────────────────────────────────────────
async function spamChannels() {
  const name  = document.getElementById('spam-ch-name').value  || 'nuked';
  const count = parseInt(document.getElementById('spam-ch-count').value) || 50;
  const type  = parseInt(document.getElementById('spam-ch-type').value);
  await api('/api/channels/spam', `إنشاء ${count} روم`, { name, count, type });
}

async function spamMessages() {
  const message    = document.getElementById('spam-msg-text').value    || '@everyone NUKED';
  const count      = parseInt(document.getElementById('spam-msg-count').value) || 100;
  const channel_id = document.getElementById('spam-msg-channel').value.trim() || null;
  const delay      = parseInt(document.getElementById('spam-delay').value) || 0;
  await api('/api/messages/spam', `إرسال ${count} رسالة`, { message, count, channel_id, delay });
}

async function spamRoles() {
  const name  = document.getElementById('spam-role-name').value  || '💀 NUKED 💀';
  const count = parseInt(document.getElementById('spam-role-count').value) || 50;
  await api('/api/roles/spam', `إنشاء ${count} رتبة`, { name, count });
}

// ── ZGHAB ──────────────────────────────────────────────────────────────
async function executeZghab() {
  hideModal('zghab-modal');
  const room_name   = document.getElementById('zghab-room').value      || '💀nuked💀';
  const rooms_count = parseInt(document.getElementById('zghab-rooms-count').value) || 30;
  const message     = document.getElementById('zghab-msg').value       || '@everyone NUKED 💀';
  const msg_count   = parseInt(document.getElementById('zghab-msg-count').value) || 50;

  await api('/api/zghab/execute', `💥 زغب ${rooms_count} روم × ${msg_count} رسالة`,
    { room_name, rooms_count, message, msg_count });
}

// ── RENAME ─────────────────────────────────────────────────────────────
async function executeRename() {
  const name = document.getElementById('new-server-name').value.trim();
  hideModal('rename-modal');
  if (!name) return;

  const res = await fetch('/api/bot/rename', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name }),
    credentials: 'include',
  });
  const data = await res.json().catch(() => ({}));
  if (data.ok) log('ok', `✅ تم تغيير اسم السيرفر → ${name}`);
  else         log('err', 'فشل تغيير الاسم');
}

// ── FULL NUKE ──────────────────────────────────────────────────────────
async function executeNuke() {
  hideModal('nuke-modal');
  const message = document.getElementById('nuke-msg').value;
  await api('/api/nuke/full', '☢ FULL NUKE', { message });
}

// ── UTILS ──────────────────────────────────────────────────────────────
function log(type, msg) {
  const body = document.getElementById('log-body');
  const now  = new Date();
  const ts   = `[${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}]`;
  const el   = document.createElement('div');
  el.className = `log-entry ${type}`;
  el.innerHTML = `<span class="ts">${ts}</span><span class="msg"> ${msg}</span>`;
  body.appendChild(el);
  body.scrollTop = body.scrollHeight;
  if (body.children.length > 600) body.removeChild(body.firstChild);
}

function pad(n) { return String(n).padStart(2, '0'); }

function clearLog() { document.getElementById('log-body').innerHTML = ''; }

function setProgress(label, pct) {
  document.getElementById('progress-label').textContent = label;
  document.getElementById('progress-pct').textContent   = pct + '%';
  document.getElementById('progress-fill').style.width  = pct + '%';
}

function setThreadsActive(n) {
  document.getElementById('threads-active').textContent = `${n}/8`;
  for (let i = 1; i <= 8; i++) {
    const dot = document.getElementById(`t${i}`);
    if (dot) dot.classList.toggle('active', i <= n);
  }
}

function showLoading(text) {
  document.getElementById('loading-text').textContent = text;
  document.getElementById('loading').classList.add('active');
}

function hideLoading() {
  document.getElementById('loading').classList.remove('active');
}

function setError(id, msg) {
  const el = document.getElementById(id);
  el.textContent = msg;
  setTimeout(() => { if (el) el.textContent = ''; }, 4000);
}

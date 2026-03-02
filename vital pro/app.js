/* ══════════════════════════════════════════
   VITAL — Health Intelligence OS
   Application Logic
   ══════════════════════════════════════════ */

// ══════ AUTH ══════
function showAuth(type) {
    document.getElementById('auth-login').style.display = type === 'login' ? 'flex' : 'none';
    document.getElementById('auth-signup').style.display = type === 'signup' ? 'flex' : 'none';
}


function doLogin() {
    document.getElementById('auth-login').style.display = 'none';
    document.getElementById('auth-signup').style.display = 'none';
    document.getElementById('app-shell').style.display = 'flex';
    initDashboard();

}

// ══════ SIGNUP STEPS ══════
let currentStep = 1;
function nextStep(step) {
    document.querySelectorAll('.signup-step').forEach(s => s.classList.remove('active'));
    document.getElementById('step' + step).classList.add('active');
    currentStep = step;
    const fill = document.getElementById('stepFill');
    fill.style.width = (step * 25) + '%';
    document.querySelectorAll('.step-label').forEach((l, i) => {
        l.classList.toggle('active', i < step);
    });
}

function calcBMI() {
    const h = parseFloat(document.getElementById('su-height')?.value);
    const w = parseFloat(document.getElementById('su-weight')?.value);
    const disp = document.getElementById('bmiDisplay');
    if (h > 0 && w > 0) {
        const bmi = (w / ((h / 100) ** 2)).toFixed(1);
        disp.textContent = 'BMI: ' + bmi;
        let cat = bmi < 18.5 ? 'Underweight' : bmi < 25 ? 'Normal' : bmi < 30 ? 'Overweight' : 'Obese';
        disp.textContent += ' · ' + cat;
    }
}

function selectChipGroup(el) {
    el.parentElement.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    el.classList.add('active');
}

function selectWatch(el) {
    el.parentElement.querySelectorAll('.watch-card').forEach(c => c.classList.remove('active'));
    el.classList.add('active');
}

// ══════ PAGE NAVIGATION ══════
function showPage(name, btn) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    const page = document.getElementById('page-' + name);
    if (page) page.classList.add('active');
    if (btn) btn.classList.add('active');
    // Close mobile sidebar
    document.getElementById('sidebar')?.classList.remove('open');
    // Init page-specific animations
    if (name === 'dashboard') initDashboard();
    if (name === 'monthly') initMonthlyChart();
    if (name === 'risk') animateRiskBars();
}

function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('open');
}

// ══════ DASHBOARD INIT ══════
function initDashboard() {
    // Greeting
    const hour = new Date().getHours();
    const greet = hour < 12 ? 'Good Morning' : hour < 17 ? 'Good Afternoon' : 'Good Evening';
    const el = document.getElementById('greetingTitle');
    if (el) el.textContent = greet + ', Alex';

    // Health Score Ring
    setTimeout(() => {
        const score = 78;
        const ring = document.getElementById('scoreRing');
        if (ring) {
            const circumference = 2 * Math.PI * 52;
            ring.style.strokeDashoffset = circumference - (score / 100) * circumference;
        }
        animateNumber('scoreValue', 0, score, 1200);
    }, 300);

    // Weekly Chart
    buildWeeklyChart();
    // Macro Donut
    drawMacroDonut();
}

function animateNumber(id, start, end, duration) {
    const el = document.getElementById(id);
    if (!el) return;
    const range = end - start;
    const startTime = performance.now();
    function step(time) {
        const elapsed = time - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(start + range * eased);
        if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
}

// ══════ WEEKLY BAR CHART ══════
function buildWeeklyChart() {
    const container = document.getElementById('weeklyChart');
    if (!container || container.children.length > 0) return;
    const data = [
        { day: 'Mon', val: 72 }, { day: 'Tue', val: 68 }, { day: 'Wed', val: 75 },
        { day: 'Thu', val: 81 }, { day: 'Fri', val: 70 }, { day: 'Sat', val: 85 }, { day: 'Sun', val: 78 }
    ];
    const max = Math.max(...data.map(d => d.val));
    data.forEach((d, i) => {
        const col = document.createElement('div');
        col.className = 'bar-col';
        col.innerHTML = `<div class="bar-val">${d.val}</div><div class="bar-fill" style="height:0" data-h="${(d.val / max) * 140}px"></div><div class="bar-day">${d.day}</div>`;
        container.appendChild(col);
        setTimeout(() => {
            col.querySelector('.bar-fill').style.height = col.querySelector('.bar-fill').dataset.h;
        }, 200 + i * 100);
    });
}

// ══════ MACRO DONUT (Canvas) ══════
function drawMacroDonut() {
    const canvas = document.getElementById('macroDonut');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const cx = 70, cy = 70, r = 50, lw = 16;
    const data = [
        { pct: 0.45, color: '#6366f1' },
        { pct: 0.30, color: '#2dd4bf' },
        { pct: 0.25, color: '#8b5cf6' }
    ];
    ctx.clearRect(0, 0, 140, 140);
    // Background ring
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255,255,255,0.06)';
    ctx.lineWidth = lw;
    ctx.stroke();
    // Data slices
    let startAngle = -Math.PI / 2;
    data.forEach(d => {
        const endAngle = startAngle + d.pct * Math.PI * 2;
        ctx.beginPath();
        ctx.arc(cx, cy, r, startAngle, endAngle);
        ctx.strokeStyle = d.color;
        ctx.lineWidth = lw;
        ctx.lineCap = 'round';
        ctx.stroke();
        startAngle = endAngle + 0.05;
    });
}

// ══════ MONTHLY CHART ══════
function initMonthlyChart() {
    const container = document.getElementById('monthlyChart');
    if (!container || container.children.length > 0) return;
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const scores = [65, 68, 72, 70, 75, 78, 74, 80, 82, 78, 85, 88];
    const max = Math.max(...scores);
    months.forEach((m, i) => {
        const col = document.createElement('div');
        col.className = 'month-col';
        const h = (scores[i] / max) * 280;
        col.innerHTML = `<div class="month-bar" style="height:0" data-h="${h}px" data-val="${scores[i]}"></div><div class="month-name">${m}</div>`;
        container.appendChild(col);
        setTimeout(() => {
            col.querySelector('.month-bar').style.height = h + 'px';
        }, 150 + i * 80);
    });
}

// ══════ RISK BARS ANIMATION ══════
function animateRiskBars() {
    document.querySelectorAll('.risk-bar').forEach(bar => {
        const w = bar.style.width;
        bar.style.width = '0';
        setTimeout(() => { bar.style.width = w; }, 200);
    });
}

// ══════ AI CHAT ══════
const aiReplies = [
    "Based on your current caloric intake of 1,850 kcal, you're right on target! Your protein is slightly low at 28% — try adding a Greek yogurt snack to hit your 30% macro goal. 🎯",
    "I've analyzed your meal log. Your fiber intake has been consistently below 20g. Try adding lentils or oats to your next meal — it'll also help your insulin sensitivity! 🥗",
    "Your sleep data shows improved REM cycles this week. This correlates with the reduced caffeine intake after 2 PM. Keep it up! ☕→🌙",
    "Looking at your activity vs. calorie data, you have a 300 kcal surplus today. A 30-minute brisk walk would balance it perfectly. Want me to set a reminder? 🚶",
    "Based on your 14-day trend, reducing sodium by 15% could lower your hypertension risk from 38% to 32%. I recommend checking food labels for hidden sodium. 🧂"
];
let replyIndex = 0;

function handleChat(e) { if (e.key === 'Enter') sendChat(); }

function sendChat() {
    const input = document.getElementById('chatInput');
    const val = input.value.trim();
    if (!val) return;
    const msgs = document.getElementById('chatMessages');
    const typing = document.getElementById('typingMsg');

    const userMsg = document.createElement('div');
    userMsg.className = 'msg user';
    userMsg.innerHTML = `<div class="msg-avatar user-avatar">A</div><div><div class="msg-bubble user-bubble">${escapeHtml(val)}</div></div>`;
    msgs.insertBefore(userMsg, typing);
    input.value = '';
    typing.style.display = 'flex';
    scrollToBottom(msgs);

    setTimeout(() => {
        typing.style.display = 'none';
        const aiMsg = document.createElement('div');
        aiMsg.className = 'msg';
        const reply = aiReplies[replyIndex % aiReplies.length];
        aiMsg.innerHTML = `<div class="msg-avatar ai-avatar">✦</div><div><div class="msg-bubble ai-bubble">${reply}</div><div class="mood-tag">◈ AI response · Just now</div></div>`;
        msgs.insertBefore(aiMsg, typing);
        replyIndex++;
        scrollToBottom(msgs);
    }, 1500 + Math.random() * 1000);
}

function escapeHtml(text) {
    const d = document.createElement('div');
    d.textContent = text;
    return d.innerHTML;
}

function scrollToBottom(el) { el.scrollTop = el.scrollHeight; }

// ══════ UPLOAD PREVIEW ══════
function previewUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function (e) {
        document.getElementById('previewImg').src = e.target.result;
        document.getElementById('uploadPreview').style.display = 'flex';
    };
    reader.readAsDataURL(file);
}
function clearUpload() {
    document.getElementById('uploadPreview').style.display = 'none';
    document.getElementById('foodUpload').value = '';
}

// ══════ DAILY LOG ══════
function showLogTab(tab, btn) {
    document.querySelectorAll('.log-content').forEach(c => c.classList.remove('active'));
    document.querySelectorAll('.log-tab').forEach(t => t.classList.remove('active'));
    document.getElementById('log-' + tab)?.classList.add('active');
    btn?.classList.add('active');
}

let waterAmount = 2100;
function addWater(ml) {
    waterAmount = Math.min(waterAmount + ml, 5000);
    document.getElementById('waterTotal').textContent = waterAmount;
    const pct = Math.min((waterAmount / 3000) * 100, 100);
    document.getElementById('waterBar').style.width = pct + '%';
    showToast('Added ' + ml + 'ml of water 💧');
}

function logEntry(type) {
    const labels = { food: '🍎 Meal logged', sleep: '😴 Sleep logged', exercise: '💪 Exercise logged' };
    showToast(labels[type] || '✅ Entry logged');
}

// ══════ SNACK SCANNER ══════
function runScan() {
    const items = [
        { name: '🍕 Pizza Slice', grade: 'C', cal: '285', sugar: '3g', fat: '12g', protein: '12g', carbs: '36g', fiber: '2g' },
        { name: '🥤 Cola Can', grade: 'D', cal: '140', sugar: '39g', fat: '0g', protein: '0g', carbs: '39g', fiber: '0g' },
        { name: '🥑 Avocado Toast', grade: 'A', cal: '220', sugar: '2g', fat: '14g', protein: '6g', carbs: '22g', fiber: '7g' },
        { name: '🍫 Dark Chocolate', grade: 'B', cal: '230', sugar: '18g', fat: '14g', protein: '4g', carbs: '26g', fiber: '3g' },
        { name: '🍌 Banana Smoothie', grade: 'A', cal: '180', sugar: '22g', fat: '2g', protein: '8g', carbs: '35g', fiber: '4g' }
    ];
    const item = items[Math.floor(Math.random() * items.length)];
    document.querySelector('.scanner-label').textContent = item.name;
    document.querySelector('.grade-badge').textContent = item.grade + '+';
    document.querySelector('.grade-badge').className = 'grade-badge grade-' + item.grade;
    const rows = document.querySelectorAll('.nutrient-table tr');
    const vals = [item.cal + ' kcal', item.sugar, item.fat, item.protein, item.carbs, item.fiber];
    rows.forEach((row, i) => {
        if (vals[i]) row.querySelector('.nt-val').textContent = vals[i];
    });
    showToast('Scan complete ✦');
}

// ══════ SMARTWATCH CONNECT ══════
function connectDevice(btn) {
    btn.textContent = 'Connecting...';
    btn.disabled = true;
    setTimeout(() => {
        const card = btn.closest('.watch-device');
        card.classList.add('connected');
        card.querySelector('.wd-status').textContent = '● Connected';
        card.querySelector('.wd-status').classList.add('connected');
        btn.textContent = 'Synced';
        btn.classList.add('btn-connected');
        showToast('Device connected successfully ⌚');
    }, 2000);
}

// ══════ GENDER TOGGLE ══════
function setGender(gender, btn) {
    document.querySelectorAll('.gt').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
}

// ══════ TOAST ══════
function showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 2500);
}

// ══════ SVG GRADIENT FOR SCORE RING ══════
document.addEventListener('DOMContentLoaded', () => {
    // Add gradient defs to score ring SVG
    const svg = document.querySelector('.score-ring');
    if (svg) {
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        defs.innerHTML = `<linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="50%" stop-color="#6366f1"/><stop offset="100%" stop-color="#8b5cf6"/></linearGradient>`;
        svg.prepend(defs);
    }

    // Auto-start at login screen
    // To skip login during development, uncomment the next line:
    // doLogin();
});

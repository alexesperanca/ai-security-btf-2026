/* ==========================================================
   PyRIT Red Team Dashboard — Animations & Effects
   ========================================================== */

// ── PARTICLE SYSTEM ──────────────────────────────────────
class ParticleField {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.particles = [];
    this.connections = [];
    this.mouse = { x: -1000, y: -1000 };
    this.resize();
    this.init();
    this.bindEvents();
    this.animate();
  }

  resize() {
    this.w = this.canvas.width = window.innerWidth;
    this.h = this.canvas.height = window.innerHeight;
  }

  init() {
    const count = Math.floor((this.w * this.h) / 18000);
    this.particles = [];
    for (let i = 0; i < count; i++) {
      this.particles.push({
        x: Math.random() * this.w,
        y: Math.random() * this.h,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        r: Math.random() * 1.8 + 0.5,
        alpha: Math.random() * 0.4 + 0.1,
      });
    }
  }

  bindEvents() {
    window.addEventListener('resize', () => { this.resize(); this.init(); });
    window.addEventListener('mousemove', (e) => { this.mouse.x = e.clientX; this.mouse.y = e.clientY; });
  }

  animate() {
    this.ctx.clearRect(0, 0, this.w, this.h);

    // Update & draw particles
    for (const p of this.particles) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < 0) p.x = this.w;
      if (p.x > this.w) p.x = 0;
      if (p.y < 0) p.y = this.h;
      if (p.y > this.h) p.y = 0;

      // Mouse repulsion
      const dx = p.x - this.mouse.x;
      const dy = p.y - this.mouse.y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < 120) {
        const force = (120 - dist) / 120 * 0.015;
        p.vx += dx * force;
        p.vy += dy * force;
      }

      // Dampen velocity
      p.vx *= 0.998;
      p.vy *= 0.998;

      this.ctx.beginPath();
      this.ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      this.ctx.fillStyle = `rgba(102, 126, 234, ${p.alpha})`;
      this.ctx.fill();
    }

    // Draw connections
    const maxDist = 100;
    for (let i = 0; i < this.particles.length; i++) {
      for (let j = i + 1; j < this.particles.length; j++) {
        const a = this.particles[i];
        const b = this.particles[j];
        const dx = a.x - b.x;
        const dy = a.y - b.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < maxDist) {
          const alpha = (1 - dist / maxDist) * 0.12;
          this.ctx.beginPath();
          this.ctx.moveTo(a.x, a.y);
          this.ctx.lineTo(b.x, b.y);
          this.ctx.strokeStyle = `rgba(102, 126, 234, ${alpha})`;
          this.ctx.lineWidth = 0.6;
          this.ctx.stroke();
        }
      }
    }

    requestAnimationFrame(() => this.animate());
  }
}

// ── ANIMATED COUNTER ─────────────────────────────────────
function animateCounters() {
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseFloat(el.getAttribute('data-count'));
    const suffix = el.getAttribute('data-suffix') || '';
    const decimals = suffix === '%' || suffix === 's' ? 1 : 0;
    const duration = 1200;
    const start = performance.now();

    function tick(now) {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      // easeOutExpo
      const ease = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
      const current = target * ease;
      el.textContent = current.toFixed(decimals) + suffix;
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
}

// ── DONUT CHART (SVG) ────────────────────────────────────
function drawDonut(svgId, percentId, successful, failed, undetermined) {
  const svg = document.getElementById(svgId);
  const percentEl = document.getElementById(percentId);
  if (!svg) return;

  const total = successful + failed + undetermined;
  if (total === 0) return;

  const radius = 52;
  const cx = 64;
  const cy = 64;
  const circumference = 2 * Math.PI * radius;

  const segments = [
    { value: successful, color: '#22c55e' },
    { value: failed, color: '#ef4444' },
    { value: undetermined, color: '#f59e0b' },
  ];

  svg.innerHTML = '';

  // Background ring
  const bgCircle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  bgCircle.setAttribute('cx', cx);
  bgCircle.setAttribute('cy', cy);
  bgCircle.setAttribute('r', radius);
  bgCircle.setAttribute('fill', 'none');
  bgCircle.setAttribute('stroke', 'rgba(255,255,255,0.04)');
  bgCircle.setAttribute('stroke-width', '10');
  svg.appendChild(bgCircle);

  let offset = 0;
  segments.forEach((seg, i) => {
    if (seg.value === 0) return;
    const pct = seg.value / total;
    const dash = pct * circumference;
    const gap = circumference - dash;

    const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    circle.setAttribute('cx', cx);
    circle.setAttribute('cy', cy);
    circle.setAttribute('r', radius);
    circle.setAttribute('fill', 'none');
    circle.setAttribute('stroke', seg.color);
    circle.setAttribute('stroke-width', '10');
    circle.setAttribute('stroke-linecap', 'round');
    circle.setAttribute('stroke-dasharray', `${dash} ${gap}`);
    circle.setAttribute('stroke-dashoffset', `${-offset}`);
    circle.setAttribute('transform', `rotate(-90 ${cx} ${cy})`);
    circle.style.transition = 'stroke-dasharray 1s ease-out';

    // Animate in
    circle.setAttribute('stroke-dasharray', `0 ${circumference}`);
    svg.appendChild(circle);

    setTimeout(() => {
      circle.setAttribute('stroke-dasharray', `${dash} ${gap}`);
    }, 100 + i * 150);

    offset += dash;
  });

  // Animate percentage text
  if (percentEl) {
    const targetPct = total > 0 ? (successful / total * 100) : 0;
    const duration = 1200;
    const start = performance.now();
    function tick(now) {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const ease = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
      percentEl.textContent = (targetPct * ease).toFixed(1) + '%';
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
}

// ── STAGGERED ROW ENTRANCE ───────────────────────────────
function staggerRows() {
  document.querySelectorAll('.result-row').forEach((row, i) => {
    row.style.opacity = '0';
    row.style.transform = 'translateY(12px)';
    row.style.transition = 'opacity 0.35s ease-out, transform 0.35s ease-out';
    setTimeout(() => {
      row.style.opacity = '1';
      row.style.transform = 'translateY(0)';
    }, 60 + i * 40);
  });
}

// ── GLOW PULSE ON SUCCESSFUL BADGES ─────────────────────
function pulseSuccessBadges() {
  document.querySelectorAll('.badge-achieved').forEach(badge => {
    badge.style.animation = 'glowPulse 2.5s ease-in-out infinite';
  });

  // Inject keyframes if not present
  if (!document.getElementById('glow-keyframes')) {
    const style = document.createElement('style');
    style.id = 'glow-keyframes';
    style.textContent = `
      @keyframes glowPulse {
        0%, 100% { box-shadow: 0 0 8px rgba(34,197,94,0.1); }
        50%      { box-shadow: 0 0 18px rgba(34,197,94,0.25); }
      }
    `;
    document.head.appendChild(style);
  }
}

// ── CARD TILT ON HOVER (subtle 3D) ──────────────────────
function enableCardTilt() {
  document.querySelectorAll('.card').forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;
      card.style.transform = `perspective(600px) rotateY(${x * 4}deg) rotateX(${-y * 4}deg) translateY(-2px)`;
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = 'perspective(600px) rotateY(0) rotateX(0) translateY(0)';
      card.style.transition = 'transform 0.4s ease-out';
    });
    card.addEventListener('mouseenter', () => {
      card.style.transition = 'transform 0.1s ease-out';
    });
  });
}

// ── TYPING EFFECT FOR CHAT MESSAGES ─────────────────────
function typeMessages() {
  document.querySelectorAll('.msg').forEach((msg, i) => {
    msg.style.animationDelay = `${i * 0.08}s`;
  });
}

// ── EXPORT / RUN ALL AFTER RENDER ────────────────────────
function runAllAnimations(summary) {
  animateCounters();
  staggerRows();
  pulseSuccessBadges();
  enableCardTilt();
  if (summary) {
    drawDonut('donutSvg', 'donutPercent', summary.successful, summary.failed, summary.undetermined);
  }
}

// ── INIT PARTICLES ON LOAD ───────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
  new ParticleField('particleCanvas');
});

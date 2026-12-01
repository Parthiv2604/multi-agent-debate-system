"""Design tokens and global CSS for Delibera AI."""
from __future__ import annotations

import streamlit as st

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Instrument+Serif:ital@0;1&display=swap');

:root {
  --bg-0: #070b14;
  --bg-1: #0d1424;
  --bg-2: #121c31;
  --panel: rgba(18, 28, 49, 0.78);
  --panel-solid: #121c31;
  --border: rgba(148, 163, 184, 0.18);
  --text: #e8eefc;
  --muted: #93a4c3;
  --pro: #10b981;
  --pro-dim: rgba(16, 185, 129, 0.16);
  --con: #f43f5e;
  --con-dim: rgba(244, 63, 94, 0.16);
  --judge: #8b5cf6;
  --judge-dim: rgba(139, 92, 246, 0.18);
  --accent: #38bdf8;
  --warn: #fbbf24;
  --radius: 14px;
  --shadow: 0 18px 50px rgba(0, 0, 0, 0.35);
  --font: "DM Sans", "Segoe UI", sans-serif;
  --display: "Instrument Serif", Georgia, serif;
}

html, body, [class*="css"], .stApp {
  font-family: var(--font) !important;
  color: var(--text);
}
.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(56, 189, 248, 0.08), transparent 55%),
    radial-gradient(900px 500px at 90% 0%, rgba(139, 92, 246, 0.10), transparent 50%),
    linear-gradient(180deg, var(--bg-0), var(--bg-1) 40%, #0a1020);
}
section[data-testid="stSidebar"] {
  background: rgba(8, 12, 22, 0.92) !important;
  border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] * { color: var(--text); }
div[data-testid="stToolbar"] { background: transparent; }

/* Brand */
.brand-lockup { margin: 0.2rem 0 1.4rem; }
.brand-kicker {
  letter-spacing: 0.18em;
  text-transform: uppercase;
  font-size: 0.72rem;
  color: var(--accent);
  font-weight: 600;
  margin-bottom: 0.35rem;
}
.brand-title {
  font-family: var(--display);
  font-size: clamp(2.4rem, 4vw, 3.4rem);
  line-height: 1.05;
  margin: 0;
  background: linear-gradient(120deg, #f8fbff 10%, #a5b4fc 55%, #67e8f9);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  animation: brand-in 0.9s ease both;
}
.brand-sub {
  color: var(--muted);
  margin-top: 0.55rem;
  max-width: 46rem;
  font-size: 1.02rem;
}
@keyframes brand-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}

.panel, .glass {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  backdrop-filter: blur(10px);
}

.hero-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 1.1rem;
  margin: 1rem 0 1.4rem;
}
@media (max-width: 900px) {
  .hero-grid { grid-template-columns: 1fr; }
}

.agent-intro {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.85rem;
  margin: 1rem 0 1.2rem;
}
@media (max-width: 900px) {
  .agent-intro { grid-template-columns: 1fr; }
}
.agent-intro .card {
  padding: 1rem 1.05rem;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  background: var(--panel);
  min-height: 120px;
  transition: transform 0.2s ease, border-color 0.2s ease;
}
.agent-intro .card:hover { transform: translateY(-2px); }
.agent-intro .pro { border-color: rgba(16,185,129,.45); box-shadow: inset 3px 0 0 var(--pro); }
.agent-intro .con { border-color: rgba(244,63,94,.45); box-shadow: inset 3px 0 0 var(--con); }
.agent-intro .judge { border-color: rgba(139,92,246,.45); box-shadow: inset 3px 0 0 var(--judge); }
.agent-intro h3 { margin: 0 0 0.35rem; font-size: 1rem; }
.agent-intro p { margin: 0; color: var(--muted); font-size: 0.92rem; }
.pill {
  display: inline-block;
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  font-weight: 700;
  padding: 0.18rem 0.5rem;
  border-radius: 999px;
  margin-bottom: 0.45rem;
}
.pill-pro { background: var(--pro-dim); color: #6ee7b7; }
.pill-con { background: var(--con-dim); color: #fda4af; }
.pill-judge { background: var(--judge-dim); color: #c4b5fd; }

.example-chip {
  display: inline-block;
  margin: 0.25rem 0.35rem 0.25rem 0;
  padding: 0.35rem 0.7rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: rgba(255,255,255,0.03);
  color: var(--muted);
  font-size: 0.82rem;
}
.workflow-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.7rem;
}
.workflow-steps span {
  font-size: 0.78rem;
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 0.28rem 0.65rem;
  background: rgba(255,255,255,0.02);
}

/* Arena */
.arena-wrap {
  position: relative;
  border: 1px solid var(--border);
  border-radius: 18px;
  background:
    radial-gradient(circle at 50% 55%, rgba(56,189,248,0.07), transparent 42%),
    var(--panel);
  padding: 0.6rem 0.6rem 0.2rem;
  overflow: hidden;
  margin: 0.6rem 0 1rem;
}
.arena-svg { width: 100%; height: auto; display: block; }
.arena-node { transition: opacity 0.35s ease; }
.arena-node.idle { opacity: 0.45; }
.arena-node.active .pulse {
  animation: pulse-ring 1.6s ease-out infinite;
}
.arena-node.done .check { opacity: 1; }
.arena-node .check { opacity: 0; transition: opacity 0.3s ease; }
@keyframes pulse-ring {
  0% { opacity: 0.7; transform-origin: center; transform: scale(0.92); }
  70% { opacity: 0; transform: scale(1.18); }
  100% { opacity: 0; transform: scale(1.22); }
}
.path-flow {
  stroke-dasharray: 6 10;
  animation: none;
  opacity: 0.25;
}
.path-flow.active {
  opacity: 0.95;
  animation: dash-move 1.1s linear infinite;
}
@keyframes dash-move {
  to { stroke-dashoffset: -64; }
}
@media (prefers-reduced-motion: reduce) {
  .arena-node.active .pulse,
  .path-flow.active,
  .brand-title,
  .thinking-dots span,
  .card-enter {
    animation: none !important;
  }
}

/* Timeline */
.timeline {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.35rem;
  margin: 0.5rem 0 0.9rem;
}
@media (max-width: 900px) {
  .timeline { grid-template-columns: repeat(4, 1fr); }
}
.tl-item {
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.45rem 0.4rem;
  text-align: center;
  font-size: 0.72rem;
  color: var(--muted);
  background: rgba(255,255,255,0.02);
}
.tl-item.pending { opacity: 0.55; }
.tl-item.active {
  border-color: var(--accent);
  color: #e0f2fe;
  box-shadow: 0 0 0 1px rgba(56,189,248,0.25);
}
.tl-item.done {
  border-color: rgba(16,185,129,0.45);
  color: #a7f3d0;
}
.tl-item.failed {
  border-color: rgba(244,63,94,0.55);
  color: #fecdd3;
}

/* Argument cards */
.arg-card {
  border-radius: var(--radius);
  border: 1px solid var(--border);
  background: var(--panel);
  padding: 0.95rem 1.05rem;
  margin-bottom: 0.75rem;
  box-shadow: var(--shadow);
}
.arg-card.pro { box-shadow: inset 3px 0 0 var(--pro), var(--shadow); }
.arg-card.con { box-shadow: inset 3px 0 0 var(--con), var(--shadow); }
.arg-card.judge { box-shadow: inset 3px 0 0 var(--judge), var(--shadow); }
.arg-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem 0.8rem;
  color: var(--muted);
  font-size: 0.78rem;
  margin: 0.35rem 0 0.65rem;
}
.arg-body {
  white-space: pre-wrap;
  line-height: 1.5;
  font-size: 0.95rem;
  color: var(--text);
}
.card-enter { animation: card-in 0.45s ease both; }
@keyframes card-in {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: none; }
}
.skeleton {
  border-radius: var(--radius);
  border: 1px dashed var(--border);
  min-height: 110px;
  background: linear-gradient(90deg, rgba(255,255,255,0.02), rgba(255,255,255,0.06), rgba(255,255,255,0.02));
  background-size: 200% 100%;
  animation: shimmer 1.4s linear infinite;
  margin-bottom: 0.75rem;
  padding: 1rem;
  color: var(--muted);
  font-size: 0.9rem;
}
@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.thinking {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  color: var(--muted);
  font-size: 0.92rem;
  margin: 0.35rem 0 0.8rem;
}
.thinking-dots span {
  display: inline-block;
  width: 6px; height: 6px;
  margin-right: 3px;
  border-radius: 50%;
  background: var(--accent);
  animation: blink 1.2s infinite ease-in-out;
}
.thinking-dots span:nth-child(2) { animation-delay: 0.15s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.3s; }
@keyframes blink {
  0%, 80%, 100% { opacity: 0.25; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-2px); }
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.6rem;
  margin: 0.7rem 0 1rem;
}
@media (max-width: 800px) {
  .stats-row { grid-template-columns: repeat(2, 1fr); }
}
.stat {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 0.7rem 0.8rem;
  background: rgba(255,255,255,0.03);
}
.stat .label { color: var(--muted); font-size: 0.75rem; }
.stat .value { font-size: 1.15rem; font-weight: 700; margin-top: 0.15rem; }

.verdict-banner {
  border-radius: 16px;
  border: 1px solid var(--border);
  padding: 1.15rem 1.25rem;
  margin: 0.6rem 0 1rem;
  background: var(--judge-dim);
  animation: card-in 0.55s ease both;
}
.verdict-banner.Pro { background: var(--pro-dim); border-color: rgba(16,185,129,.4); }
.verdict-banner.Con { background: var(--con-dim); border-color: rgba(244,63,94,.4); }
.verdict-banner.Close { background: var(--judge-dim); border-color: rgba(139,92,246,.45); }
.verdict-banner h2 {
  font-family: var(--display);
  font-size: 2rem;
  margin: 0.2rem 0 0.35rem;
}
.char-count { color: var(--muted); font-size: 0.82rem; text-align: right; margin-top: -0.35rem; }
.char-count.warn { color: #fbbf24; }
.char-count.over { color: #fb7185; }

.present-mode .brand-title { font-size: 3.2rem; }
.present-mode .arg-body { font-size: 1.08rem; }

div[data-testid="stAlert"] {
  border-radius: 10px;
}
</style>
"""


def inject_theme() -> None:
    st.markdown(THEME_CSS, unsafe_allow_html=True)

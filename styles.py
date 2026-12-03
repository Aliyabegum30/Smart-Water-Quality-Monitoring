"""Global CSS. Mostly targets AquaGuard's own `ag-` classes; only a few
stable Streamlit hooks (data-testid, st-key-*) are used."""

import streamlit as st

COLORS = {
    "navy": "#10243A",
    "teal": "#176B72",
    "aqua": "#42B8A5",
    "background": "#F4F8FB",
    "card": "#FFFFFF",
    "text": "#183247",
    "muted": "#718096",
    "success": "#2F855A",
    "warning": "#B7791F",
    "critical": "#C53030",
}

_CSS = """
<style>
.block-container { padding-top: 3.5rem; padding-bottom: 2rem; max-width: 1280px; }
h1, h2, h3 { color: #10243A; letter-spacing: -0.01em; }
h3 { font-size: 1.15rem !important; }

/* Page header */
.ag-header { display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:12px;
  padding-bottom:14px; margin-bottom:6px; border-bottom:1px solid #DCE6EE; }
.ag-eyebrow { color:#176B72; font-size:.74rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }
.ag-title { color:#10243A; font-size:1.7rem; font-weight:700; line-height:1.25; margin:2px 0 4px; }
.ag-subtitle { color:#5B6B7F; font-size:.95rem; max-width:720px; }

/* Dashboard hero */
.ag-hero { background:#10243A; border-radius:16px; padding:26px 28px; color:#fff; display:flex;
  justify-content:space-between; flex-wrap:wrap; gap:18px; border-left:6px solid #42B8A5; }
.ag-hero .ag-eyebrow { color:#42B8A5; }
.ag-hero .ag-title { color:#fff; }
.ag-hero .ag-subtitle { color:#C5D4E3; }
.ag-hero-side { display:flex; flex-direction:column; gap:8px; align-items:flex-start; justify-content:center; }
.ag-hero-meta { color:#C5D4E3; font-size:.82rem; }

/* Pills */
.ag-pill { display:inline-flex; align-items:center; gap:7px; border-radius:999px; padding:4px 12px;
  font-size:.8rem; font-weight:600; background:#EDF2F7; color:#4A5568; white-space:nowrap; }
.ag-pill::before { content:""; width:8px; height:8px; border-radius:50%; background:currentColor; }
.ag-pill.success { background:#E6F4EC; color:#276749; }
.ag-pill.warning { background:#FDF2DC; color:#8C5A0B; }
.ag-pill.critical { background:#FDE8E8; color:#B02A2A; }
.ag-pill.info { background:#E2F4F1; color:#176B72; }

/* Card grid */
.ag-grid { display:grid; gap:14px; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); }
.ag-grid.compact { grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); }
.ag-card { background:#fff; border:1px solid #E1EAF1; border-radius:14px; padding:16px 18px;
  box-shadow:0 1px 3px rgba(16,36,58,.06); border-top:3px solid #42B8A5;
  transition:transform .15s ease, box-shadow .15s ease; animation:ag-in .3s ease both; }
.ag-card:hover { transform:translateY(-2px); box-shadow:0 6px 16px rgba(16,36,58,.09); }
.ag-card.success { border-top-color:#2F855A; }
.ag-card.warning { border-top-color:#D69E2E; }
.ag-card.critical { border-top-color:#C53030; }
.ag-card.teal { border-top-color:#176B72; }
.ag-card-head { display:flex; justify-content:space-between; gap:8px; color:#5B6B7F; font-size:.82rem; font-weight:600; }
.ag-card-value { color:#10243A; font-size:1.8rem; font-weight:700; line-height:1.3; margin-top:4px;
  overflow-wrap:anywhere; font-variant-numeric:tabular-nums; }
.ag-grid.compact .ag-card-value { font-size:1.25rem; }
.ag-card-unit { color:#718096; font-size:.8rem; font-weight:500; margin-left:4px; }
.ag-card-note { color:#718096; font-size:.78rem; }

/* Alert feed, banners, empty states */
.ag-feed-item { background:#fff; border:1px solid #E1EAF1; border-left:4px solid #A0AEC0; border-radius:10px;
  padding:10px 14px; margin-bottom:8px; display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; }
.ag-feed-item.critical { border-left-color:#C53030; }
.ag-feed-item.warning { border-left-color:#D69E2E; }
.ag-feed-title { color:#183247; font-weight:600; font-size:.9rem; }
.ag-feed-meta { color:#718096; font-size:.78rem; }
.ag-banner { border-radius:12px; padding:14px 18px; border:1px solid; animation:ag-in .3s ease both; }
.ag-banner strong { display:block; font-size:1rem; }
.ag-banner.success { background:#EEF8F2; border-color:#BEE3CB; color:#22543D; }
.ag-banner.warning { background:#FEF6E7; border-color:#F6DDA5; color:#744210; }
.ag-banner.critical { background:#FEF0F0; border-color:#F5C2C2; color:#822727; }
.ag-banner.info { background:#EAF7F5; border-color:#BFE5DF; color:#14545A; }
.ag-empty { background:#fff; border:1px dashed #C3D3E0; border-radius:14px; padding:30px 20px; text-align:center; }
.ag-empty strong { color:#10243A; display:block; margin-bottom:4px; }
.ag-empty span { color:#718096; font-size:.9rem; }

/* Probability meter */
.ag-meter { height:8px; background:#E6EEF4; border-radius:99px; overflow:hidden; margin-top:8px; }
.ag-meter > div { height:100%; background:#176B72; border-radius:99px; }

/* Sidebar */
.ag-brand { padding:0 2px 12px; border-bottom:1px solid #2A4663; margin-bottom:4px; }
.ag-brand-name { color:#fff; font-size:1.4rem; font-weight:700; }
.ag-brand-sub { color:#8FA9C2; font-size:.8rem; }
.ag-nav-group { color:#7F9BB6; font-size:.68rem; font-weight:700; letter-spacing:.14em; margin:12px 0 0; }
.ag-note { background:#1A3550; border:1px solid #2A4663; border-radius:12px; padding:12px 14px;
  color:#C5D4E3; font-size:.78rem; line-height:1.5; margin-top:18px; }

/* Streamlit widgets */
[data-testid="stForm"] { border:none; padding:0; }
.ag-footer { color:#718096; font-size:.78rem; text-align:center; border-top:1px solid #DCE6EE;
  padding-top:14px; margin-top:28px; }

@keyframes ag-in { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
@media (max-width: 640px) {
  .ag-title { font-size:1.35rem; }
  .ag-hero { padding:18px; }
}
@media (prefers-reduced-motion: reduce) { .ag-card, .ag-banner { animation:none; transition:none; } }
</style>
"""


def apply_styles():
    st.html(_CSS)

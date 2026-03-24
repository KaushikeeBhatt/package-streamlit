"""
EGAL Phase 2 — Operator Review UI  (v5)
Run:
    python generate_mock_data.py
    streamlit run review_ui.py
"""

import streamlit as st
import json, time, shutil
import numpy as np
from pathlib import Path
from datetime import datetime
import pandas as pd

# ── Config ────────────────────────────────────────────────────────────────────
QUEUE_DIR    = Path("egmr_queue")
REVIEWED_DIR = Path("reviewed_samples")
REVIEWED_DIR.mkdir(exist_ok=True)

CLASS_COLOR = {
    "Intact":           {"dark": "#34d399", "light": "#059669"},
    "Damaged_Seal":     {"dark": "#f59e0b", "light": "#d97706"},
    "Damaged_Deformed": {"dark": "#f87171", "light": "#dc2626"},
}

st.set_page_config(page_title="EGAL · Review", page_icon="⬡",
                   layout="wide", initial_sidebar_state="collapsed")

for k, v in [("t0", None), ("mode", "semi"), ("theme", "dark"), ("flash", ""), ("flash_type", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

D = st.session_state.theme == "dark"

# ── Palette ───────────────────────────────────────────────────────────────────
if D:
    bg      = "#0c0c0d"
    surface = "#141415"
    line    = "#232326"
    line2   = "#2e2e32"
    tx      = "#f0f0f0"
    tx2     = "#888"
    tx3     = "#444"
    accent  = "#5b5bd6"
    acc_t   = "#a5a5f5"
    accent_bg = "#1e1b4b"
    mode_bg = "#1a1a1f"
else:
    bg      = "#fafaf9"
    surface = "#ffffff"
    line    = "#e8e8e5"
    line2   = "#d4d4d0"
    tx      = "#1a1a1a"
    tx2     = "#888"
    tx3     = "#bbb"
    accent  = "#5b5bd6"
    acc_t   = "#5b5bd6"
    accent_bg = "#eef2ff"
    mode_bg = "#f0f0ef"

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&family=IBM+Plex+Mono:wght@400;500&display=swap');

*, html, body, [class*="css"] {{
  font-family: 'Inter', sans-serif !important;
  box-sizing: border-box;
}}
.mono {{ font-family: 'IBM Plex Mono', monospace !important; }}

.stApp {{ background: {bg} !important; }}
.stApp > header,
[data-testid="stHeader"],
[data-testid="stToolbar"],
.stDeployButton,
footer, #MainMenu,
section[data-testid="stSidebar"] {{ display: none !important; }}
.block-container {{
  padding: 0 !important; margin: 0 !important; max-width: 100% !important;
}}
[data-testid="stAppViewContainer"] {{ padding-top: 0 !important; }}

/* ── NAV ── */
.nav {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 28px;
  height: 48px;
  background: {bg};
  border-bottom: 1px solid {line};
}}
.nav-left  {{ display: flex; align-items: center; gap: 24px; }}
.nav-right {{ display: flex; align-items: center; gap: 16px; }}
.brand {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 13px; font-weight: 500; color: {tx};
  letter-spacing: .04em;
}}
.brand em {{ color: {accent}; font-style: normal; }}
.crumb {{
  font-size: 12px; color: {tx3}; letter-spacing: .01em;
}}
.crumb b {{ color: {tx2}; font-weight: 400; }}
.nav-tag {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 10px; color: {tx2};
  border: 1px solid {line2};
  padding: 2px 8px; border-radius: 3px;
  background: {surface};
}}
.nav-tag.hi {{ border-color: {accent}; color: {acc_t}; }}
.timer-block {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 15px; color: {tx}; letter-spacing: .06em;
  display: flex; align-items: center; gap: 6px;
}}
.timer-block .dot {{
  width: 5px; height: 5px; border-radius: 50%; background: #34d399;
  flex-shrink: 0;
}}
.timer-block .dot.hot {{ background: #f87171; }}

/* ── RULE ── */
.rule {{ height: 1px; background: {line}; }}

/* ── LAYOUT ── */
.main-grid {{
  display: grid;
  grid-template-columns: 1fr 380px;
  min-height: calc(100vh - 49px);
}}
.panel-left {{
  padding: 24px 28px;
  border-right: 1px solid {line};
}}
.panel-right {{
  padding: 24px 24px;
  background: {surface};
}}

/* ── TYPOGRAPHY ── */
.eyebrow {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 10px; font-weight: 500; color: {tx3};
  letter-spacing: .12em; text-transform: uppercase;
  margin-bottom: 10px;
}}
.section-gap {{ margin-top: 28px; }}

/* ── IMAGE AREA ── */
.img-frame {{
  background: {mode_bg};
  border: 1px solid {line};
  border-radius: 6px;
  overflow: hidden;
}}
.img-caption {{
  font-size: 11px; color: {tx3}; margin-top: 5px;
  font-family: 'IBM Plex Mono', monospace !important;
  letter-spacing: .03em;
}}
.img-missing {{
  height: 200px; display: flex; align-items: center; justify-content: center;
  background: {mode_bg}; border: 1px dashed {line2}; border-radius: 6px;
  font-size: 11px; color: {tx3};
  font-family: 'IBM Plex Mono', monospace !important;
}}

/* ── META ROW ── */
.meta {{
  display: flex; gap: 20px; margin-top: 12px;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11px; color: {tx3};
}}
.meta span {{ color: {tx2}; }}

/* ── QUEUE LIST ── */
.queue-item {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid {line};
}}
.queue-item:last-child {{ border-bottom: none; }}
.queue-item.active {{ padding: 8px 10px; margin: 0 -10px;
  background: {mode_bg}; border-radius: 4px; border-bottom: none; }}
.qi-left  {{ display: flex; align-items: center; gap: 10px; }}
.qi-dot   {{ width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }}
.qi-id    {{ font-family:'IBM Plex Mono',monospace!important; font-size:11px; color:{tx2}; }}
.qi-cls   {{ font-size: 12px; color: {tx}; }}
.qi-score {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11px; color: {tx3};
}}
.qi-score b {{ color: {tx2}; font-weight: 400; }}

/* ── STATS ROW ── */
.stats-row {{
  display: grid; grid-template-columns: 1fr 1fr 1fr 1fr;
  gap: 0;
  border: 1px solid {line};
  border-radius: 6px;
  overflow: hidden;
}}
.stat-cell {{
  padding: 12px 14px;
  border-right: 1px solid {line};
}}
.stat-cell:last-child {{ border-right: none; }}
.stat-n {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 20px; font-weight: 500; color: {tx};
  line-height: 1; margin-bottom: 4px;
}}
.stat-l {{ font-size: 10px; color: {tx3}; letter-spacing: .06em; }}

/* ── RIGHT PANEL: SCORE BLOCK ── */
.score-row {{
  display: flex; align-items: baseline; gap: 10px;
  margin-bottom: 14px;
}}
.score-big {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 36px; font-weight: 500; color: {tx};
  line-height: 1;
}}
.score-tag {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11px; padding: 2px 7px; border-radius: 3px;
  border: 1px solid;
}}

/* ── SIGNAL GRID ── */
.sig-grid {{
  display: grid; grid-template-columns: 1fr 1fr 1fr;
  gap: 1px; background: {line};
  border: 1px solid {line}; border-radius: 5px;
  overflow: hidden; margin-bottom: 20px;
}}
.sig-cell {{
  background: {bg};
  padding: 10px 12px;
}}
.sig-val {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 15px; font-weight: 500; color: {tx};
  margin-bottom: 2px;
}}
.sig-lbl {{ font-size: 10px; color: {tx3}; letter-spacing: .06em; }}
.sig-bar-bg {{
  height: 2px; background: {line}; border-radius: 1px;
  margin-top: 6px; overflow: hidden;
}}
.sig-bar-fill {{ height: 100%; border-radius: 1px; }}

/* ── PREDICTION ── */
.pred-name {{
  font-size: 22px; font-weight: 400; color: {tx};
  margin: 0 0 4px;
  letter-spacing: -.01em;
}}
.pred-conf {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12px; color: {tx3};
}}

/* ── PROB BARS ── */
.pb-row {{
  display: flex; align-items: center; gap: 10px;
  padding: 6px 0;
  border-bottom: 1px solid {line};
}}
.pb-row:last-child {{ border-bottom: none; }}
.pb-name {{ font-size: 12px; color: {tx2}; width: 130px; flex-shrink: 0; }}
.pb-track {{ flex: 1; height: 3px; background: {line2}; border-radius: 2px; overflow: hidden; }}
.pb-fill  {{ height: 100%; border-radius: 2px; }}
.pb-pct   {{ font-family:'IBM Plex Mono',monospace!important; font-size:11px; color:{tx3}; width:28px; text-align:right; }}

/* ── DIVIDER ── */
.thin-rule {{ height:1px; background:{line}; margin: 20px 0; }}

/* ── ALL BUTTONS base ── */
.stButton > button {{
  font-family: 'Inter', sans-serif !important;
  font-weight: 500 !important;
  font-size: 13px !important;
  border-radius: 5px !important;
  border: 1px solid {line2} !important;
  background: {bg} !important;
  color: {tx2} !important;
  height: 44px !important;
  min-height: unset !important;
  padding: 0 14px !important;
  letter-spacing: 0 !important;
  transition: all .1s !important;
  white-space: nowrap !important;
}}
.stButton > button:hover {{
  border-color: {line2} !important;
  background: {mode_bg} !important;
  color: {tx} !important;
}}

/* Intact = green tint */
.btn-intact .stButton > button {{
  background: {'#0d2016' if D else '#f0fdf4'} !important;
  border-color: {'#1a4028' if D else '#bbf7d0'} !important;
  color: {'#34d399' if D else '#059669'} !important;
}}
.btn-intact .stButton > button:hover {{
  background: {'#122b1f' if D else '#dcfce7'} !important;
  border-color: {'#22c55e' if D else '#86efac'} !important;
  color: {'#6ee7b7' if D else '#047857'} !important;
}}
/* Seal = amber tint */
.btn-seal .stButton > button {{
  background: {'#1c1204' if D else '#fffbeb'} !important;
  border-color: {'#3d2a08' if D else '#fde68a'} !important;
  color: {'#f59e0b' if D else '#d97706'} !important;
}}
.btn-seal .stButton > button:hover {{
  background: {'#251908' if D else '#fef3c7'} !important;
  border-color: {'#d97706' if D else '#fbbf24'} !important;
  color: {'#fbbf24' if D else '#b45309'} !important;
}}
/* Deformed = red tint */
.btn-def .stButton > button {{
  background: {'#1f0a0a' if D else '#fef2f2'} !important;
  border-color: {'#3d1212' if D else '#fecaca'} !important;
  color: {'#f87171' if D else '#dc2626'} !important;
}}
.btn-def .stButton > button:hover {{
  background: {'#2b0d0d' if D else '#fee2e2'} !important;
  border-color: {'#ef4444' if D else '#f87171'} !important;
  color: {'#fca5a5' if D else '#b91c1c'} !important;
}}
/* Util buttons (skip / flag) */
.btn-util > div > div > div > div > button,
.btn-util .stButton > button {{
  font-size: 12px !important;
  height: 34px !important;
  min-height: 34px !important;
  max-height: 34px !important;
  padding: 0 12px !important;
  line-height: 34px !important;
  color: {tx3} !important;
  border-color: {line} !important;
  background: {bg} !important;
}}
.btn-util > div > div > div > div > button:hover,
.btn-util .stButton > button:hover {{
  color: {tx2} !important;
  background: {mode_bg} !important;
  border-color: {line2} !important;
}}
/* Theme/mode control buttons — must beat all other specificity */
.btn-ctrl > div > div > div > div > button,
.btn-ctrl .stButton > button {{
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11px !important;
  height: 28px !important;
  min-height: 28px !important;
  max-height: 28px !important;
  min-width: 90px !important;
  padding: 0 12px !important;
  line-height: 28px !important;
  border-radius: 3px !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  color: {tx3} !important;
  border-color: {line} !important;
  background: {bg} !important;
}}
.btn-ctrl > div > div > div > div > button:hover,
.btn-ctrl .stButton > button:hover {{
  color: {tx2} !important;
  background: {mode_bg} !important;
}}

/* ── COLD CARD ── */
.cold-note {{
  padding: 16px;
  background: {'#1a1200' if D else '#fffbeb'};
  border: 1px solid {'#3d2a08' if D else '#fde68a'};
  border-radius: 5px;
  margin-bottom: 20px;
}}
.cold-note p {{ font-size:12px; color:{'#b45309' if D else '#92400e'}; margin:0; line-height:1.6; }}

/* ── FLASH ── */
.flash {{
  padding: 10px 14px;
  border-radius: 4px;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11px; margin-top: 10px;
}}

/* ── EXPANDER ── */
[data-testid="stExpander"] {{
  border: 1px solid {line} !important;
  border-radius: 4px !important;
  background: {bg} !important;
}}

/* Fix Streamlit image border */
.stImage img {{ border-radius: 5px !important; }}

::-webkit-scrollbar {{ width: 3px; background: {bg}; }}
::-webkit-scrollbar-thumb {{ background: {line2}; border-radius: 2px; }}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def load_pending():
    recs = []
    for jf in sorted(QUEUE_DIR.glob("*.json")):
        try:
            r = json.loads(jf.read_text())
            if r.get("status") == "pending":
                recs.append((jf, r))
        except Exception:
            pass
    recs.sort(key=lambda x: x[1].get("uncertainty_score", 0), reverse=True)
    return recs

def load_reviewed():
    out = []
    for jf in sorted(REVIEWED_DIR.glob("*.json")):
        try: out.append(json.loads(jf.read_text()))
        except Exception: pass
    return out

def save_review(record, json_path, label, elapsed, mode):
    record.update({
        "operator_label":   label,
        "review_time_sec":  round(elapsed, 2),
        "review_mode":      mode,
        "review_timestamp": datetime.now().isoformat(),
        "status":           "reviewed",
        "label_correct":    (label == record.get("predicted_class")),
    })
    (REVIEWED_DIR / json_path.name).write_text(json.dumps(record, indent=2))
    for key in ["image_path", "gradcam_path"]:
        src = Path(record.get(key, ""))
        if src.exists():
            try: shutil.copy(src, REVIEWED_DIR / src.name)
            except Exception: pass
    try: json_path.unlink()
    except Exception: pass

def unc_color(s):
    if s >= 0.65: return "#f87171" if D else "#dc2626"
    if s >= 0.35: return "#f59e0b" if D else "#d97706"
    return "#34d399" if D else "#059669"

def unc_label(s):
    return "HIGH" if s >= 0.65 else ("MED" if s >= 0.35 else "LOW")

def cls_color(c):
    mode = "dark" if D else "light"
    return CLASS_COLOR.get(c, {}).get(mode, tx2)

def fmt_t(s): return f"{int(s//60):02d}:{int(s%60):02d}"

# ── Load ──────────────────────────────────────────────────────────────────────
pending  = load_pending()
reviewed = load_reviewed()
total    = len(pending) + len(reviewed)
semi_t   = [r["review_time_sec"] for r in reviewed if r.get("review_mode")=="semi" and r.get("review_time_sec")]
cold_t   = [r["review_time_sec"] for r in reviewed if r.get("review_mode")=="cold" and r.get("review_time_sec")]
correct  = [r for r in reviewed if r.get("label_correct") is True]
pct      = int(len(reviewed)/total*100) if total else 0
is_semi  = st.session_state.mode == "semi"

elapsed = time.time() - st.session_state.t0 if st.session_state.t0 else 0
dot_cls = "dot hot" if elapsed > 25 else "dot"


# ── NAV ────────────────────────────────────────────────────────────────────────────────
cur_id = pending[0][1]["image_id"] if pending else "—"

def _tag(label, active=False):
    """Render an inline HTML-only style badge (no links)."""
    if active:
        return (f'<span style="font-family:IBM Plex Mono,monospace;font-size:11px;'
                f'height:28px;padding:2px 10px;border-radius:4px;'
                f'border:1px solid {accent};background:{accent_bg};color:{acc_t};'
                f'white-space:nowrap;display:inline-flex;align-items:center;">'
                f'{label}</span>')
    return (f'<span style="font-family:IBM Plex Mono,monospace;font-size:11px;'
                f'height:28px;padding:2px 10px;border-radius:4px;'
                f'border:1px solid {line2};background:{mode_bg};color:{tx2};'
                f'white-space:nowrap;display:inline-flex;align-items:center;">'
                f'{label}</span>')

# Nav info + timer (pure HTML, no interaction)
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
  padding:0 24px;height:48px;background:{bg};border-bottom:1px solid {line};">
  <div style="display:flex;align-items:center;gap:16px;">
    <span style="font-family:IBM Plex Mono,monospace;font-size:13px;
      font-weight:500;color:{tx};letter-spacing:.04em;">
      EG<span style="color:{accent};">AL</span>
    </span>
    <span style="font-size:11px;color:{tx3};">
      phase-2 / <span style="color:{tx2};">operator-review</span>
    </span>
    {_tag(cur_id, active=True)}
    {_tag(f"{len(reviewed)}/{total} reviewed")}
    {_tag("semi-auto" if is_semi else "cold", active=True)}
  </div>
  <div style="display:flex;align-items:center;gap:6px;">
    <div style="width:5px;height:5px;border-radius:50%;
      flex-shrink:0;background:{"#f87171" if elapsed>25 else "#34d399"};"></div>
    <span style="font-family:IBM Plex Mono,monospace;font-size:15px;
      color:{tx};letter-spacing:.06em;">{fmt_t(elapsed)}</span>
  </div>
</div>
<div style="height:2px;background:{line};">
  <div style="height:100%;width:{pct}%;background:{accent};"></div>
</div>
""", unsafe_allow_html=True)

# Nav controls — top-level columns so each gets enough viewport width
# 2 units each = ~120px minimum, plenty for single-word buttons
st.markdown(f'<div class="ctrl-strip">', unsafe_allow_html=True)
_nc1, _nc2, _nc3, _ncspc = st.columns([2, 2, 2, 14])
with _nc1:
    if st.button("☾ dark" if D else "☀ light", key="btn_theme", use_container_width=True):
        st.session_state.theme = "light" if D else "dark"
        st.rerun()
with _nc2:
    if st.button("semi-auto", key="btn_semi", use_container_width=True):
        st.session_state.mode = "semi"; st.rerun()
with _nc3:
    if st.button("cold baseline", key="btn_cold", use_container_width=True):
        st.session_state.mode = "cold"; st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

# ── EMPTY STATE ───────────────────────────────────────────────────────────────
if not pending:
    st.markdown(f"""
    <div style="max-width:480px;margin:80px auto;text-align:center;">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;
                  color:{tx3};letter-spacing:.1em;margin-bottom:12px;">QUEUE EMPTY</div>
      <div style="font-size:14px;color:{tx2};line-height:1.7;">
        All samples reviewed.<br>
        Run <code style="font-family:'IBM Plex Mono',monospace;
        color:{acc_t};font-size:12px;">python generate_mock_data.py</code>
        to generate a new batch.
      </div>
    </div>
    """, unsafe_allow_html=True)
    if reviewed:
        st.markdown(f"<div style='padding:0 28px;'>", unsafe_allow_html=True)
        df = pd.DataFrame([{
            "ID": r["image_id"], "Predicted": r.get("predicted_class",""),
            "Operator": r.get("operator_label","—"),
            "Match": "✓" if r.get("label_correct") else "✗",
            "Secs": r.get("review_time_sec","—"),
            "Mode": r.get("review_mode","—"),
        } for r in reviewed])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Export CSV", df.to_csv(index=False), "egal_reviews.csv", "text/csv")
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


# ── RECORD ────────────────────────────────────────────────────────────────────
json_path, rec = pending[0]
if st.session_state.t0 is None:
    st.session_state.t0 = time.time()

elapsed  = time.time() - st.session_state.t0
score    = rec.get("uncertainty_score", 0)
pred     = rec.get("predicted_class", "Unknown")
conf     = rec.get("confidence", 0)
gc_v     = rec.get("gradcam_score", 0)
probs    = rec.get("class_probs", {})
ent_v    = rec.get("entropy", 0)
margin_v = rec.get("confidence_margin", 0)
uc       = unc_color(score)
ul       = unc_label(score)
pc       = cls_color(pred)


# ═══════════════════════════════════════════════════════════════════════
#  TWO COLUMNS
# ═══════════════════════════════════════════════════════════════════════
left, right = st.columns([1.45, 0.8], gap="large")


# ════ LEFT ══════════════════════════════════════════════════════════════
with left:
    st.markdown(f"<div style='padding: 2px 2px 2px;'>", unsafe_allow_html=True)

    # ── Images ──────────────────────────────────────────────────────────
    st.markdown('<div class="eyebrow">Sample</div>', unsafe_allow_html=True)
    ic, gc = st.columns(2, gap="small")
    img_p = Path(rec.get("image_path",""))
    gc_p  = Path(rec.get("gradcam_path",""))

    with ic:
        if img_p.exists():
            st.image(str(img_p), use_container_width=True)
            st.markdown(f'<div class="img-caption">detection · bbox {rec.get("bbox",[])} </div>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="img-missing">image not found</div>', unsafe_allow_html=True)

    with gc:
        if gc_p.exists():
            st.image(str(gc_p), use_container_width=True)
            st.markdown(f'<div class="img-caption">grad-cam · score {gc_v:.3f}</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="img-missing">grad-cam not found</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="meta">
      <div>id <span>{rec.get("image_id","—")}</span></div>
      <div>captured <span>{rec.get("timestamp","—")}</span></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Queue ────────────────────────────────────────────────────────────
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Queue</div>', unsafe_allow_html=True)

    for i, (_, r) in enumerate(pending[:6]):
        cls  = r.get("predicted_class","?")
        cc   = cls_color(cls)
        sc   = r.get("uncertainty_score",0)
        act  = "queue-item active" if i == 0 else "queue-item"
        st.markdown(f"""
        <div class="{act}">
          <div class="qi-left">
            <div class="qi-dot" style="background:{cc};"></div>
            <div class="qi-id">{r['image_id']}</div>
            <div class="qi-cls">{cls.replace("_"," ")}</div>
          </div>
          <div class="qi-score">u = <b>{sc:.3f}</b></div>
        </div>
        """, unsafe_allow_html=True)

    # ── Stats ────────────────────────────────────────────────────────────
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Session</div>', unsafe_allow_html=True)

    red_str = f"{(1-np.mean(semi_t)/np.mean(cold_t))*100:.0f}%" if semi_t and cold_t else "—"
    avg_str = f"{np.mean(semi_t):.1f}s" if semi_t else "—"
    agr_str = f"{len(correct)/len(reviewed)*100:.0f}%" if reviewed else "—"

    st.markdown(f"""
    <div class="stats-row">
      <div class="stat-cell">
        <div class="stat-n" style="color:{accent if D else accent};">{len(reviewed)}</div>
        <div class="stat-l">reviewed</div>
      </div>
      <div class="stat-cell">
        <div class="stat-n" style="color:{'#34d399' if D else '#059669'};">{red_str}</div>
        <div class="stat-l">time saved</div>
      </div>
      <div class="stat-cell">
        <div class="stat-n">{avg_str}</div>
        <div class="stat-l">avg semi</div>
      </div>
      <div class="stat-cell">
        <div class="stat-n">{agr_str}</div>
        <div class="stat-l">agreement</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if reviewed:
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.download_button("export csv →",
                           pd.DataFrame(reviewed).to_csv(index=False),
                           "egal_reviews.csv", "text/csv")

    st.markdown("</div>", unsafe_allow_html=True)


# ════ RIGHT ═════════════════════════════════════════════════════════════
with right:
    if is_semi:
        # ── Score ────────────────────────────────────────────────────────
        st.markdown('<div class="eyebrow">Uncertainty</div>', unsafe_allow_html=True)
        score_tag_style = f"border-color:{uc}33;color:{uc};"
        st.markdown(f"""
        <div class="score-row">
          <div class="score-big" style="color:{uc};">{score:.3f}</div>
          <div class="score-tag" style="{score_tag_style}">{ul}</div>
        </div>
        """, unsafe_allow_html=True)

        # ── Signals ──────────────────────────────────────────────────────
        sig_colors = {
            "gc":  "#60a5fa" if D else "#2563eb",
            "en":  "#a78bfa" if D else "#7c3aed",
            "mg":  "#fb923c" if D else "#ea580c",
        }
        st.markdown(f"""
        <div class="sig-grid">
          <div class="sig-cell">
            <div class="sig-val">{gc_v:.3f}</div>
            <div class="sig-lbl">grad-cam</div>
            <div class="sig-bar-bg">
              <div class="sig-bar-fill" style="width:{int(gc_v*100)}%;background:{sig_colors['gc']};"></div>
            </div>
          </div>
          <div class="sig-cell">
            <div class="sig-val">{ent_v:.3f}</div>
            <div class="sig-lbl">entropy</div>
            <div class="sig-bar-bg">
              <div class="sig-bar-fill" style="width:{min(int(ent_v*80),100)}%;background:{sig_colors['en']};"></div>
            </div>
          </div>
          <div class="sig-cell">
            <div class="sig-val">{margin_v:.3f}</div>
            <div class="sig-lbl">margin</div>
            <div class="sig-bar-bg">
              <div class="sig-bar-fill" style="width:{int(margin_v*100)}%;background:{sig_colors['mg']};"></div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Prediction ────────────────────────────────────────────────────
        st.markdown('<div class="eyebrow">Prediction</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="margin-bottom:14px;">
          <div class="pred-name" style="color:{pc};">{pred.replace("_"," ")}</div>
          <div class="pred-conf">{conf*100:.1f}% confidence</div>
        </div>
        """, unsafe_allow_html=True)

        for cls, p in probs.items():
            cc = cls_color(cls)
            st.markdown(f"""
            <div class="pb-row">
              <div class="pb-name">{cls.replace("_"," ")}</div>
              <div class="pb-track">
                <div class="pb-fill" style="width:{int(p*100)}%;background:{cc};"></div>
              </div>
              <div class="pb-pct">{int(p*100)}%</div>
            </div>
            """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div class="cold-note">
          <p><b>Cold baseline mode.</b><br>
          AI predictions are hidden. Label from visual inspection only.
          This session's time will be used as the annotation baseline.</p>
        </div>
        """, unsafe_allow_html=True)

    # ── Decision ──────────────────────────────────────────────────────────
    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Decision</div>', unsafe_allow_html=True)

    def on_label(label):
        t = time.time() - st.session_state.t0
        save_review(rec, json_path, label, t, st.session_state.mode)
        st.session_state.t0 = None
        st.session_state.flash = f"saved · {label.replace('_',' ')} · {t:.1f}s"
        st.session_state.flash_type = "ok"
        st.rerun()

    b1, b2, b3 = st.columns(3, gap="small")
    with b1:
        st.markdown('<div class="btn-intact">', unsafe_allow_html=True)
        if st.button("Intact", use_container_width=True, key="lbl_i"):
            on_label("Intact")
        st.markdown('</div>', unsafe_allow_html=True)
    with b2:
        st.markdown('<div class="btn-seal">', unsafe_allow_html=True)
        if st.button("Dmg Seal", use_container_width=True, key="lbl_s"):
            on_label("Damaged_Seal")
        st.markdown('</div>', unsafe_allow_html=True)
    with b3:
        st.markdown('<div class="btn-def">', unsafe_allow_html=True)
        if st.button("Deformed", use_container_width=True, key="lbl_d"):
            on_label("Damaged_Deformed")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    u1, u2 = st.columns(2, gap="small")
    with u1:
        st.markdown('<div class="btn-util">', unsafe_allow_html=True)
        if st.button("skip →", use_container_width=True, key="skip"):
            rec["uncertainty_score"] = -1.0
            json_path.write_text(json.dumps(rec, indent=2))
            st.session_state.t0 = None
            st.session_state.flash = "skipped — moved to end"
            st.session_state.flash_type = "neu"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with u2:
        st.markdown('<div class="btn-util">', unsafe_allow_html=True)
        if st.button("flag expert", use_container_width=True, key="flag"):
            rec["status"]     = "flagged_for_expert"
            rec["flagged_at"] = datetime.now().isoformat()
            json_path.write_text(json.dumps(rec, indent=2))
            st.session_state.t0 = None
            st.session_state.flash = "flagged for expert review"
            st.session_state.flash_type = "warn"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.flash:
        ft = st.session_state.flash_type
        fstyle = {
            "ok":   f"background:{'#0d2016' if D else '#f0fdf4'};border:1px solid {'#1a4028' if D else '#bbf7d0'};color:{'#34d399' if D else '#059669'};",
            "warn": f"background:{'#1a1200' if D else '#fffbeb'};border:1px solid {'#3d2a08' if D else '#fde68a'};color:{'#f59e0b' if D else '#d97706'};",
            "neu":  f"background:{mode_bg};border:1px solid {line};color:{tx3};",
        }.get(ft, "")
        st.markdown(f'<div class="flash" style="{fstyle}">{st.session_state.flash}</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)
    with st.expander("raw record", expanded=False):
        st.json({k: v for k, v in rec.items() if k not in ["image_path","gradcam_path"]})

    st.markdown("</div>", unsafe_allow_html=True)
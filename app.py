import streamlit as st
import re
import json
from collections import defaultdict
from lexer import Lexer, TokenType
from spell_checker import SpellChecker
from grammar_checker import GrammarChecker
from report_generator import generate_report

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LexiScan — Spelling Analyzer",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;600;700;800&display=swap');

:root {
    --bg: #0a0a0f;
    --surface: #111118;
    --surface2: #1a1a24;
    --border: #2a2a3a;
    --accent: #7c6af7;
    --accent2: #f76a8a;
    --accent3: #6af7c8;
    --text: #e8e8f0;
    --text-dim: #8888aa;
    --error: #f76a8a;
    --ok: #6af7c8;
    --warn: #f7c46a;
}

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background: var(--bg) !important;
    color: var(--text) !important;
}

/* Streamlit overrides */
.stApp { background: var(--bg) !important; }
.stApp > header { background: transparent !important; }
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
.block-container { padding-top: 2rem !important; max-width: 1400px !important; }

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent), #5a4fd4) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.6rem 2rem !important;
    letter-spacing: 0.05em !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(124,106,247,0.4) !important;
}

/* Text area */
.stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.9rem !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(124,106,247,0.2) !important;
}

/* File uploader */
.stFileUploader {
    background: var(--surface2) !important;
    border: 1.5px dashed var(--border) !important;
    border-radius: 10px !important;
    padding: 1rem !important;
}

/* Metric cards */
.metric-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.metric-card.accent1::before { background: var(--accent); }
.metric-card.accent2::before { background: var(--accent2); }
.metric-card.accent3::before { background: var(--accent3); }
.metric-card.accent4::before { background: var(--warn); }
.metric-num {
    font-size: 2.2rem;
    font-weight: 800;
    line-height: 1;
}
.metric-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin-top: 0.3rem;
}

/* Token table */
.token-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
}
.token-table th {
    background: var(--surface2);
    padding: 0.7rem 1rem;
    text-align: left;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.75rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-dim);
    border-bottom: 1px solid var(--border);
}
.token-table td {
    padding: 0.6rem 1rem;
    border-bottom: 1px solid rgba(42,42,58,0.5);
    color: var(--text);
}
.token-table tr:hover td { background: rgba(124,106,247,0.05); }

/* Token type badges */
.badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.05em;
}
.badge-word    { background: rgba(124,106,247,0.2); color: var(--accent); }
.badge-num     { background: rgba(247,196,106,0.2); color: var(--warn); }
.badge-punct   { background: rgba(106,247,200,0.2); color: var(--accent3); }
.badge-space   { background: rgba(136,136,170,0.15); color: var(--text-dim); }
.badge-unknown { background: rgba(247,106,138,0.2); color: var(--accent2); }

/* Error items */
.error-item {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--error);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.error-word {
    font-family: 'Space Mono', monospace;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--error);
}
.suggestions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-top: 0.6rem;
}
.sugg-chip {
    background: rgba(124,106,247,0.15);
    border: 1px solid rgba(124,106,247,0.3);
    color: var(--accent);
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
    cursor: pointer;
}

/* Grammar issues */
.grammar-item {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--warn);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}

/* Section headers */
.section-header {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 0.75rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin: 1.5rem 0 0.8rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* Corrected text box */
.corrected-box {
    background: var(--surface2);
    border: 1px solid rgba(106,247,200,0.3);
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
}

/* Phase pipeline */
.pipeline {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin: 0.8rem 0;
}
.phase {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.4rem 0.9rem;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.phase.done { border-color: rgba(106,247,200,0.4); color: var(--accent3); }
.phase-arrow { color: var(--text-dim); font-size: 0.7rem; }

/* Sidebar */
.sidebar-logo {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 1.6rem;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.sidebar-sub {
    font-size: 0.72rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin-bottom: 1.5rem;
}

/* Info boxes */
.info-box {
    background: rgba(124,106,247,0.08);
    border: 1px solid rgba(124,106,247,0.2);
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    font-size: 0.85rem;
    color: var(--text-dim);
    margin: 0.8rem 0;
}

/* Stagger animation */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
.fade-up { animation: fadeUp 0.4s ease both; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--surface); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">LexiScan</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Compiler-Based Spelling Analyzer</div>', unsafe_allow_html=True)

    st.markdown("### ⚙️ Settings")
    show_tokens     = st.toggle("Show Token Stream",         value=True)
    show_grammar    = st.toggle("Show Grammar Checks",       value=True)
    show_corrected  = st.toggle("Show Corrected Text",       value=True)
    max_suggestions = st.slider("Max Suggestions per Word",  1, 8, 5)

    st.markdown("---")
    st.markdown("### 🔬 Compiler Pipeline")
    st.markdown("""
<div class="info-box">
<b>1. Lexical Analysis</b><br>Tokenises input into WORDs, NUMBERs, PUNCTs, SPACEs<br><br>
<b>2. Spell Validation</b><br>Each WORD token is checked against a dictionary using edit-distance<br><br>
<b>3. Grammar Check</b><br>Rule-based patterns detect common grammatical errors<br><br>
<b>4. Code Generation</b><br>Corrected token stream is reassembled into clean text
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📁 Upload a File")
    uploaded_file = st.file_uploader(
        "Upload .txt or .md",
        type=["txt", "md"],
        label_visibility="collapsed"
    )

# ─── Main Area ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="fade-up" style="margin-bottom:1.5rem;">
  <h1 style="font-family:'Syne',sans-serif;font-weight:800;font-size:2.4rem;margin:0;">
    English Spelling Analyzer
  </h1>
  <p style="color:var(--text-dim);font-size:0.95rem;margin-top:0.3rem;">
    Compiler-technique frontend · Lexical tokenisation · Edit-distance correction
  </p>
</div>
""", unsafe_allow_html=True)

# ─── Compiler pipeline display ───────────────────────────────────────────────
st.markdown("""
<div class="pipeline">
  <span class="phase done">① Lexer</span>
  <span class="phase-arrow">▶</span>
  <span class="phase done">② Token Stream</span>
  <span class="phase-arrow">▶</span>
  <span class="phase done">③ Spell Validator</span>
  <span class="phase-arrow">▶</span>
  <span class="phase done">④ Grammar Checker</span>
  <span class="phase-arrow">▶</span>
  <span class="phase done">⑤ Code Generation</span>
</div>
""", unsafe_allow_html=True)

# ─── Input section ───────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Input</div>', unsafe_allow_html=True)

default_text = (
    "Ths is an exmple sentance to demonstrat teh speling anlayzer. "
    "It uses compilr techniqes to identfy and corect errrors in Englsh txt. "
    "The quik brown fox jumps ovr the laazy dog."
)

# Pre-fill from uploaded file
if uploaded_file:
    file_text = uploaded_file.read().decode("utf-8", errors="ignore")
    input_text = st.text_area(
        "Text to analyse",
        value=file_text,
        height=160,
        label_visibility="collapsed",
        placeholder="Paste or type your text here…",
    )
    st.caption(f"📄 Loaded from **{uploaded_file.name}** — {len(file_text)} characters")
else:
    input_text = st.text_area(
        "Text to analyse",
        value=default_text,
        height=160,
        label_visibility="collapsed",
        placeholder="Paste or type your text here…",
    )

col_btn1, col_btn2, _ = st.columns([1, 1, 6])
with col_btn1:
    analyse_btn = st.button("🔬 Analyse", use_container_width=True)
with col_btn2:
    if st.button("🗑 Clear", use_container_width=True):
        st.rerun()
import re

def generate_corrected_text(text, spell_results, gram_issues):
    
    corrected_text = text

    # ── Spelling Fixes (SAFE) ──
    for err in spell_results:
        wrong = err["token"].value
        if err["suggestions"]:
            correct = err["suggestions"][0]

            corrected_text = re.sub(
                rf'\b{re.escape(wrong)}\b',
                correct,
                corrected_text,
                count=1
            )

    # ── Grammar Fixes (SAFE) ──
    for issue in gram_issues:

        found = issue["found"]
        suggestion = issue["suggestion"]

        # ❗ Skip long phrases (prevents corruption)
        if len(found.split()) > 3:
            continue

        corrected_text = re.sub(
            rf'\b{re.escape(found)}\b',
            suggestion,
            corrected_text,
            count=1
        )

    # ── Capitalization fix ──
    corrected_text = corrected_text.strip()
    if corrected_text:
        corrected_text = corrected_text[0].upper() + corrected_text[1:]

    return corrected_text
# ─── Analysis ────────────────────────────────────────────────────────────────
if analyse_btn and input_text.strip():
    with st.spinner("Running compiler pipeline…"):
        lexer         = Lexer(input_text)
        tokens        = lexer.tokenize()
        spell_checker = SpellChecker(max_suggestions=max_suggestions)
        spell_results = spell_checker.check_tokens(tokens)
        gram_checker  = GrammarChecker()
        gram_issues   = gram_checker.check(input_text)
        corrected = generate_corrected_text(input_text, spell_results, gram_issues)

    # ── Metrics bar ──────────────────────────────────────────────────────────
    total_words    = sum(1 for t in tokens if t.type == TokenType.WORD)
    total_errors   = len(spell_results)
    accuracy       = round((1 - total_errors / max(total_words, 1)) * 100, 1)
    total_grammar  = len(gram_issues)

    st.markdown('<div class="section-header">Analysis Summary</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-card accent1 fade-up">
          <div class="metric-num">{len(tokens)}</div>
          <div class="metric-label">Total Tokens</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card accent2 fade-up">
          <div class="metric-num" style="color:var(--error)">{total_errors}</div>
          <div class="metric-label">Spelling Errors</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        col = "var(--ok)" if accuracy >= 80 else "var(--warn)" if accuracy >= 60 else "var(--error)"
        st.markdown(f"""
        <div class="metric-card accent3 fade-up">
          <div class="metric-num" style="color:{col}">{accuracy}%</div>
          <div class="metric-label">Accuracy</div>
        </div>""", unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-card accent4 fade-up">
          <div class="metric-num" style="color:var(--warn)">{total_grammar}</div>
          <div class="metric-label">Grammar Issues</div>
        </div>""", unsafe_allow_html=True)

    # ── Token Stream ─────────────────────────────────────────────────────────
    if show_tokens:
        st.markdown('<div class="section-header">Token Stream (Lexical Analysis)</div>', unsafe_allow_html=True)
        badge_map = {
            TokenType.WORD:        ("badge-word",    "WORD"),
            TokenType.NUMBER:      ("badge-num",     "NUMBER"),
            TokenType.PUNCTUATION: ("badge-punct",   "PUNCT"),
            TokenType.WHITESPACE:  ("badge-space",   "SPACE"),
            TokenType.UNKNOWN:     ("badge-unknown", "UNKNOWN"),
        }
        rows_html = ""
        for i, tok in enumerate(tokens[:120]):  # cap display
            cls, label = badge_map.get(tok.type, ("badge-unknown", str(tok.type)))
            is_err = tok.value.lower() in [e["token"].value.lower() for e in spell_results]
            err_mark = "⚠️ " if (is_err and tok.type == TokenType.WORD) else ""
            display_val = tok.value.replace(" ", "·").replace("\n", "↵")
            rows_html += f"""
            <tr>
              <td>{i+1}</td>
              <td><span class="badge {cls}">{label}</span></td>
              <td style="font-family:'Space Mono',monospace;">{err_mark}{display_val}</td>
              <td>{tok.position}</td>
            </tr>"""
        if len(tokens) > 120:
            rows_html += f"<tr><td colspan='4' style='color:var(--text-dim);text-align:center;padding:0.8rem;'>… and {len(tokens)-120} more tokens</td></tr>"

        st.markdown(f"""
        <div style="overflow-x:auto;max-height:320px;overflow-y:auto;border:1px solid var(--border);border-radius:10px;">
          <table class="token-table">
            <thead><tr><th>#</th><th>Type</th><th>Value</th><th>Position</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>""", unsafe_allow_html=True)

    # ── Spelling Errors ───────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Spelling Errors & Suggestions</div>', unsafe_allow_html=True)
    if spell_results:
        for err in spell_results:
            sugg_chips = "".join(
                f'<span class="sugg-chip">{s}</span>' for s in err["suggestions"]
            )
            best = err["suggestions"][0] if err["suggestions"] else "—"
            st.markdown(f"""
            <div class="error-item fade-up">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span class="error-word">✗ {err["token"].value}</span>
                <span style="font-size:0.78rem;color:var(--text-dim);">pos {err["token"].position} · distance {err.get("min_distance","?")}</span>
              </div>
              <div style="font-size:0.82rem;color:var(--text-dim);margin-top:0.3rem;">
                Best match: <strong style="color:var(--ok);">{best}</strong>
              </div>
              <div class="suggestions">{sugg_chips}</div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="error-item" style="border-left-color:var(--ok);">
          <span style="color:var(--ok);">✓ No spelling errors found!</span>
        </div>""", unsafe_allow_html=True)

    # ── Grammar Checks ────────────────────────────────────────────────────────
    if show_grammar:
        st.markdown('<div class="section-header">Grammar Analysis</div>', unsafe_allow_html=True)
        if gram_issues:
            for issue in gram_issues:
                st.markdown(f"""
                <div class="grammar-item fade-up">
                  <div style="font-weight:700;color:var(--warn);">⚠ {issue["rule"]}</div>
                  <div style="font-family:'Space Mono',monospace;margin:0.4rem 0;font-size:0.85rem;">
                    <span style="color:var(--error);">"{issue["found"]}"</span>
                    → <span style="color:var(--ok);">"{issue["suggestion"]}"</span>
                  </div>
                  <div style="font-size:0.8rem;color:var(--text-dim);">{issue["explanation"]}</div>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="grammar-item" style="border-left-color:var(--ok);">
              <span style="color:var(--ok);">✓ No grammar issues detected!</span>
            </div>""", unsafe_allow_html=True)

    # ── Corrected Text ────────────────────────────────────────────────────────
    if show_corrected:
        st.markdown('<div class="section-header">Corrected Output (Code Generation Phase)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="corrected-box">{corrected}</div>', unsafe_allow_html=True)
        st.download_button(
            "⬇ Download Corrected Text",
            data=corrected,
            file_name="corrected_output.txt",
            mime="text/plain",
        )

    # ── Detailed Report ───────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Full Report</div>', unsafe_allow_html=True)
    report = generate_report(input_text, tokens, spell_results, gram_issues, corrected, accuracy)
    with st.expander("📄 View / Download Full Analysis Report"):
        st.text(report)
        st.download_button(
            "⬇ Download Report (.txt)",
            data=report,
            file_name="lexiscan_report.txt",
            mime="text/plain",
        )

elif analyse_btn:
    st.warning("⚠️ Please enter some text to analyse.")
else:
    st.markdown("""
    <div class="info-box fade-up" style="margin-top:1rem;">
      👆 Enter text above (or upload a file from the sidebar) and click <b>Analyse</b> to run the compiler pipeline.
    </div>""", unsafe_allow_html=True)

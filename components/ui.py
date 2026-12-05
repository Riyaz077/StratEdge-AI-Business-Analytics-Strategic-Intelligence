import streamlit as st
from pathlib import Path
def inject_css():
    css=Path(__file__).resolve().parents[1]/"assets"/"styles.css"
    st.markdown(css.read_text(encoding="utf-8"),unsafe_allow_html=True)
def header(module,dataset_name,rows,cols):
    st.markdown(f"""<div class="stratedge-header"><div><div class="stratedge-brand">StratEdge AI <span style="color:#22D3EE">/</span> <span style="font-size:12px;color:#94A3B8;font-weight:500">Business Intelligence Platform</span></div><div class="stratedge-sub">Transform Business Data Into Strategic Decisions</div></div><div style="text-align:center"><div class="small-muted">ACTIVE WORKSPACE</div><b>{module}</b></div><div style="text-align:right"><span class="stratedge-status">● SYSTEM OPERATIONAL</span><div class="small-muted" style="margin-top:6px">{dataset_name} · {rows:,} records · {cols} fields</div></div></div>""",unsafe_allow_html=True)
def footer():
    st.markdown('<div class="footer-credit">Designed and Developed by Mohamed Riyaz S.</div>',unsafe_allow_html=True)

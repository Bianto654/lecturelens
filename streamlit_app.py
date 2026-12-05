from __future__ import annotations

import base64
import datetime
import html
import io
import os
from pathlib import Path
import re
import uuid
from urllib.parse import parse_qs, urlparse

import qrcode
import streamlit as st
from dotenv import load_dotenv

from backend.services.export_service import (
    build_flashcards_csv_bytes,
    build_markdown_str,
    extract_unique_formulas,
)
from backend.services.quiz_service import build_glossary_definitions_map
from frontend.api_client import (
    get_api_client,
    get_backend_http_url,
    get_public_app_url,
    get_public_backend_http_url,
    get_public_backend_ws_url,
)
from frontend.bidi_mic import mount_host_mic_console, mount_room_qr_card
from frontend.components import (
    render_copy_button,
    render_host_live_console,
    render_katex_transcript_list,
    render_student_live_console,
)
from frontend.i18n import tr
from frontend.presets import GLOSSARY_PRESETS

load_dotenv()

_ICON_PATH = Path(__file__).resolve().parent / "frontend" / "assets" / "lecturelens_logo_icon.png"

st.set_page_config(
    page_title="LectureLens — Teks Kuliah Langsung",
    page_icon=str(_ICON_PATH) if _ICON_PATH.exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Figma Online Educational Platform Visual System (MKS Academy Aesthetic)
# Pure White Canvas (#FFFFFF) + Warm Peach Hero/Bands (#FFF1E8, #FFF7F2)
# Soft Apricot Decorative Arch (#FFD9C6) + Signature EdTech Orange (#F77E23)
# Typography: Plus Jakarta Sans (Headings/UI) · Lexend (Body/Transcripts)
#             JetBrains Mono (Session Codes, Timestamps & Technical Badges)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Lexend:wght@400;500&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

  :root {
    --font-display: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    --font-body: 'Lexend', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  }

  /* Base readable body typography (Lexend) — strictly excludes KaTeX & Material Icons */
  html, body, .stApp {
    font-family: var(--font-body);
    font-weight: 400;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  .stApp {
    background: #ffffff !important;
    color: #333333;
  }
  .stApp p:not(.katex):not(.katex *),
  .stApp li:not(.katex):not(.katex *),
  .stApp label,
  .stApp input,
  .stApp textarea,
  .stApp [data-testid="stCaptionContainer"],
  .stApp [data-testid="stAlert"] p,
  .stApp div[data-baseweb="select"] {
    font-family: var(--font-body);
    line-height: 1.6;
  }
  .stApp h1:not(.katex):not(.katex *),
  .stApp h2:not(.katex):not(.katex *),
  .stApp h3:not(.katex):not(.katex *),
  .stApp h4:not(.katex):not(.katex *),
  div[data-testid="stExpander"] summary p {
    font-family: var(--font-display);
    font-weight: 700;
    letter-spacing: -0.02em;
  }
  .stApp code:not(.katex):not(.katex *) {
    font-family: var(--font-mono);
    font-weight: 500;
  }
  header[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.92) !important;
    backdrop-filter: blur(8px);
  }
  .block-container {
    max-width: 1040px !important;
    padding-top: 3.9rem !important;
    padding-bottom: 3rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
  }
  footer { visibility: hidden; }

  /* Primary Vibrant EdTech Orange Buttons (#F77E23) */
  button[kind="primary"],
  div[data-testid="stFormSubmitButton"] button {
    min-height: 46px !important;
    border-radius: 10px !important;
    font-family: var(--font-display) !important;
    font-weight: 700 !important;
    font-size: 13.5px !important;
    letter-spacing: -0.01em;
    background: #f77e23 !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 8px 20px rgba(247, 126, 35, 0.28) !important;
    transition: transform 0.14s ease, background 0.14s ease, box-shadow 0.14s ease !important;
  }
  button[kind="primary"] p,
  div[data-testid="stFormSubmitButton"] button p {
    font-family: var(--font-display) !important;
    font-weight: 700 !important;
    color: #ffffff !important;
  }
  button[kind="primary"] *,
  div[data-testid="stFormSubmitButton"] button * {
    color: #ffffff !important;
  }
  button[kind="primary"]:hover,
  div[data-testid="stFormSubmitButton"] button:hover {
    background: #e36a12 !important;
    transform: translateY(-1px);
    box-shadow: 0 10px 24px rgba(247, 126, 35, 0.36) !important;
  }

  /* Secondary Floating White Buttons with Orange Text (Matches Figma 'Register' Button) */
  button[kind="secondary"],
  div[data-testid="stDownloadButton"] button,
  div[data-testid="stPopover"] > button {
    min-height: 44px !important;
    border-radius: 10px !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: -0.01em;
    background: #ffffff !important;
    border: 1px solid #ffe0cc !important;
    color: #f77e23 !important;
    box-shadow: 0 6px 18px rgba(51, 51, 51, 0.06) !important;
    transition: all 0.14s ease !important;
  }
  button[kind="secondary"] p,
  div[data-testid="stDownloadButton"] button p,
  div[data-testid="stPopover"] > button p {
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    color: #f77e23 !important;
  }
  button[kind="secondary"] *,
  div[data-testid="stDownloadButton"] button *,
  div[data-testid="stPopover"] > button * {
    color: #f77e23 !important;
  }
  button[kind="secondary"]:hover,
  div[data-testid="stDownloadButton"] button:hover,
  div[data-testid="stPopover"] > button:hover {
    background: #fff7f2 !important;
    border-color: #f77e23 !important;
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(247, 126, 35, 0.14) !important;
  }

  /* Compact Horizontal Segmented Navigation (Warm Peach Track + Active #F77E23 Pill) */
  div[data-testid="stButtonGroup"] {
    width: 100%;
  }
  div[data-testid="stButtonGroup"] > div {
    display: flex !important;
    flex-wrap: nowrap !important;
    overflow-x: auto !important;
    scrollbar-width: none;
    width: 100% !important;
    gap: 6px !important;
    padding: 5px !important;
    border-radius: 14px !important;
    background: #fff7f2 !important;
    border: 1px solid #ffe2cf !important;
    box-shadow: 0 4px 14px rgba(247, 126, 35, 0.07);
  }
  div[data-testid="stButtonGroup"] > div::-webkit-scrollbar {
    display: none;
  }
  div[data-testid="stButtonGroup"] button {
    flex: 1 0 auto !important;
    min-height: 40px !important;
    padding: 7px 14px !important;
    border-radius: 10px !important;
    border: 1px solid transparent !important;
    background: transparent !important;
    color: #555555 !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: -0.01em;
    white-space: nowrap !important;
    box-shadow: none !important;
    transition: all 0.14s ease !important;
  }
  div[data-testid="stButtonGroup"] button p,
  div[data-testid="stButtonGroup"] button span {
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    color: inherit !important;
  }
  div[data-testid="stButtonGroup"] button:hover {
    background: #fff1e8 !important;
    color: #d9620f !important;
    border-color: #ffd9c6 !important;
  }
  div[data-testid="stButtonGroup"] button[aria-checked="true"],
  div[data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
  div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {
    background: #f77e23 !important;
    color: #ffffff !important;
    border-color: #f77e23 !important;
    box-shadow: 0 6px 16px rgba(247, 126, 35, 0.28) !important;
  }
  div[data-testid="stButtonGroup"] button[aria-checked="true"] *,
  div[data-testid="stButtonGroup"] button[kind="segmented_controlActive"] *,
  div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] * {
    color: #ffffff !important;
  }

  /* Airy Pure White Cards with Soft Shadow (Matches Figma Course & Form Cards) */
  div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #f2e6de !important;
    border-radius: 18px !important;
    box-shadow: 0 10px 30px rgba(51, 51, 51, 0.06) !important;
  }
  div[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #ffe2cf !important;
    border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(51, 51, 51, 0.04) !important;
  }
  input[type="text"], textarea, div[data-baseweb="select"] > div {
    border-radius: 10px !important;
    border: 1px solid #e5e7eb !important;
    background: #fafafa !important;
    color: #333333 !important;
    font-family: var(--font-body) !important;
  }
  input[type="text"]:focus, textarea:focus {
    border-color: #f77e23 !important;
    background: #ffffff !important;
  }

  /* Streamlit Tabs (Soft Peach + Active Vibrant Orange) */
  div[data-testid="stTabs"] [role="tablist"] {
    gap: 8px;
    border-bottom: 1px solid #f2e6de !important;
    padding-bottom: 8px;
    margin-bottom: 12px;
  }
  div[data-testid="stTabs"] button[role="tab"] {
    background: #fff7f2 !important;
    color: #555555 !important;
    border: 1px solid #ffe2cf !important;
    border-radius: 999px !important;
    padding: 7px 18px !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: -0.01em;
  }
  div[data-testid="stTabs"] button[role="tab"] p {
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
  }
  div[data-testid="stTabs"] button[role="tab"] * {
    color: #555555 !important;
  }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #f77e23 !important;
    border-color: #f77e23 !important;
    box-shadow: 0 6px 16px rgba(247, 126, 35, 0.25) !important;
  }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] * {
    color: #ffffff !important;
  }
  div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    display: none !important;
  }

  /* Brand Header (Matches Figma MKS Monogram Style) */
  .fg-brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-family: var(--font-display);
    font-size: 23px;
    font-weight: 800;
    color: #333333;
    letter-spacing: -0.03em;
    line-height: 1;
    padding: 4px 0;
  }
  .fg-brand-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: #fff1e8;
    border: 1.5px solid #ffd9c6;
  }
  .fg-brand-accent {
    color: #f77e23;
  }

  /* Signature Figma Warm Peach Hero with Soft Apricot Right Arch */
  .fg-hero {
    position: relative;
    overflow: hidden;
    background: #fff1e8;
    border-radius: 26px;
    padding: 34px 32px 32px;
    margin: 10px 0 22px;
    border: 1px solid #ffe3d1;
  }
  .fg-hero-arch {
    position: absolute;
    top: 0;
    right: 26px;
    width: 39%;
    height: 92%;
    background: #ffd9c6;
    border-radius: 0 0 180px 180px;
    pointer-events: none;
    z-index: 0;
  }
  .fg-hero-grid {
    position: relative;
    z-index: 2;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 28px;
  }
  .fg-hero-copy {
    flex: 1.15;
    min-width: 270px;
  }
  .fg-hero h1 {
    font-family: var(--font-display);
    font-size: 38px;
    font-weight: 800;
    line-height: 1.16;
    letter-spacing: -0.025em;
    color: #333333;
    margin: 0 0 14px 0;
  }
  .fg-accent-word {
    position: relative;
    display: inline-block;
    color: #f77e23;
    padding-bottom: 6px;
  }
  .fg-accent-word svg {
    position: absolute;
    left: 0;
    bottom: -2px;
    width: 100%;
    height: 10px;
  }
  .fg-hero p {
    font-family: var(--font-body);
    font-size: 14.5px;
    font-weight: 400;
    line-height: 1.62;
    color: #666666;
    margin: 0 0 18px 0;
    max-width: 470px;
  }
  .fg-hero-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .fg-stat-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #ffffff;
    border: 1px solid #ffe0cc;
    color: #333333;
    padding: 6px 13px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 500;
    box-shadow: 0 4px 12px rgba(247, 126, 35, 0.08);
  }

  /* Right Hero Dashed Oval Visual + Floating Stat Badge (Matches Figma Portrait Motif) */
  .fg-hero-visual {
    position: relative;
    flex: 0.85;
    min-width: 260px;
    display: flex;
    justify-content: center;
    padding: 8px 6px 14px;
  }
  .fg-dashed-frame {
    position: relative;
    width: 100%;
    max-width: 330px;
    border: 2px dashed #f5b793;
    border-radius: 28px;
    padding: 12px;
    background: rgba(255, 255, 255, 0.45);
  }
  .fg-preview-card {
    background: #ffffff;
    border-radius: 20px;
    padding: 16px;
    box-shadow: 0 14px 32px rgba(51, 51, 51, 0.08);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .fg-preview-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .fg-live-dot-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #f77e23;
    color: #ffffff;
    border-radius: 999px;
    padding: 4px 11px;
    font-family: var(--font-display);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.02em;
  }
  .fg-preview-meta {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    color: #888888;
  }
  .fg-preview-line {
    background: #fff9f5;
    border: 1px solid #ffe4d2;
    border-radius: 12px;
    padding: 10px 12px;
    font-family: var(--font-body);
    font-size: 13px;
    font-weight: 400;
    line-height: 1.6;
    color: #333333;
  }
  .fg-preview-gloss {
    background: #fff1e8;
    border-bottom: 2px solid #f77e23;
    color: #d9620f;
    font-family: var(--font-body);
    font-weight: 500;
    padding: 1px 6px;
    border-radius: 5px;
  }
  .fg-preview-math {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #ffffff;
    border: 1.5px solid #f77e23;
    border-radius: 8px;
    padding: 1px 8px;
    font-weight: 600;
    color: #333333;
  }
  .fg-preview-auto {
    background: #f77e23;
    color: #ffffff;
    border-radius: 999px;
    padding: 1px 6px;
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }
  .fg-float-badge {
    position: absolute;
    bottom: -10px;
    left: -10px;
    background: #ffffff;
    border-radius: 14px;
    padding: 10px 14px;
    box-shadow: 0 12px 28px rgba(51, 51, 51, 0.12);
    border: 1px solid #ffe8d9;
    display: flex;
    align-items: center;
    gap: 10px;
    z-index: 3;
  }
  .fg-float-icon {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: #fff1e8;
    color: #f77e23;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
  }
  .fg-float-title {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    color: #f77e23;
    line-height: 1.2;
  }
  .fg-float-sub {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 500;
    color: #555555;
    line-height: 1.25;
  }

  /* 3 Pastel Peach Feature Cards Row (Matches Figma Live Chat / Examination / Competition) */
  .fg-features-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
    margin: 22px 0 26px;
  }
  .fg-feat-card {
    background: #fff7f2;
    border: 1px solid #ffe8d9;
    border-radius: 16px;
    padding: 20px 18px;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  .fg-feat-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(247, 126, 35, 0.1);
  }
  .fg-feat-icon {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #ffe4d2;
    color: #f77e23;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    margin-bottom: 12px;
  }
  .fg-feat-title {
    font-family: var(--font-display);
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #333333;
    margin-bottom: 5px;
  }
  .fg-feat-desc {
    font-family: var(--font-body);
    font-size: 12.5px;
    font-weight: 400;
    line-height: 1.62;
    color: #666666;
  }

  /* Centered Figma Section Titles */
  .fg-section-head {
    text-align: center;
    margin: 26px 0 16px;
  }
  .fg-section-head h2 {
    font-family: var(--font-display);
    font-size: 26px;
    font-weight: 800;
    color: #333333;
    margin: 0 0 4px 0;
    letter-spacing: -0.02em;
  }
  .fg-section-head p {
    font-family: var(--font-body);
    font-size: 13.5px;
    line-height: 1.6;
    color: #666666;
    margin: 0;
  }

  /* Warm Peach Quick Join Callout Strip */
  .fg-join-band {
    background: #fff1e8;
    border: 1px solid #ffe0cc;
    border-radius: 18px;
    padding: 16px 20px;
    margin: 8px 0 12px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .fg-join-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .fg-join-icon {
    width: 42px;
    height: 42px;
    border-radius: 50%;
    background: #f77e23;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
    flex-shrink: 0;
    box-shadow: 0 6px 14px rgba(247, 126, 35, 0.28);
  }
  .fg-join-title {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #333333;
  }
  .fg-join-sub {
    font-family: var(--font-body);
    font-size: 12.5px;
    line-height: 1.6;
    color: #666666;
  }

  /* Room / Studio / Create / Transcript Warm Peach Page Banners */
  .fg-page-banner {
    position: relative;
    overflow: hidden;
    background: #fff1e8;
    border: 1px solid #ffe0cc;
    border-radius: 22px;
    padding: 22px 24px;
    margin: 10px 0 18px;
  }
  .fg-page-banner::after {
    content: '';
    position: absolute;
    top: 0;
    right: 24px;
    width: 180px;
    height: 85%;
    background: #ffd9c6;
    border-radius: 0 0 110px 110px;
    opacity: 0.72;
    pointer-events: none;
  }
  .fg-page-banner-inner {
    position: relative;
    z-index: 2;
  }
  .fg-page-banner h2 {
    font-family: var(--font-display);
    margin: 8px 0 4px;
    font-size: 24px;
    font-weight: 800;
    color: #333333;
    letter-spacing: -0.02em;
    line-height: 1.25;
  }
  .fg-page-banner .sub {
    font-family: var(--font-body);
    font-size: 13.5px;
    line-height: 1.6;
    color: #666666;
  }

  /* Course / Session Row (Matches Figma Popular Courses Card Aesthetics) */
  .fg-course-row {
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .fg-course-tile {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    color: #ffffff;
    font-family: var(--font-display);
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.03em;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 8px 18px rgba(247, 126, 35, 0.2);
  }
  .fg-dot-ok {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #16a34a;
    display: inline-block;
  }
  .fg-dot-live {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: currentColor;
    display: inline-block;
  }
  .fg-course-title {
    font-family: var(--font-display);
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #333333;
    line-height: 1.3;
  }
  .fg-course-sub {
    font-family: var(--font-body);
    font-size: 12.5px;
    line-height: 1.55;
    color: #666666;
    margin-top: 2px;
  }

  /* Clean Soft Pill Badges */
  .fg-pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    margin: 8px 0 4px;
  }
  .fg-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 12px;
    border-radius: 999px;
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 600;
    line-height: 1.35;
  }
  .fg-pill-mono {
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em;
  }
  .fg-pill-orange { background: #f77e23; color: #ffffff; }
  .fg-pill-peach  { background: #ffe7d6; color: #c7570b; }
  .fg-pill-white  { background: #ffffff; color: #333333; border: 1px solid #ffe0cc; }
  .fg-pill-green  { background: #ecfdf5; color: #166534; border: 1px solid #bbf7d0; }
  .fg-pill-yellow { background: #fef3c7; color: #92400e; }
  .fg-pill-dark   { background: #333333; color: #ffffff; }

  /* Summary & Study Guide Header inside White Cards */
  .fg-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 15px;
    border-radius: 12px;
    background: #fff7f2;
    border: 1px solid #ffe2cf;
    color: #333333;
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 14px;
    letter-spacing: -0.01em;
    margin-bottom: 12px;
  }

  /* Sleek Dark Footer (Matches Figma Black Bottom Footer) */
  .fg-footer {
    margin-top: 34px;
    background: #111111;
    color: #e5e5e5;
    border-radius: 20px;
    padding: 22px 26px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }
  .fg-footer-brand {
    font-family: var(--font-display);
    font-size: 18px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
  }
  .fg-footer-brand span { color: #f77e23; }
  .fg-footer-note {
    font-family: var(--font-body);
    font-size: 12px;
    color: #b5b5b5;
    max-width: 620px;
    line-height: 1.6;
  }

  @media (max-width: 768px) {
    .fg-hero { padding: 24px 20px; }
    .fg-hero h1 { font-size: 29px; }
    .fg-hero-arch { width: 100%; height: 42%; top: auto; bottom: 0; right: 0; border-radius: 40px 40px 0 0; opacity: 0.55; }
    .fg-features-grid { grid-template-columns: 1fr; }
    .fg-float-badge { position: static; margin-top: 10px; }
  }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session State & Direct QR Deep-Link Handling
# ---------------------------------------------------------------------------

if "ui_lang" not in st.session_state:
    st.session_state.ui_lang = "id"
if "student_id" not in st.session_state:
    st.session_state.student_id = f"stu-{uuid.uuid4().hex[:8]}"
if "page" not in st.session_state:
    st.session_state.page = "home"
if "active_session_id" not in st.session_state:
    st.session_state.active_session_id = ""
if "created_room" not in st.session_state:
    st.session_state.created_room = None
if "glossary_draft" not in st.session_state:
    st.session_state.glossary_draft = ""
if "seen_utterance_ids" not in st.session_state:
    st.session_state.seen_utterance_ids = set()
if "last_action_ts" not in st.session_state:
    st.session_state.last_action_ts = 0
if "student_qr_entry" not in st.session_state:
    st.session_state.student_qr_entry = False
if "full_dark_mode" not in st.session_state:
    st.session_state.full_dark_mode = False
if "focus_mode" not in st.session_state:
    st.session_state.focus_mode = False
if "quiz_cache" not in st.session_state:
    st.session_state.quiz_cache = {}
if "create_title_draft" not in st.session_state:
    st.session_state.create_title_draft = ""
if "create_code_draft" not in st.session_state:
    st.session_state.create_code_draft = ""
if "create_topic_draft" not in st.session_state:
    st.session_state.create_topic_draft = ""
if "last_uploaded_glossary_file_id" not in st.session_state:
    st.session_state.last_uploaded_glossary_file_id = None
if "last_uploaded_glossary_count" not in st.session_state:
    st.session_state.last_uploaded_glossary_count = 0
if "_last_applied_preset" not in st.session_state:
    st.session_state._last_applied_preset = None
if "_reset_create_form" not in st.session_state:
    st.session_state._reset_create_form = False

qp_page = str(st.query_params.get("page", "")).strip().lower()
qp_session = str(st.query_params.get("session", "")).strip().upper()
qp_sig = f"{qp_page}|{qp_session}"

if qp_sig != st.session_state.get("_synced_qp"):
    st.session_state._synced_qp = qp_sig
    if qp_session:
        st.session_state.active_session_id = qp_session
        target_page = qp_page if qp_page in ("host", "join", "transcript") else "join"
        st.session_state.page = target_page
        st.session_state.student_qr_entry = target_page == "join"
    elif qp_page in ("home", "create", "host", "join", "transcript"):
        st.session_state.page = qp_page


def _sync_query_params(page: str) -> None:
    st.query_params["page"] = page
    if st.session_state.active_session_id and page in ("host", "join", "transcript"):
        st.query_params["session"] = st.session_state.active_session_id
    elif "session" in st.query_params and page in ("home", "create"):
        del st.query_params["session"]
    st.session_state._synced_qp = f"{page}|{st.query_params.get('session', '')}"


def navigate(page: str, session_id: str = "") -> None:
    st.session_state.page = page
    st.session_state.top_nav_control = page
    st.session_state._nav_page_mirror = page
    if session_id:
        st.session_state.active_session_id = session_id.upper()
    if page != "join":
        st.session_state.student_qr_entry = False

    _sync_query_params(page)
    st.rerun()


def _on_top_nav_change() -> None:
    picked = st.session_state.get("top_nav_control")
    if not picked:
        st.session_state.top_nav_control = st.session_state.page
        return
    if picked != st.session_state.page:
        st.session_state.page = picked
        st.session_state._nav_page_mirror = picked
        if picked != "join":
            st.session_state.student_qr_entry = False
        _sync_query_params(picked)


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def _allow_bulk_delete() -> bool:
    raw = ""
    try:
        if "ALLOW_BULK_DELETE" in st.secrets:
            raw = str(st.secrets["ALLOW_BULK_DELETE"])
    except Exception:
        pass
    if not raw:
        raw = os.getenv("ALLOW_BULK_DELETE", "false")
    return raw.strip().lower() in ("1", "true", "yes", "on")


def extract_session_code(raw: str) -> str:
    txt = raw.strip()
    if not txt:
        return ""
    if "://" in txt or "session=" in txt or "/join/" in txt:
        parsed = urlparse(
            txt if "://" in txt else f"https://example.com/{txt.lstrip('/')}"
        )
        qs = parse_qs(parsed.query)
        if qs.get("session"):
            return qs["session"][0].strip().upper()
        parts = [p for p in parsed.path.split("/") if p]
        if parts:
            return parts[-1].strip().upper()
    return re.sub(r"[^A-Za-z0-9_-]", "", txt).upper()


@st.cache_data(show_spinner=False)
def make_qr_data_url(url: str) -> str:
    qr = qrcode.QRCode(border=2, box_size=8)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#333333", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def parse_csv_glossary(content: str) -> list[str]:
    skip = {"term", "terms", "glossary", "istilah", "glosarium", "kata"}
    found: list[str] = []
    for line in content.splitlines():
        for cell in re.split(r"[,;]", line):
            val = cell.strip().strip("\"'")
            if val and val.lower() not in skip:
                found.append(val)
    return list(dict.fromkeys(found))


def resolve_public_app_url() -> str:
    try:
        ctx_url = getattr(st.context, "url", None)
        if ctx_url:
            parsed = urlparse(str(ctx_url))
            if parsed.scheme and parsed.netloc:
                return f"{parsed.scheme}://{parsed.netloc}".rstrip("/")
    except Exception:
        pass

    configured = get_public_app_url()
    if configured and "localhost" not in configured and "127.0.0.1" not in configured:
        return configured

    try:
        fwd_host = st.context.headers.get("x-forwarded-host") or st.context.headers.get(
            "host", ""
        )
        if fwd_host and "localhost" not in fwd_host and "127.0.0.1" not in fwd_host:
            return f"https://{fwd_host}".rstrip("/")
    except Exception:
        pass

    return configured


SUBJECT_PALETTES = [
    "linear-gradient(135deg, #ff9642, #f77e23)",
    "linear-gradient(135deg, #333333, #1e1e1e)",
    "linear-gradient(135deg, #fb923c, #ea580c)",
    "linear-gradient(135deg, #f59e0b, #d97706)",
    "linear-gradient(135deg, #4b5563, #1f2937)",
]


def subject_visual(title: str) -> tuple[str, str]:
    idx = sum(ord(ch) for ch in title) % len(SUBJECT_PALETTES)
    words = [w for w in re.sub(r"[^A-Za-z0-9\s]", "", title).split() if w]
    if len(words) >= 2:
        mono = (words[0][0] + words[1][0]).upper()
    elif words:
        mono = words[0][:2].upper()
    else:
        mono = "LL"
    return SUBJECT_PALETTES[idx], mono


@st.cache_data(show_spinner=False)
def _load_brand_logo_html(icon_path_str: str) -> str:
    icon_p = Path(icon_path_str)
    if icon_p.exists():
        b64 = base64.b64encode(icon_p.read_bytes()).decode("ascii")
        return (
            f'<img src="data:image/png;base64,{b64}" alt="LectureLens" '
            f'style="width:32px;height:32px;display:block;object-fit:contain;" />'
        )
    return (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<path d="M4 5V19H11" stroke="#333333" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M13 5V19H20" stroke="#F77E23" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    )


@st.cache_data(ttl=15, show_spinner=False)
def get_cached_health(
    _client, backend_url: str, is_embedded: bool, client_type: str
):
    return _client.health()


@st.cache_data(show_spinner=False)
def get_cached_glossary_definitions(
    session_id: str,
    glossary_tuple: tuple[str, ...],
    caption_count: int,
    ui_lang: str,
    course_title: str,
    topic: str,
    _captions: list[dict],
) -> dict[str, str]:
    return build_glossary_definitions_map(
        list(glossary_tuple),
        course_title,
        topic,
        _captions,
        ui_lang=ui_lang,
    )


@st.cache_data(show_spinner=False)
def get_cached_export_bytes(
    _client,
    client_type: str,
    session_id: str,
    fmt: str,
    caption_count: int,
    polish_status: str,
    has_summary: bool,
) -> bytes:
    return _client.download_export(session_id, fmt)


BRAND_SVG = _load_brand_logo_html(str(_ICON_PATH))

UNDERLINE_SVG = """
<svg viewBox="0 0 180 12" fill="none" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none" aria-hidden="true">
  <path d="M3 9C48 2.5 128 2 177 7.5" stroke="#F77E23" stroke-width="4" stroke-linecap="round"/>
</svg>
"""

ICON_MIC_SVG = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
  <path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/>
</svg>
"""

ICON_MATH_SVG = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M18 4H6l6 8-6 8h12"/>
</svg>
"""

ICON_BOOK_SVG = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
  <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
</svg>
"""

ICON_QR_SVG = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/>
  <rect x="3" y="14" width="7" height="7"/><path d="M14 14h3v3h-3zM18 18h3v3h-3z"/>
</svg>
"""

ICON_SPARK_SVG = """
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/>
</svg>
"""


def page_banner_html(pills_html: str, title: str, subtitle: str) -> str:
    return (
        f'<div class="fg-page-banner">'
        f'  <div class="fg-page-banner-inner">'
        f'    <div class="fg-pill-row" style="margin:0 0 6px;">{pills_html}</div>'
        f'    <h2>{_esc(title)}</h2>'
        f'    <div class="sub">{_esc(subtitle)}</div>'
        f'  </div>'
        f'</div>'
    )


api = get_api_client()
lang = st.session_state.ui_lang
backend_http = get_backend_http_url()
public_backend_http = get_public_backend_http_url()
backend_ws = get_public_backend_ws_url()
public_app_url = resolve_public_app_url()
health = get_cached_health(
    api, backend_http, bool(getattr(api, "is_embedded", False)), type(api).__name__
)


# True Full-Page High-Contrast Dark Mode CSS override when toggled on
if st.session_state.full_dark_mode:
    st.markdown(
        """
<style>
  .stApp { background: #0e1117 !important; color: #f8fafc !important; }
  header[data-testid="stHeader"] { background: rgba(14, 17, 23, 0.92) !important; }
  .fg-brand { color: #f8fafc !important; }
  .fg-brand-mark { background: #ffffff !important; border-color: #f77e23 !important; }
  .fg-hero, .fg-page-banner, .fg-join-band, .fg-feat-card {
    background: #161b22 !important;
    border-color: #2d3545 !important;
  }
  .fg-hero-arch, .fg-page-banner::after { background: #261b14 !important; opacity: 0.55 !important; }
  .fg-dashed-frame {
    background: rgba(22, 27, 34, 0.72) !important;
    border-color: #6b3c1c !important;
  }
  .fg-hero h1, .fg-page-banner h2, .fg-section-head h2, .fg-feat-title, .fg-course-title, .fg-join-title, .fg-card-header {
    color: #f8fafc !important;
  }
  .fg-hero p, .fg-page-banner .sub, .fg-section-head p, .fg-feat-desc, .fg-course-sub, .fg-join-sub {
    color: #a8b3c7 !important;
  }
  .fg-preview-card, .fg-preview-line, .fg-float-badge,
  div[data-testid="stVerticalBlockBorderWrapper"],
  div[data-testid="stExpander"] {
    background: #161b22 !important;
    border-color: #2d3545 !important;
    color: #f8fafc !important;
  }
  .fg-preview-meta, .fg-float-sub { color: #94a3b8 !important; }
  .fg-preview-gloss { background: #362112 !important; color: #ffa866 !important; }
  .fg-preview-math { background: #1e2430 !important; color: #f8fafc !important; }
  .fg-card-header { background: #1e2430 !important; border-color: #2d3545 !important; }
  .fg-stat-chip, .fg-pill-white { background: #1e2430 !important; color: #f8fafc !important; border-color: #2d3545 !important; }
  .fg-pill-peach { background: #362112 !important; color: #ffa866 !important; }
  .fg-pill-green { background: #052e16 !important; color: #86efac !important; border-color: #166534 !important; }
  .fg-pill-yellow { background: #422006 !important; color: #fde68a !important; border: 1px solid #854d0e !important; }
  .fg-pill-dark { background: #2d3545 !important; color: #f8fafc !important; }
  div[data-testid="stAlert"] {
    background: #161b22 !important;
    border: 1px solid #2d3545 !important;
    color: #e2e8f0 !important;
  }
  div[data-testid="stAlert"] p,
  div[data-testid="stAlert"] div {
    color: #e2e8f0 !important;
  }
  div[data-testid="stTabs"] [role="tablist"] {
    border-bottom-color: #2d3545 !important;
  }
  div[data-testid="stTabs"] button[role="tab"] {
    background: #1c222d !important;
    border-color: #364154 !important;
    color: #cbd5e1 !important;
  }
  div[data-testid="stTabs"] button[role="tab"] * { color: #cbd5e1 !important; }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #f77e23 !important;
    border-color: #f77e23 !important;
  }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] * { color: #ffffff !important; }
  div[data-testid="stButtonGroup"] > div {
    background: #161b22 !important;
    border-color: #2d3545 !important;
    box-shadow: none !important;
  }
  div[data-testid="stButtonGroup"] button {
    background: transparent !important;
    color: #cbd5e1 !important;
    border-color: transparent !important;
  }
  div[data-testid="stButtonGroup"] button:hover {
    background: #1e2430 !important;
    color: #ffa866 !important;
    border-color: #364154 !important;
  }
  div[data-testid="stButtonGroup"] button[aria-checked="true"],
  div[data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
  div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {
    background: #f77e23 !important;
    color: #ffffff !important;
    border-color: #f77e23 !important;
  }
  button[kind="secondary"],
  div[data-testid="stDownloadButton"] button,
  div[data-testid="stPopover"] > button {
    background: #1c222d !important;
    border-color: #364154 !important;
    color: #ffa866 !important;
  }
  button[kind="secondary"] *,
  div[data-testid="stDownloadButton"] button *,
  div[data-testid="stPopover"] > button * { color: #ffa866 !important; }
  div[data-testid="stPopoverBody"] {
    background: #161b22 !important;
    border: 1px solid #364154 !important;
    color: #f8fafc !important;
  }
  div[data-testid="stFileUploader"] section,
  div[data-testid="stFileUploaderDropzone"] {
    background: #161b22 !important;
    border-color: #364154 !important;
    color: #e2e8f0 !important;
  }
  pre, code:not(.katex):not(.katex *) {
    background: #161b22 !important;
    color: #e2e8f0 !important;
  }
  input[type="text"], textarea, div[data-baseweb="select"] > div {
    background: #161b22 !important;
    border-color: #364154 !important;
    color: #f8fafc !important;
  }
  label, .stMarkdown, .stCaption, [data-testid="stWidgetLabel"] p, .katex { color: #e2e8f0 !important; }
</style>
""",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Brand Top Bar (hidden cleanly during Student Focus / Theater Mode)
# ---------------------------------------------------------------------------

_in_focus = bool(st.session_state.focus_mode and st.session_state.page == "join")

if not _in_focus:
    hdr_l, hdr_m, hdr_r = st.columns([6.5, 1.8, 1.7])
    with hdr_l:
        st.markdown(
            f'<div class="fg-brand">'
            f'  <span class="fg-brand-mark">{BRAND_SVG}</span>'
            f'  <span>Lecture<span class="fg-brand-accent">Lens</span></span>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with hdr_m:
        dark_lbl = (
            tr(lang, "dark_mode_on")
            if st.session_state.full_dark_mode
            else tr(lang, "dark_mode_off")
        )
        if st.button(dark_lbl, key="global_dark_toggle", use_container_width=True):
            st.session_state.full_dark_mode = not st.session_state.full_dark_mode
            st.rerun()
    with hdr_r:
        next_lang = "en" if lang == "id" else "id"
        if st.button(f"{lang.upper()} / {next_lang.upper()}", use_container_width=True):
            st.session_state.ui_lang = next_lang
            st.rerun()

if not health:
    st.error(tr(lang, "backend_offline", url=backend_http))
    st.stop()

# Compact Horizontal Segmented Navigation (hidden during QR entry or Focus Mode)
if not _in_focus and not (st.session_state.student_qr_entry and st.session_state.page == "join"):
    NAV_PAGES = ["home", "create", "host", "join", "transcript"]
    nav_labels = {
        "home": tr(lang, "nav_home"),
        "create": tr(lang, "nav_create"),
        "host": tr(lang, "nav_host"),
        "join": tr(lang, "nav_student"),
        "transcript": tr(lang, "nav_transcript"),
    }
    if (
        "top_nav_control" not in st.session_state
        or st.session_state.get("_nav_page_mirror") != st.session_state.page
    ):
        st.session_state.top_nav_control = st.session_state.page
        st.session_state._nav_page_mirror = st.session_state.page

    st.segmented_control(
        "Navigation",
        options=NAV_PAGES,
        format_func=lambda p: nav_labels[p],
        key="top_nav_control",
        on_change=_on_top_nav_change,
        label_visibility="collapsed",
    )


# ---------------------------------------------------------------------------
# PAGE 1: HOME (Figma Online Educational Platform Layout)
# ---------------------------------------------------------------------------

if st.session_state.page == "home":
    sessions = api.list_sessions()
    db_badge = (
        "Supabase PostgreSQL"
        if health.get("database") == "supabase-postgresql"
        else tr(lang, "hero_db_cloud")
    )
    gem_badge = (
        f"Gemini {health.get('gemini_model', 'Flash')}"
        if health.get("gemini_configured")
        else tr(lang, "hero_math_smart")
    )

    hero_h1 = (
        f'Teks Kuliah Langsung<br>untuk Masa <span class="fg-accent-word">Depan{UNDERLINE_SVG}</span>'
        if lang == "id"
        else f'Accessible Live Captions<br>for the <span class="fg-accent-word">Future{UNDERLINE_SVG}</span>'
    )
    hero_sub = (
        "Dosen berbicara dari satu perangkat, teks real-time dengan rumus KaTeX otomatis, glosarium kuliah, dan Study Guide PDF rapi langsung hadir di HP setiap mahasiswa."
        if lang == "id"
        else "Speak from one host device while live captions, automatic KaTeX math, glossary matching, and polished AI study guides stream directly to every student phone."
    )
    preview_line_1 = (
        'Hari ini kita bahas <span class="fg-preview-gloss">Integral Riemann</span> dan '
        '<span class="fg-preview-math">∫ 5x² dx <span class="fg-preview-auto">otomatis</span></span>'
        if lang == "id"
        else 'Today we cover <span class="fg-preview-gloss">Riemann Integral</span> and '
        '<span class="fg-preview-math">∫ 5x² dx <span class="fg-preview-auto">auto</span></span>'
    )
    preview_line_2 = (
        'Lalu turunan <span class="fg-preview-math">d/dx (2x⁵) <span class="fg-preview-auto">otomatis</span></span> '
        'disusun rapi jadi panduan belajar.'
        if lang == "id"
        else 'Then derivative <span class="fg-preview-math">d/dx (2x⁵) <span class="fg-preview-auto">auto</span></span> '
        'is polished into clean study paragraphs.'
    )

    st.markdown(
        f'<div class="fg-hero">'
        f'  <div class="fg-hero-arch" aria-hidden="true"></div>'
        f'  <div class="fg-hero-grid">'
        f'    <div class="fg-hero-copy">'
        f'      <h1>{hero_h1}</h1>'
        f'      <p>{_esc(hero_sub)}</p>'
        f'      <div class="fg-hero-stats">'
        f'        <span class="fg-stat-chip"><span class="fg-dot-ok"></span>{_esc(db_badge)}</span>'
        f'        <span class="fg-stat-chip">{_esc(gem_badge)}</span>'
        f'        <span class="fg-stat-chip">{_esc(tr(lang, "hero_saved_sessions", count=len(sessions)))}</span>'
        f'      </div>'
        f'    </div>'
        f'    <div class="fg-hero-visual">'
        f'      <div class="fg-dashed-frame">'
        f'        <div class="fg-preview-card">'
        f'          <div class="fg-preview-top">'
        f'            <span class="fg-live-dot-pill"><span class="fg-dot-live"></span>{_esc(tr(lang, "status_live"))}</span>'
        f'            <span class="fg-preview-meta">KALK-2026</span>'
        f'          </div>'
        f'          <div class="fg-preview-line">{preview_line_1}</div>'
        f'          <div class="fg-preview-line">{preview_line_2}</div>'
        f'        </div>'
        f'        <div class="fg-float-badge">'
        f'          <div class="fg-float-icon">{ICON_SPARK_SVG}</div>'
        f'          <div>'
        f'            <div class="fg-float-title">{_esc(tr(lang, "hero_float_title"))}</div>'
        f'            <div class="fg-float-sub">{_esc(tr(lang, "hero_float_sub"))}</div>'
        f'          </div>'
        f'        </div>'
        f'      </div>'
        f'    </div>'
        f'  </div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Hero Action CTAs (Primary Orange + Crisp White Secondary)
    cta1, cta2 = st.columns(2)
    with cta1:
        if st.button(
            tr(lang, "btn_create"),
            key="home_create",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.created_room = None
            navigate("create")
    with cta2:
        if st.button(
            tr(lang, "btn_demo"),
            key="home_demo",
            use_container_width=True,
        ):
            is_id = lang == "id"
            demo = api.create_session(
                {
                    "course_title": "Kalkulus II (Demo)" if is_id else "Calculus II (Demo)",
                    "course_code": "KALK2",
                    "topic": (
                        "Bab 4 — Integral Tentu & Konvergensi"
                        if is_id
                        else "Chapter 4 — Definite Integrals & Convergence"
                    ),
                    "date": datetime.date.today().isoformat(),
                    "language": "id-ID" if is_id else "en-US",
                    "glossary": [
                        "Integral Riemann",
                        "Eigenvalue",
                        "Transformasi Fourier",
                        "Konvergensi",
                        "Persamaan Diferensial",
                    ]
                    if is_id
                    else [
                        "Riemann Integral",
                        "Eigenvalue",
                        "Fourier Transform",
                        "Convergence",
                        "Differential Equation",
                    ],
                }
            )
            navigate("host", demo["id"])

    # 3 Soft Peach Feature Cards (Matching Figma Live Chat / Examination / Competition Row)
    if lang == "id":
        feats = [
            (ICON_MIC_SVG, "Teks Kuliah Langsung", "Tombol mikrofon besar ramah HP & sinkronisasi real-time via QR ruangan langsung."),
            (ICON_MATH_SVG, "KaTeX & Glosarium", "Rumus integral, turunan, pangkat, serta istilah teknis dosen terdeteksi otomatis."),
            (ICON_BOOK_SVG, "Study Guide Akademik", "Transkrip mentah otomatis dirapikan jadi paragraf utuh siap ekspor PDF & DOCX."),
        ]
    else:
        feats = [
            (ICON_MIC_SVG, "Live Captions", "Large touch-friendly host mic & instant student access via direct room QR scan."),
            (ICON_MATH_SVG, "KaTeX & Glossary", "Spoken integrals, derivatives, powers, and course jargon formatted automatically."),
            (ICON_BOOK_SVG, "AI Study Guide", "Post-session async refinement turns choppy speech into polished PDF & DOCX notes."),
        ]

    feat_cards_html = "".join(
        f'<div class="fg-feat-card">'
        f'  <div class="fg-feat-icon">{icon}</div>'
        f'  <div class="fg-feat-title">{_esc(title)}</div>'
        f'  <div class="fg-feat-desc">{_esc(desc)}</div>'
        f'</div>'
        for icon, title, desc in feats
    )
    st.markdown(f'<div class="fg-features-grid">{feat_cards_html}</div>', unsafe_allow_html=True)

    # Quick Join Room Section (Warm Peach Callout + Floating White Form Card)
    st.markdown(
        f'<div class="fg-join-band">'
        f'  <div class="fg-join-left">'
        f'    <div class="fg-join-icon">{ICON_QR_SVG}</div>'
        f'    <div>'
        f'      <div class="fg-join-title">{_esc(tr(lang, "join_band_title"))}</div>'
        f'      <div class="fg-join-sub">{_esc(tr(lang, "join_band_sub"))}</div>'
        f'    </div>'
        f'  </div>'
        f'  <span class="fg-pill fg-pill-white">{_esc(tr(lang, "join_band_pill"))}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        jc1, jc2 = st.columns([7, 3])
        with jc1:
            join_raw = st.text_input(
                tr(lang, "btn_join"),
                placeholder=tr(lang, "join_placeholder"),
                label_visibility="collapsed",
            )
        with jc2:
            if st.button(
                tr(lang, "btn_join_room"),
                type="primary",
                use_container_width=True,
            ):
                code = extract_session_code(join_raw)
                if code:
                    navigate("join", code)
                else:
                    st.warning(tr(lang, "join_placeholder"))

    # Centered Section Header (Matching Figma "Explore Our Popular Course")
    st.markdown(
        f'<div class="fg-section-head">'
        f'  <h2>{_esc(tr(lang, "past_sessions"))}</h2>'
        f'  <p>{_esc(tr(lang, "home_sessions_sub"))}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if not sessions:
        st.info(tr(lang, "no_sessions"))
    else:
        with st.container(border=True):
            sf1, sf2 = st.columns([7, 3])
            with sf1:
                home_query = st.text_input(
                    "Search sessions",
                    placeholder=tr(lang, "home_search_placeholder"),
                    label_visibility="collapsed",
                    key="home_session_search",
                )
            with sf2:
                status_filter = st.selectbox(
                    "Status filter",
                    options=["all", "live", "ended"],
                    format_func=lambda k: tr(
                        lang,
                        "filter_all"
                        if k == "all"
                        else "filter_live"
                        if k == "live"
                        else "filter_ended",
                    ),
                    label_visibility="collapsed",
                    key="home_status_filter",
                )

        filtered_sessions = sessions
        if home_query.strip():
            hq = home_query.strip().lower()
            filtered_sessions = [
                s
                for s in filtered_sessions
                if hq in s["course_title"].lower()
                or hq in s["topic"].lower()
                or hq in s["id"].lower()
            ]
        if status_filter == "live":
            filtered_sessions = [s for s in filtered_sessions if s["status"] in ("live", "paused")]
        elif status_filter == "ended":
            filtered_sessions = [s for s in filtered_sessions if s["status"] == "ended"]

        if not filtered_sessions:
            st.info(tr(lang, "no_matching_sessions"))

        for s in filtered_sessions:
            tile_bg, mono = subject_visual(s["course_title"])
            status_cls = (
                "fg-pill-orange"
                if s["status"] == "live"
                else "fg-pill-yellow"
                if s["status"] == "paused"
                else "fg-pill-green"
            )
            status_lbl = (
                f'<span class="fg-dot-live"></span>{_esc(tr(lang, "status_live"))}'
                if s["status"] == "live"
                else _esc(tr(lang, "status_paused"))
                if s["status"] == "paused"
                else _esc(tr(lang, "status_ended"))
            )
            seg_lbl = tr(lang, "segments_count", count=s["caption_count"])
            with st.container(border=True):
                left, right = st.columns([5.4, 4.6])
                with left:
                    st.markdown(
                        f'<div class="fg-course-row">'
                        f'  <div class="fg-course-tile" style="background:{tile_bg};">{_esc(mono)}</div>'
                        f'  <div>'
                        f'    <div class="fg-course-title">{_esc(s["course_title"])}</div>'
                        f'    <div class="fg-course-sub">{_esc(s["topic"])}</div>'
                        f'    <div class="fg-pill-row" style="margin:6px 0 0;">'
                        f'      <span class="fg-pill {status_cls}">{status_lbl}</span>'
                        f'      <span class="fg-pill fg-pill-peach fg-pill-mono">{_esc(s["id"])}</span>'
                        f'      <span class="fg-pill fg-pill-white fg-pill-mono">{_esc(seg_lbl)}</span>'
                        f'    </div>'
                        f'  </div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                with right:
                    st.write("")
                    b1, b2, b3, b4 = st.columns(4)
                    with b1:
                        if st.button(tr(lang, "btn_host_short"), key=f"h_{s['id']}", use_container_width=True):
                            navigate("host", s["id"])
                    with b2:
                        if st.button(tr(lang, "btn_join_short"), key=f"j_{s['id']}", use_container_width=True):
                            navigate("join", s["id"])
                    with b3:
                        if st.button(tr(lang, "btn_notes_short"), key=f"t_{s['id']}", use_container_width=True):
                            navigate("transcript", s["id"])
                    with b4:
                        with st.popover(tr(lang, "btn_delete"), use_container_width=True):
                            st.caption(tr(lang, "delete_confirm_prompt", code=s["id"]))
                            if st.button(
                                tr(lang, "btn_confirm_delete"),
                                key=f"d_{s['id']}",
                                type="primary",
                                use_container_width=True,
                            ):
                                api.delete_session(s["id"])
                                if st.session_state.active_session_id == s["id"]:
                                    st.session_state.active_session_id = ""
                                if (
                                    st.session_state.created_room
                                    and st.session_state.created_room.get("id") == s["id"]
                                ):
                                    st.session_state.created_room = None
                                st.rerun()

        if _allow_bulk_delete():
            with st.expander(tr(lang, "manage_history"), expanded=False):
                confirm_wipe = st.checkbox(
                    tr(lang, "confirm_delete_all"),
                    key="confirm_delete_all_sessions",
                )
                if st.button(
                    tr(lang, "btn_delete_all"),
                    type="primary",
                    disabled=not confirm_wipe,
                    use_container_width=True,
                ):
                    api.delete_all_sessions()
                    st.session_state.active_session_id = ""
                    st.session_state.created_room = None
                    st.rerun()


# ---------------------------------------------------------------------------
# PAGE 2: CREATE SESSION
# ---------------------------------------------------------------------------

elif st.session_state.page == "create":
    if st.session_state._reset_create_form:
        st.session_state.glossary_draft = ""
        st.session_state.create_title_draft = ""
        st.session_state.create_code_draft = ""
        st.session_state.create_topic_draft = ""
        st.session_state._last_applied_preset = None
        st.session_state.last_uploaded_glossary_file_id = None
        st.session_state.last_uploaded_glossary_count = 0
        st.session_state._reset_create_form = False

    created = st.session_state.created_room
    if created:
        st.markdown(
            page_banner_html(
                f'<span class="fg-pill fg-pill-orange">{_esc(tr(lang, "pill_room_ready"))}</span>'
                f'<span class="fg-pill fg-pill-white fg-pill-mono">{_esc(created["id"])}</span>',
                created["course_title"],
                tr(lang, "qr_banner_subtitle", topic=created["topic"]),
            ),
            unsafe_allow_html=True,
        )
        join_url = f"{public_app_url}/?page=join&session={created['id']}"
        mount_room_qr_card(
            session_id=created["id"],
            fallback_origin=public_app_url,
            server_join_url=join_url,
            qr_data_url=make_qr_data_url(join_url),
            ui_lang=lang,
        )
        st.write("")
        c_a, c_b = st.columns(2)
        with c_a:
            if st.button(
                tr(lang, "open_host"), type="primary", use_container_width=True
            ):
                sid = created["id"]
                st.session_state.created_room = None
                navigate("host", sid)
        with c_b:
            if st.button(tr(lang, "open_student"), use_container_width=True):
                sid = created["id"]
                st.session_state.created_room = None
                navigate("join", sid)
    else:
        st.markdown(
            page_banner_html(
                f'<span class="fg-pill fg-pill-orange">{_esc(tr(lang, "pill_lecturer_studio"))}</span>',
                tr(lang, "create_title"),
                tr(lang, "create_subtitle"),
            ),
            unsafe_allow_html=True,
        )

        past_with_glossary = [
            s for s in api.list_sessions() if s.get("glossary")
        ]

        with st.container(border=True):
            up_col1, up_col2 = st.columns([5.2, 4.8])
            with up_col1:
                csv_file = st.file_uploader(
                    tr(lang, "upload_csv"), type=["csv", "txt"], key="glossary_csv"
                )
                if csv_file is None:
                    st.session_state.last_uploaded_glossary_file_id = None
                    st.session_state.last_uploaded_glossary_count = 0
                else:
                    fid = getattr(csv_file, "file_id", None) or f"{csv_file.name}:{csv_file.size}"
                    if fid != st.session_state.last_uploaded_glossary_file_id:
                        imported = parse_csv_glossary(
                            csv_file.getvalue().decode("utf-8", errors="ignore")
                        )
                        existing = [
                            x.strip()
                            for x in st.session_state.glossary_draft.splitlines()
                            if x.strip()
                        ]
                        merged = list(dict.fromkeys(existing + imported))
                        st.session_state.glossary_draft = "\n".join(merged)
                        st.session_state.last_uploaded_glossary_file_id = fid
                        st.session_state.last_uploaded_glossary_count = len(imported)
                    st.success(
                        tr(
                            lang,
                            "csv_imported_ok",
                            count=st.session_state.last_uploaded_glossary_count,
                        )
                    )
            with up_col2:
                preset_keys = list(GLOSSARY_PRESETS.keys())
                chosen_preset = st.selectbox(
                    tr(lang, "preset_label"),
                    options=preset_keys,
                    format_func=lambda k: str(
                        GLOSSARY_PRESETS[k]["label_id" if lang == "id" else "label_en"]
                    ),
                    key="glossary_preset_select",
                )
                if st.button(
                    tr(lang, "btn_load_preset"),
                    use_container_width=True,
                ):
                    p = GLOSSARY_PRESETS[chosen_preset]
                    prev_key = st.session_state._last_applied_preset
                    prev_p = GLOSSARY_PRESETS.get(prev_key) if prev_key else None
                    prev_titles = (
                        {str(prev_p["course_title_id"]), str(prev_p["course_title_en"])}
                        if prev_p
                        else set()
                    )
                    prev_codes = {str(prev_p["course_code"])} if prev_p else set()
                    prev_topics = (
                        {str(prev_p["topic_id"]), str(prev_p["topic_en"])}
                        if prev_p
                        else set()
                    )

                    st.session_state.glossary_draft = "\n".join(p["terms"])  # type: ignore[arg-type]
                    cur_title = st.session_state.create_title_draft.strip()
                    cur_code = st.session_state.create_code_draft.strip()
                    cur_topic = st.session_state.create_topic_draft.strip()

                    if not cur_title or cur_title in prev_titles:
                        st.session_state.create_title_draft = str(
                            p["course_title_id" if lang == "id" else "course_title_en"]
                        )
                    if not cur_code or cur_code in prev_codes:
                        st.session_state.create_code_draft = str(p["course_code"])
                    if not cur_topic or cur_topic in prev_topics:
                        st.session_state.create_topic_draft = str(
                            p["topic_id" if lang == "id" else "topic_en"]
                        )
                    st.session_state._last_applied_preset = chosen_preset
                    st.rerun()

            if past_with_glossary:
                rg1, rg2 = st.columns([7, 3])
                with rg1:
                    reuse_idx = st.selectbox(
                        tr(lang, "reuse_course_glossary"),
                        options=list(range(len(past_with_glossary))),
                        format_func=lambda i: (
                            f"{past_with_glossary[i]['course_title']} — "
                            f"{past_with_glossary[i]['topic']} "
                            f"({tr(lang, 'preset_terms_count', count=len(past_with_glossary[i]['glossary']))})"
                        ),
                        key="reuse_course_glossary_select",
                    )
                with rg2:
                    st.write("")
                    st.write("")
                    if st.button(
                        tr(lang, "btn_apply_glossary"),
                        key="btn_apply_prev_glossary",
                        use_container_width=True,
                    ):
                        chosen = past_with_glossary[reuse_idx]
                        st.session_state.glossary_draft = "\n".join(chosen["glossary"])
                        if not st.session_state.create_title_draft.strip():
                            st.session_state.create_title_draft = chosen["course_title"]
                        st.session_state._last_applied_preset = None
                        st.rerun()

            with st.form("create_session_form"):
                col_a, col_b = st.columns([7, 3])
                with col_a:
                    course_title = st.text_input(
                        tr(lang, "course_title"),
                        key="create_title_draft",
                        placeholder=tr(lang, "placeholder_course_title"),
                    )
                with col_b:
                    course_code = st.text_input(
                        tr(lang, "course_code"),
                        key="create_code_draft",
                        placeholder="KALK202",
                    )
                topic = st.text_input(
                    tr(lang, "topic"),
                    key="create_topic_draft",
                    placeholder=tr(lang, "placeholder_topic"),
                )
                col_c, col_d = st.columns(2)
                with col_c:
                    sess_date = st.date_input(tr(lang, "date"), value=datetime.date.today())
                with col_d:
                    speech_lang = st.selectbox(
                        tr(lang, "speech_lang"),
                        options=["id-ID", "en-US"],
                        index=0 if lang == "id" else 1,
                    )
                glossary_text = st.text_area(
                    tr(lang, "glossary_label"),
                    key="glossary_draft",
                    height=120,
                    help=tr(lang, "glossary_help"),
                )
                submitted = st.form_submit_button(
                    tr(lang, "start_session"),
                    type="primary",
                    use_container_width=True,
                )

        if submitted:
            if not course_title.strip() or not topic.strip():
                st.error(tr(lang, "err_course_topic_required"))
            else:
                terms = [t.strip() for t in glossary_text.splitlines() if t.strip()]
                room = api.create_session(
                    {
                        "course_title": course_title.strip(),
                        "course_code": course_code.strip() or None,
                        "topic": topic.strip(),
                        "date": sess_date.isoformat(),
                        "language": speech_lang,
                        "glossary": terms,
                    }
                )
                st.session_state.created_room = room
                st.session_state.active_session_id = room["id"]
                st.session_state._reset_create_form = True
                st.rerun()


# ---------------------------------------------------------------------------
# PAGE 3: HOST LIVE SCREEN
# ---------------------------------------------------------------------------

elif st.session_state.page == "host":
    sid = st.session_state.active_session_id
    if not sid:
        sessions = api.list_sessions()
        if sessions:
            sid = sessions[0]["id"]
            st.session_state.active_session_id = sid
    sess = api.get_session(sid) if sid else None

    if not sess:
        st.info(tr(lang, "host_select_first"))
        if st.button(tr(lang, "btn_create"), type="primary"):
            navigate("create")
        st.stop()

    st.markdown(
        page_banner_html(
            f'<span class="fg-pill fg-pill-orange fg-pill-mono">{_esc(tr(lang, "pill_host", code=sess["id"]))}</span>'
            f'<span class="fg-pill fg-pill-white fg-pill-mono">{_esc(sess["date"])}</span>',
            sess["course_title"],
            sess["topic"],
        ),
        unsafe_allow_html=True,
    )

    join_url = f"{public_app_url}/?page=join&session={sess['id']}"
    with st.expander(tr(lang, "share_qr_expander", code=sess["id"]), expanded=False):
        mount_room_qr_card(
            session_id=sess["id"],
            fallback_origin=public_app_url,
            server_join_url=join_url,
            qr_data_url=make_qr_data_url(join_url),
            ui_lang=lang,
        )

    if not getattr(api, "is_embedded", False):
        render_host_live_console(
            session=sess,
            ws_base_url=backend_ws,
            http_base_url=public_backend_http,
            ui_lang=lang,
        )
    else:
        if "demo_cursor" not in st.session_state:
            st.session_state.demo_cursor = 0

        demo_lines = (
            [
                "Selamat pagi, hari ini kita bahas Integral Riemann dan Konvergensi deret.",
                "Perhatikan integral dari 5x² dan hitung de per de ex dari 2x pangkat 5.",
                "Pada metode eiginvalue kita menjumpai akar dari x tambah satu sebelum Transformasi Fourier.",
                "Cek papan sebelah kiri [unclear] lalu evaluasi limit x menuju nol dari sin x per x.",
            ]
            if sess["language"].startswith("id")
            else [
                "Good morning everyone, today we study Riemann Integral and Convergence.",
                "Consider the integral from zero to one of x squared dx and derivative of y with respect to x.",
                "In eiginvalue decomposition we encounter square root of x plus one before Fourier Transform.",
                "Check the board [unclear] then compute limit as x approaches zero of sin x over x.",
            ]
        )

        host_caps = api.list_captions(sess["id"])

        utterance, action = mount_host_mic_console(
            session_id=sess["id"],
            speech_lang=sess["language"],
            ui_lang=lang,
            caption_count=len(host_caps),
        )

        if utterance and isinstance(utterance, dict):
            uid = str(utterance.get("id", ""))
            txt = str(utterance.get("text", "")).strip()
            if uid and txt and uid not in st.session_state.seen_utterance_ids:
                st.session_state.seen_utterance_ids.add(uid)
                api.submit_caption(
                    sess["id"],
                    txt,
                    confidence=float(utterance.get("confidence", 0.92)),
                )
                host_caps = api.list_captions(sess["id"])

        if action and isinstance(action, dict):
            ats = int(action.get("ts", 0))
            if ats and ats != st.session_state.last_action_ts:
                st.session_state.last_action_ts = ats
                atype = action.get("type")
                if atype == "pause":
                    api.patch_session(sess["id"], {"status": "paused"})
                elif atype == "resume":
                    api.patch_session(sess["id"], {"status": "live"})
                elif atype == "language" and action.get("language"):
                    api.patch_session(sess["id"], {"language": action["language"]})
                elif atype == "demo_one":
                    line = demo_lines[st.session_state.demo_cursor % len(demo_lines)]
                    st.session_state.demo_cursor += 1
                    api.submit_caption(sess["id"], line)
                    host_caps = api.list_captions(sess["id"])
                elif atype == "end":
                    api.patch_session(sess["id"], {"status": "ended"})
                    navigate("transcript", sess["id"])

        with st.container(border=True):
            with st.form("embedded_manual_caption", clear_on_submit=True):
                m1, m2 = st.columns([8, 2])
                with m1:
                    u_in = st.text_input(
                        "Caption",
                        placeholder=tr(lang, "host_manual_placeholder"),
                        label_visibility="collapsed",
                    )
                with m2:
                    if st.form_submit_button(
                        tr(lang, "btn_send"),
                        type="primary",
                        use_container_width=True,
                    ):
                        if u_in.strip():
                            api.submit_caption(sess["id"], u_in.strip())
                            st.rerun()

        st.markdown(tr(lang, "live_transcript_heading"))
        if host_caps:
            host_defs = get_cached_glossary_definitions(
                sess["id"],
                tuple(sess.get("glossary") or []),
                len(host_caps),
                lang,
                sess["course_title"],
                sess["topic"],
                host_caps,
            )
            render_katex_transcript_list(
                host_caps,
                ui_lang=lang,
                glossary_defs=host_defs,
                force_dark=st.session_state.full_dark_mode,
            )
        else:
            st.info(tr(lang, "host_no_captions"))

    # Live Mid-Lecture Glossary Editor (works in both FastAPI and Embedded modes!)
    all_host_caps = api.list_captions(sess["id"])
    with st.expander(
        f"{tr(lang, 'live_glossary_title')} ({len(sess.get('glossary') or [])})",
        expanded=False,
    ):
        if sess.get("glossary"):
            g_chips = "".join(
                f'<span class="fg-pill fg-pill-peach">{_esc(g)}</span>'
                for g in sess["glossary"]
            )
            st.markdown(
                f'<div class="fg-pill-row" style="margin-bottom:10px;">{g_chips}</div>',
                unsafe_allow_html=True,
            )
        with st.form("live_add_glossary_form", clear_on_submit=True):
            lg1, lg2 = st.columns([7.5, 2.5])
            with lg1:
                new_terms_raw = st.text_input(
                    "New terms",
                    placeholder=tr(lang, "live_glossary_placeholder"),
                    label_visibility="collapsed",
                )
            with lg2:
                if st.form_submit_button(
                    tr(lang, "btn_add_terms"),
                    type="primary",
                    use_container_width=True,
                ):
                    added_terms = [
                        x.strip()
                        for x in re.split(r"[,;\n]", new_terms_raw)
                        if x.strip()
                    ]
                    if added_terms:
                        merged_g = list(
                            dict.fromkeys((sess.get("glossary") or []) + added_terms)
                        )
                        api.patch_session(sess["id"], {"glossary": merged_g})
                        st.toast(tr(lang, "toast_terms_added", count=len(added_terms)))
                        st.rerun()

    # Inline Host Caption Edit / Delete (fixes ASR typos & re-parses KaTeX live!)
    if all_host_caps:
        with st.expander(tr(lang, "live_edit_title"), expanded=False):
            rev_caps = list(reversed(all_host_caps))
            sel_idx = st.selectbox(
                tr(lang, "edit_select_line"),
                options=list(range(len(rev_caps))),
                format_func=lambda i: (
                    f"#{rev_caps[i]['seq']} — {rev_caps[i]['processed_text'][:78]}"
                ),
                key="host_edit_cap_select",
            )
            target_cap = rev_caps[sel_idx]
            edited_txt = st.text_input(
                tr(lang, "edit_input_label"),
                value=target_cap["raw_text"],
                key=f"host_edit_txt_{target_cap['seq']}",
            )
            ec1, ec2 = st.columns([7, 3])
            with ec1:
                if st.button(
                    tr(lang, "btn_save_reparse"),
                    type="primary",
                    key="btn_save_edited_cap",
                    use_container_width=True,
                ):
                    if edited_txt.strip():
                        api.update_caption(
                            sess["id"], int(target_cap["seq"]), edited_txt.strip()
                        )
                        st.toast(tr(lang, "toast_line_updated", seq=target_cap["seq"]))
                        st.rerun()
            with ec2:
                if st.button(
                    tr(lang, "btn_delete_line"),
                    key="btn_delete_edited_cap",
                    use_container_width=True,
                ):
                    api.delete_caption(sess["id"], int(target_cap["seq"]))
                    st.toast(tr(lang, "toast_line_deleted", seq=target_cap["seq"]))
                    st.rerun()

    with st.expander(tr(lang, "upload_audio_title"), expanded=False):
        st.caption(tr(lang, "upload_audio_help"))
        audio_file = st.file_uploader(
            "Audio file",
            type=["mp3", "wav", "m4a", "ogg", "webm", "flac"],
            label_visibility="collapsed",
        )
        if audio_file is not None:
            st.audio(audio_file.getvalue())
            if st.button(
                tr(lang, "btn_transcribe_audio"),
                type="primary",
                use_container_width=True,
            ):
                with st.spinner(tr(lang, "spinner_transcribing")):
                    try:
                        added = api.transcribe_audio_file(
                            session_id=sess["id"],
                            filename=audio_file.name,
                            data=audio_file.getvalue(),
                            content_type=audio_file.type or "audio/mpeg",
                            language=sess["language"],
                        )
                        st.success(tr(lang, "transcribe_success", count=len(added)))
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))


# ---------------------------------------------------------------------------
# PAGE 4: STUDENT CAPTION SCREEN
# ---------------------------------------------------------------------------

elif st.session_state.page == "join":
    sid = st.session_state.active_session_id
    if not sid:
        st.markdown(
            page_banner_html(
                f'<span class="fg-pill fg-pill-orange">{_esc(tr(lang, "pill_student_room"))}</span>',
                tr(lang, "btn_join"),
                tr(lang, "student_join_subtitle"),
            ),
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            code_in = st.text_input(tr(lang, "join_placeholder"))
            if st.button(
                tr(lang, "btn_join_room"),
                type="primary",
                use_container_width=True,
            ):
                c = extract_session_code(code_in)
                if c:
                    navigate("join", c)
        st.stop()

    sess = api.get_session(sid)
    if not sess:
        st.error(tr(lang, "room_not_found", code=sid))
        if st.button(tr(lang, "nav_home"), type="primary"):
            navigate("home")
        st.stop()

    status_pill = (
        f'<span class="fg-pill fg-pill-yellow">{_esc(tr(lang, "status_paused"))}</span>'
        if sess["status"] == "paused"
        else f'<span class="fg-pill fg-pill-green">{_esc(tr(lang, "status_ended"))}</span>'
        if sess["status"] == "ended"
        else f'<span class="fg-pill fg-pill-orange"><span class="fg-dot-live"></span>{_esc(tr(lang, "status_live"))}</span>'
    )
    if not st.session_state.focus_mode:
        st.markdown(
            page_banner_html(
                f'{status_pill}<span class="fg-pill fg-pill-white fg-pill-mono">{_esc(tr(lang, "pill_room", code=sess["id"]))}</span>',
                sess["course_title"],
                sess["topic"],
            ),
            unsafe_allow_html=True,
        )

    s_nav1, s_nav2, s_nav3, s_nav4 = st.columns(4)
    with s_nav1:
        if st.button(
            tr(lang, "exit_focus")
            if st.session_state.focus_mode
            else tr(lang, "focus_mode"),
            key="stu_focus_toggle",
            type="primary" if st.session_state.focus_mode else "secondary",
            use_container_width=True,
        ):
            st.session_state.focus_mode = not st.session_state.focus_mode
            st.rerun()
    with s_nav2:
        if st.button(
            tr(lang, "dark_mode_on")
            if st.session_state.full_dark_mode
            else tr(lang, "full_dark_mode"),
            key="stu_dark_toggle",
            use_container_width=True,
        ):
            st.session_state.full_dark_mode = not st.session_state.full_dark_mode
            st.rerun()
    with s_nav3:
        if st.button(tr(lang, "nav_transcript"), key="stu_to_tr", use_container_width=True):
            st.session_state.focus_mode = False
            navigate("transcript", sess["id"])
    with s_nav4:
        if st.button(tr(lang, "nav_home"), key="stu_to_home", use_container_width=True):
            st.session_state.focus_mode = False
            navigate("home")

    stu_init_caps = api.list_captions(sess["id"])
    stu_defs = get_cached_glossary_definitions(
        sess["id"],
        tuple(sess.get("glossary") or []),
        len(stu_init_caps),
        lang,
        sess["course_title"],
        sess["topic"],
        stu_init_caps,
    )

    if not getattr(api, "is_embedded", False):
        render_student_live_console(
            session=sess,
            ws_base_url=backend_ws,
            http_base_url=public_backend_http,
            student_id=st.session_state.student_id,
            ui_lang=lang,
            glossary_defs=stu_defs,
            force_dark=st.session_state.full_dark_mode,
            tall_mode=st.session_state.focus_mode,
        )
    else:
        if "stu_pause_poll" not in st.session_state:
            st.session_state.stu_pause_poll = False

        if not st.session_state.focus_mode:
            with st.container(border=True):
                st.session_state.stu_pause_poll = st.toggle(
                    tr(lang, "pause_auto_refresh"),
                    value=st.session_state.stu_pause_poll,
                )

        @st.fragment(
            run_every=None
            if st.session_state.stu_pause_poll
            else datetime.timedelta(seconds=1.5)
        )
        def _live_student_feed():
            live_sess = api.get_session(sess["id"])
            if not live_sess:
                st.error(tr(lang, "session_not_found"))
                return
            if live_sess["status"] == "ended":
                st.success(tr(lang, "student_session_ended"))
                return
            if live_sess["status"] == "paused":
                st.warning(tr(lang, "student_session_paused"))
            live_caps = api.list_captions(sess["id"])
            if not live_caps:
                st.info(tr(lang, "student_waiting"))
                return
            live_defs = get_cached_glossary_definitions(
                live_sess["id"],
                tuple(live_sess.get("glossary") or []),
                len(live_caps),
                lang,
                live_sess["course_title"],
                live_sess["topic"],
                live_caps,
            )
            render_katex_transcript_list(
                live_caps,
                ui_lang=lang,
                student_mode=True,
                glossary_defs=live_defs,
                force_dark=st.session_state.full_dark_mode,
                tall_mode=st.session_state.focus_mode,
            )

        _live_student_feed()


# ---------------------------------------------------------------------------
# PAGE 5: TRANSCRIPT, ASYNC STUDY GUIDE, GEMINI SUMMARY & DOCX/PDF EXPORT
# ---------------------------------------------------------------------------

elif st.session_state.page == "transcript":
    sid = st.session_state.active_session_id
    if not sid:
        sessions = api.list_sessions()
        if sessions:
            sid = sessions[0]["id"]
            st.session_state.active_session_id = sid
    sess = api.get_session(sid) if sid else None

    if not sess:
        st.info(tr(lang, "transcript_no_session"))
        st.stop()

    captions = api.list_captions(sess["id"])
    polish_status = sess.get("polish_status") or "idle"

    polish_pill = (
        f'<span class="fg-pill fg-pill-green">{_esc(tr(lang, "polish_ready"))}</span>'
        if polish_status == "ready"
        else f'<span class="fg-pill fg-pill-yellow">{_esc(tr(lang, "polish_running"))}</span>'
        if polish_status == "processing"
        else f'<span class="fg-pill fg-pill-white">{_esc(tr(lang, "polish_raw"))}</span>'
    )

    st.markdown(
        page_banner_html(
            f'<span class="fg-pill fg-pill-orange fg-pill-mono">{_esc(sess["id"])}</span>'
            f'<span class="fg-pill fg-pill-white fg-pill-mono">{_esc(tr(lang, "segments_count", count=len(captions)))}</span>'
            f'{polish_pill}',
            sess["course_title"],
            f'{sess["topic"]} · {sess["date"]}',
        ),
        unsafe_allow_html=True,
    )

    if sess["glossary"]:
        chips = "".join(
            f'<span class="fg-pill fg-pill-peach">{_esc(g)}</span>' for g in sess["glossary"]
        )
        st.markdown(f'<div class="fg-pill-row" style="margin-bottom:14px;">{chips}</div>', unsafe_allow_html=True)

    # Lightweight async watcher while background post-session polish is running
    if polish_status == "processing":
        @st.fragment(run_every=datetime.timedelta(seconds=2.0))
        def _watch_polish_status():
            fresh = api.get_session(sess["id"])
            if fresh and fresh.get("polish_status") != "processing":
                st.rerun()
            st.info(tr(lang, "polish_processing"))

        _watch_polish_status()

    ai1, ai2 = st.columns(2)
    with ai1:
        if st.button(
            tr(lang, "btn_polish"),
            type="primary",
            disabled=len(captions) == 0,
            use_container_width=True,
        ):
            with st.spinner(tr(lang, "spinner_polishing")):
                res = api.polish_transcript(sess["id"], wait=True)
                sess["polished_transcript_md"] = res.get("polished_transcript_md")
                sess["polish_status"] = res.get("polish_status", "ready")
                sess["polish_provider"] = res.get("provider")
                st.toast(tr(lang, "toast_study_guide_ready", provider=res.get("provider") or "ok"))
                st.rerun()
    with ai2:
        if st.button(
            tr(lang, "btn_summary"),
            disabled=len(captions) == 0,
            use_container_width=True,
        ):
            with st.spinner(tr(lang, "spinner_summarizing")):
                res = api.generate_summary(sess["id"])
                sess["summary_md"] = res["summary_md"]
                st.toast(tr(lang, "toast_summary_ready", provider=res["provider"]))
                st.rerun()

    if captions:
        md_export_str = build_markdown_str(sess, captions)
        sess_id = sess["id"]
        sess_date_slug = sess["date"]
        cap_count = len(captions)
        has_summary = bool(sess.get("summary_md"))
        client_type = type(api).__name__

        def _lazy_export(fmt: str):
            return lambda: get_cached_export_bytes(
                api,
                client_type,
                sess_id,
                fmt,
                cap_count,
                polish_status,
                has_summary,
            )

        ex1, ex2, ex3, ex4 = st.columns([2.3, 2.3, 2.6, 2.8])
        with ex1:
            st.download_button(
                tr(lang, "export_docx"),
                data=_lazy_export("docx"),
                file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
        with ex2:
            st.download_button(
                tr(lang, "export_pdf"),
                data=_lazy_export("pdf"),
                file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        with ex3:
            render_copy_button(
                md_export_str,
                label=tr(lang, "copy_md"),
                copied_label=tr(lang, "copied_md"),
                key_id=f"md_{sess_id}",
            )
        with ex4:
            with st.popover(tr(lang, "more_exports"), use_container_width=True):
                st.download_button(
                    tr(lang, "export_txt"),
                    data=_lazy_export("txt"),
                    file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
                st.download_button(
                    tr(lang, "export_srt"),
                    data=_lazy_export("srt"),
                    file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.srt",
                    mime="application/x-subrip",
                    use_container_width=True,
                )
                st.download_button(
                    tr(lang, "export_vtt"),
                    data=_lazy_export("vtt"),
                    file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.vtt",
                    mime="text/vtt",
                    use_container_width=True,
                )
                st.download_button(
                    tr(lang, "export_md"),
                    data=_lazy_export("md"),
                    file_name=f"lecturelens-{sess_id.lower()}-{sess_date_slug}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

    if sess.get("summary_md"):
        with st.container(border=True):
            st.markdown(
                f'<div class="fg-card-header"><span>{_esc(tr(lang, "summary_heading"))}</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown(sess["summary_md"])

    unique_formulas = extract_unique_formulas(captions)
    formula_tab_lbl = (
        tr(lang, "tab_formulas_count", count=len(unique_formulas))
        if unique_formulas
        else tr(lang, "tab_formulas")
    )

    tab_guide, tab_formulas, tab_raw, tab_quiz = st.tabs(
        [
            tr(lang, "tab_study_guide"),
            formula_tab_lbl,
            tr(lang, "tab_raw_log"),
            tr(lang, "tab_quiz"),
        ]
    )

    with tab_guide:
        if sess.get("polished_transcript_md"):
            provider_lbl = sess.get("polish_provider") or "Academic Editor"
            with st.container(border=True):
                st.markdown(
                    f'<div class="fg-card-header">'
                    f'  <span>{_esc(tr(lang, "polish_heading"))}</span>'
                    f'  <span class="fg-pill fg-pill-peach fg-pill-mono">{_esc(provider_lbl)}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(sess["polished_transcript_md"])
        elif polish_status == "processing":
            st.info(tr(lang, "polish_processing"))
        else:
            st.info(tr(lang, "polish_empty_cta"))

    with tab_formulas:
        if not unique_formulas:
            st.info(tr(lang, "formulas_empty"))
        else:
            with st.container(border=True):
                st.markdown(
                    f'<div class="fg-card-header">'
                    f'  <span>{_esc(tr(lang, "formula_sheet_title"))}</span>'
                    f'  <span class="fg-pill fg-pill-peach fg-pill-mono">{_esc(tr(lang, "formulas_count_badge", count=len(unique_formulas)))}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                all_latex = "\n".join(f"$$ {it['latex']} $$" for it in unique_formulas)
                for f_it in unique_formulas:
                    fc1, fc2 = st.columns([6.5, 3.5])
                    with fc1:
                        st.latex(f_it["latex"])
                    with fc2:
                        st.caption(
                            f"#{f_it['seq']} · {f_it['time']} — \"{f_it['original_text']}\""
                        )
                        st.code(f_it["latex"], language="latex")
                render_copy_button(
                    all_latex,
                    label=tr(lang, "copy_all_latex"),
                    copied_label=tr(lang, "copied_all_latex"),
                    key_id=f"formulas_{sess['id']}",
                )

    with tab_raw:
        with st.container(border=True):
            query = st.text_input(
                "Search",
                placeholder=tr(lang, "search_placeholder"),
                label_visibility="collapsed",
            )

        filtered = captions
        if query.strip():
            ql = query.strip().lower()
            filtered = [
                c
                for c in filtered
                if ql in c["raw_text"].lower()
                or ql in c["processed_text"].lower()
                or any(ql in f.get("latex", "").lower() for f in c.get("formulas") or [])
            ]

        if not filtered:
            st.info(tr(lang, "no_matching_captions"))
        else:
            tr_defs = get_cached_glossary_definitions(
                sess["id"],
                tuple(sess.get("glossary") or []),
                len(captions),
                lang,
                sess["course_title"],
                sess["topic"],
                captions,
            )
            render_katex_transcript_list(
                filtered,
                ui_lang=lang,
                glossary_defs=tr_defs,
                force_dark=st.session_state.full_dark_mode,
            )

    with tab_quiz:
        q_cache_key = sess["id"]
        if st.button(
            tr(lang, "btn_quiz"),
            type="primary",
            disabled=len(captions) == 0,
            key="btn_generate_quiz",
            use_container_width=True,
        ):
            with st.spinner(tr(lang, "spinner_quiz")):
                q_res = api.generate_quiz(sess["id"])
                st.session_state.quiz_cache[q_cache_key] = q_res
                st.rerun()

        quiz_data = st.session_state.quiz_cache.get(q_cache_key)
        if not quiz_data:
            st.info(tr(lang, "quiz_empty_cta"))
        else:
            qs = quiz_data.get("questions") or []
            fcs = quiz_data.get("flashcards") or []
            if qs:
                st.markdown(tr(lang, "quiz_heading"))
                for qi, q_item in enumerate(qs, start=1):
                    with st.container(border=True):
                        st.markdown(f"**{qi}. {q_item['question']}**")
                        opts = q_item.get("options") or []
                        ans_i = int(q_item.get("answer_index", 0))
                        picked = st.radio(
                            f"q_{q_cache_key}_{qi}",
                            options=opts,
                            index=None,
                            label_visibility="collapsed",
                            key=f"quiz_pick_{q_cache_key}_{qi}",
                        )
                        if picked is not None:
                            if 0 <= ans_i < len(opts) and picked == opts[ans_i]:
                                st.success(
                                    tr(lang, "quiz_correct", explanation=q_item.get("explanation", ""))
                                )
                            else:
                                right_ans = opts[ans_i] if 0 <= ans_i < len(opts) else ""
                                st.warning(
                                    tr(
                                        lang,
                                        "quiz_incorrect",
                                        answer=right_ans,
                                        explanation=q_item.get("explanation", ""),
                                    )
                                )
            if fcs:
                st.markdown(tr(lang, "flashcards_heading"))
                st.download_button(
                    tr(lang, "download_anki_csv"),
                    data=lambda: build_flashcards_csv_bytes(fcs),
                    file_name=f"lecturelens-flashcards-{sess['id'].lower()}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
                for fi, fc in enumerate(fcs, start=1):
                    with st.expander(tr(lang, "flashcard_label", idx=fi, front=fc["front"]), expanded=False):
                        st.markdown(fc["back"])

if not _in_focus:
    st.markdown(
        f'<div class="fg-footer">'
        f'  <div class="fg-footer-brand">Lecture<span>Lens</span></div>'
        f'  <div class="fg-footer-note">{tr(lang, "privacy_note")}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

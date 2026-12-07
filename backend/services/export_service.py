from __future__ import annotations

import csv
import datetime
import io
import os
import re
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import reportlab
from docx import Document
from docx.shared import Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# ---------------------------------------------------------------------------
# Unicode TTF Font Registration for ReportLab PDFs (Cross-Platform)
# Priority: DejaVuSans (Linux/Streamlit Cloud) -> SegoeUI (Windows) -> Vera (ReportLab built-in)
# ---------------------------------------------------------------------------

_PDF_FONT_CACHE: tuple[str, str, str, bool] | None = None


def _register_unicode_pdf_fonts() -> tuple[str, str, str, bool]:
    """
    Registers a Unicode TrueType font family for ReportLab so PDF exports display
    real math symbols (∫, √, ≤, ≥, ∞, ∑, ±, ×, ·, ², ³, π, etc.).
    Returns (regular_name, bold_name, italic_name, has_full_arrows_and_greek).
    """
    global _PDF_FONT_CACHE
    if _PDF_FONT_CACHE is not None:
        return _PDF_FONT_CACHE

    rl_fonts = Path(reportlab.__file__).resolve().parent / "fonts"
    candidates = [
        # Linux / Debian / Ubuntu (Streamlit Community Cloud)
        (
            "LLDejaVu",
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
            True,
        ),
        # Windows
        (
            "LLSegoeUI",
            Path(r"C:\Windows\Fonts\segoeui.ttf"),
            Path(r"C:\Windows\Fonts\segoeuib.ttf"),
            Path(r"C:\Windows\Fonts\segoeuii.ttf"),
            Path(r"C:\Windows\Fonts\segoeuiz.ttf"),
            True,
        ),
        # macOS
        (
            "LLArialUnicode",
            Path("/Library/Fonts/Arial Unicode.ttf"),
            Path("/Library/Fonts/Arial Unicode.ttf"),
            Path("/Library/Fonts/Arial Unicode.ttf"),
            Path("/Library/Fonts/Arial Unicode.ttf"),
            True,
        ),
        # ReportLab bundled Bitstream Vera (guaranteed fallback on every OS!)
        (
            "LLVera",
            rl_fonts / "Vera.ttf",
            rl_fonts / "VeraBd.ttf",
            rl_fonts / "VeraIt.ttf",
            rl_fonts / "VeraBI.ttf",
            False,
        ),
    ]

    for fam, reg_p, bold_p, ital_p, bi_p, full_glyphs in candidates:
        if reg_p.exists():
            try:
                reg_name = fam
                bold_name = f"{fam}-Bold" if bold_p.exists() else fam
                ital_name = f"{fam}-Italic" if ital_p.exists() else fam
                bi_name = f"{fam}-BoldItalic" if bi_p.exists() else bold_name

                pdfmetrics.registerFont(TTFont(reg_name, str(reg_p)))
                if bold_name != reg_name:
                    pdfmetrics.registerFont(TTFont(bold_name, str(bold_p)))
                if ital_name != reg_name:
                    pdfmetrics.registerFont(TTFont(ital_name, str(ital_p)))
                if bi_name not in (reg_name, bold_name):
                    pdfmetrics.registerFont(TTFont(bi_name, str(bi_p)))

                registerFontFamily(
                    fam,
                    normal=reg_name,
                    bold=bold_name,
                    italic=ital_name,
                    boldItalic=bi_name,
                )
                _PDF_FONT_CACHE = (reg_name, bold_name, ital_name, full_glyphs)
                return _PDF_FONT_CACHE
            except Exception:
                continue

    _PDF_FONT_CACHE = ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", False)
    return _PDF_FONT_CACHE


def _fmt_time(ts_ms: int) -> str:
    return datetime.datetime.fromtimestamp(ts_ms / 1000.0).strftime("%H:%M:%S")


def _fmt_srt_ts(ms: int) -> str:
    ms = max(0, int(ms))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1_000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def _fmt_vtt_ts(ms: int) -> str:
    return _fmt_srt_ts(ms).replace(",", ".")


def _latex_to_readable(
    latex: str,
    latin1_safe: bool = False,
    full_unicode: bool = True,
) -> str:
    """
    Converts LaTeX math commands into clean human-readable Unicode notation.
    When full_unicode=True (Word, TXT, and DejaVu/SegoeUI PDFs), renders ∫, ∑, √,
    ∞, ≤, ≥, ≠, →, Greek letters, and superscripts cleanly!
    """
    s = latex.strip()
    # Replace \frac{a}{b} -> (a)/(b)
    s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)

    if latin1_safe:
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)
        s = re.sub(r"\\int_\{?([^\s^]+)\}?\^\{?([^\s]+)\}?", r"integral[\1..\2] ", s)
        s = s.replace(r"\int", "integral ")
        s = s.replace(r"\sum", "sum ")
        s = s.replace(r"\lim_", "lim_").replace(r"\lim", "lim")
        s = s.replace(r"\to", " -> ").replace(r"\infty", "infinity")
        s = s.replace(r"\le", " <= ").replace(r"\ge", " >= ").replace(r"\neq", " != ")
    else:
        arrow = " → " if full_unicode else " -> "
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
        s = re.sub(
            r"\\int_\{?([^\s^]+)\}?\^\{?([^\s]+)\}?",
            rf"∫[\1{arrow.strip()}\2] ",
            s,
        )
        s = s.replace(r"\int", "∫ ")
        s = s.replace(r"\sum", "∑ ")
        s = s.replace(r"\lim", "lim")
        s = s.replace(r"\to", arrow)
        s = s.replace(r"\infty", "∞")
        s = s.replace(r"\le", " ≤ ").replace(r"\ge", " ≥ ").replace(r"\neq", " ≠ ")

        greek = {
            r"\alpha": "α" if full_unicode else "alpha",
            r"\beta": "β" if full_unicode else "beta",
            r"\gamma": "γ" if full_unicode else "gamma",
            r"\delta": "δ" if full_unicode else "delta",
            r"\epsilon": "ε" if full_unicode else "epsilon",
            r"\theta": "θ" if full_unicode else "theta",
            r"\lambda": "λ" if full_unicode else "lambda",
            r"\mu": "μ" if full_unicode else "mu",
            r"\pi": "π",
            r"\phi": "φ" if full_unicode else "phi",
            r"\sigma": "σ" if full_unicode else "sigma",
            r"\omega": "ω" if full_unicode else "omega",
        }
        for cmd, sym in greek.items():
            s = s.replace(cmd, sym)

    s = s.replace(r"\pm", " ± ").replace(r"\times", " × ").replace(r"\cdot", " · ")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = (
        s.replace(r"\,", " ")
        .replace(r"\;", " ")
        .replace(r"\sin", "sin")
        .replace(r"\cos", "cos")
        .replace(r"\tan", "tan")
        .replace(r"\log", "log")
        .replace(r"\ln", "ln")
    )
    s = re.sub(r"\^\{?2\}?", "²", s)
    s = re.sub(r"\^\{?3\}?", "³", s)
    if full_unicode and not latin1_safe:
        s = re.sub(r"\^\{?4\}?", "⁴", s)
        s = re.sub(r"\^\{?5\}?", "⁵", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^\1", s)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def extract_unique_formulas(captions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicates all KaTeX formulas detected across a session's captions in order."""
    seen: set[str] = set()
    items: list[dict[str, Any]] = []
    for cap in captions:
        for f in cap.get("formulas") or []:
            latex = str(f.get("latex", "")).strip()
            if not latex:
                continue
            key = re.sub(r"\s+", "", latex)
            if key in seen:
                continue
            seen.add(key)
            items.append(
                {
                    "latex": latex,
                    "readable": _latex_to_readable(latex, latin1_safe=False, full_unicode=True),
                    "original_text": str(f.get("original_text", "")).strip(),
                    "seq": cap.get("seq", 0),
                    "time": _fmt_time(cap.get("timestamp_ms", 0)),
                }
            )
    return items


# Inline Markdown token splitter: **bold**, *italic*, $$math$$, $math$
_INLINE_MD_RE = re.compile(
    r"(\*\*[^*]+\*\*|\$\$[^$]+\$\$|\$[^$\n]+\$|\*[^*\n]+\*)"
)


def _add_markdown_runs_docx(paragraph, text: str) -> None:
    """Adds styled runs (**bold**, *italic*, $LaTeX$) into a python-docx paragraph."""
    pos = 0
    for m in _INLINE_MD_RE.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos : m.start()])
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            r.bold = True
            r.font.color.rgb = RGBColor(0xD9, 0x62, 0x0F)
        elif tok.startswith("$$") and tok.endswith("$$"):
            r = paragraph.add_run(f" {_latex_to_readable(tok[2:-2], latin1_safe=False)} ")
            r.bold = True
            r.font.color.rgb = RGBColor(0xC2, 0x41, 0x0C)
        elif tok.startswith("$") and tok.endswith("$"):
            r = paragraph.add_run(_latex_to_readable(tok[1:-1], latin1_safe=False))
            r.bold = True
            r.font.color.rgb = RGBColor(0xC2, 0x41, 0x0C)
        elif tok.startswith("*") and tok.endswith("*"):
            r = paragraph.add_run(tok[1:-1])
            r.italic = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def _markdown_inline_to_reportlab_html(
    text: str, latin1_safe: bool = False, full_unicode: bool = True
) -> str:
    """Converts inline Markdown (**bold**, *italic*, $LaTeX$) into safe ReportLab XML."""
    parts: list[str] = []
    pos = 0
    for m in _INLINE_MD_RE.finditer(text):
        if m.start() > pos:
            parts.append(escape(text[pos : m.start()]))
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            parts.append(f"<b><font color='#D9620F'>{escape(tok[2:-2])}</font></b>")
        elif tok.startswith("$$") and tok.endswith("$$"):
            readable = _latex_to_readable(tok[2:-2], latin1_safe=latin1_safe, full_unicode=full_unicode)
            parts.append(f" <b><font color='#C2410C'>{escape(readable)}</font></b> ")
        elif tok.startswith("$") and tok.endswith("$"):
            readable = _latex_to_readable(tok[1:-1], latin1_safe=latin1_safe, full_unicode=full_unicode)
            parts.append(f"<b><font color='#C2410C'>{escape(readable)}</font></b>")
        elif tok.startswith("*") and tok.endswith("*"):
            parts.append(f"<i>{escape(tok[1:-1])}</i>")
        pos = m.end()
    if pos < len(text):
        parts.append(escape(text[pos:]))
    return "".join(parts)


# ---------------------------------------------------------------------------
# Markdown, TXT, SRT, VTT, Flashcards CSV Builders
# ---------------------------------------------------------------------------


def build_markdown_str(session: dict, captions: list[dict]) -> str:
    """Builds clean Notion/Obsidian-ready Markdown including Study Guide & Formula Sheet."""
    lines = [
        f"# {session['course_title']} — {session['topic']}",
        "",
        f"- **Date:** {session['date']}",
        f"- **Room ID:** `{session['id']}`",
        f"- **Language:** `{session['language']}`",
    ]
    glossary = session.get("glossary") or []
    if glossary:
        lines.append(f"- **Glossary:** {', '.join(glossary)}")
    lines.append("")

    formulas = extract_unique_formulas(captions)
    if formulas:
        lines.extend(["## Formula Cheat Sheet", ""])
        for item in formulas:
            lines.append(f"- `${item['latex']}$` — *\"{item['original_text']}\"* (`{item['time']}`)")
        lines.append("")

    if session.get("summary_md"):
        lines.extend(["## Post-Session Summary", "", session["summary_md"].strip(), ""])

    if session.get("polished_transcript_md"):
        lines.extend(["## Academic Study Guide", "", session["polished_transcript_md"].strip(), ""])

    lines.extend(["## Timestamped Segment Log", ""])
    for cap in captions:
        lines.append(f"- `[{_fmt_time(cap['timestamp_ms'])}]` {cap['processed_text']}")
    return "\n".join(lines).strip() + "\n"


def build_md_bytes(session: dict, captions: list[dict]) -> bytes:
    return build_markdown_str(session, captions).encode("utf-8")


def build_txt_bytes(session: dict, captions: list[dict]) -> bytes:
    lines = [
        "LECTURELENS ACADEMIC STUDY GUIDE & TRANSCRIPT",
        "=" * 60,
        f"Course  : {session['course_title']}",
        f"Topic   : {session['topic']}",
        f"Date    : {session['date']}",
        f"Room ID : {session['id']}",
        f"Glossary: {', '.join(session.get('glossary') or []) or '-'}",
        "=" * 60,
        "",
    ]

    formulas = extract_unique_formulas(captions)
    if formulas:
        lines.extend(["FORMULA CHEAT SHEET", "-" * 60])
        for i, item in enumerate(formulas, start=1):
            lines.append(f"{i}. {item['readable']}   |  LaTeX: {item['latex']}  ({item['time']})")
        lines.append("")

    if session.get("summary_md"):
        lines.extend(["POST-SESSION SUMMARY", "-" * 60, session["summary_md"], ""])

    if session.get("polished_transcript_md"):
        provider = session.get("polish_provider") or "academic-editor"
        lines.extend(
            [
                f"STRUCTURED STUDY GUIDE ({provider})",
                "-" * 60,
                session["polished_transcript_md"],
                "",
            ]
        )

    lines.extend(["APPENDIX: TIMESTAMPED SEGMENT LOG", "-" * 60, ""])
    for cap in captions:
        lines.append(f"[{_fmt_time(cap['timestamp_ms'])}] (#{cap['seq']}) {cap['processed_text']}")
        for f in cap.get("formulas") or []:
            tag = "automatic/ambiguous" if f.get("ambiguous") else "automatic"
            lines.append(f"    -> Formula ({tag}): \"{f['original_text']}\" => {f['latex']}")

    return "\n".join(lines).encode("utf-8")


def _caption_relative_spans(captions: list[dict]) -> list[tuple[int, int, str]]:
    """Computes clean non-overlapping relative subtitle timing spans in milliseconds."""
    if not captions:
        return []
    base_ts = int(captions[0].get("timestamp_ms") or 0)
    spans: list[tuple[int, int, str]] = []
    for idx, cap in enumerate(captions):
        start_ms = max(0, int(cap.get("timestamp_ms") or base_ts) - base_ts)
        if idx > 0 and start_ms <= spans[-1][0]:
            start_ms = spans[-1][1]
        text = str(cap.get("processed_text") or cap.get("raw_text") or "").strip()
        words = max(1, len(text.split()))
        est_dur = max(2200, min(7000, words * 360))
        if idx + 1 < len(captions):
            next_start = max(0, int(captions[idx + 1].get("timestamp_ms") or 0) - base_ts)
            if next_start > start_ms + 800:
                end_ms = min(start_ms + est_dur, next_start - 100)
            else:
                end_ms = start_ms + est_dur
        else:
            end_ms = start_ms + est_dur
        spans.append((start_ms, end_ms, text))
    return spans


def build_srt_bytes(session: dict, captions: list[dict]) -> bytes:
    """Exports SubRip (.srt) timestamped subtitles ready for lecture video recordings."""
    spans = _caption_relative_spans(captions)
    blocks: list[str] = []
    for i, (start_ms, end_ms, text) in enumerate(spans, start=1):
        blocks.append(f"{i}\n{_fmt_srt_ts(start_ms)} --> {_fmt_srt_ts(end_ms)}\n{text}\n")
    return "\n".join(blocks).encode("utf-8")


def build_vtt_bytes(session: dict, captions: list[dict]) -> bytes:
    """Exports WebVTT (.vtt) subtitles compatible with HTML5 players, YouTube, and LMS platforms."""
    spans = _caption_relative_spans(captions)
    blocks = [
        f"WEBVTT\nNOTE LectureLens | {session['course_title']} - {session['topic']} ({session['id']})\n"
    ]
    for i, (start_ms, end_ms, text) in enumerate(spans, start=1):
        blocks.append(f"{i}\n{_fmt_vtt_ts(start_ms)} --> {_fmt_vtt_ts(end_ms)}\n{text}\n")
    return "\n".join(blocks).encode("utf-8")


def build_flashcards_csv_bytes(flashcards: list[dict[str, str]]) -> bytes:
    """Exports Anki / Quizlet-compatible UTF-8 CSV (Front, Back)."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Front", "Back"])
    for fc in flashcards:
        writer.writerow([fc.get("front", "").strip(), fc.get("back", "").strip()])
    return buf.getvalue().encode("utf-8-sig")


# ---------------------------------------------------------------------------
# Word (.docx) & Unicode PDF (.pdf) Exporters
# ---------------------------------------------------------------------------


def build_docx_bytes(session: dict, captions: list[dict]) -> bytes:
    """
    Exports session metadata, Formula Sheet, optional Gemini summary, polished academic
    study-guide paragraphs, and timestamped segment log appendix as .docx via python-docx.
    """
    doc = Document()
    doc.core_properties.author = "LectureLens"
    doc.core_properties.title = f"{session['course_title']} — {session['topic']}"

    doc.add_heading(session["course_title"], level=1)
    p_topic = doc.add_paragraph()
    run_topic = p_topic.add_run(session["topic"])
    run_topic.bold = True
    run_topic.font.size = Pt(13)
    run_topic.font.color.rgb = RGBColor(0xD9, 0x62, 0x0F)

    p_meta = doc.add_paragraph()
    meta_run = p_meta.add_run(
        f"Date: {session['date']}   |   Room: {session['id']}   |   Language: {session['language']}"
    )
    meta_run.font.size = Pt(10)
    meta_run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    glossary = session.get("glossary") or []
    if glossary:
        p_gl = doc.add_paragraph()
        r1 = p_gl.add_run("Glossary: ")
        r1.bold = True
        r1.font.size = Pt(10)
        r2 = p_gl.add_run(", ".join(glossary))
        r2.italic = True
        r2.font.size = Pt(10)

    formulas = extract_unique_formulas(captions)
    if formulas:
        doc.add_heading("Formula Cheat Sheet", level=2)
        for item in formulas:
            p = doc.add_paragraph(style="List Bullet")
            r_eq = p.add_run(item["readable"])
            r_eq.bold = True
            r_eq.font.color.rgb = RGBColor(0xC2, 0x41, 0x0C)
            r_sp = p.add_run(f"   (spoken: \"{item['original_text']}\" · {item['time']})")
            r_sp.italic = True
            r_sp.font.size = Pt(9.5)
            r_sp.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    if session.get("summary_md"):
        doc.add_heading("Post-Session Summary", level=2)
        for raw_line in session["summary_md"].splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("### "):
                doc.add_heading(line[4:].strip(), level=3)
            elif line.startswith("## "):
                doc.add_heading(line[3:].strip(), level=3)
            elif line.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                _add_markdown_runs_docx(p, line[2:].strip())
            else:
                p = doc.add_paragraph()
                _add_markdown_runs_docx(p, line.lstrip("> ").strip())

    if session.get("polished_transcript_md"):
        provider = session.get("polish_provider") or "Academic Editor"
        doc.add_heading("Structured Academic Study Guide", level=2)
        p_note = doc.add_paragraph()
        nr = p_note.add_run(f"Post-session refined transcript ({provider})")
        nr.italic = True
        nr.font.size = Pt(9.5)
        nr.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        for raw_line in session["polished_transcript_md"].splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("### "):
                doc.add_heading(line[4:].strip(), level=3)
            elif line.startswith("## "):
                doc.add_heading(line[3:].strip(), level=3)
            elif line.startswith("> "):
                p = doc.add_paragraph()
                r = p.add_run(line[2:].strip().strip("*"))
                r.italic = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
            elif line.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                _add_markdown_runs_docx(p, line[2:].strip())
            else:
                p = doc.add_paragraph()
                _add_markdown_runs_docx(p, line)

    appendix_title = (
        "Appendix: Timestamped Segment Log"
        if session.get("polished_transcript_md")
        else "Full Transcript"
    )
    doc.add_heading(appendix_title, level=2)
    for cap in captions:
        p = doc.add_paragraph()
        t_run = p.add_run(f"[{_fmt_time(cap['timestamp_ms'])}] (#{cap['seq']}) ")
        t_run.font.size = Pt(9.5)
        t_run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        segments = cap.get("segments") or []
        if not segments:
            p.add_run(cap["processed_text"])
            continue

        for seg in segments:
            st = seg.get("type")
            if st == "text":
                p.add_run(seg.get("text", ""))
            elif st == "glossary":
                r = p.add_run(seg.get("matched_term", ""))
                r.bold = True
                r.font.color.rgb = RGBColor(0xD9, 0x62, 0x0F)
            elif st == "formula":
                readable = _latex_to_readable(seg.get("latex", ""), latin1_safe=False)
                r = p.add_run(
                    f" \"{seg.get('original_text', '')}\" [{readable} · auto] "
                )
                r.italic = True
                r.font.color.rgb = RGBColor(0xC2, 0x41, 0x0C)
            elif st == "unclear":
                r = p.add_run(" [unclear] ")
                r.italic = True
                r.font.color.rgb = RGBColor(0xB4, 0x53, 0x09)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def build_pdf_bytes(session: dict, captions: list[dict]) -> bytes:
    """
    Exports session metadata, Formula Sheet, optional Gemini summary, polished academic
    study-guide paragraphs, and timestamped segment log as a crisp Unicode .pdf via ReportLab.
    """
    reg_font, bold_font, ital_font, full_unicode = _register_unicode_pdf_fonts()
    latin1_only = reg_font == "Helvetica"

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title=f"{session['course_title']} - {session['topic']}",
        author="LectureLens",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "LLTitle",
        parent=styles["Heading1"],
        fontName=bold_font,
        fontSize=18,
        leading=23,
        textColor=colors.HexColor("#2A2A2E"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "LLSubtitle",
        parent=styles["Normal"],
        fontName=bold_font,
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#F77E23"),
        spaceAfter=10,
    )
    section_style = ParagraphStyle(
        "LLSection",
        parent=styles["Heading2"],
        fontName=bold_font,
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#2A2A2E"),
        spaceBefore=12,
        spaceAfter=6,
    )
    subhead_style = ParagraphStyle(
        "LLSubhead",
        parent=styles["Heading3"],
        fontName=bold_font,
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#D9620F"),
        spaceBefore=8,
        spaceAfter=4,
    )
    note_style = ParagraphStyle(
        "LLNote",
        parent=styles["Normal"],
        fontName=ital_font,
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#666666"),
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "LLBody",
        parent=styles["Normal"],
        fontName=reg_font,
        fontSize=10,
        leading=15.5,
        textColor=colors.HexColor("#333333"),
        spaceAfter=7,
    )
    bullet_style = ParagraphStyle(
        "LLBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=4,
    )

    story = [
        Paragraph(escape(session["course_title"]), title_style),
        Paragraph(escape(session["topic"]), subtitle_style),
    ]

    meta_rows = [
        ["Date", session["date"], "Room ID", session["id"]],
        [
            "Language",
            session["language"],
            "Segments",
            str(len(captions)),
        ],
    ]
    meta_table = Table(meta_rows, colWidths=[2.6 * cm, 5.5 * cm, 2.6 * cm, 6.2 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFF7F2")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#D9620F")),
                ("TEXTCOLOR", (2, 0), (2, -1), colors.HexColor("#D9620F")),
                ("FONTNAME", (0, 0), (-1, -1), reg_font),
                ("FONTNAME", (0, 0), (0, -1), bold_font),
                ("FONTNAME", (2, 0), (2, -1), bold_font),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#FFD9C6")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 10))

    glossary = session.get("glossary") or []
    if glossary:
        story.append(
            Paragraph(
                f"<b>Glossary:</b> {escape(', '.join(glossary))}",
                body_style,
            )
        )

    formulas = extract_unique_formulas(captions)
    if formulas:
        story.append(Paragraph("Formula Cheat Sheet", section_style))
        for item in formulas:
            eq_txt = _latex_to_readable(
                item["latex"], latin1_safe=latin1_only, full_unicode=full_unicode
            )
            story.append(
                Paragraph(
                    f"&bull; <b><font color='#C2410C'>{escape(eq_txt)}</font></b> "
                    f"<font color='#666666'><i>(\"{escape(item['original_text'])}\" · {item['time']})</i></font>",
                    bullet_style,
                )
            )

    if session.get("summary_md"):
        story.append(Paragraph("Post-Session Summary", section_style))
        for raw_line in session["summary_md"].splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("### ") or line.startswith("## "):
                story.append(Paragraph(escape(line.lstrip("#").strip()), subhead_style))
            elif line.startswith("- "):
                story.append(
                    Paragraph(
                        f"&bull; {_markdown_inline_to_reportlab_html(line[2:].strip(), latin1_safe=latin1_only, full_unicode=full_unicode)}",
                        bullet_style,
                    )
                )
            else:
                story.append(
                    Paragraph(
                        _markdown_inline_to_reportlab_html(
                            line.lstrip("> ").strip(),
                            latin1_safe=latin1_only,
                            full_unicode=full_unicode,
                        ),
                        body_style,
                    )
                )

    if session.get("polished_transcript_md"):
        provider = session.get("polish_provider") or "Academic Editor"
        story.append(Paragraph("Structured Academic Study Guide", section_style))
        story.append(
            Paragraph(
                f"<i>Post-session refined transcript ({escape(provider)})</i>",
                note_style,
            )
        )
        for raw_line in session["polished_transcript_md"].splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("### ") or line.startswith("## "):
                story.append(Paragraph(escape(line.lstrip("#").strip()), subhead_style))
            elif line.startswith("> "):
                story.append(
                    Paragraph(
                        f"<i>{escape(line[2:].strip().strip('*'))}</i>",
                        note_style,
                    )
                )
            elif line.startswith("- "):
                story.append(
                    Paragraph(
                        f"&bull; {_markdown_inline_to_reportlab_html(line[2:].strip(), latin1_safe=latin1_only, full_unicode=full_unicode)}",
                        bullet_style,
                    )
                )
            else:
                story.append(
                    Paragraph(
                        _markdown_inline_to_reportlab_html(
                            line, latin1_safe=latin1_only, full_unicode=full_unicode
                        ),
                        body_style,
                    )
                )

    appendix_title = (
        "Appendix: Timestamped Segment Log"
        if session.get("polished_transcript_md")
        else "Full Transcript"
    )
    story.append(Paragraph(appendix_title, section_style))
    for cap in captions:
        ts = _fmt_time(cap["timestamp_ms"])
        parts = [f"<font color='#64748B'>[{ts}] (#{cap['seq']})</font> "]
        segments = cap.get("segments") or []
        if not segments:
            parts.append(escape(cap["processed_text"]))
        else:
            for seg in segments:
                st = seg.get("type")
                if st == "text":
                    parts.append(escape(seg.get("text", "")))
                elif st == "glossary":
                    parts.append(
                        f"<b><font color='#D9620F'>{escape(seg.get('matched_term', ''))}</font></b>"
                    )
                elif st == "formula":
                    readable = _latex_to_readable(
                        seg.get("latex", ""),
                        latin1_safe=latin1_only,
                        full_unicode=full_unicode,
                    )
                    parts.append(
                        f" <i><font color='#C2410C'>\"{escape(seg.get('original_text', ''))}\" "
                        f"[{escape(readable)} · auto]</font></i> "
                    )
                elif st == "unclear":
                    parts.append(" <b><font color='#B45309'>[unclear]</font></b> ")
        story.append(Paragraph("".join(parts), body_style))

    doc.build(story)
    return buf.getvalue()

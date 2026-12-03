from __future__ import annotations

import json
import logging
import re
from typing import Any

from backend.config import get_settings
from backend.services.export_service import _latex_to_readable, extract_unique_formulas

logger = logging.getLogger(__name__)

# Curated bilingual STEM quick explanations for instant zero-latency glossary popovers
QUICK_TERM_DEFINITIONS: dict[str, dict[str, str]] = {
    "antiderivative": {
        "id": "Fungsi F(x) yang turunannya sama dengan f(x), yaitu kebalikan dari diferensiasi.",
        "en": "A function F(x) whose derivative equals f(x); the inverse operation of differentiation.",
    },
    "antiturunan": {
        "id": "Fungsi F(x) yang turunannya sama dengan f(x), merupakan inti dari integral tak tentu.",
        "en": "A function F(x) whose derivative equals f(x), forming the core of indefinite integration.",
    },
    "indefinite integral": {
        "id": "Keluarga seluruh antiturunan suatu fungsi f(x), ditulis ∫ f(x) dx = F(x) + C tanpa batas atas/bawah.",
        "en": "The family of all antiderivatives of f(x), written ∫ f(x) dx = F(x) + C with no limits.",
    },
    "integral tak tentu": {
        "id": "Keluarga seluruh antiturunan f(x) tanpa batas integrasi, selalu menyertakan konstanta integrasi C.",
        "en": "The general family of antiderivatives of f(x) without bounds, always including constant C.",
    },
    "riemann integral": {
        "id": "Integral tentu yang didefinisikan sebagai limit jumlah Riemann untuk menghitung luas bertanda di bawah kurva.",
        "en": "Definite integral defined as the limit of Riemann sums measuring signed area under a curve.",
    },
    "integral riemann": {
        "id": "Integral tentu sebagai limit jumlah luas persegi panjang (jumlah Riemann) di bawah grafik fungsi.",
        "en": "Definite integral defined as the limit of rectangular Riemann sums under a curve.",
    },
    "u-substitution": {
        "id": "Teknik integrasi untuk fungsi komposit dengan mengganti bagian dalam sebagai variabel u (kebalikan aturan rantai).",
        "en": "Integration technique for composite functions by substituting an inner expression u (reverse chain rule).",
    },
    "substitusi-u": {
        "id": "Teknik integral dengan memisalkan u = g(x) sehingga du = g'(x) dx untuk menyederhanakan integran.",
        "en": "Integration method setting u = g(x) and du = g'(x) dx to simplify composite integrands.",
    },
    "integration by parts": {
        "id": "Teknik integral hasil kali fungsi menggunakan rumus ∫ u dv = u·v − ∫ v du (kebalikan aturan hasil kali).",
        "en": "Technique for products of functions using ∫ u dv = u·v − ∫ v du (reverse product rule).",
    },
    "integral parsial": {
        "id": "Metode mengintegralkan perkalian dua fungsi melalui rumus ∫ u dv = u·v − ∫ v du.",
        "en": "Method for integrating products of two functions using ∫ u dv = u·v − ∫ v du.",
    },
    "constant of integration": {
        "id": "Konstanta sembarang C pada integral tak tentu karena turunan konstanta selalu bernilai nol.",
        "en": "Arbitrary constant C added to indefinite integrals because the derivative of any constant is zero.",
    },
    "konstanta integrasi": {
        "id": "Konstanta sembarang C yang muncul pada hasil integral tak tentu karena turunan konstanta adalah 0.",
        "en": "Arbitrary constant C added to indefinite integrals because differentiating a constant yields 0.",
    },
    "eigenvalue": {
        "id": "Skalar λ yang memenuhi A·v = λ·v untuk suatu vektor eigen tak nol v pada transformasi linear A.",
        "en": "Scalar λ satisfying A·v = λ·v for a non-zero eigenvector v under linear transformation A.",
    },
    "eigenvector": {
        "id": "Vektor tak nol v yang arahnya tetap (hanya diskalakan faktor λ) saat dikenai matriks A.",
        "en": "Non-zero vector v whose direction stays unchanged (scaled only by λ) under matrix A.",
    },
    "fourier transform": {
        "id": "Transformasi yang menguraikan sinyal domain waktu menjadi komponen frekuensi penyusunnya.",
        "en": "Integral transform decomposing a time-domain signal into its constituent frequencies.",
    },
    "transformasi fourier": {
        "id": "Alat analisis yang mengubah fungsi domain waktu/ruang menjadi spektrum frekuensi.",
        "en": "Mathematical transform converting a time- or space-domain function into its frequency spectrum.",
    },
    "konvergensi": {
        "id": "Sifat barisan, deret, atau integral tak wajar yang mendekati suatu nilai batas terhingga.",
        "en": "Property of a sequence, series, or improper integral approaching a finite limiting value.",
    },
    "convergence": {
        "id": "Sifat barisan, deret, atau integral yang menuju satu nilai batas terhingga yang pasti.",
        "en": "Property of a sequence, series, or integral approaching a definite finite limit.",
    },
    "persamaan diferensial": {
        "id": "Persamaan matematika yang menghubungkan suatu fungsi dengan satu atau lebih turunannya.",
        "en": "Mathematical equation relating an unknown function to one or more of its derivatives.",
    },
    "differential equation": {
        "id": "Persamaan yang melibatkan fungsi tak diketahui beserta turunan-turunannya.",
        "en": "Equation involving an unknown function together with its derivatives.",
    },
    "chain rule": {
        "id": "Aturan turunan fungsi komposit: d/dx [f(g(x))] = f'(g(x)) · g'(x).",
        "en": "Derivative rule for composite functions: d/dx [f(g(x))] = f'(g(x)) · g'(x).",
    },
    "aturan rantai": {
        "id": "Aturan diferensiasi fungsi komposit: turunan fungsi luar dikali turunan fungsi dalam.",
        "en": "Differentiation rule for composite functions: outer derivative times inner derivative.",
    },
    "power rule": {
        "id": "Aturan pangkat untuk integral (∫ xⁿ dx = xⁿ⁺¹/(n+1) + C untuk n ≠ −1) maupun turunan.",
        "en": "Power rule for integration (∫ xⁿ dx = xⁿ⁺¹/(n+1) + C for n ≠ −1) and differentiation.",
    },
    "aturan pangkat": {
        "id": "Rumus cepat integrasi/diferensiasi suku berpangkat xⁿ (untuk integral: n ≠ −1).",
        "en": "Rule for integrating or differentiating power terms xⁿ (with n ≠ −1 for integration).",
    },
    "asimtot": {
        "id": "Garis lurus yang didekati kurva suatu fungsi secara terus-menerus menuju tak hingga tanpa menyentuhnya.",
        "en": "A line that a curve approaches arbitrarily closely as a variable goes toward infinity.",
    },
    "gradient descent": {
        "id": "Algoritma optimasi iteratif yang memperbarui parameter ke arah gradien negatif fungsi loss.",
        "en": "Iterative optimization algorithm updating parameters opposite the loss function gradient.",
    },
    "backpropagation": {
        "id": "Metode komputasi gradien bobot jaringan saraf tiruan secara efisien menggunakan aturan rantai.",
        "en": "Algorithm computing neural network weight gradients efficiently via the chain rule.",
    },
    "overfitting": {
        "id": "Kondisi model terlalu menghafal data latih sehingga performanya menurun pada data baru.",
        "en": "When a model memorizes training noise and generalizes poorly to unseen data.",
    },
}


def build_glossary_definitions_map(
    glossary: list[str],
    course_title: str,
    topic: str,
    captions: list[dict[str, Any]],
    ui_lang: str = "id",
) -> dict[str, str]:
    """
    Produces a lightweight {term_lower: 1-sentence explanation} lookup for instant student
    tap-to-explain popovers inside the caption stream (zero network latency!).
    """
    lang_key = "id" if ui_lang == "id" else "en"
    out: dict[str, str] = {}
    for term in glossary:
        clean = term.strip()
        if not clean:
            continue
        lk = clean.lower()
        if lk in QUICK_TERM_DEFINITIONS:
            out[lk] = QUICK_TERM_DEFINITIONS[lk][lang_key]
            continue

        # Fallback: locate the first lecture sentence that mentions this term!
        snippet = ""
        for cap in captions:
            txt = str(cap.get("processed_text") or "")
            if lk in txt.lower():
                snippet = txt[:135].strip()
                if len(txt) > 135:
                    snippet += "..."
                break

        if snippet:
            out[lk] = (
                f"Istilah dalam {course_title} ({topic}). Disebut saat kuliah: \"{snippet}\""
                if lang_key == "id"
                else f"Course term in {course_title} ({topic}). Mentioned in class: \"{snippet}\""
            )
        else:
            out[lk] = (
                f"Istilah teknis kunci pada {course_title} — {topic}."
                if lang_key == "id"
                else f"Key technical term for {course_title} — {topic}."
            )
    return out


# ---------------------------------------------------------------------------
# Transcript-Grounded Self-Check Quiz & Flashcards Generator
# ---------------------------------------------------------------------------


def _local_quiz_and_flashcards(
    course_title: str,
    topic: str,
    glossary: list[str],
    captions: list[dict[str, Any]],
    language: str,
) -> dict[str, Any]:
    """
    Deterministic, zero-hallucination fallback building self-check MCQs and flashcards
    strictly from the lecture's formulas, glossary mentions, and spoken segments.
    """
    is_id = language.startswith("id")
    formulas = extract_unique_formulas(captions)
    defs_map = build_glossary_definitions_map(
        glossary, course_title, topic, captions, ui_lang="id" if is_id else "en"
    )

    flashcards: list[dict[str, str]] = []
    questions: list[dict[str, Any]] = []

    # 1. Formula flashcards & MCQs
    for f in formulas[:4]:
        eq = f["readable"]
        spoken = f["original_text"]
        flashcards.append(
            {
                "front": (
                    f"Tuliskan notasi matematis untuk ucapan kuliah: \"{spoken}\""
                    if is_id
                    else f"Write the mathematical notation for the lecture phrase: \"{spoken}\""
                ),
                "back": f"{eq}   (LaTeX: {f['latex']})",
            }
        )

    if formulas:
        target = formulas[0]
        distractors = [x["readable"] for x in formulas[1:4] if x["readable"] != target["readable"]]
        filler_eqs = ["d/dx (x²) = 2x", "∫ 0 dx = C", "lim x → 0 (x) = 0", "∑ n = 1"]
        for fe in filler_eqs:
            if len(distractors) >= 3:
                break
            if fe != target["readable"] and fe not in distractors:
                distractors.append(fe)
        opts = [target["readable"]] + distractors[:3]
        questions.append(
            {
                "question": (
                    f"Manakah ekspresi matematis yang sesuai dengan ucapan dosen: \"{target['original_text']}\"?"
                    if is_id
                    else f"Which mathematical expression matches the lecturer's spoken phrase: \"{target['original_text']}\"?"
                ),
                "options": opts,
                "answer_index": 0,
                "explanation": (
                    f"Terekam pada menit {target['time']} sebagai {target['readable']} (LaTeX: {target['latex']})."
                    if is_id
                    else f"Captured at {target['time']} as {target['readable']} (LaTeX: {target['latex']})."
                ),
            }
        )

    # 2. Glossary-grounded flashcards & MCQs (only terms actually mentioned in transcript!)
    mentioned_terms: list[str] = []
    full_lower = " ".join(str(c.get("processed_text") or "") for c in captions).lower()
    for term in glossary:
        if term.strip() and term.strip().lower() in full_lower:
            mentioned_terms.append(term.strip())
    if not mentioned_terms:
        mentioned_terms = [t.strip() for t in glossary[:4] if t.strip()]

    for term in mentioned_terms[:5]:
        defn = defs_map.get(term.lower(), "")
        flashcards.append(
            {
                "front": (
                    f"Apa peran/definisi istilah '{term}' pada topik {topic}?"
                    if is_id
                    else f"What is the meaning/role of '{term}' in {topic}?"
                ),
                "back": defn,
            }
        )

    for idx, term in enumerate(mentioned_terms[:2]):
        # Find the caption sentence containing this term and create a fill-in-the-blank MCQ
        sent = ""
        for cap in captions:
            txt = str(cap.get("processed_text") or "")
            if term.lower() in txt.lower():
                sent = txt
                break
        if not sent:
            continue
        blanked = re.sub(re.escape(term), "______", sent, count=1, flags=re.I)
        other_terms = [t for t in glossary if t.strip().lower() != term.lower()]
        extras = (
            ["Konstanta Sembarang", "Matriks Identitas", "Limit Tak Hingga"]
            if is_id
            else ["Arbitrary Constant", "Identity Matrix", "Infinite Limit"]
        )
        distractors = [t.strip() for t in other_terms[:3]]
        for ex in extras:
            if len(distractors) >= 3:
                break
            if ex.lower() != term.lower() and ex not in distractors:
                distractors.append(ex)
        # Rotate answer position deterministically so answer isn't always index 0
        ans_idx = (idx + 1) % 4
        opts = distractors[:3]
        opts.insert(ans_idx, term)
        questions.append(
            {
                "question": (
                    f"Lengkapi pernyataan kuliah berikut: \"{blanked}\""
                    if is_id
                    else f"Complete this lecture statement: \"{blanked}\""
                ),
                "options": opts[:4],
                "answer_index": ans_idx,
                "explanation": (
                    f"Istilah yang dibahas pada segmen tersebut adalah '{term}'. {defs_map.get(term.lower(), '')}"
                    if is_id
                    else f"The concept discussed in that segment is '{term}'. {defs_map.get(term.lower(), '')}"
                ),
            }
        )

    if not flashcards and captions:
        for cap in captions[:3]:
            flashcards.append(
                {
                    "front": (
                        f"Poin kuliah #{cap['seq']} ({course_title} — {topic})"
                        if is_id
                        else f"Lecture point #{cap['seq']} ({course_title} — {topic})"
                    ),
                    "back": str(cap.get("processed_text") or cap.get("raw_text") or ""),
                }
            )

    return {
        "questions": questions,
        "flashcards": flashcards,
        "provider": "local-transcript-study",
    }


def generate_quiz_and_flashcards(
    course_title: str,
    topic: str,
    glossary: list[str],
    captions: list[dict[str, Any]],
    language: str = "id-ID",
) -> dict[str, Any]:
    """
    Generates 4 transcript-grounded multiple-choice self-check questions and 5–6 concise
    study flashcards using Google Gemini Flash (with deterministic local fallback).
    """
    if not captions:
        return {"questions": [], "flashcards": [], "provider": "empty"}

    settings = get_settings()
    if settings.is_gemini_configured:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.gemini_api_key.strip())
            is_id = language.startswith("id")
            lang_label = "Indonesian" if is_id else "English"
            transcript_lines = "\n".join(
                f"#{c['seq']}: {c['processed_text']}" for c in captions[:80]
            )
            prompt = (
                f"You are an academic study coach creating a quick self-check quiz and flashcards in {lang_label}.\n"
                f"Course: {course_title} | Topic: {topic}\n"
                f"Glossary: {', '.join(glossary[:40]) or '-'}\n\n"
                "STRICT GROUNDING RULE:\n"
                "- Base EVERY question and flashcard ONLY on facts, terms, and formulas actually present in the transcript below.\n"
                "- Do NOT invent external syllabus content or unproven claims.\n"
                "- Return ONLY valid JSON with keys:\n"
                '  {"questions": [{"question": str, "options": [str, str, str, str], "answer_index": int, "explanation": str}], '
                '"flashcards": [{"front": str, "back": str}]}\n'
                "- Produce 3 to 4 crisp MCQs and 4 to 6 concise flashcards.\n\n"
                f"Transcript:\n{transcript_lines}"
            )
            resp = client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.25,
                    response_mime_type="application/json",
                ),
            )
            raw_json = (resp.text or "").strip()
            parsed = json.loads(raw_json)
            qs = parsed.get("questions") or []
            fcs = parsed.get("flashcards") or []
            if qs or fcs:
                return {
                    "questions": qs[:5],
                    "flashcards": fcs[:8],
                    "provider": f"gemini:{settings.gemini_model}",
                }
        except Exception as exc:
            logger.warning("Gemini quiz generation fallback: %s", exc)

    return _local_quiz_and_flashcards(course_title, topic, glossary, captions, language)

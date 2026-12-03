from __future__ import annotations

from pathlib import Path

_CALC1_FILE = (
    Path(__file__).resolve().parent.parent
    / "glossary_calculus1_integral_tak_tentu.txt"
)


def _load_calc1_terms() -> list[str]:
    if _CALC1_FILE.exists():
        terms = [
            ln.strip()
            for ln in _CALC1_FILE.read_text(encoding="utf-8", errors="ignore").splitlines()
            if ln.strip()
        ]
        if terms:
            return terms
    return [
        "Integral Tak Tentu",
        "Indefinite Integral",
        "Antiturunan",
        "Antiderivative",
        "Konstanta Integrasi",
        "Constant of Integration",
        "Substitusi-u",
        "u-Substitution",
        "Integral Parsial",
        "Integration by Parts",
        "Aturan Pangkat",
        "Power Rule",
        "Aturan Rantai",
        "Chain Rule",
    ]


GLOSSARY_PRESETS: dict[str, dict[str, object]] = {
    "calc1_indefinite": {
        "label_id": "Kalkulus 1 — Integral Tak Tentu (66 Istilah ID+EN)",
        "label_en": "Calculus 1 — Indefinite Integrals (66 Bilingual Terms)",
        "course_title_id": "Kalkulus 1",
        "course_title_en": "Calculus 1",
        "course_code": "MA1101",
        "topic_id": "Integral Tak Tentu & Teknik Substitusi",
        "topic_en": "Indefinite Integrals & Substitution",
        "terms": _load_calc1_terms(),
    },
    "calc2_definite": {
        "label_id": "Kalkulus II — Integral Tentu & Deret",
        "label_en": "Calculus II — Definite Integrals & Series",
        "course_title_id": "Kalkulus II",
        "course_title_en": "Calculus II",
        "course_code": "MA1201",
        "topic_id": "Integral Riemann, Konvergensi & Deret Taylor",
        "topic_en": "Riemann Integrals, Convergence & Taylor Series",
        "terms": [
            "Integral Riemann",
            "Riemann Integral",
            "Teorema Dasar Kalkulus",
            "Fundamental Theorem of Calculus",
            "Konvergensi",
            "Convergence",
            "Divergensi",
            "Divergence",
            "Deret Taylor",
            "Taylor Series",
            "Deret Maclaurin",
            "Integral Tak Wajar",
            "Improper Integral",
            "Asimtot",
            "Persamaan Diferensial",
            "Differential Equation",
        ],
    },
    "linear_algebra": {
        "label_id": "Aljabar Linear — Matriks & Eigenvalue",
        "label_en": "Linear Algebra — Matrices & Eigenvalues",
        "course_title_id": "Aljabar Linear Elementer",
        "course_title_en": "Linear Algebra",
        "course_code": "MA2021",
        "topic_id": "Eigenvalue, Eigenvector & Diagonalisasi",
        "topic_en": "Eigenvalues, Eigenvectors & Diagonalization",
        "terms": [
            "Eigenvalue",
            "Eigenvector",
            "Vektor Eigen",
            "Determinan",
            "Matriks Ortogonal",
            "Orthogonal Matrix",
            "Ruang Vektor",
            "Vector Space",
            "Basis Ortogonal",
            "Eliminasi Gauss",
            "Transformasi Linear",
            "Singular Value Decomposition",
            "Diagonalisasi",
            "Rank Matriks",
            "Nullspace",
        ],
    },
    "ai_ml": {
        "label_id": "Kecerdasan Buatan & Machine Learning",
        "label_en": "Artificial Intelligence & Machine Learning",
        "course_title_id": "Dasar Kecerdasan Buatan",
        "course_title_en": "Machine Learning Foundations",
        "course_code": "IF3170",
        "topic_id": "Gradient Descent, Backpropagation & Generalisasi",
        "topic_en": "Gradient Descent, Backpropagation & Generalization",
        "terms": [
            "Gradient Descent",
            "Backpropagation",
            "Overfitting",
            "Underfitting",
            "Regularisasi",
            "Regularization",
            "Cross-Entropy Loss",
            "Softmax",
            "Attention Mechanism",
            "Transformer",
            "Hyperparameter",
            "Embedding",
            "Epoch",
            "Batch Normalization",
            "Precision dan Recall",
        ],
    },
    "physics_mech": {
        "label_id": "Fisika Dasar I — Mekanika Klasik",
        "label_en": "Physics I — Classical Mechanics",
        "course_title_id": "Fisika Dasar I",
        "course_title_en": "Physics I",
        "course_code": "FI1101",
        "topic_id": "Kinematika, Dinamika Newton & Energi",
        "topic_en": "Kinematics, Newtonian Dynamics & Energy",
        "terms": [
            "Hukum Newton",
            "Momentum Linear",
            "Kekekalan Energi",
            "Conservation of Energy",
            "Momen Inersia",
            "Moment of Inertia",
            "Torsi",
            "Torque",
            "Gerak Harmonik Sederhana",
            "Simple Harmonic Motion",
            "Gaya Sentripetal",
            "Impuls",
            "Koefisien Gesek",
            "Usaha dan Daya",
        ],
    },
}

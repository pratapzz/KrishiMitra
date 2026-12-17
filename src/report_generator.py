"""Downloadable CSV and PDF prediction report generators for KrishiMitra AI."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import io
from pathlib import Path
from typing import Any, Mapping, Sequence
import warnings as py_warnings

from fpdf import FPDF

from src.config import EXPECTED_FEATURES
from src.crop_information import get_crop_info
from src.localization import get_feature_label, get_feature_unit, normalize_lang


EXPERIMENTAL_DISCLAIMER = (
    "EXPERIMENTAL USE DISCLAIMER: KrishiMitra AI is an educational machine learning "
    "decision-support prototype trained on a static public benchmark dataset. "
    "Model probabilities represent statistical similarity to training samples, NOT a "
    "guarantee of crop suitability, yield, profitability, or market demand. Always "
    "consult certified local agronomists or Krishi Vigyan Kendra (KVK) specialists "
    "before making agricultural decisions."
)

REPORT_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "title": "KrishiMitra AI - Crop Pattern Prediction Report",
        "generated": "Generated At",
        "model_name": "Model Name",
        "model_version": "Model Version",
        "test_accuracy": "Test Accuracy",
        "test_macro_f1": "Test Macro F1",
        "entered_params": "Entered Soil & Weather Parameters",
        "col_feature": "Feature",
        "col_display_name": "Parameter",
        "col_value": "Entered Value",
        "col_unit": "Unit / Scale Note",
        "top_predictions": "Top Crop Pattern Predictions (Model Probability - Not a Guarantee)",
        "col_rank": "Rank",
        "col_crop": "Crop",
        "col_prob": "Model Probability (%)",
        "prob_suffix": "model probability",
        "prob_unsupported": "Probability not supported",
        "warnings": "Out-of-Distribution / Validation Warnings",
        "model_summary": "Model Evaluation Summary",
        "training_date": "Training Date",
        "disclaimer_title": "Experimental-Use Disclaimer",
        "disclaimer": EXPERIMENTAL_DISCLAIMER,
    },
    "bn": {
        "title": "কৃষিমিত্র AI - ফসল প্যাটার্ন প্রতিবেদন",
        "generated": "তৈরির সময়",
        "model_name": "মডেলের নাম",
        "model_version": "মডেল সংস্করণ",
        "test_accuracy": "টেস্ট অ্যাকুরেসি",
        "test_macro_f1": "টেস্ট ম্যাক্রো F1",
        "entered_params": "প্রদত্ত মাটি ও আবহাওয়ার তথ্য",
        "col_feature": "কোড",
        "col_display_name": "বৈশিষ্ট্য",
        "col_value": "প্রদত্ত মান",
        "col_unit": "একক / স্কেল",
        "top_predictions": "শীর্ষ ৩টি সম্ভাব্য ফসল (মডেল সম্ভাবনা - ফলনের নিশ্চয়তা নয়)",
        "col_rank": "ক্রম",
        "col_crop": "ফসল",
        "col_prob": "মডেল সম্ভাবনা (%)",
        "prob_suffix": "মডেল সম্ভাবনা",
        "prob_unsupported": "সম্ভাবনা সমর্থিত নয়",
        "warnings": "সীমা-বহির্ভূত ইনপুট সতর্কতা",
        "model_summary": "মডেল মূল্যায়ন সারসংক্ষেপ",
        "training_date": "প্রশিক্ষণের তারিখ",
        "disclaimer_title": "পরীক্ষামূলক ব্যবহারের বিজ্ঞপ্তি",
        "disclaimer": (
            "কৃষিমিত্র AI একটি শিক্ষামূলক ও সহায়ক টুল। এটি ফলন, বাজারদর বা লাভের নিশ্চয়তা দেয় না। "
            "চাষের আগে স্থানীয় কৃষি বিজ্ঞান কেন্দ্র (KVK)-এর পরামর্শ নিন।"
        ),
    },
    "hi": {
        "title": "कृषिमित्र AI - फसल पैटर्न रिपोर्ट",
        "generated": "रिपोर्ट समय",
        "model_name": "मॉडल का नाम",
        "model_version": "मॉडल संस्करण",
        "test_accuracy": "टेस्ट सटीकता",
        "test_macro_f1": "टेस्ट मैक्रो F1",
        "entered_params": "दर्ज मिट्टी और मौसम मापदंड",
        "col_feature": "कोड",
        "col_display_name": "मापदंड",
        "col_value": "दर्ज मान",
        "col_unit": "इकाई / पैमाना",
        "top_predictions": "शीर्ष 3 संभावित फसलें (मॉडल संभावना - उपज की गारंटी नहीं)",
        "col_rank": "रैंक",
        "col_crop": "फसल",
        "col_prob": "मॉडल संभावना (%)",
        "prob_suffix": "मॉडल संभावना",
        "prob_unsupported": "संभावना समर्थित नहीं",
        "warnings": "सीमा से बाहर इनपुट चेतावनी",
        "model_summary": "मॉडल मूल्यांकन सारांश",
        "training_date": "प्रशिक्षण तिथि",
        "disclaimer_title": "प्रायोगिक उपयोग अस्वीकरण",
        "disclaimer": (
            "कृषिमित्र AI केवल निर्णय-सहायता के लिए है। यह उपज, बाजार भाव या मुनाफे की गारंटी नहीं देता। "
            "बुवाई से पहले स्थानीय कृषि विज्ञान केंद्र (KVK) से सलाह लें।"
        ),
    },
}


def _ascii_safe(text: str) -> str:
    """Sanitize strings for built-in PDF core fonts (Latin-1 safe)."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2022": "*",
        "\u2264": "<=",
        "\u2265": ">=",
    }
    out = str(text)
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out.encode("latin-1", errors="replace").decode("latin-1")


def _configure_pdf_font(pdf: FPDF, lang: str) -> tuple[str, bool]:
    """Configure a Unicode TTF font for Bengali/Hindi if available; else use Helvetica."""
    safe_lang = normalize_lang(lang)
    font_candidates: dict[str, list[Path]] = {
        "bn": [Path(r"C:\Windows\Fonts\vrinda.ttf"), Path(r"C:\Windows\Fonts\Nirmala.ttc")],
        "hi": [Path(r"C:\Windows\Fonts\Nirmala.ttc")],
    }
    for font_path in font_candidates.get(safe_lang, []):
        if font_path.exists():
            try:
                with py_warnings.catch_warnings():
                    py_warnings.simplefilter("ignore")
                    pdf.add_font("IndicFont", fname=str(font_path))
                return "IndicFont", True
            except Exception:
                continue
    return "Helvetica", False


def generate_csv_report(
    entered_params: Mapping[str, float],
    top_predictions: Sequence[Mapping[str, Any]],
    model_info: Mapping[str, Any],
    warnings: Sequence[str] | None = None,
    generated_at: str | None = None,
    lang: str = "en",
) -> bytes:
    """Generate a localized UTF-8 CSV report as bytes."""
    safe_lang = normalize_lang(lang)
    labels = REPORT_LABELS[safe_lang]
    timestamp = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow([labels["title"]])
    writer.writerow([labels["generated"], timestamp])
    writer.writerow([labels["model_name"], model_info.get("selected_model", "Unknown")])
    writer.writerow([labels["model_version"], model_info.get("model_version", "Unknown")])
    writer.writerow([labels["test_accuracy"], model_info.get("test_accuracy", "N/A")])
    writer.writerow([labels["test_macro_f1"], model_info.get("test_macro_f1", "N/A")])
    writer.writerow([])

    writer.writerow([labels["entered_params"]])
    writer.writerow([labels["col_feature"], labels["col_display_name"], labels["col_value"], labels["col_unit"]])
    for feat in EXPECTED_FEATURES:
        writer.writerow([
            feat,
            get_feature_label(feat, safe_lang),
            entered_params.get(feat, ""),
            get_feature_unit(feat, safe_lang),
        ])
    writer.writerow([])

    writer.writerow([labels["top_predictions"]])
    writer.writerow([labels["col_rank"], labels["col_crop"], labels["col_prob"]])
    for idx, pred in enumerate(top_predictions[:3], start=1):
        crop_code = str(pred.get("crop", ""))
        crop_name = get_crop_info(crop_code, lang=safe_lang)["display_name"]
        prob = pred.get("probability")
        prob_str = f"{prob * 100:.2f}%" if prob is not None else labels["prob_unsupported"]
        writer.writerow([idx, f"{crop_name} ({crop_code})", prob_str])
    writer.writerow([])

    if warnings:
        writer.writerow([labels["warnings"]])
        for warn in warnings:
            writer.writerow([warn])
        writer.writerow([])

    writer.writerow([labels["disclaimer_title"], labels["disclaimer"]])
    return buffer.getvalue().encode("utf-8-sig")


def generate_pdf_report(
    entered_params: Mapping[str, float],
    top_predictions: Sequence[Mapping[str, Any]],
    model_info: Mapping[str, Any],
    warnings_list: Sequence[str] | None = None,
    generated_at: str | None = None,
    lang: str = "en",
    *,
    warnings: Sequence[str] | None = None,
) -> bytes:
    """Generate a printable PDF prediction report as bytes."""
    effective_warnings = warnings if warnings is not None else warnings_list
    safe_lang = normalize_lang(lang)
    timestamp = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    font_family, unicode_ok = _configure_pdf_font(pdf, safe_lang)
    render_lang = safe_lang if unicode_ok else "en"
    labels = REPORT_LABELS[render_lang]

    def fmt(text: str) -> str:
        return str(text) if unicode_ok else _ascii_safe(text)

    def set_f(style: str = "", size: int = 10) -> None:
        # Custom TTF loaded without bold variant uses regular style cleanly
        actual_style = "" if font_family != "Helvetica" else style
        pdf.set_font(font_family, style=actual_style, size=size)

    # Header band
    pdf.set_fill_color(27, 67, 50)
    pdf.rect(0, 0, 210, 28, style="F")
    pdf.set_text_color(255, 255, 255)
    set_f("B", 15)
    pdf.set_xy(14, 7)
    pdf.cell(0, 8, fmt(labels["title"]), new_x="LMARGIN", new_y="NEXT")
    set_f("", 9)
    pdf.set_x(14)
    pdf.cell(
        0,
        5,
        fmt(
            f"{labels['generated']}: {timestamp} | {labels['model_name']}: "
            f"{model_info.get('selected_model', 'Unknown')} (v{model_info.get('model_version', '1.0.0')})"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_y(35)
    pdf.set_text_color(27, 42, 32)

    # Top Predictions Section
    set_f("B", 12)
    pdf.set_x(pdf.l_margin)
    pdf.cell(pdf.epw, 8, fmt(labels["top_predictions"]), new_x="LMARGIN", new_y="NEXT")
    set_f("", 10)

    if top_predictions:
        for idx, pred in enumerate(top_predictions[:3], start=1):
            crop_code = str(pred.get("crop", ""))
            crop_name = fmt(get_crop_info(crop_code, lang=render_lang)["display_name"])
            prob = pred.get("probability")
            prob_text = (
                f"{prob * 100:.2f}% {fmt(labels['prob_suffix'])}"
                if prob is not None
                else fmt(labels["prob_unsupported"])
            )
            pdf.set_x(pdf.l_margin)
            pdf.cell(pdf.epw, 7, f"  #{idx}: {crop_name} ({crop_code}) - {prob_text}", new_x="LMARGIN", new_y="NEXT")
    else:
        pdf.set_x(pdf.l_margin)
        pdf.cell(pdf.epw, 7, "  No predictions available.", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)

    # Entered Parameters Table
    set_f("B", 12)
    pdf.set_x(pdf.l_margin)
    pdf.cell(pdf.epw, 8, fmt(labels["entered_params"]), new_x="LMARGIN", new_y="NEXT")
    set_f("B", 10)
    pdf.set_fill_color(237, 242, 234)
    col_w_param = 54
    col_w_val = 32
    col_w_note = pdf.epw - col_w_param - col_w_val
    pdf.set_x(pdf.l_margin)
    pdf.cell(col_w_param, 7, fmt(labels["col_display_name"]), border=1, fill=True)
    pdf.cell(col_w_val, 7, fmt(labels["col_value"]), border=1, fill=True)
    pdf.cell(col_w_note, 7, fmt(labels["col_unit"]), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    set_f("", 9)
    for feat in EXPECTED_FEATURES:
        display_name = fmt(get_feature_label(feat, render_lang))
        unit_note = fmt(get_feature_unit(feat, render_lang))
        val = entered_params.get(feat, "")
        val_str = f"{float(val):.2f}" if isinstance(val, (int, float)) else str(val)
        pdf.set_x(pdf.l_margin)
        pdf.cell(col_w_param, 7, display_name, border=1)
        pdf.cell(col_w_val, 7, val_str, border=1)
        pdf.cell(col_w_note, 7, unit_note, border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)

    # Warnings if any
    if effective_warnings:
        set_f("B", 11)
        pdf.set_text_color(154, 52, 18)
        pdf.set_x(pdf.l_margin)
        pdf.cell(pdf.epw, 7, fmt(labels["warnings"]), new_x="LMARGIN", new_y="NEXT")
        set_f("", 9)
        for warn in effective_warnings:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 5, fmt(f"* {warn}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(27, 42, 32)
        pdf.ln(3)

    # Model Metadata Section
    set_f("B", 12)
    pdf.set_x(pdf.l_margin)
    pdf.cell(pdf.epw, 8, fmt(labels["model_summary"]), new_x="LMARGIN", new_y="NEXT")
    set_f("", 9)
    acc = model_info.get("test_accuracy")
    f1 = model_info.get("test_macro_f1")
    acc_str = f"{float(acc) * 100:.2f}%" if isinstance(acc, (int, float)) else "N/A"
    f1_str = f"{float(f1) * 100:.2f}%" if isinstance(f1, (int, float)) else "N/A"
    pdf.set_x(pdf.l_margin)
    pdf.cell(
        pdf.epw,
        6,
        fmt(
            f"{labels['model_name']}: {model_info.get('selected_model', 'Unknown')} | "
            f"v{model_info.get('model_version', 'Unknown')} | "
            f"{labels['test_accuracy']}: {acc_str} | {labels['test_macro_f1']}: {f1_str}"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_x(pdf.l_margin)
    pdf.cell(
        pdf.epw,
        6,
        fmt(f"{labels['training_date']}: {model_info.get('training_date', 'Unknown')}"),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.ln(5)

    # Disclaimer Box
    pdf.set_fill_color(254, 243, 199)
    pdf.set_draw_color(180, 83, 9)
    set_f("B", 10)
    pdf.set_x(pdf.l_margin)
    pdf.cell(pdf.epw, 7, fmt(labels["disclaimer_title"]), border="LTR", fill=True, new_x="LMARGIN", new_y="NEXT")
    set_f("", 9)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, 5, fmt(labels["disclaimer"]), border="LBR", fill=True, new_x="LMARGIN", new_y="NEXT")

    with py_warnings.catch_warnings():
        py_warnings.simplefilter("ignore")
        raw_out = pdf.output()
    return bytes(raw_out) if isinstance(raw_out, (bytes, bytearray)) else raw_out.encode("latin-1")

"""Interactive Plotly visualization builders for KrishiMitra AI."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import EXPECTED_FEATURES, FEATURE_DESCRIPTIONS

FOREST_GREEN = "#225B42"
NATURAL_GREEN = "#3B8764"
MINT_GREEN = "#75C496"
SOFT_SAGE = "#BDE7F5"
EARTHY_AMBER = "#DFB362"
GRID_COLOR = "#DCE7D5"
TEXT_DARK = "#253B30"


def _apply_clean_layout(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    """Apply consistent agri-tech styling to all Plotly charts."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT_DARK)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.75)",
        font=dict(color=TEXT_DARK, family="sans-serif"),
        height=height,
        margin=dict(l=45, r=25, t=55, b=45),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    return fig


def plot_top_probabilities(top_predictions: Sequence[Mapping[str, Any]]) -> go.Figure:
    """Horizontal bar chart of top-3 predicted crop probabilities."""
    crops = [str(p["crop"]).title() for p in top_predictions][::-1]
    probs = [float(p["probability"]) * 100.0 if p.get("probability") is not None else 0.0 for p in top_predictions][::-1]

    colors = [SOFT_SAGE, MINT_GREEN, FOREST_GREEN][-len(crops):]
    fig = go.Figure(
        go.Bar(
            x=probs,
            y=crops,
            orientation="h",
            marker_color=colors,
            text=[f"{p:.1f}%" for p in probs],
            textposition="outside",
        )
    )
    fig.update_xaxes(range=[0, max(105, (max(probs) if probs else 100) + 12)], title="Model Probability (%)")
    fig.update_yaxes(title="")
    return _apply_clean_layout(fig, "Top Crop Pattern Matches (Model Probability)", height=260)


def plot_npk_comparison(
    entered_params: Mapping[str, float],
    feature_stats: Mapping[str, Mapping[str, float]],
) -> go.Figure:
    """Compare entered N, P, K values against benchmark dataset median and IQR."""
    nutrients = ["N", "P", "K"]
    labels = ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)"]
    entered_vals = [float(entered_params[n]) for n in nutrients]
    medians = [float(feature_stats[n]["median"]) for n in nutrients]
    q25 = [float(feature_stats[n]["q25"]) for n in nutrients]
    q75 = [float(feature_stats[n]["q75"]) for n in nutrients]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Entered Sample",
            x=labels,
            y=entered_vals,
            marker_color=FOREST_GREEN,
            text=[f"{v:.1f}" for v in entered_vals],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Dataset Median",
            x=labels,
            y=medians,
            marker_color=EARTHY_AMBER,
            error_y=dict(
                type="data",
                symmetric=False,
                array=[hi - m for hi, m in zip(q75, medians)],
                arrayminus=[m - lo for lo, m in zip(q25, medians)],
                color="#6C584C",
            ),
            text=[f"{m:.1f}" for m in medians],
            textposition="auto",
        )
    )
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=1.12))
    fig.update_yaxes(title="Dataset Soil Nutrient Index")
    return _apply_clean_layout(
        fig,
        "Entered NPK vs. Training Dataset Median & Interquartile Range",
        height=370,
    )


def plot_feature_percentile_profile(
    entered_params: Mapping[str, float],
    df: pd.DataFrame,
) -> go.Figure:
    """Show empirical percentile rank of each entered parameter within the dataset."""
    names: list[str] = []
    percentiles: list[float] = []
    hover_texts: list[str] = []

    for feat in EXPECTED_FEATURES:
        val = float(entered_params[feat])
        series = df[feat].astype(float)
        pct = float((series <= val).mean() * 100.0)
        names.append(FEATURE_DESCRIPTIONS[feat]["display_name"])
        percentiles.append(round(pct, 1))
        hover_texts.append(
            f"{FEATURE_DESCRIPTIONS[feat]['display_name']}: {val:.2f} "
            f"(Percentile: {pct:.1f}%, Dataset Range: [{series.min():.1f}, {series.max():.1f}])"
        )

    fig = go.Figure(
        go.Bar(
            x=percentiles[::-1],
            y=names[::-1],
            orientation="h",
            marker_color=NATURAL_GREEN,
            text=[f"{p:.0f}th pct" for p in percentiles[::-1]],
            textposition="outside",
            hovertext=hover_texts[::-1],
            hoverinfo="text",
        )
    )
    fig.update_xaxes(range=[0, 112], title="Percentile Within Training Benchmark Dataset (%)")
    return _apply_clean_layout(
        fig,
        "Entered Soil & Climate Percentile Position Relative to Dataset",
        height=370,
    )


def plot_feature_distribution_overlay(
    df: pd.DataFrame,
    feature_name: str,
    entered_value: float,
) -> go.Figure:
    """Histogram of a dataset feature with a vertical line marking the user's input."""
    display = FEATURE_DESCRIPTIONS[feature_name]["display_name"]
    unit_note = FEATURE_DESCRIPTIONS[feature_name]["unit_note"]
    fig = px.histogram(
        df,
        x=feature_name,
        nbins=32,
        color_discrete_sequence=[MINT_GREEN],
        opacity=0.82,
    )
    fig.add_vline(
        x=float(entered_value),
        line_width=3,
        line_dash="dash",
        line_color=FOREST_GREEN,
        annotation_text=f"Your input: {entered_value:.2f}",
        annotation_position="top right",
    )
    fig.update_xaxes(title=f"{display} ({unit_note})")
    fig.update_yaxes(title="Dataset Sample Count")
    return _apply_clean_layout(
        fig,
        f"Dataset Distribution for {display}",
        height=340,
    )


def plot_model_comparison(cv_comparison: Sequence[Mapping[str, Any]]) -> go.Figure:
    """Grouped bar chart of CV Accuracy and CV Macro F1 with standard deviation error bars."""
    comp_df = pd.DataFrame(cv_comparison)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="CV Accuracy (Mean ± Std)",
            x=comp_df["model"],
            y=comp_df["cv_accuracy_mean"],
            error_y=dict(type="data", array=comp_df["cv_accuracy_std"]),
            marker_color=FOREST_GREEN,
            text=[f"{v * 100:.2f}%" for v in comp_df["cv_accuracy_mean"]],
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="CV Macro F1 (Mean ± Std)",
            x=comp_df["model"],
            y=comp_df["cv_macro_f1_mean"],
            error_y=dict(type="data", array=comp_df["cv_macro_f1_std"]),
            marker_color=MINT_GREEN,
            text=[f"{v * 100:.2f}%" for v in comp_df["cv_macro_f1_mean"]],
            textposition="outside",
        )
    )
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=1.12))
    fig.update_yaxes(range=[0, 1.12], title="Cross-Validation Score")
    return _apply_clean_layout(
        fig,
        "Training Cross-Validation Comparison (5-Fold Stratified)",
        height=400,
    )


def plot_confusion_matrix(
    conf_matrix: Sequence[Sequence[int]],
    class_names: Sequence[str],
) -> go.Figure:
    """Interactive heatmap of the held-out test set confusion matrix."""
    z = np.array(conf_matrix)
    fig = px.imshow(
        z,
        x=list(class_names),
        y=list(class_names),
        color_continuous_scale="Greens",
        text_auto=True,
        labels=dict(x="Predicted Crop", y="Actual Crop", color="Count"),
    )
    fig.update_xaxes(tickangle=45)
    return _apply_clean_layout(
        fig,
        "Held-Out Test Set Confusion Matrix (22 Crop Classes)",
        height=640,
    )


def plot_feature_importance(
    feature_importances: Mapping[str, float],
    permutation_importances: Mapping[str, Mapping[str, float]] | None = None,
) -> go.Figure:
    """Interactive feature importance chart comparing Gini and optional Permutation importance."""
    sorted_feats = sorted(feature_importances.keys(), key=lambda k: feature_importances[k])
    labels = [FEATURE_DESCRIPTIONS[f]["display_name"] for f in sorted_feats]
    gini_vals = [float(feature_importances[f]) for f in sorted_feats]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Tree Split Importance (Gini)",
            x=gini_vals,
            y=labels,
            orientation="h",
            marker_color=NATURAL_GREEN,
            text=[f"{v:.3f}" for v in gini_vals],
            textposition="outside",
        )
    )
    if permutation_importances:
        perm_vals = [float(permutation_importances.get(f, {}).get("mean", 0.0)) for f in sorted_feats]
        fig.add_trace(
            go.Bar(
                name="Test Permutation Importance (Accuracy Drop)",
                x=perm_vals,
                y=labels,
                orientation="h",
                marker_color=EARTHY_AMBER,
                text=[f"{v:.3f}" for v in perm_vals],
                textposition="outside",
            )
        )
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=1.12))
    fig.update_xaxes(range=[0, max(gini_vals + [0.35]) * 1.25], title="Importance Score")
    return _apply_clean_layout(fig, "Feature Importance Explainability", height=390)

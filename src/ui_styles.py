"""Accessible, mobile-first pastel agri-tech CSS for KrishiMitra AI."""

from __future__ import annotations

import streamlit as st


def inject_pastel_theme_css() -> None:
    """Inject accessible pastel styling, large readable typography, and mobile responsiveness."""
    st.markdown(
        """
        <style>
        :root {
            --km-mint: #E5F5D9;
            --km-sky: #BDE7F5;
            --km-cream: #F7F8E9;
            --km-yellow: #F5DDAA;
            --km-lavender: #EAE4FA;
            --km-forest: #225B42;
            --km-text: #253B30;
            --km-muted: #4A6356;
        }

        html, body, [class*="css"] {
            font-size: 16px;
        }

        .stApp {
            background: linear-gradient(180deg, #F7F8E9 0%, #EEF6E8 55%, #F7F8E9 100%);
            color: #253B30;
        }

        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        .block-container {
            max-width: 1180px;
            padding-top: 1rem;
            padding-bottom: 3rem;
        }

        p, li, label, .stMarkdown {
            font-size: 1.02rem;
            line-height: 1.6;
            color: #253B30;
        }

        h1, h2, h3, h4 {
            color: #225B42 !important;
            letter-spacing: -0.01em;
        }

        /* Top bar */
        .km-topbar {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #D5E4CE;
            border-radius: 20px;
            padding: 0.9rem 1.3rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 8px 22px rgba(34, 91, 66, 0.06);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.75rem;
        }
        .km-brand-wrap {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        .km-brand-logo {
            width: 46px;
            height: 46px;
            border-radius: 14px;
            background: linear-gradient(135deg, #BDE7F5 0%, #E5F5D9 100%);
            border: 1px solid #C3DFC8;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.45rem;
        }
        .km-brand-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: #225B42;
            line-height: 1.15;
        }
        .km-brand-sub {
            font-size: 0.85rem;
            color: #4A6356;
        }
        .km-status-pill {
            background: #E5F5D9;
            color: #225B42;
            border: 1px solid #C4DFB6;
            border-radius: 999px;
            padding: 0.38rem 0.9rem;
            font-size: 0.84rem;
            font-weight: 700;
        }

        /* Touch-friendly accessible buttons */
        .stButton > button,
        .stDownloadButton > button {
            min-height: 46px;
            border-radius: 14px;
            font-weight: 700;
            font-size: 0.96rem;
            padding: 0.55rem 0.85rem;
            transition: all 0.16s ease;
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"] {
            background-color: #FFFFFF;
            border: 1px solid #D5E4CE;
            color: #253B30;
            box-shadow: 0 2px 6px rgba(34, 91, 66, 0.04);
        }
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"]:hover {
            background-color: #E5F5D9;
            border-color: #225B42;
            color: #225B42;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #225B42 0%, #2D7355 100%);
            color: #FFFFFF !important;
            border: 1px solid #225B42;
        }

        /* Hero card */
        .km-hero-card {
            background: linear-gradient(135deg, #BDE7F5 0%, #E5F5D9 60%, #F7F8E9 100%);
            border: 1px solid #C8E2DA;
            border-radius: 24px;
            padding: 1.65rem 1.85rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 12px 30px rgba(34, 91, 66, 0.08);
        }
        .km-hero-eyebrow {
            display: inline-block;
            background: rgba(255, 255, 255, 0.9);
            color: #225B42;
            border: 1px solid #C4DFB6;
            border-radius: 999px;
            padding: 0.28rem 0.85rem;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 0.65rem;
        }
        .km-hero-heading {
            font-size: 2.05rem;
            font-weight: 800;
            color: #225B42;
            line-height: 1.18;
            margin: 0 0 0.5rem 0;
        }

        /* Surface cards */
        .km-card {
            background-color: #FFFFFF;
            border: 1px solid #DCE7D5;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 1rem;
            box-shadow: 0 8px 22px rgba(34, 91, 66, 0.05);
        }
        .km-card-mint {
            background: linear-gradient(160deg, #E5F5D9 0%, #F7F8E9 100%);
            border: 1px solid #C6E2B7;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 8px 20px rgba(34, 91, 66, 0.06);
        }
        .km-card-sky {
            background: linear-gradient(150deg, #BDE7F5 0%, #EAF7FC 100%);
            border: 1px solid #A8D7E8;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 8px 20px rgba(34, 91, 66, 0.06);
        }
        .km-card-yellow {
            background: linear-gradient(155deg, #F5DDAA 0%, #FCF4DE 100%);
            border: 1px solid #E7CA8E;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 8px 20px rgba(34, 91, 66, 0.06);
        }
        .km-card-lavender {
            background: linear-gradient(155deg, #EAE4FA 0%, #F7F4FD 100%);
            border: 1px solid #D5CBEF;
            border-radius: 20px;
            padding: 1.25rem 1.35rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 8px 20px rgba(34, 91, 66, 0.06);
        }

        .km-stat-tile {
            background: #FFFFFF;
            border: 1px solid #DCE7D5;
            border-radius: 18px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 6px 18px rgba(34, 91, 66, 0.05);
            margin-bottom: 0.75rem;
        }
        .km-stat-label {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #4A6356;
            margin-bottom: 0.25rem;
        }
        .km-stat-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #225B42;
        }

        .km-result-hero {
            background: linear-gradient(135deg, #E5F5D9 0%, #BDE7F5 100%);
            border: 1px solid #B7DEC5;
            border-radius: 22px;
            padding: 1.4rem 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 10px 26px rgba(34, 91, 66, 0.09);
        }

        .km-timeline-item {
            background: #FFFFFF;
            border: 1px solid #DCE7D5;
            border-left: 5px solid #225B42;
            border-radius: 16px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 0.75rem;
        }

        .km-badge {
            display: inline-block;
            background-color: #FFFFFF;
            color: #225B42;
            border: 1px solid #C4DFB6;
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }

        .km-disclaimer {
            background: #FCF4DE;
            border: 1px solid #E7CA8E;
            border-left: 5px solid #D1A04B;
            border-radius: 16px;
            padding: 0.95rem 1.15rem;
            color: #4D3B19;
            font-size: 0.96rem;
            margin-bottom: 1.15rem;
        }

        [data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #DCE7D5;
            border-radius: 22px;
            padding: 1.25rem 1.4rem;
            box-shadow: 0 8px 24px rgba(34, 91, 66, 0.06);
        }

        @media (max-width: 768px) {
            html, body, [class*="css"] {
                font-size: 16px;
            }
            .block-container {
                padding-left: 0.85rem;
                padding-right: 0.85rem;
                padding-top: 0.75rem;
            }
            .km-hero-card {
                padding: 1.2rem 1.05rem;
                border-radius: 18px;
            }
            .km-hero-heading {
                font-size: 1.55rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

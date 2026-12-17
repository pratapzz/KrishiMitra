"""Reusable pastel SVG illustrations and UI components for KrishiMitra AI."""

from __future__ import annotations


def get_hero_farm_svg() -> str:
    """Return a warm pastel Indian agricultural landscape SVG illustration."""
    return """
    <svg viewBox="0 0 460 280" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Indian smart farming pastel illustration" style="width:100%; height:auto; max-height:260px; display:block;">
      <defs>
        <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#BDE7F5"/>
          <stop offset="100%" stop-color="#E5F5D9"/>
        </linearGradient>
        <linearGradient id="hillFront" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#225B42"/>
          <stop offset="100%" stop-color="#3B8764"/>
        </linearGradient>
      </defs>
      <rect width="460" height="280" rx="24" fill="url(#skyGrad)"/>
      <!-- Harvest sun -->
      <circle cx="368" cy="64" r="34" fill="#F5DDAA"/>
      <circle cx="368" cy="64" r="46" fill="#F5DDAA" opacity="0.35"/>
      <!-- Soft clouds -->
      <ellipse cx="105" cy="56" rx="38" ry="15" fill="#FFFFFF" opacity="0.9"/>
      <ellipse cx="133" cy="50" rx="26" ry="13" fill="#FFFFFF" opacity="0.95"/>
      <ellipse cx="248" cy="44" rx="28" ry="11" fill="#FFFFFF" opacity="0.8"/>
      <!-- Distant hills -->
      <path d="M0 178 Q115 124 235 168 T460 156 L460 280 L0 280 Z" fill="#C7E6BC"/>
      <!-- Coconut palm silhouette on right -->
      <path d="M402 186 Q408 140 416 108" stroke="#5A4634" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M416 108 Q396 98 386 112 M416 108 Q404 88 418 86 M416 108 Q436 96 444 110 M416 108 Q432 114 438 126" stroke="#225B42" stroke-width="4" fill="none" stroke-linecap="round"/>
      <!-- Mango tree on left -->
      <rect x="44" y="138" width="9" height="36" rx="3" fill="#6D533E"/>
      <circle cx="48" cy="126" r="24" fill="#6DB87E"/>
      <circle cx="34" cy="133" r="16" fill="#89C797"/>
      <circle cx="62" cy="133" r="16" fill="#89C797"/>
      <!-- Mid mint hill -->
      <path d="M0 202 Q150 152 290 198 T460 188 L460 280 L0 280 Z" fill="#89C797"/>
      <!-- Foreground terraced paddy field -->
      <path d="M0 230 Q165 196 320 226 T460 216 L460 280 L0 280 Z" fill="url(#hillFront)"/>
      <!-- Farmer character inspecting crops -->
      <circle cx="152" cy="176" r="11" fill="#D99B72"/>
      <!-- Traditional straw/field cap -->
      <path d="M137 171 Q152 158 167 171 Z" fill="#F5DDAA" stroke="#B78C4A" stroke-width="1.5"/>
      <rect x="142" y="187" width="20" height="32" rx="7" fill="#FFFFFF"/>
      <rect x="144" y="215" width="7" height="22" rx="3" fill="#253B30"/>
      <rect x="153" y="215" width="7" height="22" rx="3" fill="#253B30"/>
      <!-- Sprouts -->
      <g stroke="#E5F5D9" stroke-width="2.5" fill="none" stroke-linecap="round">
        <path d="M68 252 L68 228 M68 238 Q57 230 53 223 M68 236 Q79 228 83 221"/>
        <path d="M196 244 L196 220 M196 230 Q185 222 181 215 M196 228 Q207 220 211 213"/>
        <path d="M244 250 L244 226 M244 236 Q233 228 229 221 M244 234 Q255 226 259 219"/>
      </g>
      <!-- Companion badge -->
      <rect x="282" y="146" width="144" height="72" rx="16" fill="#FFFFFF" opacity="0.95"/>
      <rect x="294" y="158" width="30" height="30" rx="9" fill="#EAE4FA"/>
      <circle cx="309" cy="173" r="6.5" fill="#225B42"/>
      <text x="332" y="170" font-family="sans-serif" font-size="11.5" font-weight="700" fill="#225B42">Your Farm Mitra</text>
      <text x="332" y="185" font-family="sans-serif" font-size="10" fill="#4A6356">Land • Crop • Budget</text>
      <rect x="294" y="198" width="120" height="6" rx="3" fill="#E5F5D9"/>
      <rect x="294" y="198" width="88" height="6" rx="3" fill="#225B42"/>
    </svg>
    """


def get_weather_illustration_svg() -> str:
    """Return a clean pastel weather sun-and-cloud SVG badge."""
    return """
    <svg viewBox="0 0 84 84" width="68" height="68" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Weather illustration">
      <circle cx="48" cy="30" r="16" fill="#F5DDAA"/>
      <circle cx="48" cy="30" r="22" fill="#F5DDAA" opacity="0.35"/>
      <path d="M22 54 H58 A11 11 0 0 0 58 32 A15 15 0 0 0 29 29 A12 12 0 0 0 22 54 Z" fill="#FFFFFF" stroke="#A8D7E8" stroke-width="2"/>
      <circle cx="32" cy="64" r="3" fill="#225B42" opacity="0.65"/>
      <circle cx="44" cy="67" r="3" fill="#225B42" opacity="0.65"/>
      <circle cx="56" cy="64" r="3" fill="#225B42" opacity="0.65"/>
    </svg>
    """


def get_crop_category_svg(category: str) -> str:
    """Return a small pastel SVG emblem matching the crop's botanical category."""
    cat = category.lower()
    if "cereal" in cat:
        bg, accent = "#F5DDAA", "#225B42"
        glyph = (
            '<path d="M24 38 V14 M24 22 L17 17 M24 22 L31 17 M24 29 L17 24 M24 29 L31 24" '
            'stroke="#225B42" stroke-width="2.5" stroke-linecap="round" fill="none"/>'
        )
    elif "pulse" in cat or "legume" in cat:
        bg, accent = "#EAE4FA", "#225B42"
        glyph = (
            '<path d="M15 30 Q24 14 34 22 Q28 36 15 30 Z" fill="#C9BCEF" stroke="#225B42" stroke-width="2"/>'
            '<circle cx="21" cy="26" r="2.3" fill="#225B42"/><circle cx="27" cy="23" r="2.3" fill="#225B42"/>'
        )
    elif "fiber" in cat:
        bg, accent = "#BDE7F5", "#225B42"
        glyph = (
            '<circle cx="24" cy="23" r="6" fill="#FFFFFF" stroke="#225B42" stroke-width="2"/>'
            '<circle cx="18" cy="27" r="5" fill="#FFFFFF" stroke="#225B42" stroke-width="2"/>'
            '<circle cx="30" cy="27" r="5" fill="#FFFFFF" stroke="#225B42" stroke-width="2"/>'
        )
    elif "plantation" in cat or "beverage" in cat:
        bg, accent = "#E5F5D9", "#225B42"
        glyph = (
            '<path d="M24 37 V22 M24 22 Q16 15 12 20 M24 22 Q32 15 36 20 M24 22 Q24 12 28 11" '
            'stroke="#225B42" stroke-width="2.3" stroke-linecap="round" fill="none"/>'
        )
    else:
        bg, accent = "#E5F5D9", "#225B42"
        glyph = (
            '<circle cx="24" cy="27" r="9" fill="#F5DDAA" stroke="#225B42" stroke-width="2"/>'
            '<path d="M24 18 Q28 12 32 15" stroke="#225B42" stroke-width="2.2" stroke-linecap="round" fill="none"/>'
        )

    return (
        f'<svg viewBox="0 0 48 48" width="42" height="42" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="48" height="48" rx="14" fill="{bg}"/>'
        f'{glyph}</svg>'
    )

import React from 'react'

export const FarmHeroIllustration: React.FC<{ alt?: string }> = ({ alt }) => (
  <svg
    viewBox="0 0 360 200"
    preserveAspectRatio="xMidYMid slice"
    className="w-full h-44 md:h-52 object-cover rounded-xl shadow-sm block"
    role="img"
    aria-label={alt || ''}
    aria-hidden={!alt}
  >
    <defs>
      <linearGradient id="stitchSkyHero" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#CBEBF7" />
        <stop offset="65%" stopColor="#DDF2FA" />
        <stop offset="100%" stopColor="#E5F2DF" />
      </linearGradient>
    </defs>
    <rect width="360" height="200" fill="url(#stitchSkyHero)" />
    {/* Soft Sun */}
    <circle cx="290" cy="48" r="24" fill="#F8E5B8" />
    <circle cx="290" cy="48" r="36" fill="#F8E5B8" opacity="0.4" />
    {/* Clouds */}
    <ellipse cx="78" cy="42" rx="32" ry="12" fill="#FFFFFF" opacity="0.92" />
    <ellipse cx="104" cy="37" rx="22" ry="9" fill="#FFFFFF" opacity="0.96" />
    <ellipse cx="212" cy="54" rx="22" ry="8" fill="#FFFFFF" opacity="0.82" />
    {/* Rolling green hills */}
    <path d="M0 124 Q90 88 188 118 T360 108 L360 200 L0 200 Z" fill="#C7E6BF" />
    {/* Coconut palm */}
    <path d="M312 132 Q317 95 324 72" stroke="#6B533E" strokeWidth="4.5" fill="none" strokeLinecap="round" />
    <path d="M324 72 Q308 64 298 76 M324 72 Q316 56 327 54 M324 72 Q341 64 348 75 M324 72 Q335 84 344 92" stroke="#205C43" strokeWidth="3.5" fill="none" strokeLinecap="round" />
    {/* Village hut silhouette */}
    <polygon points="36,118 62,100 88,118" fill="#D49B54" />
    <rect x="44" y="118" width="36" height="20" rx="2" fill="#FBFDF9" />
    <rect x="57" y="124" width="10" height="14" rx="2" fill="#6B533E" />
    {/* Irrigated paddy terraces */}
    <path d="M0 142 Q125 112 245 142 T360 134 L360 200 L0 200 Z" fill="#8CC999" />
    <path d="M0 162 Q135 138 260 160 T360 152 L360 200 L0 200 Z" fill="#205C43" />
    {/* Smiling Farmer */}
    <circle cx="152" cy="118" r="10.5" fill="#D99B72" />
    <path d="M138 114 Q152 102 166 114 Z" fill="#F8E5B8" />
    <rect x="142" y="128" width="20" height="28" rx="7" fill="#FFFFFF" />
    <path d="M142 134 L128 148 M162 134 L175 146" stroke="#FFFFFF" strokeWidth="5" strokeLinecap="round" />
    <path d="M142 138 Q152 142 162 138" stroke="#205C43" strokeWidth="2.5" fill="none" />
    {/* Lush paddy stalks */}
    <g stroke="#E5F2DF" strokeWidth="2.2" fill="none" strokeLinecap="round">
      <path d="M52 182 L52 160 M52 170 Q44 164 41 158 M52 168 Q60 162 63 156" />
      <path d="M98 178 L98 156 M98 166 Q90 160 87 154 M98 164 Q106 158 109 152" />
      <path d="M214 176 L214 154 M214 164 Q206 158 203 152 M214 162 Q222 156 225 150" />
      <path d="M268 180 L268 158 M268 168 Q260 162 257 156 M268 166 Q276 160 279 154" />
    </g>
  </svg>
)

export const LeafCheckIllustration: React.FC<{ alt?: string }> = ({ alt }) => (
  <svg
    viewBox="0 0 320 150"
    preserveAspectRatio="xMidYMid slice"
    className="w-full h-36 object-cover rounded-xl shadow-sm block"
    role="img"
    aria-label={alt || ''}
    aria-hidden={!alt}
  >
    <defs>
      <linearGradient id="leafBg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#E5F2DF" />
        <stop offset="100%" stopColor="#C8E6DF" />
      </linearGradient>
    </defs>
    <rect width="320" height="150" fill="url(#leafBg)" />
    <circle cx="265" cy="40" r="28" fill="#F8E5B8" opacity="0.8" />
    {/* Detailed Leaf */}
    <path
      d="M72 122 C76 58 140 28 214 34 C202 104 148 134 72 122 Z"
      fill="#205C43"
    />
    <path d="M72 122 Q138 80 206 40" stroke="#E5F2DF" strokeWidth="3.2" fill="none" strokeLinecap="round" />
    <path d="M114 95 L102 72 M142 78 L128 56 M128 88 L156 94 M164 64 L184 68" stroke="#E5F2DF" strokeWidth="2.4" fill="none" strokeLinecap="round" />
    {/* Magnifying Glass */}
    <circle cx="174" cy="70" r="24" fill="#FFFFFF" opacity="0.92" stroke="#174A36" strokeWidth="4" />
    <circle cx="174" cy="70" r="16" fill="#DDF2FA" opacity="0.7" />
    <line x1="191" y1="87" x2="216" y2="112" stroke="#174A36" strokeWidth="7" strokeLinecap="round" />
    {/* Benign inspection spot + harmless beetle */}
    <circle cx="170" cy="68" r="4" fill="#8C5A00" />
    <circle cx="180" cy="75" r="2.5" fill="#205C43" />
    <circle cx="242" cy="96" r="8" fill="#8C5A00" opacity="0.85" />
    <circle cx="242" cy="87" r="4.5" fill="#2D2206" />
  </svg>
)

export const CropGuideIllustration: React.FC<{ alt?: string }> = ({ alt }) => (
  <svg
    viewBox="0 0 320 140"
    preserveAspectRatio="xMidYMid slice"
    className="w-full h-32 object-cover rounded-xl shadow-sm block"
    role="img"
    aria-label={alt || ''}
    aria-hidden={!alt}
  >
    <defs>
      <linearGradient id="guideBg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#F5EFFB" />
        <stop offset="100%" stopColor="#E5F2DF" />
      </linearGradient>
    </defs>
    <rect width="320" height="140" fill="url(#guideBg)" />
    <path d="M0 105 Q160 88 320 105 L320 140 L0 140 Z" fill="#D4EAD0" />
    {/* Golden Rice Stalks */}
    <g stroke="#B8860B" strokeWidth="3" fill="none" strokeLinecap="round">
      <path d="M58 118 Q62 74 74 42" />
      <path d="M74 120 Q78 76 92 48" />
    </g>
    <g fill="#F2C94C">
      <ellipse cx="75" cy="40" rx="5" ry="9" transform="rotate(20 75 40)" />
      <ellipse cx="68" cy="52" rx="5" ry="8" transform="rotate(15 68 52)" />
      <ellipse cx="93" cy="46" rx="5" ry="9" transform="rotate(25 93 46)" />
      <ellipse cx="86" cy="58" rx="5" ry="8" transform="rotate(20 86 58)" />
    </g>
    {/* Maize Cob */}
    <ellipse cx="145" cy="82" rx="14" ry="30" fill="#F4C542" />
    <path d="M130 112 Q122 86 136 66 Q135 96 145 112 Z" fill="#205C43" />
    <path d="M160 112 Q168 86 154 66 Q155 96 145 112 Z" fill="#174A36" />
    {/* Mango */}
    <path d="M210 56 C230 56 238 82 222 102 C208 114 188 102 190 82 C192 66 198 56 210 56 Z" fill="#F5A623" />
    <path d="M210 56 Q216 42 224 44" stroke="#205C43" strokeWidth="3" fill="none" strokeLinecap="round" />
    {/* Red Lentils & Leaves Bowl */}
    <path d="M242 94 A28 22 0 0 0 298 94 Z" fill="#205C43" />
    <circle cx="258" cy="89" r="5" fill="#E07A5F" />
    <circle cx="270" cy="86" r="5" fill="#E07A5F" />
    <circle cx="282" cy="89" r="5" fill="#E07A5F" />
  </svg>
)

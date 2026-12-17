"""Static SVG drawings and model replies for offline tests."""

FIXTURE_GOOD_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
  <rect x="0" y="0" width="400" height="300" fill="#eef7ff"/>
  <circle cx="110" cy="220" r="45" fill="none" stroke="#263238" stroke-width="5"/>
  <circle cx="290" cy="220" r="45" fill="none" stroke="#263238" stroke-width="5"/>
  <circle cx="110" cy="220" r="6" fill="#546e7a"/>
  <circle cx="290" cy="220" r="6" fill="#546e7a"/>
  <path d="M110 220 L155 155 L195 220 Z" fill="none" stroke="#e53935" stroke-width="5"/>
  <path d="M155 155 L260 155 L195 220" fill="none" stroke="#e53935" stroke-width="5"/>
  <path d="M250 135 L290 220" fill="none" stroke="#e53935" stroke-width="5"/>
  <path d="M135 135 Q120 95 165 85 Q210 80 230 120 Q190 155 135 135 Z" fill="#ffffff" stroke="#455a64"/>
  <path d="M205 105 Q200 65 225 60 L240 85 L230 120 Z" fill="#ffffff" stroke="#455a64"/>
  <path d="M244 65 L310 78 L245 88 Z" fill="#ffb300" stroke="#ef6c00"/>
  <path d="M145 115 Q170 90 195 115 Q170 140 145 115 Z" fill="#cfd8dc" stroke="#607d8b"/>
  <path d="M175 140 L180 170 L195 195" fill="none" stroke="#ef6c00" stroke-width="5"/>
  <path d="M195 140 L210 165 L200 215" fill="none" stroke="#ef6c00" stroke-width="5"/>
  <ellipse cx="230" cy="72" rx="18" ry="20" fill="#ffffff" stroke="#455a64"/>
  <circle cx="235" cy="68" r="3" fill="#212121"/>
  <line x1="140" y1="150" x2="170" y2="150" stroke="#263238" stroke-width="6"/>
  <line x1="250" y1="135" x2="270" y2="130" stroke="#263238" stroke-width="5"/>
  <line x1="180" y1="220" x2="210" y2="220" stroke="#455a64" stroke-width="3"/>
  <line x1="110" y1="180" x2="110" y2="260" stroke="#90a4ae"/>
  <line x1="290" y1="180" x2="290" y2="260" stroke="#90a4ae"/>
  <text x="200" y="290" text-anchor="middle" font-size="16" fill="#263238">Pelican on a bicycle</text>
</svg>"""

FIXTURE_BROKEN_SVG = '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L10 10"></svg>'

FIXTURE_REPLY_WITH_FENCE = (
    "Here is a pelican riding a bicycle:\n\n```svg\n"
    + FIXTURE_GOOD_SVG
    + "\n```\n\nEnjoy the drawing!"
)

FIXTURE_REPLY_NO_SVG = "A pelican pedals a red bicycle beneath a clear blue sky."

"""Design styles and finish materials: the single source of truth for validation and for GET /v1/catalog."""

SURFACES = ("floor", "walls", "ceiling", "cabinets")

STYLES = [
    {"id": "modern", "label": "מודרני", "description": "קווים נקיים, צבעים ניטרליים ומעט קישוטים."},
    {"id": "scandinavian", "label": "סקנדינבי", "description": "עצים בהירים, קירות לבנים וטקסטיל נעים."},
    {"id": "industrial", "label": "תעשייתי", "description": "בטון חשוף, מתכת שחורה ומרקמים גלויים."},
    {"id": "mid-century", "label": "אמצע המאה", "description": "עץ טיק חם, רגליים מחודדות והדגשים נועזים."},
    {"id": "japandi", "label": "ג׳פנדי", "description": "מינימליזם רגוע עם חומרים טבעיים בעבודת יד."},
    {"id": "classic", "label": "קלאסי", "description": "סימטריה, קרניזים ורהיטים על־זמניים."},
    {"id": "mediterranean", "label": "ים־תיכוני", "description": "טרקוטה, טיח סיד וגוונים שטופי שמש."},
    {"id": "bohemian", "label": "בוהמייני", "description": "שכבות של דוגמאות, צמחים ופריטים שנאספו עם הזמן."},
]

# `surfaces`: where the material can be applied. `color`: swatch shown in the UI.
MATERIALS = [
    {"id": "oak-floor", "label": "אלון טבעי", "surfaces": ["floor", "cabinets"], "color": "#c9a46b"},
    {"id": "walnut-floor", "label": "אגוז", "surfaces": ["floor", "cabinets"], "color": "#6b4a32"},
    {"id": "polished-concrete", "label": "בטון מוחלק", "surfaces": ["floor", "walls"], "color": "#9a9a97"},
    {"id": "porcelain-stone", "label": "גרניט פורצלן דמוי אבן", "surfaces": ["floor", "walls"], "color": "#b8b2a7"},
    {"id": "terracotta-tile", "label": "אריחי טרקוטה", "surfaces": ["floor", "walls"], "color": "#b9573a"},
    {"id": "white-paint", "label": "צבע לבן חם", "surfaces": ["walls", "ceiling", "cabinets"], "color": "#f3efe6"},
    {"id": "sage-paint", "label": "צבע ירוק מרווה", "surfaces": ["walls", "cabinets"], "color": "#9caf88"},
    {"id": "navy-paint", "label": "צבע כחול נייבי עמוק", "surfaces": ["walls", "cabinets"], "color": "#26364f"},
    {"id": "lime-plaster", "label": "טיח סיד", "surfaces": ["walls"], "color": "#e4dccb"},
    {"id": "black-metal", "label": "מתכת שחורה", "surfaces": ["cabinets"], "color": "#2b2b2b"},
]

STYLE_IDS = frozenset(style["id"] for style in STYLES)
MATERIALS_BY_ID = {material["id"]: material for material in MATERIALS}

# Rough placeholder estimates (USD), NOT supplier prices: a starting point the user edits (PRD FR-10, MVP-06).
# Furniture: per item. Materials: per square metre. The source of real benchmarks is an open PRD decision (12).
FURNITURE_PRICES_USD = {
    "sofa": 900, "armchair": 350, "coffee-table": 200, "tv-unit": 300, "dining-table": 500, "chair": 90,
    "double-bed": 700, "single-bed": 350, "wardrobe": 600, "desk": 250,
    "kitchen-counter": 2500, "kitchen-island": 2000, "sink": 250, "stove": 500, "fridge": 800,
    "toilet": 250, "bathtub": 700, "shower": 600, "vanity": 400,
}
MATERIAL_PRICES_USD = {
    "oak-floor": 70, "walnut-floor": 95, "polished-concrete": 60, "porcelain-stone": 45, "terracotta-tile": 50,
    "white-paint": 8, "sage-paint": 9, "navy-paint": 9, "lime-plaster": 25, "black-metal": 120,
}
# Very rough multipliers so the defaults land in the project's currency; the user still edits every price.
CURRENCY_FACTOR = {"USD": 1.0, "EUR": 0.9, "GBP": 0.8, "ILS": 3.6}
WALL_HEIGHT_M = 2.5
CABINET_M2 = 3.0  # starting quantity for a cabinets surface; there is no geometry to measure

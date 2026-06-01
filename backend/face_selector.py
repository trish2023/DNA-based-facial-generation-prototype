"""Face key construction and image matching.

Builds the deterministic face key from predicted trait values and resolves it to
a static image URL. When the exact image is missing it falls back to the closest
available key by trait priority (skin tone first, then eye color) per FR-20.
Face images are produced in a later phase, so the fallback is best-effort.
"""

import os

FACES_DIR = os.path.join(os.path.dirname(__file__), "static", "faces")

# Defaults keep the key well-formed even when a driver trait is missing.
KEY_DEFAULTS = {
    "skin_tone": "medium",
    "eye_color": "brown",
    "hair_texture": "straight",
    "freckles": "absent",
    "tanning": "low",
}

KEY_ORDER = ["skin_tone", "eye_color", "hair_texture", "freckles", "tanning"]


def build_face_key(trait_values):
    """Construct ``{skin_tone}_{eye_color}_{hair_texture}_{freckles}_{tanning}``."""
    parts = [
        str(trait_values.get(key, KEY_DEFAULTS[key])).lower().replace(" ", "-")
        for key in KEY_ORDER
    ]
    return "_".join(parts)


def _available_keys():
    if not os.path.isdir(FACES_DIR):
        return []
    return [f[:-4] for f in os.listdir(FACES_DIR) if f.lower().endswith(".png")]


def select_face(trait_values):
    """Return ``(face_key, face_url)`` for the predicted traits.

    Uses the exact key when an image exists; otherwise falls back to the closest
    key matching skin tone then eye color. If nothing matches (e.g. no images
    generated yet), returns the constructed key and its conventional URL.
    """
    face_key = build_face_key(trait_values)
    available = _available_keys()

    if not available or face_key in available:
        return face_key, f"/static/faces/{face_key}.png"

    skin = str(trait_values.get("skin_tone", KEY_DEFAULTS["skin_tone"])).lower()
    eye = str(trait_values.get("eye_color", KEY_DEFAULTS["eye_color"])).lower()

    by_skin = [k for k in available if k.startswith(f"{skin}_")]
    by_skin_eye = [k for k in by_skin if k.startswith(f"{skin}_{eye}_")]

    fallback = (by_skin_eye or by_skin or available)[0]
    return fallback, f"/static/faces/{fallback}.png"

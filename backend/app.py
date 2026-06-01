"""DNA-to-Face Composite Generator — Flask backend (Stage 2: SNP parsing).

Routes:
  POST /api/parse            -> parse raw SNP file text into traits + face key
  GET  /api/demo-files       -> list of available demo files
  GET  /api/demo-files/<id>  -> raw text of one demo file
"""

import os

from flask import Flask, jsonify, request, abort, Response
from flask_cors import CORS

from parser import extract_snps
from trait_scorer import load_lookup, score_traits
from face_selector import select_face

BASE_DIR = os.path.dirname(__file__)
DEMO_DIR = os.path.join(BASE_DIR, "..", "demo_files")

# Manifest of demo files surfaced to the frontend (FR-02, API spec §9).
DEMO_FILES = [
    {
        "id": "caucasian_male",
        "label": "Sample A — Case #2024-09A",
        "filename": "sample_caucasian_male.csv",
    },
    {
        "id": "south_asian_female",
        "label": "Sample B — Case #2024-11C",
        "filename": "sample_south_asian_female.csv",
    },
    {
        "id": "mixed_heritage",
        "label": "Sample C — Case #2025-02F",
        "filename": "sample_mixed_heritage.csv",
    },
]

app = Flask(__name__, static_folder="static", static_url_path="/static")
CORS(app)

# Loaded once at startup (FR-09).
SNP_LOOKUP = load_lookup()


@app.post("/api/parse")
def parse():
    raw_text = request.get_data(as_text=True) or ""

    parsed_snps = extract_snps(raw_text)
    parsed_count = len(parsed_snps)

    recognized_count, traits, trait_values = score_traits(parsed_snps, SNP_LOOKUP)

    if recognized_count == 0:
        return (
            jsonify({"error": "No recognizable SNP markers found in the uploaded file."}),
            400,
        )

    face_key, face_url = select_face(trait_values)

    return jsonify(
        {
            "parsed_count": parsed_count,
            "recognized_count": recognized_count,
            "traits": traits,
            "face_key": face_key,
            "face_url": face_url,
        }
    )


@app.get("/api/demo-files")
def list_demo_files():
    return jsonify({"files": DEMO_FILES})


@app.get("/api/demo-files/<file_id>")
def get_demo_file(file_id):
    entry = next((f for f in DEMO_FILES if f["id"] == file_id), None)
    if entry is None:
        abort(404)

    path = os.path.join(DEMO_DIR, entry["filename"])
    if not os.path.isfile(path):
        abort(404)

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

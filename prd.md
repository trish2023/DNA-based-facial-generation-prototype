# Product Requirements Document
## DNA-to-Face Composite Generator — Hackathon Prototype

**Version:** 1.0  
**Status:** Draft  
**Type:** Simulated End-to-End Prototype

---

## 1. Overview

### 1.1 Purpose
This document defines the requirements for a hackathon prototype that simulates a DNA-to-face composite generation pipeline. The prototype demonstrates how SNP (Single Nucleotide Polymorphism) data from a DNA sample can be parsed, mapped to physical traits, and used to generate a 2D composite facial sketch — without requiring a live trained model or real genomic datasets.

### 1.2 Problem Statement
In criminal investigations, DNA collected at a crime scene can only identify a suspect if their DNA (or a close relative's) already exists in a criminal database. When there is no database match and no witnesses, investigators have no way to determine what the perpetrator looks like.

### 1.3 Proposed Solution
A system that reads SNP markers from a DNA sample and uses known phenotype-associated SNPs — sourced from datasets like INDIgenomes, HirisPlex, and 1000 Genomes — to predict physical traits (skin tone, eye color, hair type, face structure, etc.) and generate a 2D composite face image of the likely perpetrator.

### 1.4 Prototype Scope
This prototype **simulates** the full pipeline using:
- Fake SNP input files with realistic rsID formatting
- A hardcoded SNP-to-trait lookup table based on published phenotype associations
- Pre-generated face images tagged by trait combinations
- An animated UI that walks through each stage of the pipeline

---

## 2. Goals & Success Criteria

| Goal | Success Metric |
|---|---|
| Demonstrate the full pipeline end-to-end | A judge can upload a file and receive a face output within 10 seconds |
| Convey scientific credibility | SNP markers used are based on real published associations (HirisPlex, INDIgenomes) |
| Handle demo failure gracefully | "Load demo file" fallback always produces a successful output |
| Communicate novelty clearly | Each pipeline stage is visually distinct and labeled with its real-world equivalent |

---

## 3. Users

**Primary user (demo context):** Hackathon judges, evaluators, and observers watching a live demo.

**Secondary user:** The team member running the demo at the presentation station.

There is no authentication, no user accounts, and no data persistence. The app is stateless and single-session.

---

## 4. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      React Frontend                      │
│  File Upload → Parsing Animation → Trait Panel → Face   │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP POST /api/parse
                         ▼
┌─────────────────────────────────────────────────────────┐
│                     Flask Backend                        │
│  SNP Extractor → Lookup Table → Trait Scorer → Key Hash │
└────────────────────────┬────────────────────────────────┘
                         │ JSON response
                         ▼
┌─────────────────────────────────────────────────────────┐
│                   Static Asset Layer                     │
│  /faces/   →  15–20 pre-generated composite images      │
└─────────────────────────────────────────────────────────┘
```

---

## 5. Functional Requirements

### 5.1 File Upload (Stage 1)

**FR-01** The app must provide a drag-and-drop upload zone that accepts `.txt` and `.csv` files.

**FR-02** A "Load demo file" button must be present, offering at least 3 pre-built sample SNP files that each produce a different face output.

**FR-03** Upon file selection, the app must display the filename and file size, then automatically proceed to parsing.

**FR-04** The upload zone must reject files larger than 5 MB with a user-facing error message.

**Sample input file format:**
```
# DNA Sample — Case File 2024-09A
rsID,chromosome,position,genotype
rs1426654,15,28365618,AA
rs12913832,15,28530182,GG
rs17822931,16,48258198,CC
rs1805007,16,89986117,CT
rs6119471,6,396321,GG
```

---

### 5.2 SNP Parsing (Stage 2)

**FR-05** The Flask backend must expose a `POST /api/parse` endpoint that accepts raw file text as the request body.

**FR-06** The parser must extract all rsID tokens matching the pattern `rs[0-9]+` from the input text.

**FR-07** Each extracted rsID must be checked against the SNP lookup table. Unrecognized rsIDs must be silently ignored (not cause errors).

**FR-08** The parsing response must include a `parsed_count` integer and a `recognized_count` integer for display in the UI.

**FR-09** The UI must show an animated "parsing" step — displaying each recognized rsID appearing one by one with its associated trait label — before the full trait panel appears. This animation should run for 1.5–2.5 seconds.

**SNP Lookup Table (minimum entries required):**

| rsID | Trait | Example value | Confidence range |
|---|---|---|---|
| rs1426654 | Skin tone | Light / Dark | 0.80–0.95 |
| rs12913832 | Eye color | Blue / Brown | 0.85–0.92 |
| rs1805007 | Hair color | Red / Non-red | 0.78–0.89 |
| rs17822931 | Hair texture | Straight / Curly | 0.70–0.85 |
| rs6119471 | Freckles | Present / Absent | 0.65–0.80 |
| rs2402130 | Eye color (2) | Blue modifier | 0.72–0.88 |
| rs12896399 | Eye color (3) | Intermediate | 0.68–0.82 |
| rs16891982 | Skin tone (2) | Light modifier | 0.77–0.91 |
| rs1393350 | Tanning ability | Low / High | 0.65–0.78 |
| rs4959270 | Hair color (2) | Blonde modifier | 0.70–0.84 |
| rs28777 | Skin tone (3) | South Asian | 0.75–0.88 |
| rs35264875 | Hair texture (2) | Wavy modifier | 0.68–0.80 |
| rs3827760 | Ear lobe | Attached / Free | 0.72–0.85 |
| rs4648379 | Face width | Broad / Narrow | 0.60–0.75 |
| rs7559271 | Jaw structure | Square / Soft | 0.58–0.72 |

The lookup table must be stored as a JSON file (`snp_lookup.json`) that is loaded into memory at Flask startup.

---

### 5.3 Trait Prediction Panel (Stage 3)

**FR-10** The backend must return a JSON response with the following structure:

```json
{
  "parsed_count": 12,
  "recognized_count": 8,
  "traits": [
    {
      "trait": "Skin tone",
      "value": "Light",
      "confidence": 0.91,
      "source_snps": ["rs1426654", "rs16891982"]
    },
    {
      "trait": "Eye color",
      "value": "Blue",
      "confidence": 0.87,
      "source_snps": ["rs12913832", "rs2402130"]
    }
  ],
  "face_key": "light_blue_straight_absent_low"
}
```

**FR-11** The frontend must render one row per trait, each showing:
- Trait name (left)
- Predicted value as a badge (center)
- Confidence percentage with an animated progress bar (right)

**FR-12** Confidence bars must be color-coded: green for ≥ 80%, amber for 60–79%, red for < 60%.

**FR-13** Each trait row must have a tooltip (on hover) listing the source SNP IDs that contributed to that prediction.

**FR-14** A "Source datasets" badge strip must appear below the trait panel, showing: `INDIgenomes` · `HirisPlex` · `1000 Genomes` — to indicate where real data would come from.

---

### 5.4 Face Composite Output (Stage 4)

**FR-15** The `face_key` returned by the backend must map deterministically to one of the pre-generated face images stored in `/static/faces/`.

**FR-16** Face key construction must follow the pattern:
```
{skin_tone}_{eye_color}_{hair_texture}_{freckles}_{tanning}
```
Example: `light_blue_straight_absent_low.png`

**FR-17** The frontend must display a "Generating composite sketch..." animation (progress bar or spinner) for 2–3 seconds before revealing the face image. This simulates model inference time.

**FR-18** The face image must be displayed with a "forensic sketch" visual treatment — desaturated, slightly grained, inside a case-file style card showing case number, timestamp, and a "COMPOSITE — UNVERIFIED" watermark label.

**FR-19** A minimum of 6 distinct face images must be available, covering the most common trait key combinations produced by the demo files.

**FR-20** If no matching face image exists for a generated key, the system must fall back to the closest available key using a simple trait-priority match (skin tone first, then eye color).

---

### 5.5 Demo Files

**FR-21** At least 3 pre-built demo `.csv` files must be included:

| File | Key traits | Output face |
|---|---|---|
| `sample_caucasian_male.csv` | Light skin, blue eyes, straight hair | `light_blue_straight_absent_low.png` |
| `sample_south_asian_female.csv` | Dark skin, brown eyes, curly hair | `dark_brown_curly_present_high.png` |
| `sample_mixed_heritage.csv` | Medium skin, green eyes, wavy hair | `medium_green_wavy_absent_medium.png` |

**FR-22** Each demo file must contain at least 20 rsID rows (15 recognized + 5 unrecognized noise rows) to make the parsing step feel realistic.

---

## 6. Non-Functional Requirements

**NFR-01 Performance:** The full pipeline from file upload to face display must complete within 10 seconds on a local machine.

**NFR-02 Reliability:** The demo must not crash. All edge cases (empty file, unrecognized rsIDs only, missing face image) must be handled with a graceful fallback.

**NFR-03 Portability:** The app must run with a single command (`npm start` + `flask run`) with no external API calls or internet dependency during the demo.

**NFR-04 Presentation:** The UI must look polished enough to present on a projector. Minimum font size 14px, high contrast, no placeholder or lorem ipsum text anywhere.

---

## 7. UI / UX Specifications

### 7.1 Layout
Single-page application. Vertical scroll. Four visually distinct sections corresponding to the four pipeline stages, revealed progressively as the pipeline runs.

### 7.2 Color Scheme
- Background: dark slate (`#0f1117`) for a forensic/investigative feel
- Accent: electric blue (`#3b82f6`) for interactive elements
- Success: green (`#22c55e`) for high-confidence traits
- Warning: amber (`#f59e0b`) for medium confidence
- Danger: red (`#ef4444`) for low confidence
- Face card: aged paper / sepia tone to evoke a forensic document

### 7.3 Typography
- Headings: monospace font (e.g. JetBrains Mono) for a forensic terminal aesthetic
- Body: system sans-serif
- Case file labels: uppercase tracking for the composite card

### 7.4 Key UI States

| State | What is shown |
|---|---|
| Idle | Upload zone + "Load demo file" buttons |
| Uploading | File name, size, upload progress bar |
| Parsing | Animated rsID ticker, recognized count incrementing |
| Traits ready | Full trait panel with bars and source dataset badges |
| Generating | "Generating composite sketch..." progress animation |
| Complete | Face image in case-file card + full trait summary |
| Error | Red banner with message + "Try demo file" recovery CTA |

---

## 8. File & Folder Structure

```
project/
├── frontend/                   # React app (Create React App or Vite)
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadZone.jsx
│   │   │   ├── ParsingAnimation.jsx
│   │   │   ├── TraitPanel.jsx
│   │   │   └── FaceOutput.jsx
│   │   ├── App.jsx
│   │   └── index.css
│   └── package.json
│
├── backend/                    # Flask app
│   ├── app.py                  # Main Flask routes
│   ├── parser.py               # SNP extraction logic
│   ├── trait_scorer.py         # Lookup table + trait aggregation
│   ├── face_selector.py        # Key construction + image matching
│   ├── snp_lookup.json         # SNP → trait lookup table
│   └── requirements.txt
│
├── static/
│   └── faces/                  # Pre-generated face images (PNG)
│       ├── light_blue_straight_absent_low.png
│       ├── dark_brown_curly_present_high.png
│       ├── medium_green_wavy_absent_medium.png
│       └── ...
│
└── demo_files/                 # Sample SNP input files
    ├── sample_caucasian_male.csv
    ├── sample_south_asian_female.csv
    └── sample_mixed_heritage.csv
```

---

## 9. API Specification

### `POST /api/parse`

**Request:**
```
Content-Type: text/plain
Body: raw contents of the uploaded SNP file
```

**Response (200 OK):**
```json
{
  "parsed_count": 20,
  "recognized_count": 11,
  "traits": [
    {
      "trait": "Skin tone",
      "value": "Light",
      "confidence": 0.91,
      "source_snps": ["rs1426654", "rs16891982"]
    }
  ],
  "face_key": "light_blue_straight_absent_low",
  "face_url": "/static/faces/light_blue_straight_absent_low.png"
}
```

**Response (400 Bad Request):**
```json
{
  "error": "No recognizable SNP markers found in the uploaded file."
}
```

### `GET /api/demo-files`

Returns a list of available demo files for the frontend to display as buttons.

```json
{
  "files": [
    { "id": "caucasian_male", "label": "Sample A — Case #2024-09A", "filename": "sample_caucasian_male.csv" },
    { "id": "south_asian_female", "label": "Sample B — Case #2024-11C", "filename": "sample_south_asian_female.csv" },
    { "id": "mixed_heritage", "label": "Sample C — Case #2025-02F", "filename": "sample_mixed_heritage.csv" }
  ]
}
```

---

## 10. Build Phases

### Phase 1 — Backend skeleton (Day 1, ~3 hours)
- Flask app with `/api/parse` stub returning hardcoded JSON
- SNP regex extractor
- `snp_lookup.json` with 15 entries
- Trait scorer that aggregates multiple SNPs per trait

### Phase 2 — Face asset pipeline (Day 1, ~2 hours)
- Generate 6–8 face images using Stable Diffusion or MakeHuman offline
- Name and store them per key convention
- Implement `face_selector.py` with fallback logic

### Phase 3 — React frontend (Day 2, ~4 hours)
- Upload zone + demo file buttons
- Parsing animation component
- Trait panel with animated confidence bars
- Face output with case-file styling

### Phase 4 — Integration & polish (Day 2, ~2 hours)
- Wire frontend to backend API
- End-to-end test all 3 demo files
- Add error states and fallback handling
- Final UI polish + demo rehearsal

---

## 11. Out of Scope (for this prototype)

- Real ML model inference
- Actual genomic data from INDIgenomes, HirisPlex, or 1000 Genomes
- 3D face rendering
- User accounts, authentication, or data storage
- Mobile responsiveness
- Deployment to a public server

---

## 12. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Face image doesn't match trait output convincingly | Pre-select and tag face images carefully; use forensic sketch style so all images look consistent |
| Demo file parsing returns zero recognized SNPs | Ensure demo files are tested end-to-end before presentation; keep "Load demo file" button prominent |
| Flask CORS issues blocking React frontend | Add `flask-cors` from the start; configure it during Phase 1 |
| Judges ask if the model is real | Be transparent: explain this is a simulated pipeline and show the real model architecture slide |

---

## 13. References

- HirisPlex-S system: Walsh et al., 2017 — eye, hair, and skin color prediction from DNA
- INDIgenomes: Indian population SNP database with phenotypic annotations
- 1000 Genomes Project: global SNP dataset used for population-level trait mapping
- Key SNP-phenotype associations used in lookup table sourced from published GWAS literature
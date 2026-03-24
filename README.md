# EGAL Phase 2 — Operator Review UI

## Setup

```bash
pip install -r requirements.txt
python generate_mock_data.py     # creates 50 mock EGMR records
streamlit run review_ui.py
```

## Folder Structure

```
phase2_ui/
├── review_ui.py              ← Main Streamlit app
├── generate_mock_data.py     ← Creates mock data for testing
├── requirements.txt
├── egmr_queue/               ← Pending samples (auto-created)
│   ├── img_0001.json
│   ├── img_0001.jpg
│   └── gradcam_0001.jpg
├── reviewed_samples/         ← Confirmed labels saved here
└── cold_baseline/            ← Cold annotation timing logs
```

## Features

### Semi-Auto Mode (default)
- Shows AI predicted label + confidence
- Shows Grad-CAM attention heatmap
- Shows class probability distribution bars
- Shows uncertainty score (entropy + margin + Grad-CAM)
- Times each review automatically

### Cold Baseline Mode
- Hides ALL AI predictions
- Operator labels from visual inspection only
- Used to measure annotation time WITHOUT AI assistance
- Run 20 reviews in this mode for your paper's baseline

## What to Measure for the Paper

1. Run 20+ reviews in **Semi-Auto Mode** → record average time
2. Run 20+ reviews in **Cold Baseline Mode** → record average time
3. Use the sidebar "Export Results CSV" button
4. Report:  `reduction = (1 - semi_avg / cold_avg) * 100`
5. Target: 60–70% time reduction → strong applied finding

## JSON Record Format

Each reviewed record in `reviewed_samples/` contains:

```json
{
  "image_id": "img_0001",
  "predicted_class": "Damaged_Seal",
  "confidence": 0.742,
  "gradcam_score": 0.61,
  "class_probs": {"Intact": 0.18, "Damaged_Seal": 0.74, "Damaged_Deformed": 0.08},
  "entropy": 0.832,
  "confidence_margin": 0.56,
  "uncertainty_score": 0.714,
  "operator_label": "Damaged_Seal",
  "review_time_sec": 4.2,
  "review_mode": "semi_auto",
  "label_correct": true,
  "status": "reviewed"
}
```

## Integrating with Your Real EGMR Pipeline

When your YOLOv8 model is ready, replace `generate_mock_data.py` with
your actual `save_egmr_flag()` function that writes the same JSON format
to `egmr_queue/`. The UI works unchanged.

"""
Run this ONCE to generate mock EGMR queue data for testing the UI.
Usage: python generate_mock_data.py
"""
import json, random, os, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CLASSES = ["Intact", "Damaged_Seal", "Damaged_Deformed"]
QUEUE_DIR = Path("egmr_queue")
QUEUE_DIR.mkdir(exist_ok=True)

def make_mock_image(img_id, pred_class, w=320, h=320):
    """Generate a synthetic package detection image."""
    img = Image.new("RGB", (w, h), color=(240, 235, 228))
    draw = ImageDraw.Draw(img)
    # Draw a package box
    box_x1, box_y1 = 60, 60
    box_x2, box_y2 = 260, 260
    draw.rectangle([box_x1, box_y1, box_x2, box_y2], outline=(80, 60, 40), width=3, fill=(210, 195, 175))
    # Add label/seal area
    draw.rectangle([90, 90, 230, 160], outline=(50, 100, 160), width=2, fill=(200, 220, 240))
    draw.text((100, 110), f"PKG-{img_id:04d}", fill=(30, 30, 80))
    # Simulate damage if damaged
    if pred_class == "Damaged_Seal":
        for _ in range(8):
            x = random.randint(90, 230)
            y = random.randint(90, 160)
            draw.ellipse([x-4, y-4, x+4, y+4], fill=(180, 40, 40))
    elif pred_class == "Damaged_Deformed":
        for _ in range(5):
            x1 = random.randint(60, 260)
            x2 = random.randint(60, 260)
            draw.line([x1, box_y1, x2, box_y1+20], fill=(160, 80, 20), width=3)
    # Bounding box overlay
    draw.rectangle([box_x1, box_y1, box_x2, box_y2], outline=(255, 80, 0), width=2)
    img_path = QUEUE_DIR / f"img_{img_id:04d}.jpg"
    img.save(img_path)
    return str(img_path)

def make_gradcam_image(img_id, gradcam_score, w=320, h=320):
    """Generate a synthetic Grad-CAM heatmap overlay."""
    img = Image.new("RGB", (w, h), color=(20, 20, 40))
    draw = ImageDraw.Draw(img)
    # Base package shape
    draw.rectangle([60, 60, 260, 260], outline=(80, 80, 100), width=1, fill=(30, 30, 50))
    # Heatmap blobs — intensity based on gradcam_score
    cx, cy = random.randint(100, 220), random.randint(100, 220)
    for r, alpha in [(60, int(gradcam_score * 200)), (40, int(gradcam_score * 230)), (20, 255)]:
        heat_r = int(255 * gradcam_score)
        heat_g = int(100 * (1 - gradcam_score))
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(heat_r, heat_g, 10))
    img_path = QUEUE_DIR / f"gradcam_{img_id:04d}.jpg"
    img.save(img_path)
    return str(img_path)

random.seed(42)
np.random.seed(42)
records = []
for i in range(1, 51):
    pred_class = random.choices(CLASSES, weights=[0.5, 0.3, 0.2])[0]
    conf = round(random.uniform(0.35, 0.92), 4)
    gradcam_score = round(random.uniform(0.2, 0.85), 4)
    probs = np.random.dirichlet([1, 1, 1]).tolist()
    probs = [round(p, 4) for p in probs]
    img_path = make_mock_image(i, pred_class)
    gradcam_path = make_gradcam_image(i, gradcam_score)
    entropy = -sum(p * np.log(p + 1e-9) for p in probs)
    sorted_p = sorted(probs, reverse=True)
    margin = sorted_p[0] - sorted_p[1]
    uncertainty = round((entropy * 0.4) + ((1 - gradcam_score) * 0.4) + ((1 - margin) * 0.2), 4)
    record = {
        "image_id": f"img_{i:04d}",
        "image_path": str(img_path),
        "gradcam_path": str(gradcam_path),
        "bbox": [60, 60, 260, 260],
        "predicted_class": pred_class,
        "confidence": conf,
        "gradcam_score": gradcam_score,
        "class_probs": dict(zip(CLASSES, probs)),
        "entropy": round(float(entropy), 4),
        "confidence_margin": round(margin, 4),
        "uncertainty_score": uncertainty,
        "timestamp": f"2025-03-{random.randint(1,28):02d}T{random.randint(8,18):02d}:{random.randint(0,59):02d}:00",
        "operator_label": None,
        "review_time_sec": None,
        "status": "pending"
    }
    records.append(record)
    with open(QUEUE_DIR / f"img_{i:04d}.json", "w") as f:
        json.dump(record, f, indent=2)

print(f"Generated {len(records)} mock EGMR records in egmr_queue/")
print("Run: streamlit run review_ui.py")

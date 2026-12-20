"""Pengujian otomatis untuk EcoScanner AI (klasifikasi sampah, detector, dan API Flask)."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from app import create_app
from src.waste_classifier import (
    ANORGANIK,
    ORGANIK,
    TACO_CLASS_MAP,
    classify_waste_label,
    get_supported_taxonomy,
    should_ignore_demo_label,
)
from training.prepare_taco import convert_to_yolo


class _StubDetector:
    """Stub detector untuk menguji alur Flask API secara cepat dan deterministik."""

    def get_status(self) -> dict[str, Any]:
        return {
            "status": "ready",
            "model_mode": "taco",
            "model_name": "best_sampah_komprehensif.pt",
            "model_path": "models/best_sampah_komprehensif.pt",
            "class_count": 59,
            "device": "cpu",
            "default_conf": 0.20,
        }

    def predict(
        self,
        image: Image.Image,
        conf: float | None = None,
        iou: float = 0.45,
        include_non_waste: bool = False,
    ) -> dict[str, Any]:
        w, h = image.size
        waste = classify_waste_label("Clear plastic bottle", model_mode="taco")
        return {
            "success": True,
            "model_mode": "taco",
            "model_name": "best_sampah_komprehensif.pt",
            "inference_ms": 12.3,
            "image_width": w,
            "image_height": h,
            "conf_threshold": 0.20 if conf is None else float(conf),
            "summary": {
                "total": 1,
                "organik": 0,
                "anorganik": 1,
                "dominant_category": ANORGANIK,
            },
            "detections": [
                {
                    "label": waste.raw_label,
                    "label_id": waste.label_id,
                    "category": waste.category,
                    "sub_category": waste.sub_category,
                    "confidence": 0.88,
                    "confidence_pct": 88.0,
                    "bbox": [10.0, 20.0, 110.0, 200.0],
                    "bbox_norm": [0.05, 0.1, 0.55, 1.0],
                    "color": waste.color,
                    "tip": waste.tip,
                    "bin_color": waste.bin_color,
                    "bin_label": waste.bin_label,
                    "bin_hex": waste.bin_hex,
                    "risk_level": waste.risk_level,
                    "eco_action": waste.eco_action,
                    "mitigation_steps": waste.mitigation_steps,
                }
            ],
        }


def _make_jpeg_bytes(width: int = 200, height: int = 200) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color=(25, 120, 80)).save(buf, format="JPEG")
    return buf.getvalue()


def test_taco_classification_rules() -> None:
    food = classify_waste_label("Food waste")
    assert food.category == ORGANIK
    assert food.color == "#22c55e"
    assert food.sub_category == "Sisa Makanan & Organik"

    bottle = classify_waste_label("Clear plastic bottle")
    assert bottle.category == ANORGANIK
    assert bottle.color == "#f97316"
    assert bottle.sub_category == "Plastik & Styrofoam"

    carton = classify_waste_label("Corrugated carton")
    assert carton.category == ANORGANIK
    assert carton.sub_category == "Kertas & Kardus"

    glass = classify_waste_label("Glass bottle")
    assert glass.category == ANORGANIK
    assert glass.sub_category == "Kaca & Logam"

    battery = classify_waste_label("Battery")
    cigarette = classify_waste_label("Cigarette")
    assert battery.category == ANORGANIK and battery.sub_category == "B3 (Berbahaya)"
    assert cigarette.category == ANORGANIK and cigarette.sub_category == "B3 (Berbahaya)"


def test_all_taco_keys_mapped() -> None:
    assert len(TACO_CLASS_MAP) >= 60
    for key in TACO_CLASS_MAP:
        info = classify_waste_label(key)
        assert info.category in {ORGANIK, ANORGANIK}
        assert info.color in {"#22c55e", "#f97316"}
        assert info.bin_color in {"Hijau", "Kuning", "Biru", "Merah", "Abu-abu"}
        assert len(info.mitigation_steps) == 3
        assert info.eco_action


def test_mitigation_profiles_for_risk_items() -> None:
    broken = classify_waste_label("Broken glass")
    assert broken.risk_level == "Tajam / Pecah"
    assert broken.bin_color == "Abu-abu"
    assert any("tangan kosong" in s.lower() for s in broken.mitigation_steps)

    battery = classify_waste_label("Battery")
    assert battery.risk_level == "Berbahaya / B3"
    assert battery.bin_color == "Merah"
    assert any("kutub" in s.lower() for s in battery.mitigation_steps)

    food = classify_waste_label("Food waste")
    assert food.risk_level == "Aman"
    assert food.bin_color == "Hijau"
    assert "Kompos" in food.eco_action


def test_demo_mode_filtering_and_mapping() -> None:
    assert should_ignore_demo_label("person", include_non_waste=False) is True
    assert should_ignore_demo_label("person", include_non_waste=True) is False
    assert should_ignore_demo_label("bottle", include_non_waste=False) is False

    banana = classify_waste_label("banana", model_mode="demo")
    assert banana.category == ORGANIK

    bottle = classify_waste_label("bottle", model_mode="demo")
    assert bottle.category == ANORGANIK


def test_supported_taxonomy_non_empty() -> None:
    taxonomy = get_supported_taxonomy()
    assert len(taxonomy[ORGANIK]) >= 1
    assert len(taxonomy[ANORGANIK]) >= 50


def test_flask_endpoints_with_stub() -> None:
    app = create_app(detector=_StubDetector())
    client = app.test_client()

    home_res = client.get("/")
    assert home_res.status_code == 200
    assert b"EcoScanner" in home_res.data
    assert b"scanner.js" in home_res.data
    assert b"mitigation-card" in home_res.data

    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.get_json()["model_mode"] == "taco"

    classes_res = client.get("/api/classes")
    assert classes_res.status_code == 200
    assert classes_res.get_json()["anorganik_count"] > 40

    img_bytes = _make_jpeg_bytes()
    detect_res = client.post(
        "/api/detect",
        data={"image": (io.BytesIO(img_bytes), "test.jpg"), "conf": "0.25"},
        content_type="multipart/form-data",
    )
    assert detect_res.status_code == 200
    payload = detect_res.get_json()
    assert payload["success"] is True
    assert payload["conf_threshold"] == pytest.approx(0.25)
    assert payload["summary"]["anorganik"] == 1
    det = payload["detections"][0]
    assert det["bin_color"] == "Kuning"
    assert len(det["mitigation_steps"]) == 3

    b64_str = base64.b64encode(img_bytes).decode("ascii")
    b64_res = client.post(
        "/api/detect",
        json={"image": f"data:image/jpeg;base64,{b64_str}", "conf": 0.15},
    )
    assert b64_res.status_code == 200
    assert b64_res.get_json()["conf_threshold"] == pytest.approx(0.15)


def test_flask_rejects_invalid_inputs() -> None:
    app = create_app(detector=_StubDetector())
    client = app.test_client()

    missing_res = client.post("/api/detect", data={})
    assert missing_res.status_code == 400
    assert missing_res.get_json()["success"] is False

    bad_img_res = client.post(
        "/api/detect",
        data={"image": (io.BytesIO(b"not-an-image"), "bad.jpg")},
        content_type="multipart/form-data",
    )
    assert bad_img_res.status_code == 400

    bad_conf_res = client.post(
        "/api/detect",
        data={"image": (io.BytesIO(_make_jpeg_bytes()), "ok.jpg"), "conf": "abc"},
        content_type="multipart/form-data",
    )
    assert bad_conf_res.status_code == 400


def test_prepare_taco_convert_to_yolo(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "yolo"
    (raw_dir / "batch_1").mkdir(parents=True)
    (raw_dir / "batch_2").mkdir(parents=True)

    # Buat 2 gambar dengan nama file sama di folder batch berbeda untuk menguji pencegahan tabrakan nama
    for batch in ("batch_1", "batch_2"):
        img_path = raw_dir / batch / "000001.jpg"
        Image.new("RGB", (400, 300), color=(40, 180, 90)).save(img_path, format="JPEG")

    coco_payload = {
        "categories": [
            {"id": 0, "name": "Clear plastic bottle", "supercategory": "Bottle"},
            {"id": 1, "name": "Food waste", "supercategory": "Food waste"},
            {"id": 2, "name": "Unlabeled litter", "supercategory": "Unlabeled litter"},
        ],
        "images": [
            {"id": 1, "file_name": "batch_1/000001.jpg", "width": 400, "height": 300},
            {"id": 2, "file_name": "batch_2/000001.jpg", "width": 400, "height": 300},
        ],
        "annotations": [
            {"id": 10, "image_id": 1, "category_id": 0, "bbox": [100, 50, 80, 120]},
            {"id": 11, "image_id": 2, "category_id": 1, "bbox": [50, 60, 100, 90]},
            {"id": 12, "image_id": 2, "category_id": 2, "bbox": [10, 10, 20, 20]},
        ],
    }
    ann_path = raw_dir / "annotations.json"
    ann_path.write_text(json.dumps(coco_payload), encoding="utf-8")

    data_yaml = convert_to_yolo(
        annotations_path=ann_path,
        raw_images_dir=raw_dir,
        output_dir=out_dir,
        val_ratio=0.5,
        exclude_unlabeled=True,
    )
    assert data_yaml.exists()
    yaml_text = data_yaml.read_text(encoding="utf-8")
    assert "nc: 2" in yaml_text
    assert "Unlabeled litter" not in yaml_text
    all_labels = list((out_dir / "labels").rglob("*.txt"))
    assert len(all_labels) == 2


def test_real_detector_demo_inference() -> None:
    demo_weights = Path("models/yolov8n.pt")
    if not demo_weights.exists():
        pytest.skip("Model demo models/yolov8n.pt belum diunduh")

    from src.detector import WasteDetector

    detector = WasteDetector(model_path=str(demo_weights))
    app = create_app(detector=detector)
    client = app.test_client()

    res = client.post(
        "/api/detect",
        data={"image": (io.BytesIO(_make_jpeg_bytes(320, 240)), "frame.jpg"), "conf": "0.20"},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["success"] is True
    assert payload["model_mode"] == "demo"
    assert payload["image_width"] == 320
    assert payload["image_height"] == 240



"""Wrapper inferensi YOLOv8 untuk EcoScanner AI."""

from __future__ import annotations

import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps

PROJECT_ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("YOLO_CONFIG_DIR", str(PROJECT_ROOT / ".ultralytics"))

from ultralytics import YOLO

from src.waste_classifier import (
    ANORGANIK,
    ORGANIK,
    classify_waste_label,
    should_ignore_demo_label,
)


MODELS_DIR = PROJECT_ROOT / "models"
DEFAULT_TACO_MODEL = MODELS_DIR / "best_sampah_komprehensif.pt"
ROOT_TACO_MODEL = PROJECT_ROOT / "best_sampah_komprehensif.pt"
FALLBACK_DEMO_MODEL = MODELS_DIR / "yolov8n.pt"


@dataclass(frozen=True)
class ModelDescriptor:
    path: str
    name: str
    mode: str  # "taco" atau "demo"


def resolve_model_descriptor() -> ModelDescriptor:
    """Menentukan bobot model terbaik yang tersedia di workspace."""
    env_model = os.getenv("MODEL_PATH", "").strip()
    if env_model:
        candidate = Path(env_model)
        if candidate.exists():
            is_demo = candidate.name.lower() == "yolov8n.pt"
            return ModelDescriptor(
                path=str(candidate),
                name=candidate.name,
                mode="demo" if is_demo else "taco",
            )

    for candidate in (DEFAULT_TACO_MODEL, ROOT_TACO_MODEL):
        if candidate.exists():
            return ModelDescriptor(
                path=str(candidate),
                name=candidate.name,
                mode="taco",
            )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return ModelDescriptor(
        path=str(FALLBACK_DEMO_MODEL),
        name=FALLBACK_DEMO_MODEL.name,
        mode="demo",
    )


class WasteDetector:
    """Thread-safe YOLOv8 waste detector with automatic TACO/Demo mode handling."""

    def __init__(self, model_path: str | None = None, default_conf: float = 0.20) -> None:
        self._lock = threading.Lock()
        self.default_conf = float(default_conf)

        if model_path:
            candidate = Path(model_path)
            is_demo = candidate.name.lower() == "yolov8n.pt"
            self.descriptor = ModelDescriptor(
                path=str(candidate),
                name=candidate.name,
                mode="demo" if is_demo else "taco",
            )
        else:
            self.descriptor = resolve_model_descriptor()

        self._model = YOLO(self.descriptor.path)
        names = getattr(self._model, "names", {}) or {}
        if isinstance(names, dict):
            self.class_names: dict[int, str] = {int(k): str(v) for k, v in names.items()}
        else:
            self.class_names = {idx: str(name) for idx, name in enumerate(names)}

        # Deteksi otomatis mode berdasarkan isi label jika nama file model di-rename
        if len(self.class_names) == 80 and self.class_names.get(0, "").lower() == "person":
            self.descriptor = ModelDescriptor(
                path=self.descriptor.path,
                name=self.descriptor.name,
                mode="demo",
            )

        self.device = self._detect_device()

    @staticmethod
    def _detect_device() -> str:
        try:
            import torch

            return "cuda" if torch.cuda.is_available() else "cpu"
        except Exception:
            return "cpu"

    def get_status(self) -> dict[str, Any]:
        return {
            "status": "ready",
            "model_mode": self.descriptor.mode,
            "model_name": self.descriptor.name,
            "model_path": self.descriptor.path,
            "class_count": len(self.class_names),
            "device": self.device,
            "default_conf": self.default_conf,
        }

    def predict(
        self,
        image: Image.Image,
        conf: float | None = None,
        iou: float = 0.45,
        include_non_waste: bool = False,
    ) -> dict[str, Any]:
        """Menjalankan inferensi pada PIL Image dan mengembalikan deteksi terstruktur."""
        conf_threshold = self.default_conf if conf is None else float(conf)
        conf_threshold = max(0.05, min(0.95, conf_threshold))
        iou_threshold = max(0.10, min(0.90, float(iou)))

        rgb_image = ImageOps.exif_transpose(image).convert("RGB")
        width, height = rgb_image.size
        np_image = np.asarray(rgb_image)

        started_at = time.perf_counter()
        with self._lock:
            results = self._model.predict(
                source=np_image,
                conf=conf_threshold,
                iou=iou_threshold,
                verbose=False,
                device=self.device,
            )
        elapsed_ms = round((time.perf_counter() - started_at) * 1000.0, 2)

        detections: list[dict[str, Any]] = []
        organik_count = 0
        anorganik_count = 0

        if results:
            boxes = results[0].boxes
            if boxes is not None and len(boxes) > 0:
                xyxy_list = boxes.xyxy.cpu().tolist()
                conf_list = boxes.conf.cpu().tolist()
                cls_list = boxes.cls.cpu().tolist()

                for xyxy, score, cls_idx in zip(xyxy_list, conf_list, cls_list):
                    raw_label = self.class_names.get(int(cls_idx), f"class_{int(cls_idx)}")
                    if self.descriptor.mode == "demo" and should_ignore_demo_label(
                        raw_label, include_non_waste=include_non_waste
                    ):
                        continue

                    waste = classify_waste_label(raw_label, model_mode=self.descriptor.mode)
                    if waste.category == ORGANIK:
                        organik_count += 1
                    else:
                        anorganik_count += 1

                    x1, y1, x2, y2 = [float(v) for v in xyxy]
                    x1 = max(0.0, min(float(width), x1))
                    y1 = max(0.0, min(float(height), y1))
                    x2 = max(0.0, min(float(width), x2))
                    y2 = max(0.0, min(float(height), y2))

                    conf_val = round(float(score), 4)
                    detections.append(
                        {
                            "label": waste.raw_label,
                            "label_id": waste.label_id,
                            "category": waste.category,
                            "sub_category": waste.sub_category,
                            "confidence": conf_val,
                            "confidence_pct": round(conf_val * 100.0, 1),
                            "bbox": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                            "bbox_norm": [
                                round(x1 / width, 4) if width else 0.0,
                                round(y1 / height, 4) if height else 0.0,
                                round(x2 / width, 4) if width else 0.0,
                                round(y2 / height, 4) if height else 0.0,
                            ],
                            "color": waste.color,
                            "tip": waste.tip,
                            "bin_color": waste.bin_color,
                            "bin_label": waste.bin_label,
                            "bin_hex": waste.bin_hex,
                            "risk_level": waste.risk_level,
                            "eco_action": waste.eco_action,
                            "mitigation_steps": waste.mitigation_steps,
                        }
                    )

        detections.sort(key=lambda item: item["confidence"], reverse=True)

        dominant_category: str | None = None
        if detections:
            if organik_count > anorganik_count:
                dominant_category = ORGANIK
            elif anorganik_count > organik_count:
                dominant_category = ANORGANIK
            else:
                dominant_category = detections[0]["category"]

        return {
            "success": True,
            "model_mode": self.descriptor.mode,
            "model_name": self.descriptor.name,
            "inference_ms": elapsed_ms,
            "image_width": width,
            "image_height": height,
            "conf_threshold": conf_threshold,
            "summary": {
                "total": len(detections),
                "organik": organik_count,
                "anorganik": anorganik_count,
                "dominant_category": dominant_category,
            },
            "detections": detections,
        }

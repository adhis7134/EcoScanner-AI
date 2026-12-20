"""Entry point aplikasi web Flask EcoScanner AI (port 7860)."""

from __future__ import annotations

import base64
import io
import os
from typing import Any

from flask import Flask, jsonify, render_template, request
from PIL import Image, UnidentifiedImageError

from src.detector import WasteDetector
from src.waste_classifier import get_supported_taxonomy


def _open_pil_image(raw_bytes: bytes) -> Image.Image:
    """Membuka bytes gambar secara aman meski Ultralytics mem-patch PIL.Image.open."""
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img.load()
        return img
    except (UnidentifiedImageError, ModuleNotFoundError, OSError) as exc:
        raise ValueError("Format gambar tidak dikenali atau file rusak.") from exc


def _decode_request_image() -> Image.Image:
    """Membaca gambar dari multipart form-data ('image') atau JSON base64."""
    if "image" in request.files:
        file_storage = request.files["image"]
        raw_bytes = file_storage.read()
        if not raw_bytes:
            raise ValueError("File gambar kosong.")
        return _open_pil_image(raw_bytes)

    if request.is_json:
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        image_b64 = payload.get("image")
        if isinstance(image_b64, str) and image_b64.strip():
            if "," in image_b64:
                image_b64 = image_b64.split(",", 1)[1]
            raw_bytes = base64.b64decode(image_b64, validate=True)
            return _open_pil_image(raw_bytes)

    raise ValueError("Field 'image' (file atau base64) tidak ditemukan pada request.")


def _parse_bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "ya", "on"}


def create_app(detector: WasteDetector | None = None) -> Flask:
    """Factory function untuk inisialisasi Flask app (memudahkan testing dan production)."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB
    app.config["JSON_SORT_KEYS"] = False

    default_conf = float(os.getenv("CONF_THRESHOLD", "0.20"))
    active_detector = detector

    def get_detector() -> WasteDetector:
        nonlocal active_detector
        if active_detector is None:
            active_detector = WasteDetector(default_conf=default_conf)
        return active_detector

    @app.get("/")
    def index():
        status = get_detector().get_status()
        return render_template("index.html", model_status=status)

    @app.get("/api/health")
    def health():
        return jsonify(get_detector().get_status())

    @app.get("/api/classes")
    def classes():
        taxonomy = get_supported_taxonomy()
        return jsonify(
            {
                "organik_count": len(taxonomy["Organik"]),
                "anorganik_count": len(taxonomy["Anorganik"]),
                "categories": taxonomy,
            }
        )

    @app.post("/api/detect")
    def detect():
        try:
            image = _decode_request_image()
        except (ValueError, UnidentifiedImageError, base64.binascii.Error) as exc:
            return jsonify({"success": False, "error": f"Gambar tidak valid: {exc}"}), 400

        raw_conf = request.form.get("conf")
        if raw_conf is None and request.is_json:
            raw_conf = (request.get_json(silent=True) or {}).get("conf")

        raw_include_non_waste = request.form.get("include_non_waste")
        if raw_include_non_waste is None and request.is_json:
            raw_include_non_waste = (request.get_json(silent=True) or {}).get("include_non_waste")

        conf: float | None = None
        if raw_conf is not None and str(raw_conf).strip() != "":
            try:
                conf = float(raw_conf)
            except ValueError:
                return jsonify({"success": False, "error": "Parameter 'conf' harus berupa angka."}), 400

        include_non_waste = _parse_bool(raw_include_non_waste, default=False)
        result = get_detector().predict(
            image=image,
            conf=conf,
            include_non_waste=include_non_waste,
        )
        return jsonify(result)

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    host = os.getenv("HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    # Preload detector before serving so first request is instant
    app.logger.info("Memuat model YOLOv8 EcoScanner AI...")
    with app.app_context():
        _ = app.view_functions["health"]()
    print(f"\n[EcoScanner AI] Buka di browser laptop untuk kamera live: http://localhost:{port}")
    print("[EcoScanner AI] (Akses kamera via IP LAN seperti 10.x.x.x / 192.168.x.x diblokir browser tanpa HTTPS)\n")
    app.run(host=host, port=port, debug=debug, threaded=True)

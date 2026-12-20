"""Script pelatihan YOLOv8n pada dataset TACO (default 100 epoch sesuai paper)."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

os.environ.setdefault(
    "YOLO_CONFIG_DIR",
    str(Path(__file__).resolve().parent.parent / ".ultralytics"),
)

from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="Latih model YOLOv8n pada dataset TACO.")
    parser.add_argument("--data", type=Path, default=Path("datasets/taco_yolo/data.yaml"))
    parser.add_argument("--weights", type=str, default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", type=str, default="")
    parser.add_argument("--project", type=Path, default=Path("runs/ecoscanner"))
    parser.add_argument("--name", type=str, default="yolov8n_taco")
    parser.add_argument(
        "--export-path",
        type=Path,
        default=Path("models/best_sampah_komprehensif.pt"),
    )
    args = parser.parse_args()

    if not args.data.exists():
        raise FileNotFoundError(
            f"File {args.data} tidak ditemukan. Jalankan `python training/prepare_taco.py` terlebih dahulu."
        )

    model = YOLO(args.weights)
    train_kwargs = {
        "data": str(args.data),
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "project": str(args.project),
        "name": args.name,
        "exist_ok": True,
    }
    if args.device:
        train_kwargs["device"] = args.device

    results = model.train(**train_kwargs)

    save_dir = Path(getattr(results, "save_dir", args.project / args.name))
    best_pt = save_dir / "weights" / "best.pt"
    if not best_pt.exists():
        raise FileNotFoundError(f"Bobot terbaik tidak ditemukan di {best_pt}")

    args.export_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_pt, args.export_path)
    print(f"[OK] Model terbaik berhasil disalin ke: {args.export_path}")


if __name__ == "__main__":
    main()

"""Unduh dataset TACO dan konversi anotasi COCO ke format YOLOv8 (59 kelas sampah spesifik)."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests
import yaml
from PIL import Image, ImageOps
from sklearn.model_selection import train_test_split


TACO_ANNOTATIONS_URL = "https://raw.githubusercontent.com/pedropro/TACO/master/data/annotations.json"


def download_annotations(dest_path: Path) -> Path:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dest_path.exists() and dest_path.stat().st_size > 1000:
        print(f"[INFO] Menggunakan annotations.json yang sudah ada: {dest_path}")
        return dest_path

    print(f"[INFO] Mengunduh annotations.json dari {TACO_ANNOTATIONS_URL}...")
    response = requests.get(TACO_ANNOTATIONS_URL, timeout=60)
    response.raise_for_status()
    dest_path.write_bytes(response.content)
    print(f"[OK] annotations.json tersimpan ({len(response.content) / 1024:.1f} KB)")
    return dest_path


def _download_single_image(img_meta: dict[str, Any], raw_images_dir: Path) -> tuple[int, bool]:
    file_rel = img_meta["file_name"]
    dest_file = raw_images_dir / file_rel
    dest_file.parent.mkdir(parents=True, exist_ok=True)

    if dest_file.exists() and dest_file.stat().st_size > 512:
        return img_meta["id"], True

    urls = [u for u in (img_meta.get("flickr_url"), img_meta.get("flickr_640_url")) if u]
    for url in urls:
        try:
            resp = requests.get(url, timeout=30)
            if resp.status_code == 200 and len(resp.content) > 512:
                dest_file.write_bytes(resp.content)
                return img_meta["id"], True
        except requests.RequestException:
            continue

    return img_meta["id"], False


def download_taco_images(
    images: list[dict[str, Any]],
    raw_images_dir: Path,
    workers: int = 8,
) -> set[int]:
    """Mengunduh gambar TACO secara paralel dan mengembalikan set image_id yang berhasil."""
    available_ids: set[int] = set()
    total = len(images)
    print(f"[INFO] Memeriksa/mengunduh {total} gambar TACO (workers={workers})...")

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_download_single_image, img, raw_images_dir) for img in images]
        done_count = 0
        for future in as_completed(futures):
            img_id, ok = future.result()
            if ok:
                available_ids.add(img_id)
            done_count += 1
            if done_count % 200 == 0 or done_count == total:
                print(f"  Progress unduh: {done_count}/{total} (berhasil: {len(available_ids)})")

    return available_ids


def _save_oriented_image(src_path: Path, dst_path: Path, expected_w: int, expected_h: int) -> tuple[int, int]:
    """Memastikan orientasi piksel gambar cocok dengan width/height di annotations.json."""
    with Image.open(src_path) as im:
        raw_w, raw_h = im.size
        transposed = ImageOps.exif_transpose(im)
        trans_w, trans_h = transposed.size

        if (trans_w, trans_h) == (expected_w, expected_h):
            chosen = transposed
        elif (raw_w, raw_h) == (expected_w, expected_h):
            chosen = im
        else:
            chosen = transposed

        rgb = chosen.convert("RGB")
        rgb.save(dst_path, format="JPEG", quality=92)
        return rgb.size


def convert_to_yolo(
    annotations_path: Path,
    raw_images_dir: Path,
    output_dir: Path,
    val_ratio: float = 0.2,
    seed: int = 42,
    exclude_unlabeled: bool = True,
) -> Path:
    with annotations_path.open("r", encoding="utf-8") as f:
        coco = json.load(f)

    categories = coco["categories"]
    if exclude_unlabeled:
        categories = [c for c in categories if c["name"].strip().lower() != "unlabeled litter"]

    categories = sorted(categories, key=lambda c: c["id"])
    cat_id_to_idx = {cat["id"]: idx for idx, cat in enumerate(categories)}
    class_names = [cat["name"] for cat in categories]

    anns_by_img: dict[int, list[dict[str, Any]]] = {}
    for ann in coco["annotations"]:
        if ann["category_id"] not in cat_id_to_idx:
            continue
        anns_by_img.setdefault(ann["image_id"], []).append(ann)

    valid_images = []
    for img in coco["images"]:
        src_file = raw_images_dir / img["file_name"]
        if src_file.exists() and src_file.stat().st_size > 512 and img["id"] in anns_by_img:
            valid_images.append(img)

    if not valid_images:
        raise RuntimeError("Tidak ada gambar TACO valid yang ditemukan untuk dikonversi.")

    train_imgs, val_imgs = train_test_split(valid_images, test_size=val_ratio, random_state=seed)

    for split_name in ("train", "val"):
        (output_dir / "images" / split_name).mkdir(parents=True, exist_ok=True)
        (output_dir / "labels" / split_name).mkdir(parents=True, exist_ok=True)

    def write_split(subset: list[dict[str, Any]], split_name: str) -> int:
        written = 0
        for img in subset:
            src_path = raw_images_dir / img["file_name"]
            safe_stem = Path(img["file_name"]).with_suffix("").as_posix().replace("/", "_")
            dst_img = output_dir / "images" / split_name / f"{safe_stem}.jpg"
            dst_lbl = output_dir / "labels" / split_name / f"{safe_stem}.txt"

            try:
                actual_w, actual_h = _save_oriented_image(
                    src_path, dst_img, int(img["width"]), int(img["height"])
                )
            except Exception as exc:
                print(f"[WARN] Melewati {img['file_name']}: {exc}")
                continue

            # Gunakan ukuran referensi JSON jika cocok, atau actual jika berbeda
            ref_w = float(img["width"] or actual_w)
            ref_h = float(img["height"] or actual_h)
            if (actual_w, actual_h) != (int(ref_w), int(ref_h)):
                scale_x = actual_w / ref_w
                scale_y = actual_h / ref_h
            else:
                scale_x = 1.0
                scale_y = 1.0

            lines: list[str] = []
            for ann in anns_by_img.get(img["id"], []):
                bx, by, bw, bh = [float(v) for v in ann["bbox"]]
                if bw <= 0 or bh <= 0:
                    continue
                bx *= scale_x
                bw *= scale_x
                by *= scale_y
                bh *= scale_y

                xc = max(0.0, min(1.0, (bx + bw / 2.0) / actual_w))
                yc = max(0.0, min(1.0, (by + bh / 2.0) / actual_h))
                nw = max(0.0, min(1.0, bw / actual_w))
                nh = max(0.0, min(1.0, bh / actual_h))
                cls_idx = cat_id_to_idx[ann["category_id"]]
                lines.append(f"{cls_idx} {xc:.6f} {yc:.6f} {nw:.6f} {nh:.6f}")

            if lines:
                dst_lbl.write_text("\n".join(lines) + "\n", encoding="utf-8")
                written += 1
            elif dst_img.exists():
                dst_img.unlink()
        return written

    train_count = write_split(train_imgs, "train")
    val_count = write_split(val_imgs, "val")

    data_yaml_path = output_dir / "data.yaml"
    yaml_payload = {
        "path": str(output_dir.resolve()),
        "train": "images/train",
        "val": "images/val",
        "nc": len(class_names),
        "names": class_names,
    }
    data_yaml_path.write_text(yaml.safe_dump(yaml_payload, sort_keys=False, allow_unicode=True), encoding="utf-8")

    print(
        f"[OK] Dataset YOLO siap di {output_dir} | "
        f"kelas={len(class_names)} | train={train_count} | val={val_count}"
    )
    return data_yaml_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Siapkan dataset TACO ke format YOLOv8.")
    parser.add_argument("--raw-dir", type=Path, default=Path("datasets/taco_raw"))
    parser.add_argument("--output-dir", type=Path, default=Path("datasets/taco_yolo"))
    parser.add_argument("--val-ratio", type=float, default=0.2)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--include-unlabeled", action="store_true")
    args = parser.parse_args()

    ann_path = download_annotations(args.raw_dir / "annotations.json")
    with ann_path.open("r", encoding="utf-8") as f:
        coco = json.load(f)

    if not args.skip_download:
        download_taco_images(coco["images"], args.raw_dir, workers=args.workers)

    convert_to_yolo(
        annotations_path=ann_path,
        raw_images_dir=args.raw_dir,
        output_dir=args.output_dir,
        val_ratio=args.val_ratio,
        exclude_unlabeled=not args.include_unlabeled,
    )


if __name__ == "__main__":
    main()

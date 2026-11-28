#!/usr/bin/env python3
"""
Convert Canon .CR3 RAW archival scans in the repository root to web-ready .jpg
files inside ./jpg/, preserving orientation and skipping already-converted files.

Usage:
    python scripts/convert_cr3_to_jpg.py
    python scripts/convert_cr3_to_jpg.py --quality 90 --jobs 8
    python scripts/convert_cr3_to_jpg.py --mode thumb
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import rawpy
from PIL import Image, ImageOps


def convert_one(
    src_path: Path,
    dst_path: Path,
    mode: str,
    quality: int,
    user_flip: int,
    wb_scale: tuple[float, float, float] | None,
    overwrite: bool,
) -> tuple[str, str, int]:
    """Convert a single .CR3 file to .jpg. Returns (filename, status, bytes)."""
    if dst_path.exists() and not overwrite:
        return (src_path.name, "skipped", dst_path.stat().st_size)

    tmp_path = dst_path.with_suffix(".jpg.tmp")
    try:
        with rawpy.imread(str(src_path)) as raw:
            if mode == "thumb":
                thumb = raw.extract_thumb()
                if thumb.format == rawpy.ThumbFormat.JPEG:
                    with Image.open(io.BytesIO(thumb.data)) as img:
                        img = ImageOps.exif_transpose(img).convert("RGB")
                        img.save(tmp_path, format="JPEG", quality=quality, optimize=True)
                elif thumb.format == rawpy.ThumbFormat.BITMAP:
                    img = Image.fromarray(thumb.data).convert("RGB")
                    img.save(tmp_path, format="JPEG", quality=quality, optimize=True)
                else:
                    raise RuntimeError(f"Unsupported thumb format: {thumb.format}")
            else:
                if wb_scale is not None:
                    cam_wb = raw.camera_whitebalance
                    r_wb = cam_wb[0] * wb_scale[0]
                    g_wb = cam_wb[1] * wb_scale[1]
                    b_wb = cam_wb[2] * wb_scale[2]
                    rgb = raw.postprocess(
                        user_wb=[r_wb, g_wb, b_wb, g_wb],
                        user_flip=user_flip,
                    )
                else:
                    rgb = raw.postprocess(use_camera_wb=True, user_flip=user_flip)
                img = Image.fromarray(rgb)
                img.save(tmp_path, format="JPEG", quality=quality, optimize=True)

        os.replace(tmp_path, dst_path)
        return (src_path.name, "converted", dst_path.stat().st_size)
    except Exception as exc:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        return (src_path.name, f"error: {exc}", 0)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Batch convert .CR3 files to jpg/*.jpg")
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=repo_root / "cr3",
        help="Directory containing .CR3 files (default: ./cr3)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=repo_root / "jpg",
        help="Output directory for .jpg files (default: ./jpg)",
    )
    parser.add_argument(
        "--mode",
        choices=("demosaic", "thumb"),
        default="demosaic",
        help="demosaic: full RAW decode with camera WB (default); thumb: fast embedded JPEG",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=75,
        help="JPEG quality 1-95 (default: 75)",
    )
    parser.add_argument(
        "--flip",
        type=int,
        default=5,
        help="LibRaw user_flip orientation (-1=auto/EXIF, 0=none, 3=180, 5=90 CCW, 6=90 CW; default: 5)",
    )
    parser.add_argument(
        "--wb-scale",
        type=float,
        nargs=3,
        default=[0.9954, 1.0274, 0.9785],
        metavar=("R", "G", "B"),
        help="Neutral-ramp WB multipliers applied to camera_whitebalance (default: 0.9954 1.0274 0.9785)",
    )
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=min(8, os.cpu_count() or 4),
        help="Parallel worker processes (default: min(8, CPU count))",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing .jpg files in output-dir",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Process at most N files (useful for testing)",
    )
    args = parser.parse_args()

    cr3_files = sorted(
        p for p in args.input_dir.iterdir()
        if p.is_file() and p.suffix.lower() == ".cr3"
    )
    if args.limit > 0:
        cr3_files = cr3_files[: args.limit]

    if not cr3_files:
        print(f"No .CR3 files found in {args.input_dir}")
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    total = len(cr3_files)
    print(
        f"Found {total} .CR3 file(s) | mode={args.mode} | quality={args.quality} | jobs={args.jobs}"
    )

    t0 = time.monotonic()
    converted = 0
    skipped = 0
    errors = 0
    total_bytes = 0

    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = {
            pool.submit(
                convert_one,
                src,
                args.output_dir / f"{src.stem}.jpg",
                args.mode,
                args.quality,
                args.flip,
                tuple(args.wb_scale) if args.wb_scale else None,
                args.overwrite,
            ): src
            for src in cr3_files
        }
        for idx, fut in enumerate(as_completed(futures), start=1):
            name, status, size = fut.result()
            total_bytes += size
            if status == "converted":
                converted += 1
            elif status == "skipped":
                skipped += 1
            else:
                errors += 1
                print(f"\n[ERROR] {name}: {status}", file=sys.stderr)

            if idx % 10 == 0 or idx == total:
                elapsed = time.monotonic() - t0
                print(
                    f"\rProgress: {idx}/{total} | converted={converted} skipped={skipped} errors={errors} | {elapsed:.1f}s",
                    end="",
                    flush=True,
                )

    print()
    elapsed = time.monotonic() - t0
    print(
        f"Done in {elapsed:.1f}s — converted={converted}, skipped={skipped}, errors={errors}, "
        f"output={total_bytes / (1024 * 1024):.1f} MB"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

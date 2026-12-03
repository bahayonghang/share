#!/usr/bin/env python3
"""Build searchable vector PDF and 1600x900 overview thumbnails for this HTML slide deck."""

from __future__ import annotations

import argparse
import concurrent.futures
import os
import queue
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_browser() -> str:
    env_bin = os.environ.get("CHROME_PATH") or os.environ.get("BROWSER_PATH")
    if env_bin and Path(env_bin).is_file():
        return env_bin

    candidates = [
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    raise RuntimeError(
        "No Chromium-based browser found. Install Chrome/Edge or set CHROME_PATH."
    )


def list_slides() -> list[Path]:
    slides = sorted((ROOT / "slides").glob("*.html"))
    if not slides:
        raise RuntimeError(f"No HTML slides found under {ROOT / 'slides'}")
    return slides


def merge_pdfs(page_pdfs: list[Path], out_pdf: Path) -> int:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    try:
        import pymupdf  # type: ignore

        merged = pymupdf.open()
        for pdf_file in page_pdfs:
            with pymupdf.open(pdf_file) as sub:
                merged.insert_pdf(sub)
        merged.save(out_pdf)
        count = len(merged)
        merged.close()
        return count
    except ImportError:
        pass

    try:
        from pypdf import PdfWriter  # type: ignore

        writer = PdfWriter()
        for pdf_file in page_pdfs:
            writer.append(str(pdf_file))
        with out_pdf.open("wb") as fh:
            writer.write(fh)
        return len(page_pdfs)
    except ImportError as exc:
        raise RuntimeError(
            "Missing PDF merger library. Install PyMuPDF (`pip install pymupdf`) or pypdf (`pip install pypdf`)."
        ) from exc


def _make_profile_pool(tmp_dir: Path, workers: int) -> queue.Queue[Path]:
    """Create a bounded pool of isolated Chromium user-data-dir paths."""
    pool: queue.Queue[Path] = queue.Queue()
    for idx in range(max(1, workers)):
        profile_dir = tmp_dir / f"profile-{idx}"
        profile_dir.mkdir(parents=True, exist_ok=True)
        pool.put(profile_dir)
    return pool


def build_pdf(out_rel: str, workers: int) -> None:
    browser = find_browser()
    slides = list_slides()
    out_pdf = (ROOT / out_rel).resolve()

    with tempfile.TemporaryDirectory(
        prefix="deck-pdf-", ignore_cleanup_errors=True
    ) as tmp:
        tmp_dir = Path(tmp)
        profile_pool = _make_profile_pool(tmp_dir, workers)

        def render_one(slide: Path) -> Path:
            dest = tmp_dir / f"{slide.stem}.pdf"
            profile_dir = profile_pool.get()
            try:
                cmd = [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    f"--user-data-dir={profile_dir}",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={dest}",
                    slide.resolve().as_uri(),
                ]
                subprocess.run(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=60,
                    check=True,
                )
            finally:
                profile_pool.put(profile_dir)
            return dest

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            page_pdfs = list(pool.map(render_one, slides))

        pages = merge_pdfs(page_pdfs, out_pdf)

    size_mb = out_pdf.stat().st_size / (1024 * 1024)
    print(f"Built {out_pdf.relative_to(ROOT)} ({pages} pages, {size_mb:.2f} MB)")


def build_thumbs(workers: int) -> None:
    try:
        from PIL import Image  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Missing Pillow (`pip install pillow`) required to resize thumbnails."
        ) from exc

    browser = find_browser()
    slides = list_slides()
    thumbs_dir = ROOT / "thumbs"
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix="deck-thumbs-", ignore_cleanup_errors=True
    ) as tmp:
        tmp_dir = Path(tmp)
        profile_pool = _make_profile_pool(tmp_dir, workers)

        def render_thumb(slide: Path) -> Path:
            png_path = tmp_dir / f"{slide.stem}.png"
            profile_dir = profile_pool.get()
            try:
                cmd = [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    f"--user-data-dir={profile_dir}",
                    "--hide-scrollbars",
                    "--force-device-scale-factor=1",
                    "--window-size=1920,1080",
                    f"--screenshot={png_path}",
                    slide.resolve().as_uri(),
                ]
                subprocess.run(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=60,
                    check=True,
                )
            finally:
                profile_pool.put(profile_dir)
            jpg_path = thumbs_dir / f"{slide.stem}.jpg"
            with Image.open(png_path) as im:
                im.convert("RGB").resize((1600, 900), Image.Resampling.LANCZOS).save(
                    jpg_path, quality=88, optimize=True
                )
            return jpg_path

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            built = list(pool.map(render_thumb, slides))

    print(f"Generated {len(built)} thumbnails in {thumbs_dir.relative_to(ROOT)}/")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build slide deck PDF or thumbnails.")
    parser.add_argument("action", choices=["pdf", "thumbs"])
    parser.add_argument("--out", default="exports/ai-research-workflow.pdf")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    if args.action == "pdf":
        build_pdf(args.out, args.workers)
    else:
        build_thumbs(args.workers)
    return 0


if __name__ == "__main__":
    sys.exit(main())

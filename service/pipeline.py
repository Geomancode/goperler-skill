from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image

from .art_director import create_master
from .config import Settings
from .models import BeadJobRequest
from .source_images import load_source, save_validated_image

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts" / "make_bead_pattern.py"
EFFECTS = ROOT / "scripts" / "render_exact_effects.py"
REQUIRED_EFFECTS = (
    "product-standard-hole.png", "product-full-fuse.png", "product-towel.png", "product-textured-mesh.png",
    "scene-standard-hole.png", "scene-full-fuse.png", "scene-towel.png", "scene-textured-mesh.png",
)
PUBLIC_FILES = (
    "grid.png", "grid.csv", "color-counts.csv", "pattern.png", "presentation-pattern.png",
    "presentation-preview.png", "distance-preview.png", *REQUIRED_EFFECTS,
)


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=420)
    if completed.returncode:
        tail = (completed.stderr or completed.stdout)[-3000:]
        raise RuntimeError(f"Pattern pipeline failed: {tail}")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_output(directory: Path, size: int, max_colors: int) -> dict:
    summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    audit = json.loads((directory / "effect-color-audit.json").read_text(encoding="utf-8"))
    if not summary.get("ok"):
        raise RuntimeError(f"{size}x{size} construction validation failed.")
    if summary.get("grid") != f"{size}x{size}":
        raise RuntimeError("Generated grid size does not match the request.")
    color_count = int(summary.get("used_color_count", summary.get("colors_used", 0)))
    if color_count and color_count > max_colors:
        raise RuntimeError("Generated pattern exceeds the requested color ceiling.")
    missing = [name for name in PUBLIC_FILES if not (directory / name).is_file()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {', '.join(missing)}")
    if audit.get("ok") is False:
        raise RuntimeError("Finished-product color audit failed.")
    with Image.open(directory / "pattern.png") as image:
        if image.size != (size, size):
            raise RuntimeError("Pattern PNG is not an exact cell map.")
    manifest = {
        "ok": True,
        "grid": f"{size}x{size}",
        "used_color_count": color_count,
        "used_bead_count": int(summary["used_bead_count"]),
        "opaque_white_cell_count": int(summary["opaque_white_cell_count"]),
        "color_ceiling": max_colors,
        "construction_is_mirrored": bool(summary["orientation"]["construction_mirrored_from_input"]),
        "finished_product_matches_input_direction": bool(audit["presentation_matches_input_direction"]),
        "all_product_and_scene_variants_use_identical_cell_map": bool(
            audit["all_product_and_scene_variants_use_identical_cell_map"]
        ),
        "all_finishes_preserve_every_white_highlight_cell": bool(
            audit["all_finishes_preserve_every_white_highlight_cell"]
        ),
        "one_bead_one_base_color": bool(audit["one_bead_one_base_color"]),
        "files": {name: _sha256(directory / name) for name in PUBLIC_FILES},
    }
    (directory / "public-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def run_pipeline(job_dir: Path, request: BeadJobRequest, settings: Settings) -> dict:
    palette_path = settings.validate_palette()
    source_dir = job_dir / "source"
    input_data, mime = load_source(request.source_image_url, request.source_image_data_url, settings)
    source = save_validated_image(input_data, mime, source_dir / "input")
    master = create_master(source, source_dir / "master.png", request, settings)
    results: list[dict] = []
    design_mode = "portrait-cartoon" if request.subject_type == "person" else "semantic"
    for size in request.sizes:
        max_colors = request.max_colors_52 if size == 52 else request.max_colors_78
        output = job_dir / f"{size}x{size}"
        command = [
            sys.executable, str(GENERATOR), str(master), str(output),
            "--palette", str(palette_path),
            "--grid-size", str(size), "--subject-mode", "cutout", "--design-mode", design_mode,
            "--max-colors", str(max_colors), "--require-white-beads",
            "--portrait-view", request.portrait_view,
        ]
        _run(command)
        _run([sys.executable, str(EFFECTS), str(output)])
        results.append(_validate_output(output, size, max_colors))
    source.unlink(missing_ok=True)
    master.unlink(missing_ok=True)
    shutil.rmtree(source_dir, ignore_errors=True)
    archive = job_dir / "deliverables.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for size in request.sizes:
            folder = job_dir / f"{size}x{size}"
            for name in (*PUBLIC_FILES, "public-manifest.json"):
                path = folder / name
                bundle.write(path, path.relative_to(job_dir))
    return {
        "sizes": results,
        "download_path": "deliverables.zip",
        "download_sha256": _sha256(archive),
        "retention_hours": settings.retention_hours,
    }

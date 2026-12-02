#!/usr/bin/env python3
"""End-to-end smoke test for the private job service and downloadable bundle."""

from __future__ import annotations

import base64
import io
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw
from palette_fixture import write_test_palette

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from service.config import Settings
from service.jobs import JobService
from service.models import BeadJobRequest


def source_data_url() -> str:
    image = Image.new("RGBA", (160, 180), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((25, 10, 135, 118), fill=(72, 35, 34, 255))
    draw.ellipse((44, 30, 116, 104), fill=(243, 190, 151, 255))
    draw.ellipse((58, 52, 70, 66), fill=(25, 20, 20, 255))
    draw.ellipse((90, 52, 102, 66), fill=(25, 20, 20, 255))
    draw.rectangle((61, 54, 64, 57), fill=(255, 255, 255, 255))
    draw.rectangle((93, 54, 96, 57), fill=(255, 255, 255, 255))
    draw.line((68, 83, 92, 83), fill=(165, 62, 72, 255), width=4)
    draw.polygon([(38, 96), (122, 96), (145, 178), (15, 178)], fill=(238, 238, 244, 255))
    draw.rectangle((18, 120, 42, 170), fill=(208, 42, 50, 255))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="goperler-service-") as temp_name:
        settings = Settings(
            palette_path=str(write_test_palette(Path(temp_name) / "synthetic-test-palette.csv")),
            data_dir=Path(temp_name),
            bearer_token="test-token",
            synchronous=True,
            art_director="deterministic",
            public_base_url="https://example.invalid",
        )
        service = JobService(settings)
        request = BeadJobRequest(
            source_image_data_url=source_data_url(),
            sizes=[52, 78],
            max_colors_52=30,
            max_colors_78=40,
            subject_type="object",
        )
        record = service.create(request)
        assert record.status == "succeeded", record.error
        assert record.request is None
        assert record.result and len(record.result["sizes"]) == 2
        archive = settings.data_dir / record.id / "deliverables.zip"
        assert archive.is_file()
        with zipfile.ZipFile(archive) as bundle:
            names = set(bundle.namelist())
            for size in (52, 78):
                prefix = f"{size}x{size}/"
                assert prefix + "grid.png" in names
                assert prefix + "grid.csv" in names
                assert prefix + "public-manifest.json" in names
                assert prefix + "product-towel.png" in names
                assert prefix + "scene-textured-mesh.png" in names
                assert prefix + "semantic-weight.png" not in names
                assert prefix + "summary.json" not in names
                assert prefix + "pattern.json" not in names
        service.delete(record.id)
        assert not (settings.data_dir / record.id).exists()
    print("Private service smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

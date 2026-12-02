"""User palette import, privacy, validation, and opaque-white regressions."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from palette_fixture import write_test_palette

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.make_bead_pattern import load_palette
from service.config import Settings
from service.models import BeadJobRequest
from service.pipeline import run_pipeline


def main():
    with tempfile.TemporaryDirectory(prefix="palette-import-test-") as directory:
        path = Path(directory)
        Image.new("RGBA", (52, 52), (255, 255, 255, 255)).save(path / "white.png")
        command = [sys.executable, str(ROOT / "scripts/make_bead_pattern.py"),
                   str(path / "white.png"), str(path / "out"),
                   "--subject-mode", "keep", "--design-mode", "flat", "--max-colors", "1", "--require-white-beads"]
        missing = subprocess.run(command, capture_output=True, text=True)
        assert missing.returncode != 0 and "--palette" in missing.stderr, "Must require user-supplied palette"
        assert not (path / "out").exists()
        palette = write_test_palette(path / "private-user-table.csv")
        original = palette.read_text(encoding="utf-8")
        assert len(load_palette(palette)) == 221
        for invalid in ["\n".join(original.splitlines()[:-1]), original + "T1,test,#FFFFFF\n",
                        original + original.splitlines()[1] + "\n", original.replace("#", "invalid", 1),
                        original.replace("A1,", "123,", 1)]:
            palette.write_text(invalid, encoding="utf-8")
            try:
                load_palette(palette)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid, incomplete, duplicate, or extended palette accepted")
        palette.write_text(original, encoding="utf-8")
        subprocess.run(command + ["--palette", str(palette)], check=True, capture_output=True)
        result = json.loads((path / "out/pattern.json").read_text(encoding="utf-8"))
        assert {c for row in result["cells"] for c in row if c} == {"H2"}
        assert result["palette"]["color_count"] == 221
        assert result["palette"]["name"] == "User-supplied MARD 221 screen reference"
        assert result["palette"]["source_file"] == palette.name
        summary = json.loads((path / "out/summary.json").read_text(encoding="utf-8"))
        assert summary["ok"] and summary["opaque_white_cell_count"] == 2704
        settings = Settings(art_director="deterministic", allow_anonymous=True, palette_path=str(palette))
        settings.validate()
        palette.unlink()
        with patch("service.pipeline.create_master") as create_master, patch("service.pipeline.load_source") as load_source:
            try:
                run_pipeline(path / "job", BeadJobRequest(source_image_url="https://example.invalid/input.png"), settings)
            except (ValueError, FileNotFoundError, RuntimeError):
                pass
            else:
                raise AssertionError("Missing palette must fail before source download or paid AI")
            create_master.assert_not_called()
            load_source.assert_not_called()
    print("User-supplied MARD 221 import regressions passed (synthetic colors only)")


if __name__ == "__main__":
    main()

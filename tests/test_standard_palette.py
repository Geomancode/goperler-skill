"""Default matching must never select extended-series beads, including T1 white."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from palette_fixture import write_test_palette

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="mard221-test-") as directory:
        path = Path(directory)
        palette = write_test_palette(path / "synthetic-test-palette.csv")
        Image.new("RGBA", (52, 52), (255, 255, 255, 255)).save(path / "white.png")
        subprocess.run([
            sys.executable, str(ROOT / "scripts/make_bead_pattern.py"),
            str(path / "white.png"), str(path / "out"),
            "--palette", str(palette),
            "--subject-mode", "keep", "--design-mode", "flat", "--max-colors", "1",
            "--require-white-beads",
        ], check=True, capture_output=True)
        result = json.loads((path / "out/pattern.json").read_text(encoding="utf-8"))
        codes = {cell for row in result["cells"] for cell in row if cell}
        assert codes == {"H2"}, f"Standard white should be H2, not extension colors: {codes}"
        assert result["palette"]["color_count"] == 221
        assert result["palette"]["name"] == "User-supplied MARD 221 screen reference"
        summary = json.loads((path / "out/summary.json").read_text(encoding="utf-8"))
        assert summary["ok"]
        assert summary["opaque_white_cell_count"] == 2704
    print("MARD 221 default and opaque H2 white regression passed")


if __name__ == "__main__":
    main()

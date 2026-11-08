"""Construction metadata must address the same beads as the mirrored cell grid."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bead", ROOT / "scripts/make_bead_pattern.py")
bead = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bead)

for size, source_x, expected_x, box_x, width, expected_box_x in (
    (52, 21, 32, 21, 3, 30),
    (78, 35, 44, 31, 6, 43),
    (52, 1, 52, 1, 1, 52),
    (78, 78, 1, 78, 1, 1),
):
    bead.GRID_SIZE = size
    anchor = {"feature": "eye_highlight", "x": source_x, "y": 20,
              "code": "H2", "pupil_bbox": [box_x, 19, width, 4]}
    mirrored = bead.mirror_feature_anchors_x([anchor])[0]
    assert mirrored["x"] == expected_x, (size, mirrored)
    assert mirrored["pupil_bbox"] == [expected_box_x, 19, width, 4]
    assert bead.mirror_feature_anchors_x([mirrored])[0] == anchor
print("One-based feature and pupil-box mirror tests passed")

# Contributing

Contributions are welcome when they improve construction accuracy, facial readability, palette handling, validation, documentation, or privacy.

## Development setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python tests/test_smoke.py
```

## Pull-request expectations

- Keep the grid exactly 52×52 or 78×78.
- Do not add user photographs, generated portraits derived from private photos, or output archives.
- Preserve transparent empty cells and opaque white construction cells.
- Keep changes to 52×52 and 78×78 eye rules independently testable.
- Add a focused test for algorithmic changes.
- Update `CHANGELOG.md` for user-visible behavior.
- Record palette provenance and licensing for any new palette data.

## Design review

Numerical validation is necessary but not sufficient. Review `distance-preview.png` and `preview-on-grid.png`; reject faces that look muddy, frightening, cross-eyed, noisy, or mechanically reduced.


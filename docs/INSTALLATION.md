# Installation

## Requirements

- Codex with personal Skill support.
- Python 3.10 or newer.
- `numpy` and `Pillow` from `requirements.txt`.
- Optional image-generation capability for the anime-Q art-direction prepass.

## Clone as a Codex Skill

### Windows PowerShell

```powershell
$skillRoot = Join-Path $env:USERPROFILE '.codex\skills\make-52x52-bead-pattern'
git clone https://github.com/Geomancode/mard-photo-to-bead-pattern-skill.git $skillRoot
python -m pip install -r (Join-Path $skillRoot 'requirements.txt')
```

Restart or refresh Codex so that `SKILL.md` is rediscovered.

### macOS or Linux

```bash
git clone https://github.com/Geomancode/mard-photo-to-bead-pattern-skill.git \
  ~/.codex/skills/make-52x52-bead-pattern
python3 -m pip install -r ~/.codex/skills/make-52x52-bead-pattern/requirements.txt
```

## Supply your palette

No palette CSV is installed. Obtain an authorized MARD 221 screen-reference CSV and keep it outside this checkout. Pass its path with `--palette` on every conversion. Schema, code ranges and validation are documented in [PALETTE_IMPORT.md](PALETTE_IMPORT.md). Automated tests create fictional colors and do not require or reproduce a real palette.

## Verify

```powershell
python tests/test_smoke.py
```

The test must end successfully and produce a temporary `summary.json` with `ok: true`.

## Update

```powershell
Set-Location "$env:USERPROFILE\.codex\skills\make-52x52-bead-pattern"
git pull --ff-only
python -m pip install -r requirements.txt
```

## Uninstall

Remove only the exact Skill directory after verifying its resolved path. Generated pattern directories stored elsewhere are not removed automatically.


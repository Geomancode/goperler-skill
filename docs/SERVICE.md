# Optional self-hosted generation service

The original engine, art-direction prompts, API and MCP service are open source. Each operator supplies their own authorized MARD 221 palette and AI credentials. This repository includes neither palette data nor access to the author's hosted service.

## What one successful job returns

For every requested size (52×52 and/or 78×78), the ZIP contains the construction chart and CSV, color counts, exact mirrored construction cell map, input-direction presentation map, four separate clean finished-product renders, four separate photographic scene renders, and a sanitized public quality manifest. All eight renders use the same MARD cell assignment and preserve one base color per bead. Internal masks, semantic maps, prompts, thresholds, debug images, and raw audit records are deliberately excluded from the public ZIP and API response.

## Environment

```text
BEAD_PALETTE_PATH=/private/mard-221.csv  required user-supplied CSV; mounted read-only, not baked into the image
OPENAI_API_KEY=...                 required in production; store as a managed secret
BEAD_API_TOKEN=...                 required unless anonymous access is explicitly enabled
BEAD_PUBLIC_BASE_URL=https://...   public service origin, without a trailing slash
BEAD_DATA_DIR=/tmp/goperler-jobs   writable job directory
BEAD_RETENTION_HOURS=24            automatic retention window
BEAD_ART_DIRECTOR=openai           use deterministic only for tests with transparent art
OPENAI_DOMAIN_VERIFICATION_TOKEN=  optional plugin verification challenge
BEAD_ALLOWED_HOSTS=...             exact public MCP hosts; DNS-rebinding protection stays enabled
```

Never commit either secret. Source images and art-directed masters are deleted immediately after successful conversion; embedded source data is then scrubbed from job metadata. Generated jobs are deleted after the retention window or through the delete endpoint. Successful jobs return a short-lived, job-specific download URL so the global bearer token never appears in a browser link.

## Local run

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-service.txt
$env:BEAD_PALETTE_PATH = "YOUR_PRIVATE_MARD_221.csv"
$env:BEAD_API_TOKEN = "use-a-long-random-token"
$env:OPENAI_API_KEY = "configured-outside-source-control"
$env:BEAD_PUBLIC_BASE_URL = "http://localhost:8000"
.venv\Scripts\python -m service.run
```

Health check: `GET /v1/health`. MCP Streamable HTTP endpoint: `/mcp`. REST endpoints are `POST /v1/jobs`, `GET /v1/jobs/{id}`, `GET /v1/jobs/{id}/download`, and `DELETE /v1/jobs/{id}`. Except for the health and optional verification routes, send `Authorization: Bearer <token>`.

Palette configuration is validated at startup and again before source download or a paid AI call. API clients cannot select arbitrary server file paths. Mount the CSV from private storage; it is excluded from Docker build context and Git. See [palette import](PALETTE_IMPORT.md).

## Container and Cloud Run

The included Dockerfile listens on the platform-provided `PORT`. For a small private beta, use one instance because job state currently lives on one instance's ephemeral disk. A production rollout should move job metadata and ZIP archives to durable object storage and put generation work on a queue before raising the instance count.

Deploying the container and calling the image model can incur cloud/API charges. Configure secrets in the cloud secret manager; never pass an API key in a command, Git commit, screenshot, issue, or chat message.

## Release checks

```powershell
python -m py_compile service\*.py
python tests\test_service.py
python tests\test_api.py
```

Before enabling the public connector, also run positive tests for front, profile, back, 52-only, 78-only, and dual-size jobs; negative tests for bad auth, invalid URLs, oversize uploads, unsupported formats, and invalid color ceilings; confirm deletion and expiry; and inspect one complete ZIP manually.

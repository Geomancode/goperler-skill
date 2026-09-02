from __future__ import annotations

from contextlib import asynccontextmanager
import secrets

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.base import BaseHTTPMiddleware

from .config import Settings
from .jobs import JobService
from .models import BeadJobRequest

settings = Settings()
jobs = JobService(settings)
mcp = FastMCP(
    "GoPerler MARD Bead Designer",
    instructions=(
        "Create production-ready 52x52 and 78x78 MARD fuse-bead patterns from one source image. "
        "Create a job, poll it until succeeded, then use the returned authenticated download URL."
    ),
    stateless_http=True,
    json_response=True,
    streamable_http_path="/",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=list(settings.allowed_hosts),
        allowed_origins=list(settings.allowed_origins),
    ),
)


def _job_payload(record, include_request: bool = False) -> dict:
    payload = record.model_dump(mode="json")
    payload.pop("download_token", None)
    # Never echo a source data URL back into responses or logs.
    payload.pop("request", None)
    if record.status == "succeeded" and record.result:
        payload["download_url"] = (
            f"{settings.public_base_url}/v1/jobs/{record.id}/download?token={record.download_token}"
        )
    return payload


@mcp.tool(
    annotations={"title": "Create bead-pattern job", "readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}
)
def create_bead_job(
    source_image_url: str | None = None,
    source_image_data_url: str | None = None,
    sizes: list[int] | None = None,
    max_colors_52: int = 30,
    max_colors_78: int = 40,
    subject_type: str = "person",
    portrait_view: str = "front",
    notes: str = "",
) -> dict:
    """Start a private conversion. Supply exactly one public HTTPS image URL or base64 data URL."""
    request = BeadJobRequest(
        source_image_url=source_image_url,
        source_image_data_url=source_image_data_url,
        sizes=sizes or [52, 78],
        max_colors_52=max_colors_52,
        max_colors_78=max_colors_78,
        subject_type=subject_type,
        portrait_view=portrait_view,
        notes=notes,
    )
    return _job_payload(jobs.create(request), include_request=False)


@mcp.tool(annotations={"title": "Get bead-pattern job", "readOnlyHint": True, "destructiveHint": False, "openWorldHint": False})
def get_bead_job(job_id: str) -> dict:
    """Return job state, quality-audit summary, and download URL when ready."""
    try:
        return _job_payload(jobs.get(job_id), include_request=False)
    except KeyError as exc:
        raise ValueError("Job not found.") from exc


@mcp.tool(annotations={"title": "Delete bead-pattern job", "readOnlyHint": False, "destructiveHint": True, "openWorldHint": False})
def delete_bead_job(job_id: str) -> dict:
    """Permanently delete a job and all generated files before automatic expiry."""
    try:
        jobs.delete(job_id)
    except KeyError as exc:
        raise ValueError("Job not found.") from exc
    return {"id": job_id, "deleted": True}


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.validate()
    async with mcp.session_manager.run():
        yield


class BearerAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in {"/v1/health", "/.well-known/openai-apps-challenge"}:
            return await call_next(request)
        if settings.allow_anonymous:
            return await call_next(request)
        if request.method == "GET" and request.url.path.endswith("/download"):
            parts = request.url.path.strip("/").split("/")
            if len(parts) == 4 and parts[:2] == ["v1", "jobs"]:
                try:
                    record = jobs.get(parts[2])
                except KeyError:
                    record = None
                token = request.query_params.get("token", "")
                if record is not None and token and secrets.compare_digest(token, record.download_token):
                    return await call_next(request)
        authorization = request.headers.get("authorization", "")
        if authorization != f"Bearer {settings.bearer_token}":
            return JSONResponse({"detail": "Unauthorized"}, status_code=401, headers={"WWW-Authenticate": "Bearer"})
        return await call_next(request)


app = FastAPI(title="GoPerler private generation service", version="0.1.0", docs_url=None, redoc_url=None, lifespan=lifespan)
app.add_middleware(BearerAuthMiddleware)


@app.get("/v1/health")
def healthz() -> dict:
    return {"ok": True}


@app.get("/.well-known/openai-apps-challenge", response_class=PlainTextResponse)
def verification_challenge() -> str:
    if not settings.verification_token:
        raise HTTPException(404, "Verification token is not configured.")
    return settings.verification_token


@app.post("/v1/jobs", status_code=202)
def create_job(request: BeadJobRequest, background_tasks: BackgroundTasks) -> dict:
    return _job_payload(jobs.create(request, background_tasks))


@app.get("/v1/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    try:
        return _job_payload(jobs.get(job_id))
    except KeyError:
        raise HTTPException(404, "Job not found.")


@app.delete("/v1/jobs/{job_id}")
def delete_job(job_id: str) -> dict:
    try:
        jobs.delete(job_id)
    except KeyError:
        raise HTTPException(404, "Job not found.")
    return {"id": job_id, "deleted": True}


@app.get("/v1/jobs/{job_id}/download")
def download(job_id: str):
    try:
        record = jobs.get(job_id)
    except KeyError:
        raise HTTPException(404, "Job not found.")
    if record.status != "succeeded":
        raise HTTPException(409, "Job is not ready.")
    archive = settings.data_dir / job_id / "deliverables.zip"
    if not archive.is_file():
        raise HTTPException(404, "Deliverable archive not found.")
    return FileResponse(archive, media_type="application/zip", filename=f"goperler-{job_id}.zip")


app.mount("/mcp", mcp.streamable_http_app())

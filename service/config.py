from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    data_dir: Path = Path(os.getenv("BEAD_DATA_DIR", ".service-data")).resolve()
    bearer_token: str = os.getenv("BEAD_API_TOKEN", "").strip()
    allow_anonymous: bool = _bool("BEAD_ALLOW_ANONYMOUS")
    synchronous: bool = _bool("BEAD_SYNCHRONOUS")
    art_director: str = os.getenv("BEAD_ART_DIRECTOR", "openai").strip().lower()
    palette_path: str = os.getenv("BEAD_PALETTE_PATH", "").strip()
    openai_model: str = os.getenv("BEAD_OPENAI_MODEL", "gpt-image-2").strip()
    public_base_url: str = os.getenv("BEAD_PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/")
    max_source_bytes: int = int(os.getenv("BEAD_MAX_SOURCE_BYTES", str(15 * 1024 * 1024)))
    retention_hours: int = int(os.getenv("BEAD_RETENTION_HOURS", "24"))
    verification_token: str = os.getenv("OPENAI_DOMAIN_VERIFICATION_TOKEN", "").strip()
    allowed_hosts: tuple[str, ...] = tuple(
        item.strip()
        for item in os.getenv(
            "BEAD_ALLOWED_HOSTS",
            "127.0.0.1:*,localhost:*,[::1]:*",
        ).split(",")
        if item.strip()
    )
    allowed_origins: tuple[str, ...] = tuple(
        item.strip()
        for item in os.getenv(
            "BEAD_ALLOWED_ORIGINS",
            "http://127.0.0.1:*,http://localhost:*,http://[::1]:*,https://chatgpt.com,https://chat.openai.com",
        ).split(",")
        if item.strip()
    )

    def validate(self) -> None:
        self.validate_palette()
        if not self.allow_anonymous and not self.bearer_token:
            raise RuntimeError("Set BEAD_API_TOKEN or explicitly enable BEAD_ALLOW_ANONYMOUS.")
        if self.art_director not in {"openai", "deterministic"}:
            raise RuntimeError("BEAD_ART_DIRECTOR must be openai or deterministic.")
        if self.art_director == "openai" and not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is required for the OpenAI art director.")
        if not self.allowed_hosts:
            raise RuntimeError("BEAD_ALLOWED_HOSTS must contain at least one exact host or host:* pattern.")

    def validate_palette(self) -> Path:
        from scripts.make_bead_pattern import load_palette

        if not self.palette_path:
            raise RuntimeError("Set BEAD_PALETTE_PATH to your authorized MARD 221 CSV; no palette is bundled.")
        path = Path(self.palette_path).expanduser().resolve()
        load_palette(path)
        return path

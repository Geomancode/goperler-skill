from __future__ import annotations

import base64
import binascii
import ipaddress
import mimetypes
import socket
from pathlib import Path
from urllib.parse import urlparse

import httpx
from PIL import Image

from .config import Settings

ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp"}


def _assert_public_https(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Image URL must be a public HTTPS URL without embedded credentials.")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(parsed.hostname, parsed.port or 443)}
    except socket.gaierror as exc:
        raise ValueError("Image host could not be resolved.") from exc
    if not addresses:
        raise ValueError("Image host did not resolve.")
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global:
            raise ValueError("Private, loopback, link-local, and reserved image hosts are not allowed.")


def _decode_data_url(value: str, limit: int) -> tuple[bytes, str]:
    if not value.startswith("data:") or ";base64," not in value:
        raise ValueError("source_image_data_url must be a base64 image data URL.")
    header, encoded = value.split(",", 1)
    mime = header[5:].split(";", 1)[0].lower()
    if mime not in ALLOWED_MIME:
        raise ValueError("Only JPEG, PNG, and WebP source images are accepted.")
    if len(encoded) > ((limit + 2) // 3) * 4 + 8:
        raise ValueError("Source image is too large.")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Invalid base64 source image.") from exc
    return data, mime


def load_source(url: str | None, data_url: str | None, settings: Settings) -> tuple[bytes, str]:
    if data_url:
        data, mime = _decode_data_url(data_url, settings.max_source_bytes)
    else:
        assert url
        current = url
        data = b""
        mime = ""
        with httpx.Client(timeout=25.0, follow_redirects=False) as client:
            for _ in range(4):
                _assert_public_https(current)
                with client.stream("GET", current, headers={"Accept": "image/*"}) as response:
                    if response.is_redirect:
                        location = response.headers.get("location")
                        if not location:
                            raise ValueError("Invalid image redirect.")
                        current = str(response.url.join(location))
                        continue
                    response.raise_for_status()
                    mime = response.headers.get("content-type", "").split(";", 1)[0].lower()
                    if mime not in ALLOWED_MIME:
                        raise ValueError("Remote resource is not a supported image.")
                    chunks: list[bytes] = []
                    length = 0
                    for chunk in response.iter_bytes():
                        length += len(chunk)
                        if length > settings.max_source_bytes:
                            raise ValueError("Source image is too large.")
                        chunks.append(chunk)
                    data = b"".join(chunks)
                    break
            else:
                raise ValueError("Too many image redirects.")
    if not data:
        raise ValueError("Source image is empty.")
    return data, mime


def save_validated_image(data: bytes, mime: str, destination_stem: Path) -> Path:
    suffix = mimetypes.guess_extension(mime) or ".img"
    destination = destination_stem.with_suffix(suffix)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    try:
        with Image.open(destination) as image:
            image.verify()
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise ValueError("Source data is not a valid image.") from exc
    return destination


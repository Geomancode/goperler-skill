#!/usr/bin/env python3
"""Protocol smoke test for auth, REST health, and the Streamable HTTP MCP route."""

from __future__ import annotations

import asyncio
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from palette_fixture import write_test_palette

ROOT = Path(__file__).resolve().parents[1]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


async def inspect_mcp(base_url: str) -> None:
    async with httpx.AsyncClient(headers={"Authorization": "Bearer test-token"}, timeout=20) as client:
        async with streamable_http_client(f"{base_url}/mcp/", http_client=client) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                response = await session.list_tools()
                names = {tool.name for tool in response.tools}
                assert names == {"create_bead_job", "get_bead_job", "delete_bead_job"}


def main() -> int:
    port = free_port()
    base_url = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="goperler-api-") as temp_name:
        environment = os.environ.copy()
        environment.update(
            {
                "PORT": str(port),
                "BEAD_API_TOKEN": "test-token",
                "BEAD_ART_DIRECTOR": "deterministic",
                "BEAD_DATA_DIR": temp_name,
                "BEAD_PALETTE_PATH": str(write_test_palette(Path(temp_name) / "synthetic-test-palette.csv")),
                "BEAD_PUBLIC_BASE_URL": base_url,
            }
        )
        process = subprocess.Popen(
            [sys.executable, "-m", "service.run"],
            cwd=ROOT,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            for _ in range(50):
                try:
                    if httpx.get(f"{base_url}/v1/health", timeout=1).status_code == 200:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError("API did not become healthy.")
            assert httpx.get(f"{base_url}/v1/jobs/not-a-job", timeout=5).status_code == 401
            assert httpx.get(
                f"{base_url}/v1/jobs/not-a-job",
                headers={"Authorization": "Bearer test-token"},
                timeout=5,
            ).status_code == 404
            asyncio.run(inspect_mcp(base_url))
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
    print("REST and MCP protocol smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
subprocess.run(
    ["docker", "build", "-t", "saar-aaa-tools:latest", "src/tacacs_server"],
    cwd=ROOT,
    check=True,
)

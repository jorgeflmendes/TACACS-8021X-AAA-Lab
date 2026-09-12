#!/usr/bin/env python3
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
subprocess.run(
    ["docker", "build", "-t", "saar-8021x-supplicant:latest", "src/supplicant"],
    cwd=ROOT,
    check=True,
)

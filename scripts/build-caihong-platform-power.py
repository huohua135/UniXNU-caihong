#!/usr/bin/env python3
"""Build the caihong platform-power archive (stage 0).

Compiles package/CaihongPlatformSleep.c into build/caihong-platform-power/.
The kernel references arm64_platform_sleep_hook from ArmCpu::start; sheng gets it
from a prelinked archive, this build has no prelink baseline yet.
"""
import os
import subprocess
import sys
from pathlib import Path

tree = Path(os.environ.get("UNIXNU_TREE", ".")).resolve()
out = tree / "build" / "caihong-platform-power"
out.mkdir(parents=True, exist_ok=True)
src_candidates = [
    tree / "package" / "CaihongPlatformSleep.c",
    tree / "scripts" / ".." / "package" / "CaihongPlatformSleep.c",
]
src = next((p for p in src_candidates if p.is_file()), None)
if src is None:
    raise SystemExit("CaihongPlatformSleep.c not found under the tree")

obj = out / "CaihongPlatformSleep.o"
lib = out / "libCaihongPlatformPower.a"
arch = os.environ.get("UNIXNU_XNU_ARCH", "arm64e")
target = os.environ.get("UNIXNU_TARGET", f"{arch}-apple-ios26.0")
clang = os.environ.get("XNU_CLANG", "clang++")
subprocess.run([clang, "-target", target, "-c", "-O2", "-fno-exceptions",
                "-nostdinc++", str(src), "-o", str(obj)], check=True)
if lib.exists():
    lib.unlink()
subprocess.run(["ar", "rcs", str(lib), str(obj)], check=True)
print(f"caihong platform power: {lib}")
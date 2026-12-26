"""A private Postgres that lives only while the tests run. It never touches a real database."""

import atexit
import os
import shutil
import subprocess
import tempfile
import unittest
from functools import cache
from pathlib import Path

PLACES = ("/opt/homebrew/opt/postgresql@17/bin", "/usr/local/opt/postgresql@17/bin", "/usr/lib/postgresql/*/bin")


def _programs() -> Path | None:
    found = shutil.which("initdb")
    if found:
        return Path(found).parent
    for place in PLACES:
        for folder in sorted(Path("/").glob(place.lstrip("/")), reverse=True):
            if (folder / "initdb").exists():
                return folder
    return None


@cache
def database_url() -> str:
    programs = _programs()
    if programs is None:
        if os.environ.get("REQUIRE_DATABASE_TESTS"):
            raise RuntimeError("Postgres is not installed, so the database tests cannot run")
        raise unittest.SkipTest("Postgres is not installed: see README.md")
    # A socket path has a short length limit, so the folder sits directly in /tmp.
    folder = Path(tempfile.mkdtemp(prefix="tribunal-", dir="/tmp"))
    data = folder / "data"
    # Without a plain locale, Postgres refuses to start on a Mac.
    quiet = {"check": True, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
             "env": {**os.environ, "LC_ALL": "C"}}
    subprocess.run([programs / "initdb", "-D", data, "-U", "test", "-A", "trust", "--no-sync", "-E", "UTF8"], **quiet)
    options = f"-k {folder} -c listen_addresses= -c fsync=off"
    subprocess.run([programs / "pg_ctl", "-D", data, "-o", options, "-w", "start"], **quiet)

    def stop() -> None:
        subprocess.run([programs / "pg_ctl", "-D", data, "-m", "immediate", "-w", "stop"], **quiet)
        shutil.rmtree(folder)

    atexit.register(stop)
    return f"postgresql://test@/postgres?host={folder}"

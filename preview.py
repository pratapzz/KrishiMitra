"""Start the local phone demo from a fresh checkout. Never modifies Git history."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify a prepared installation and exit")
    parser.add_argument("--setup", action="store_true", help="Install or refresh dependencies")
    args = parser.parse_args()
    os.chdir(ROOT)
    python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("Install Node.js 24 with npm first.")
    if not python.exists():
        venv.create(ROOT / ".venv", with_pip=True)
        args.setup = True
    if args.setup:
        subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt", "-r", "requirements-ai.txt"], check=True)
    subprocess.run([python, "setup_leaf.py"], check=True)
    if args.setup or not (ROOT / "frontend/node_modules").is_dir():
        subprocess.run([npm, "--prefix", "frontend", "ci"], check=True)
    subprocess.run([npm, "--prefix", "frontend", "run", "build"], check=True)
    subprocess.run([python, "demo.py", "--check"], check=True)
    if not args.check:
        os.environ.pop("KRISHIMITRA_DEMO", None)
        os.execv(str(python), [str(python), "-m", "uvicorn", "backend.main:app",
                               "--host", "127.0.0.1", "--port", "8775"])


if __name__ == "__main__":
    main()

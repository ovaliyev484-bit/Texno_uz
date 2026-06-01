import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path

MIN_PYTHON = (3, 10)


def _check_python() -> None:
    if sys.version_info < MIN_PYTHON:
        raise SystemExit(
            f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ required, found {sys.version.split()[0]}"
        )


def _run(cmd: list[str], title: str) -> None:
    print(f"\n{title}")
    print(">", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"Setup failed while running: {' '.join(cmd)}\nError: {e}") from e


def _run_allow_fail(cmd: list[str], title: str) -> bool:
    print(f"\n{title}")
    print(">", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def _venv_python(venv_dir: Path) -> Path:
    if platform.system().lower().startswith("win"):
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _load_requirements(req_file: Path, skip_pkgs: set[str] | None = None) -> list[str]:
    requirements: list[str] = []
    if not req_file.exists():
        return requirements

    for raw_line in req_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("-r"):
            nested = line.split(None, 1)[1].strip()
            requirements.extend(_load_requirements(req_file.parent / nested, skip_pkgs))
            continue

        pkg_name = line.split(";", 1)[0].split("==", 1)[0].split(">=", 1)[0].split("<=", 1)[0].split("~=", 1)[0].strip()
        if skip_pkgs and pkg_name.lower() in skip_pkgs:
            continue

        requirements.append(line)

    return requirements


def _ensure_venv(venv_dir: Path) -> Path:
    py = _venv_python(venv_dir)
    if py.exists():
        return py
    print(f"\nCreating venv at: {venv_dir}")
    subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    return py
def _install_pyaudio_windows(python_exe: Path) -> None:
    """
    PyAudio on Windows sometimes fails to build from source.
    Try pip, then pipwin fallback when supported.
    """
    try:
        _run([str(python_exe), "-m", "pip", "install", "pyaudio"], "Installing PyAudio (pip)...")
        return
    except SystemExit:
        pass

    if sys.version_info >= (3, 14):
        print(
            "\nPyAudio fallback via pipwin is not supported on Python 3.14+. "
            "Please use Python 3.12/3.13, or install a prebuilt wheel manually from Christoph Gohlke."
        )
        return

    _run([str(python_exe), "-m", "pip", "install", "pipwin"], "Installing pipwin (PyAudio fallback)...")
    _run([str(python_exe), "-m", "pipwin", "install", "pyaudio"], "Installing PyAudio (pipwin)...")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Setup Malika assistant dependencies and optional browser binaries."
    )
    parser.add_argument(
        "--skip-playwright",
        action="store_true",
        help="Skip Playwright browser installation."
    )
    parser.add_argument(
        "--profile",
        choices=["core", "full"],
        default="full",
        help="Dependency profile: 'full' installs all runtime libraries and heavy extras. Use --profile core for a smaller install.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Install all dependencies, equivalent to --profile full.",
    )
    parser.add_argument(
        "--no-venv",
        action="store_true",
        help="Install into current Python environment (not recommended).",
    )
    args = parser.parse_args()

    _check_python()

    project_dir = Path(__file__).resolve().parent
    os.chdir(project_dir)

    python_exe: Path
    if args.no_venv:
        python_exe = Path(sys.executable)
    else:
        python_exe = _ensure_venv(project_dir / ".venv")

    if args.all:
        args.profile = "full"

    req_file = "requirements-full.txt" if args.profile == "full" else "requirements-core.txt"
    # Some Windows/embeddable setups create venv without pip.
    # Try ensurepip; if missing, fall back to get-pip.py.
    if not _run_allow_fail([str(python_exe), "-m", "pip", "--version"], "Checking pip..."):
        if not _run_allow_fail([str(python_exe), "-m", "ensurepip", "--upgrade"], "Bootstrapping pip (ensurepip)..."):
            import urllib.request
            gp = project_dir / "scratch" / "get-pip.py"
            gp.parent.mkdir(parents=True, exist_ok=True)
            print("\nDownloading get-pip.py...")
            urllib.request.urlretrieve("https://bootstrap.pypa.io/get-pip.py", gp)
            _run([str(python_exe), str(gp)], "Installing pip (get-pip.py)...")

    _run([str(python_exe), "-m", "pip", "install", "--upgrade", "pip"], "Upgrading pip...")

    requirements = _load_requirements(project_dir / req_file, skip_pkgs={"pyaudio"})
    if requirements:
        _run([str(python_exe), "-m", "pip", "install", *requirements], f"Installing requirements ({args.profile})...")
    else:
        print(f"\nNo installable requirements found in {req_file}.")

    if platform.system().lower().startswith("win"):
        _install_pyaudio_windows(python_exe)

    if (args.profile == "full") and (not args.skip_playwright):
        _run([str(python_exe), "-m", "playwright", "install"], "Installing Playwright browsers...")
    else:
        print("\nSkipping Playwright browser install by request.")
    if args.no_venv:
        print("\nSetup complete. Run 'python main.py' to start Malika.")
    else:
        print("\nSetup complete.")
        if platform.system().lower().startswith("win"):
            print(r"Run: .\.venv\Scripts\python.exe main.py")
        else:
            print("Run: ./.venv/bin/python main.py")
if __name__ == "__main__":
    main()

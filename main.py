"""Convenience launcher for the OpenCV surveillance service.

Run this file from the project root when you want to start only the Python
computer-vision service without typing the deeper `cv_service/main.py` path.
"""

from pathlib import Path
import runpy
import sys


def main() -> None:
    """Launch the Flask/OpenCV service from the root project directory."""
    service_dir = Path(__file__).resolve().parent / "cv_service"
    sys.path.insert(0, str(service_dir))
    runpy.run_path(str(service_dir / "main.py"), run_name="__main__")


if __name__ == "__main__":
    main()

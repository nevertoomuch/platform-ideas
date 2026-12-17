import sys
from pathlib import Path

site_dir = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(site_dir / "backend"), str(site_dir / "packages")]

from config.wsgi import application

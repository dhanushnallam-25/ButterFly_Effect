"""
Package the game into a distributable ZIP archive.

Usage:  python package.py
Output: butterfly_effect_game.zip (in the parent directory)
"""
import os
import zipfile
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EXCLUDE_DIRS  = {".venv", "__pycache__", ".git", ".pytest_cache", "node_modules"}
EXCLUDE_FILES = {".pyc", ".pyo"}

def package():
    game_dir = os.path.dirname(os.path.abspath(__file__))
    parent   = os.path.dirname(game_dir)
    zip_path = os.path.join(parent, "butterfly_effect_game.zip")

    count = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(game_dir):
            # prune excluded directories in-place
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for filename in files:
                if any(filename.endswith(ext) for ext in EXCLUDE_FILES):
                    continue
                abs_path  = os.path.join(root, filename)
                arc_name  = os.path.relpath(abs_path, parent)
                zf.write(abs_path, arc_name)
                count += 1

    print(f"✅ Packaged {count} files → {zip_path}")
    return zip_path


if __name__ == "__main__":
    path = package()
    size_mb = os.path.getsize(path) / 1024 / 1024
    print(f"   Archive size: {size_mb:.2f} MB")

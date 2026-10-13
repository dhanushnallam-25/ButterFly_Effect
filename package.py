"""
Package Project_Final_Optimized into a clean distributable ZIP archive.
"""
import zipfile
from pathlib import Path

def package():
    root = Path(__file__).parent.resolve()
    zip_path = root.parent / "Project_Final_Optimized.zip"

    exclude_patterns = {
        "__pycache__", ".pytest_cache", ".git", ".venv", "*.pyc", "*.tmp"
    }

    def should_exclude(p: Path) -> bool:
        for part in p.parts:
            if part in {"__pycache__", ".pytest_cache", ".git", ".venv"}:
                return True
        if p.suffix in {".pyc", ".tmp"}:
            return True
        return False

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in root.rglob("*"):
            if file.is_file() and not should_exclude(file):
                arcname = file.relative_to(root)
                zf.write(file, arcname)

    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"[OK] Packaged Project_Final_Optimized into: {zip_path} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    package()

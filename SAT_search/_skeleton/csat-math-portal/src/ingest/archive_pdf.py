"""원문 PDF(사본)를 비공개 스토리지에 보관하고, 무결성(SHA-256)을 기록합니다.
공개 사이트에는 링크/메타데이터만 노출하세요.
"""
import hashlib, shutil
from pathlib import Path
import csv

PRIVATE_DIR = Path("data/pdfs/private")
META_CSV = Path("data/metadata/index.csv")

def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def store_pdf(src_path: Path, dest_name: str) -> Path:
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    dest = PRIVATE_DIR / dest_name
    shutil.copy2(src_path, dest)
    return dest

def update_checksum(record_id: str, sha: str):
    rows = []
    with META_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["id"] == record_id:
            r["sha256"] = sha
            break
    with META_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

if __name__ == "__main__":
    # 예: python src/ingest/archive_pdf.py /path/to/2023-math.pdf 2023-math.pdf 2023-math-common-01
    import sys
    pdf_src = Path(sys.argv[1])
    dest_name = sys.argv[2]
    record_id = sys.argv[3]
    dst = store_pdf(pdf_src, dest_name)
    sha = sha256_of(dst)
    update_checksum(record_id, sha)
    print(f"Stored {dest_name}, sha256={sha}")

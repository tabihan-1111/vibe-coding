"""공식 출처(평가원/EBS 등) 링크를 수동으로 정리/검증 후
metadata CSV/JSON에 추가하는 예시 스크립트.
- 크롤링은 각 사이트의 약관/robots를 준수해야 합니다.
- 원문 PDF는 공개 배포하지 말고 비공개 스토리지에 보관하세요.
"""
import csv, json, time
from pathlib import Path

def append_official_link(row: dict, out_csv: Path):
    fieldnames = ["id","year","exam","booklet","subject","question_no",
                  "official_pdf_url","official_pdf_pages","sha256"]
    exists = out_csv.exists()
    with out_csv.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            w.writeheader()
        w.writerow(row)

if __name__ == "__main__":
    out = Path("data/metadata/index.csv")
    sample = {
        "id": "2024-math-common-02",
        "year": 2024,
        "exam": "suneung",
        "booklet": "공통",
        "subject": "수학(공통)",
        "question_no": 2,
        "official_pdf_url": "https://official.example/2024/math.pdf",
        "official_pdf_pages": "[1,2]",
        "sha256": ""
    }
    append_official_link(sample, out)
    print("Appended one sample row.")

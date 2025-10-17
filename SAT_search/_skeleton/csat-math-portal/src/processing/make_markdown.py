"""메타데이터 기반으로 마크다운 슬라이스를 생성.
원문 텍스트 대신 '요약/원리/풀이 아이디어' 등 자가 작성 내용을 포함합니다.
"""
import yaml, json
from pathlib import Path
import datetime as dt

TEMPLATE = """---
{front}
---

## 개요(요약)
{summary}

## 기본 원리
{principles}

## 풀이 아이디어(자가 작성)
{approach}

## 학습 팁
{tips}
"""

def to_front_matter(meta: dict) -> str:
    return json.dumps(meta, ensure_ascii=False, indent=2)

def write_slice(meta: dict, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    content = TEMPLATE.format(
        front=to_front_matter(meta),
        summary=meta.get("summary","주요 개념을 요약합니다."),
        principles=meta.get("principles","핵심 정의/공식/조건을 정리합니다."),
        approach=meta.get("approach","문항 구조를 분해해 풀이 아이디어를 서술합니다."),
        tips=meta.get("tips","틀린 이유를 정리하고, 유사 문제로 확장 학습합니다."),
    )
    out_path.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    # 예시 실행은 별도 준비된 meta.json을 읽어 마크다운으로 변환
    sample_meta = {
        "id": "2020-math-calc-05",
        "year": 2020,
        "exam": "suneung",
        "booklet": "선택",
        "subject": "미적분",
        "question_no": 5,
        "topics": ["미분"],
        "skills": ["계산능력"],
        "tags": ["극한","도함수"],
        "difficulty": 3,
        "official_pdf_url": "https://official.example/2020/math.pdf",
        "official_pdf_pages": [1,2],
        "solution_source": "self-authored",
        "solution_license": "CC-BY-4.0",
        "created_at": dt.datetime.utcnow().isoformat()+"Z",
        "updated_at": dt.datetime.utcnow().isoformat()+"Z",
        "summary": "극한과 도함수 연결을 점검하는 개념 문제.",
        "principles": "연속/미분 가능 조건, 극한-도함수 정의.",
        "approach": "정의에 대입 → 식 정리 → 값 비교.",
        "tips": "정의역/조건 확인 누락 주의."
    }
    write_slice(sample_meta, Path("content/slices/2020-suneung-math-calc-q05.md"))
    print("Wrote one slice into content/slices/2020-suneung-math-calc-q05.md")

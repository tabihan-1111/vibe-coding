import json
from pathlib import Path

from src.index.build_tfidf import build_index, load_documents, parse_slice  # type: ignore


def write_slice(path: Path, meta: dict, sections: dict) -> None:
    front = json.dumps(meta, ensure_ascii=False, indent=2)
    content = ["---", front, "---", ""]
    for title, body in sections.items():
        content.append(f"## {title}")
        content.append(body)
        content.append("")
    path.write_text("\n".join(content), encoding="utf-8")


def test_topics_receive_higher_weight(tmp_path: Path) -> None:
    slices_dir = tmp_path / "slices"
    slices_dir.mkdir()

    write_slice(
        slices_dir / "doc-a.md",
        {
            "id": "2024-math-prob-01",
            "question_no": 1,
            "topics": ["조건부확률"],
            "skills": ["확률계산"],
        },
        {
            "개요": "조건부확률을 이용한 기본 계산 문제.",
            "풀이": "조건부확률 공식을 그대로 적용한다.",
            "학습 팁": "용어를 정확히 기억한다.",
        },
    )

    write_slice(
        slices_dir / "doc-b.md",
        {
            "id": "2024-math-geo-01",
            "question_no": 1,
            "topics": ["기하"],
            "skills": ["도형"],
        },
        {
            "개요": "단순한 기하 문제.",
            "풀이": "삼각형 성질을 활용한다.",
            "학습 팁": "그림을 정확히 그린다.",
        },
    )

    docs = load_documents(slices_dir)
    vocab, idf, vectors = build_index(docs)
    token = "조건부확률"
    assert token in vocab
    idx = vocab[token]
    a_value = vectors[0].get(idx, 0.0)
    b_value = vectors[1].get(idx, 0.0)
    assert a_value > b_value


def test_extract_sections_handles_unknown_headers(tmp_path: Path) -> None:
    path = tmp_path / "doc.md"
    front = {"id": "2025-sample-01", "question_no": 1}
    body = "# Heading\n\n## 기타 섹션\n본문\n\n## 개요\n요약"
    path.write_text(f"---\n{json.dumps(front)}\n---\n{body}\n", encoding="utf-8")
    doc = parse_slice(path)
    assert doc.sections["summary"].strip() == "요약"
    assert doc.sections["body"]

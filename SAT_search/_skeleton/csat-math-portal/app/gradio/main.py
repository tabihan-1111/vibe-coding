import gradio as gr
import yaml, json
from pathlib import Path
from src.search.query import search
import subprocess, os

CONFIG = yaml.safe_load(Path("config/app_config.yml").read_text(encoding="utf-8"))

def ensure_index():
    idx = Path("data/index/tfidf.pkl")
    if not idx.exists():
        subprocess.run(["python","src/index/build_tfidf.py"], check=True)

def run_search(q, wrong_ids):
    ensure_index()
    query = q or ""
    if wrong_ids:
        query += " " + " ".join(wrong_ids.split(","))
    results = search(query, topk=5)
    display = []
    for score, meta in results:
        m = meta["meta"]
        name = meta["name"]
        display.append({
            "id": m.get("id"),
            "year": m.get("year"),
            "subject": m.get("subject"),
            "question_no": m.get("question_no"),
            "topics": m.get("topics"),
            "skills": m.get("skills"),
            "difficulty": m.get("difficulty"),
            "official_pdf_url": m.get("official_pdf_url"),
            "score": round(float(score), 4)
        })
    return json.dumps(display, ensure_ascii=False, indent=2)

with gr.Blocks(title="CSAT Math Search/Chatbot (Demo)") as demo:
    gr.Markdown("""# CSAT Math Search/Chatbot (Demo)
자연어로 질문하거나, 틀린 문항 번호를 쉼표로 입력하면 **유사 문항**을 찾아줍니다.
- 공개 페이지에는 **원문 링크만** 노출됩니다.
- 결과에는 `topics/skills/difficulty` 메타와 `official_pdf_url`이 포함됩니다.
""")
    with gr.Row():
        q = gr.Textbox(label="질문 (예: 조건부확률에서 자주 틀리는 개념)")
    wrong_ids = gr.Textbox(label="틀린 문항 ID/번호(쉼표 구분, 선택)", placeholder="예: 2022-10, 2023-01")
    btn = gr.Button("검색 / 유사 문제 찾기")
    out = gr.Code(label="결과(JSON)", language="json")
    btn.click(run_search, inputs=[q, wrong_ids], outputs=out)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)

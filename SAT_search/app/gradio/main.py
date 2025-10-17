"""Single-pane SAT search UI with stylised layout and detail view."""
from __future__ import annotations

import json
import os
import socket
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import gradio as gr
import yaml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.search.query import search  # noqa: E402

LOG_PATH = ROOT / "logs" / "events.jsonl"
TAXONOMY_PATH = ROOT / "content" / "taxonomy.yml"


def _load_topics() -> List[str]:
    if not TAXONOMY_PATH.exists():
        return []
    data = yaml.safe_load(TAXONOMY_PATH.read_text(encoding="utf-8")) or {}
    topics = data.get("topics", {})
    if isinstance(topics, dict):
        return list(topics.keys())
    if isinstance(topics, list):
        return [str(item) for item in topics]
    return []


TOPIC_CHOICES = sorted(_load_topics())


def _log_event(event_type: str, payload: Dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "event": event_type,
        **payload,
    }
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _format_detail(record: dict | None) -> str:
    if not record:
        return "_Run a search to view the annotated markdown note here._"

    summary_rows = [
        ("Question ID", f"`{record.get('id', 'n/a')}`"),
        ("Year / Booklet", f"{record.get('year', 'n/a')} · {record.get('booklet', 'n/a')}"),
        ("Subject / Number", f"{record.get('subject', 'n/a')} · {record.get('question_no', 'n/a')}"),
    ]
    if record.get("topics"):
        summary_rows.append(("Topics", ", ".join(record["topics"])))
    if record.get("skills"):
        summary_rows.append(("Skills", ", ".join(record["skills"])))
    if record.get("difficulty") is not None:
        summary_rows.append(("Difficulty", str(record["difficulty"])))

    official_link = record.get("official_pdf_url") or record.get("source_markdown_url")
    if official_link:
        summary_rows.append(("Official source", f"[open]({official_link})"))
    if record.get("official_pdf_fallback"):
        summary_rows.append(("Note", "Official PDF unavailable; linked to markdown instead."))

    rows_html = ["<table class='sat-summary-table'>"]
    for label, value in summary_rows:
        rows_html.append(f"<tr><td>{label}</td><td>{value}</td></tr>")
    rows_html.append("</table>")

    body = record.get("body") or ""
    return "\n".join(rows_html) + "\n\n" + body


def _search(query: str, topk: int, topics: List[str]) -> Dict[str, dict]:
    results = search(query, topk=int(topk), topics_filter=topics or None)
    records: Dict[str, dict] = {}
    for _, record in results:
        record_id = record.get("id")
        if record_id:
            records[str(record_id)] = record
    _log_event(
        "search",
        {
            "query": query,
            "topk": topk,
            "topics": topics,
            "hits": list(records.keys()),
        },
    )
    return records


def _is_port_available(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("0.0.0.0", port))
        except OSError:
            return False
    return True


def _pick_port() -> int | None:
    env_port = os.environ.get("GRADIO_SERVER_PORT")
    if env_port:
        try:
            candidate = int(env_port)
            if candidate > 0 and _is_port_available(candidate):
                return candidate
        except ValueError:
            pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("0.0.0.0", 0))
        return sock.getsockname()[1]


with gr.Blocks(
    title="SAT Search Demo",
    css="""
    body, .gradio-container {
        background: linear-gradient(135deg, #eef3ff 0%, #cfdaf9 100%);
        font-family: 'Noto Sans KR', 'Segoe UI', sans-serif;
        color: #1b2952;
    }
    .sat-banner {
        text-align: center;
        padding: 1.5rem 0 2rem 0;
    }
    .sat-banner h1 {
        font-size: 2.6rem;
        margin-bottom: 0.5rem;
        color: #1b2952;
    }
    .sat-banner p {
        margin: 0;
        color: #354d8c;
    }
    .sat-card {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 16px;
        border: 1px solid rgba(27, 41, 82, 0.12);
        box-shadow: 0 10px 30px rgba(27, 41, 82, 0.15);
        padding: 1.6rem;
    }
    .sat-inputs textarea, .sat-inputs select, .sat-inputs input, .sat-inputs button {
        border-radius: 10px !important;
    }
    .sat-metric {
        text-align: center;
        margin-top: 1rem;
    }
    .sat-metric span {
        display: block;
        color: #5468a5;
        letter-spacing: 0.06em;
    }
    .sat-metric .value {
        font-size: 2.8rem;
        font-weight: 600;
        color: #1b2952;
        margin: 0.4rem 0 0;
    }
    .sat-markdown {
        color: #1b1f33 !important;
        line-height: 1.65;
        font-size: 1.02rem;
    }
    .sat-markdown h1,
    .sat-markdown h2,
    .sat-markdown h3,
    .sat-markdown h4 {
        color: #1b1f33 !important;
    }
    .sat-markdown strong {
        color: #1b1f33 !important;
    }
    .sat-markdown code {
        background: rgba(27,41,82,0.1);
        padding: 0.2rem 0.4rem;
        border-radius: 6px;
        color: #1b1f33;
    }
    .sat-markdown p {
        margin-bottom: 0.9rem;
    }
    .sat-summary-table {
        width: 100%;
        border-collapse: collapse;
        margin-bottom: 1.3rem;
    }
    .sat-summary-table td {
        padding: 0.35rem 0.6rem;
        border-bottom: 1px solid rgba(27, 41, 82, 0.15);
        color: #1b1f33;
        font-size: 0.95rem;
    }
    .sat-summary-table td:first-child {
        width: 32%;
        font-weight: 600;
        color: #405190;
    }
    """,
) as demo:
    result_store = gr.State({})

    gr.Markdown(
        "<div class='sat-banner'>"
        "<h1>CSAT Mathematics Insight Explorer</h1>"
        "<p>Use topics and keywords to locate CSAT math items, then review the curated markdown note.</p>"
        "</div>"
    )

    with gr.Row():
        with gr.Column(scale=1, elem_classes="sat-card sat-inputs"):
            query = gr.Textbox(
                label="Search keywords",
                placeholder="e.g. conditional probability, chain rule",
                lines=2,
            )
            topk = gr.Number(label="Results", value=5, precision=0)
            topic_filter = gr.Dropdown(
                label="Topic filter",
                choices=TOPIC_CHOICES,
                multiselect=True,
                value=[],
            )
            with gr.Row():
                search_button = gr.Button("Run search", variant="primary")
                clear_button = gr.Button("Clear", variant="secondary")
            result_metric = gr.HTML(
                "<div class='sat-metric'><span>Results</span><div class='value'>0</div></div>"
            )

        with gr.Column(scale=2, elem_classes="sat-card"):
            detail_md = gr.Markdown(
                "_Run a search to view the annotated markdown note here._",
                elem_classes=["sat-markdown"],
            )

    def _search_handler(q, k, topics):
        records = _search(q, int(k or 0), topics)
        detail = _format_detail(next(iter(records.values())) if records else None)
        metric_html = (
            f"<div class='sat-metric'><span>Results</span>"
            f"<div class='value'>{len(records)}</div></div>"
        )
        return metric_html, records, detail

    def _clear_handler():
        _log_event("clear", {})
        return (
            "<div class='sat-metric'><span>Results</span><div class='value'>0</div></div>",
            {},
            "_Run a search to view the annotated markdown note here._",
        )

    query.submit(
        _search_handler,
        inputs=[query, topk, topic_filter],
        outputs=[result_metric, result_store, detail_md],
    )
    search_button.click(
        _search_handler,
        inputs=[query, topk, topic_filter],
        outputs=[result_metric, result_store, detail_md],
    )
    clear_button.click(
        _clear_handler,
        outputs=[result_metric, result_store, detail_md],
    )


if __name__ == "__main__":
    demo.launch(server_name="localhost", server_port=_pick_port())

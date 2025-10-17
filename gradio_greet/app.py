"""Simple Gradio demo that delivers a Korean greeting."""

from __future__ import annotations

import gradio as gr


def greet(name: str) -> str:
    """Return a friendly greeting, even if the caller leaves the field blank."""
    cleaned = name.strip()
    if not cleaned:
        return "안녕하세요!"
    return f"안녕하세요, {cleaned}님!"


demo = gr.Interface(
    fn=greet,
    inputs=gr.Textbox(label="Name", placeholder="Enter your name"),
    outputs=gr.Textbox(label="Greeting"),
    title="인사 봇",
    description="Enter a name to receive a Korean greeting.",
)


if __name__ == "__main__":
    demo.launch()

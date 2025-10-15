from __future__ import annotations

from collections import deque
from pathlib import Path
import sys
from typing import Deque, Optional

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from car_picker.game_logic import (
    Choice,
    Question,
    QuizEngine,
    SessionScore,
    update_score,
)
from car_picker.data.loader import load_index

INDEX_PATH = BASE_DIR / "data" / "index.json"


@st.cache_resource
def load_engine() -> QuizEngine:
    index = load_index(INDEX_PATH)
    return QuizEngine(index=index, image_root=Path(index.image_dir))


def init_session_state(engine: QuizEngine) -> None:
    if "score" not in st.session_state:
        st.session_state.score = SessionScore()
    if "recent" not in st.session_state:
        st.session_state.recent = deque(maxlen=engine.recent_buffer)  # type: Deque[str]
    if "question" not in st.session_state:
        st.session_state.question = engine.generate_question(st.session_state.recent)
    if "answered" not in st.session_state:
        st.session_state.answered = False
    if "selected_index" not in st.session_state:
        st.session_state.selected_index = None  # type: Optional[int]
    if "was_correct" not in st.session_state:
        st.session_state.was_correct = None  # type: Optional[bool]


def select_choice(engine: QuizEngine, question: Question, choice_index: int) -> None:
    if st.session_state.answered:
        return
    if not (0 <= choice_index < len(question.choices)):
        return

    choice: Choice = question.choices[choice_index]
    correct = engine.evaluate_answer(question, choice_index)
    update_score(st.session_state.score, correct, question, choice)
    st.session_state.answered = True
    st.session_state.selected_index = choice_index
    st.session_state.was_correct = correct
    st.session_state.recent.append(question.correct_entry.file)
    st.rerun()


def load_next_question(engine: QuizEngine) -> None:
    st.session_state.question = engine.generate_question(st.session_state.recent)
    st.session_state.answered = False
    st.session_state.selected_index = None
    st.session_state.was_correct = None


def reset_session(engine: QuizEngine) -> None:
    st.session_state.score = SessionScore()
    st.session_state.recent = deque(maxlen=engine.recent_buffer)
    load_next_question(engine)


def main() -> None:
    st.set_page_config(
        page_title="Car Picker Quiz",
        page_icon="🚗",
        layout="wide",
    )
    st.title("Car Picker Quiz")

    try:
        engine = load_engine()
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.info("먼저 `python -m car_picker.data.build_index --image-dir .` 명령으로 인덱스를 생성하세요.")
        return

    init_session_state(engine)

    score: SessionScore = st.session_state.score
    question: Question = st.session_state.question

    top_col1, top_col2, top_col3, top_col4 = st.columns(4)
    top_col1.metric("총 문제", str(score.total_questions))
    top_col2.metric("정답 수", str(score.correct_answers))
    top_col3.metric("정답률", f"{score.accuracy * 100:.1f}%")
    top_col4.metric("연속 정답", str(score.streak))

    st.divider()
    st.subheader("이 차는 어떤 모델일까요?")

    st.image(
        str(question.image_path),
        use_container_width=True,
    )

    cols = st.columns(2)
    for idx, choice in enumerate(question.choices):
        col = cols[idx % 2]
        disabled = st.session_state.answered
        button_label = choice.label
        key = f"{question.id}_choice_{idx}"
        if col.button(button_label, key=key, use_container_width=True, disabled=disabled):
            select_choice(engine, question, idx)

    st.divider()

    if st.session_state.answered:
        selected_index = st.session_state.selected_index
        was_correct = st.session_state.was_correct
        correct_choice = question.choices[question.correct_index]

        if was_correct:
            st.success("정답입니다! 👍")
        else:
            st.error("아쉽네요! 다음 문제에 도전해보세요.")
            if selected_index is not None:
                wrong_choice = question.choices[selected_index]
                st.write(f"선택한 답: **{wrong_choice.label}**")

        st.info(
            f"정답: **{correct_choice.label} ({question.correct_entry.year})**"
        )

        next_col1, next_col2 = st.columns([1, 1])
        next_col1.button(
            "다음 문제",
            key=f"next_{question.id}",
            use_container_width=True,
            on_click=load_next_question,
            kwargs={"engine": engine},
        )
        next_col2.button(
            "세션 초기화",
            key="reset_session",
            use_container_width=True,
            on_click=reset_session,
            kwargs={"engine": engine},
        )
    else:
        st.button(
            "세션 초기화",
            key="reset_session_pending",
            use_container_width=True,
            on_click=reset_session,
            kwargs={"engine": engine},
        )


if __name__ == "__main__":
    main()

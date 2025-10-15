from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Deque, Dict, Iterable, List, Optional, Sequence, Set
from uuid import uuid4

from .data.loader import CarIndex, CarRecord


@dataclass(frozen=True)
class Choice:
    label: str
    entry: CarRecord


@dataclass(frozen=True)
class Question:
    id: str
    image_path: Path
    correct_index: int
    choices: Sequence[Choice]
    correct_entry: CarRecord


@dataclass
class SessionScore:
    total_questions: int = 0
    correct_answers: int = 0
    streak: int = 0
    history: List[Dict] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.history is None:
            self.history = []

    @property
    def accuracy(self) -> float:
        if self.total_questions == 0:
            return 0.0
        return self.correct_answers / self.total_questions


class QuizEngine:
    def __init__(
        self,
        index: CarIndex,
        image_root: Optional[Path] = None,
        choices_per_question: int = 10,
        recent_buffer: int = 20,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.index = index
        self.image_root = image_root or index.image_dir
        self.choices_per_question = choices_per_question
        self.recent_buffer = recent_buffer
        self.rng = rng or random.Random()

    def resolve_image_path(self, entry: CarRecord) -> Path:
        candidate = self.image_root / entry.file
        if not candidate.exists():
            return Path(entry.file)
        return candidate

    def _pick_correct(self, recent_files: Set[str]) -> CarRecord:
        candidates = [
            entry for entry in self.index.entries if entry.file not in recent_files
        ]
        if not candidates:
            candidates = list(self.index.entries)
        return self.rng.choice(candidates)

    def _sample_candidates(
        self, pool: Sequence[CarRecord], exclude_files: Set[str], count: int
    ) -> List[CarRecord]:
        candidates = [entry for entry in pool if entry.file not in exclude_files]
        self.rng.shuffle(candidates)
        return candidates[:count]

    def _build_choices(self, correct: CarRecord) -> List[Choice]:
        labels_in_use: Set[str] = {correct.display_name}
        files_in_use: Set[str] = {correct.file}
        choices: List[Choice] = [Choice(label=correct.display_name, entry=correct)]

        def add_entries(entries: Iterable[CarRecord]) -> None:
            for entry in entries:
                if entry.file in files_in_use:
                    continue
                label = entry.display_name
                if label in labels_in_use:
                    # Avoid duplicate labels for clarity.
                    continue
                files_in_use.add(entry.file)
                labels_in_use.add(label)
                choices.append(Choice(label=label, entry=entry))
                if len(choices) >= self.choices_per_question:
                    break

        # Prioritise same make, different model.
        same_make_indices = self.index.by_make.get(correct.make, [])
        same_make = [
            self.index.entries[idx]
            for idx in same_make_indices
            if self.index.entries[idx].model != correct.model
        ]
        self.rng.shuffle(same_make)
        add_entries(same_make)

        if len(choices) < self.choices_per_question:
            # Vehicles sharing tokens (body style, drivetrain, etc.)
            token_matches = [
                entry
                for entry in self.index.entries
                if entry.file not in files_in_use
                and any(token in correct.tokens for token in entry.tokens)
                and entry.display_name not in labels_in_use
            ]
            self.rng.shuffle(token_matches)
            add_entries(token_matches)

        if len(choices) < self.choices_per_question:
            # Fallback: random entries from entire pool.
            remaining = [
                entry
                for entry in self.index.entries
                if entry.file not in files_in_use
                and entry.display_name not in labels_in_use
            ]
            self.rng.shuffle(remaining)
            add_entries(remaining)

        # If we still have fewer than required choices (rare), pad with any remaining entries.
        while len(choices) < self.choices_per_question:
            entry = self.rng.choice(self.index.entries)
            if entry.file in files_in_use:
                continue
            label = entry.display_name
            if label in labels_in_use:
                continue
            choices.append(Choice(label=label, entry=entry))
            files_in_use.add(entry.file)
            labels_in_use.add(label)

        self.rng.shuffle(choices)
        return choices

    def generate_question(self, recent: Optional[Deque[str]] = None) -> Question:
        recent_set = set(recent) if recent else set()
        correct = self._pick_correct(recent_set)
        choices = self._build_choices(correct)
        correct_index = next(
            idx for idx, choice in enumerate(choices) if choice.entry.file == correct.file
        )
        question_id = uuid4().hex[:8]
        image_path = self.resolve_image_path(correct)
        return Question(
            id=question_id,
            image_path=image_path,
            correct_index=correct_index,
            choices=choices,
            correct_entry=correct,
        )

    def evaluate_answer(self, question: Question, choice_index: int) -> bool:
        return choice_index == question.correct_index


def update_score(score: SessionScore, correct: bool, question: Question, choice: Choice) -> None:
    score.total_questions += 1
    if correct:
        score.correct_answers += 1
        score.streak += 1
    else:
        score.streak = 0

    score.history.append(
        {
            "question_id": question.id,
            "file": question.correct_entry.file,
            "selected": choice.entry.file,
            "correct": correct,
        }
    )

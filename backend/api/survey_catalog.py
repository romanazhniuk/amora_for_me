from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Option:
    id: str
    label: str
    score: int


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    options: list[Option]


TEEN_QUESTIONS: list[Question] = [
    Question(
        id="feel_today",
        text="Як ти почуваєшся сьогодні?",
        options=[
            Option(id="good", label="🙂 добре", score=0),
            Option(id="ok", label="😐 нормально", score=1),
            Option(id="bad", label="😔 погано", score=2),
        ],
    ),
    Question(
        id="worry",
        text="Що зараз тебе найбільше турбує?",
        options=[
            Option(id="school", label="школа / навчання", score=1),
            Option(id="friends", label="друзі / спілкування", score=1),
            Option(id="family", label="сім'я", score=1),
            Option(id="other", label="інше", score=1),
        ],
    ),
    Question(
        id="stress",
        text="Чи відчуваєш ти стрес або хвилювання останнім часом?",
        options=[
            Option(id="no", label="майже ні", score=0),
            Option(id="sometimes", label="інколи", score=1),
            Option(id="often", label="часто", score=2),
        ],
    ),
    Question(
        id="focus",
        text="Чи легко тобі зосередитися на уроках або домашніх завданнях?",
        options=[
            Option(id="easy", label="легко", score=0),
            Option(id="hard_sometimes", label="інколи важко", score=1),
            Option(id="very_hard", label="дуже важко", score=2),
        ],
    ),
    Question(
        id="talk_someone",
        text="Чи є у тебе людина, з якою ти можеш поговорити, коли тобі важко?",
        options=[
            Option(id="yes", label="так", score=0),
            Option(id="sometimes", label="інколи", score=1),
            Option(id="no", label="ні", score=2),
        ],
    ),
]


ADULT_QUESTIONS: list[Question] = [
    Question(
        id="feel_today",
        text="Як ви почуваєтесь сьогодні?",
        options=[
            Option(id="good", label="🙂 добре", score=0),
            Option(id="ok", label="😐 нормально", score=1),
            Option(id="bad", label="😔 погано", score=2),
        ],
    ),
    Question(
        id="mood_factor",
        text="Що зараз найбільше впливає на ваш настрій?",
        options=[
            Option(id="work", label="робота / навчання", score=1),
            Option(id="relationships", label="сім’я або стосунки", score=1),
            Option(id="finance", label="фінансові питання", score=1),
            Option(id="other", label="інше", score=1),
        ],
    ),
    Question(
        id="stress",
        text="Чи відчуваєте ви стрес останнім часом?",
        options=[
            Option(id="no", label="майже ні", score=0),
            Option(id="sometimes", label="інколи", score=1),
            Option(id="often", label="часто", score=2),
        ],
    ),
    Question(
        id="focus",
        text="Чи легко вам зосередитися на роботі або справах?",
        options=[
            Option(id="easy", label="легко", score=0),
            Option(id="hard_sometimes", label="інколи важко", score=1),
            Option(id="very_hard", label="дуже важко", score=2),
        ],
    ),
    Question(
        id="talk_someone",
        text="Чи маєте ви людину, з якою можете поговорити про свої переживання?",
        options=[
            Option(id="yes", label="так", score=0),
            Option(id="sometimes", label="інколи", score=1),
            Option(id="no", label="ні", score=2),
        ],
    ),
]


def get_questions(group: str) -> list[Question]:
    if group == "teen":
        return TEEN_QUESTIONS
    if group == "adult":
        return ADULT_QUESTIONS
    raise ValueError("Unknown group")


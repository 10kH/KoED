import json
import random
import re
from dataclasses import dataclass
from pathlib import Path

from .prompts import EMOTIONS_32

DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "KoED.json"
CULTURE_SPECIFIC = ("jeong", "han")


@dataclass
class Item:
    conv_id: str
    gold: list[str]
    context: str
    reference: str | None


def load(path: Path = DEFAULT_DATA) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def select(dialogues: list[dict], n_emotions: int, sample: int | None, seed: int) -> list[dict]:
    if n_emotions == 32:
        dialogues = [d for d in dialogues if not set(d["emotion"]) & set(CULTURE_SPECIFIC)]
    if sample is not None and sample < len(dialogues):
        dialogues = random.Random(seed).sample(dialogues, sample)
    return dialogues


def _roles(turns: list[dict]) -> list[str]:
    first = turns[0]["user_id"]
    if first is None:
        return ["Speaker" if i % 2 == 0 else "Listener" for i in range(len(turns))]
    return ["Speaker" if t["user_id"] == first else "Listener" for t in turns]


def to_item(dialogue: dict, lang: str) -> Item:
    """Context runs up to the Speaker's last turn; the Listener turn after it, if any,
    is kept as the reference response. The English side uses only turns that have
    an English utterance, which is the original ED conversation."""
    field = "ko_utter" if lang == "ko" else "utter"
    turns = [t for t in dialogue["dialogue"] if t[field].strip()]
    roles = _roles(turns)
    last_speaker = max(i for i, r in enumerate(roles) if r == "Speaker")
    context = "\n".join(f"{roles[i]}: {turns[i][field]}" for i in range(last_speaker + 1))
    reference = turns[last_speaker + 1][field] if last_speaker + 1 < len(turns) else None
    return Item(dialogue["conv_id"], dialogue["emotion"], context, reference)


_EN = {en: en for en, _ in EMOTIONS_32}
_KO = {ko.replace(" ", ""): en for en, ko in EMOTIONS_32}
_CULTURE = {"jeong": "jeong", "정": "jeong", "han": "han", "한": "han"}
_ANSWER_LINE = re.compile(r"^\W*emotions?\W*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)


def _label(token: str) -> str | None:
    token = token.strip(" \t*`'\".[]")
    head = re.split(r"[(（]", token, maxsplit=1)[0].strip().lower()
    inner = re.findall(r"[(（]([^)）]*)", token)
    for candidate in [head, *(s.strip().lower() for s in inner)]:
        key = candidate.replace(" ", "")
        for table in (_EN, _CULTURE, _KO):
            if key in table:
                return table[key]
    return None


def parse_emotions(text: str) -> list[str]:
    """Labels from the last `Emotion(s): ...` line, in order and without duplicates.
    Without such a line, falls back to English label words found anywhere."""
    lines = _ANSWER_LINE.findall(text)
    if lines:
        labels = [_label(tok) for tok in re.split(r"[,;/、]|\band\b", lines[-1])]
    else:
        pattern = r"\b(" + "|".join([*_EN, *CULTURE_SPECIFIC]) + r")\b"
        labels = [m.lower() for m in re.findall(pattern, text, flags=re.IGNORECASE)]
    out: list[str] = []
    for label in labels:
        if label and label not in out:
            out.append(label)
    return out

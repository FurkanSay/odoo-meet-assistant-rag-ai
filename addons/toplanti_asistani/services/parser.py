"""
voice-notes-tr-ai V0.3 markdown parser.

Kontrat: https://github.com/FurkanSay/voice-notes-tr-ai/blob/main/docs/markdown-format.md

V0.3 garantileri (V1.0'a kadar değişmeyecek):
- Bölüm başlıkları: ## Aksiyonlar, ## Kararlar, ## Transkript
- Metadata: **Anahtar:** Değer
- Aksiyon ayracı: ' — ' (U+2014 em-dash)
- Transkript zaman ayracı: '–' (U+2013 en-dash)
- Tarih: ISO YYYY-MM-DD
"""
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class ActionItem:
    text: str
    assignee: Optional[str] = None


@dataclass
class TranscriptSegment:
    start_s: int
    end_s: int
    text: str


@dataclass
class Meeting:
    title: str
    date: Optional[date] = None
    duration_s: Optional[int] = None
    language: Optional[str] = None
    language_probability: Optional[float] = None
    actions: list = field(default_factory=list)
    decisions: list = field(default_factory=list)
    segments: list = field(default_factory=list)


TITLE_RE = re.compile(r"^#\s+(.+)$", re.M)
META_RE = re.compile(r"^\*\*(?P<key>[^:]+):\*\*\s+(?P<value>.+)$", re.M)
SECTION_RE = re.compile(r"^## (Aksiyonlar|Kararlar|Transkript)\s*$", re.M)
ACTION_RE = re.compile(r"^-\s+(?:\*\*(?P<who>[^*]+)\*\*\s+—\s+)?(?P<text>.+)$")
DECISION_RE = re.compile(r"^-\s+(?P<text>.+)$")
SEGMENT_RE = re.compile(
    r"^`(?P<sm>\d+):(?P<ss>\d{2})–(?P<em>\d+):(?P<es>\d{2})`\s+(?P<text>.+)$"
)
DURATION_RE = re.compile(r"^(\d+):(\d{2})$")
LANG_RE = re.compile(r"^(?P<code>\w+)\s+\((?P<prob>\d+)%\)$")


def parse_meeting_md(md: str) -> Meeting:
    title_m = TITLE_RE.search(md)
    meeting = Meeting(title=title_m.group(1).strip() if title_m else "")

    for m in META_RE.finditer(md):
        k, v = m.group("key").strip(), m.group("value").strip()
        if k == "Tarih":
            try:
                meeting.date = date.fromisoformat(v)
            except ValueError:
                pass
        elif k == "Süre":
            dm = DURATION_RE.match(v)
            if dm:
                meeting.duration_s = int(dm.group(1)) * 60 + int(dm.group(2))
        elif k == "Dil":
            lm = LANG_RE.match(v)
            if lm:
                meeting.language = lm.group("code")
                meeting.language_probability = int(lm.group("prob")) / 100

    sections = {}
    matches = list(SECTION_RE.finditer(md))
    for i, m in enumerate(matches):
        name = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(md)
        sections[name] = md[start:end].strip()

    if "Aksiyonlar" in sections:
        for line in sections["Aksiyonlar"].splitlines():
            am = ACTION_RE.match(line.strip())
            if am:
                meeting.actions.append(
                    ActionItem(
                        text=am.group("text").strip(),
                        assignee=am.group("who").strip() if am.group("who") else None,
                    )
                )

    if "Kararlar" in sections:
        for line in sections["Kararlar"].splitlines():
            dm = DECISION_RE.match(line.strip())
            if dm:
                meeting.decisions.append(dm.group("text").strip())

    if "Transkript" in sections:
        for line in sections["Transkript"].splitlines():
            sm = SEGMENT_RE.match(line.strip())
            if sm:
                start_s = int(sm.group("sm")) * 60 + int(sm.group("ss"))
                end_s = int(sm.group("em")) * 60 + int(sm.group("es"))
                meeting.segments.append(
                    TranscriptSegment(start_s, end_s, sm.group("text").strip())
                )

    return meeting

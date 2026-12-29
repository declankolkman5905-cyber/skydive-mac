"""Pick the spoken language and build a safe local talk-back command.

Reuses the repo's 99-language catalog (`docs/languages-opensky.json`) when
present, with a compact built-in fallback. Language detection and talk-back
planning are 100% offline with zero paid services or keys.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

FILE_NAME = "language.json"
AUTO = "auto"

_FALLBACK_CATALOG: tuple[tuple[str, str], ...] = (
    ("en", "English"),
    ("es", "Spanish"),
    ("fr", "French"),
    ("de", "German"),
    ("it", "Italian"),
    ("pt", "Portuguese"),
    ("nl", "Dutch"),
    ("ru", "Russian"),
    ("ja", "Japanese"),
    ("ko", "Korean"),
    ("zh", "Chinese"),
    ("ar", "Arabic"),
    ("hi", "Hindi"),
    ("he", "Hebrew"),
    ("el", "Greek"),
    ("th", "Thai"),
    ("sv", "Swedish"),
    ("da", "Danish"),
    ("no", "Norwegian"),
    ("pl", "Polish"),
    ("tr", "Turkish"),
    ("vi", "Vietnamese"),
)

# Default macOS system voices per language code (used only when user passes no voice).
DEFAULT_VOICES: dict[str, str] = {
    "en": "Daniel",
    "es": "Monica",
    "fr": "Thomas",
    "de": "Anna",
    "it": "Alice",
    "pt": "Luciana",
    "nl": "Xander",
    "ru": "Milena",
    "ja": "Kyoko",
    "ko": "Yuna",
    "zh": "Tingting",
    "ar": "Maged",
    "hi": "Lekha",
    "sv": "Alva",
    "pl": "Zosia",
    "tr": "Yelda",
}

# High-signal stopwords for lightweight offline Latin-script detection.
# Compared after accent folding, so "cómo" matches "como".
_STOPWORDS: dict[str, frozenset[str]] = {
    "en": frozenset(
        {
            "the",
            "and",
            "is",
            "are",
            "you",
            "that",
            "for",
            "with",
            "this",
            "what",
            "please",
            "have",
            "to",
            "a",
            "an",
            "it",
            "of",
            "on",
            "in",
            "my",
            "me",
            "do",
            "can",
            "why",
            "who",
            "when",
            "where",
            "how",
            "thanks",
            "thank",
            "hello",
            "hi",
            "hey",
            "about",
            "draft",
            "email",
            "computer",
            "battery",
            "system",
            "turn",
            "research",
            "repeat",
        }
    ),
    "es": frozenset(
        {
            "el",
            "la",
            "los",
            "las",
            "que",
            "por",
            "para",
            "con",
            "una",
            "como",
            "hola",
            "gracias",
            "buenos",
            "buenas",
            "dias",
            "estas",
            "bien",
            "es",
            "de",
            "en",
            "mi",
            "tu",
            "puedes",
            "quiero",
            "cambia",
            "idioma",
            "correo",
            "sistema",
            "bateria",
            "apagar",
            "encender",
            "computadora",
            "repito",
            "repite",
            "investiga",
            "redacta",
        }
    ),
    "fr": frozenset(
        {
            "le",
            "la",
            "les",
            "des",
            "est",
            "pour",
            "avec",
            "vous",
            "une",
            "bonjour",
            "merci",
            "pas",
            "et",
            "de",
            "en",
            "mon",
            "je",
            "tu",
            "peux",
            "changer",
            "langue",
            "ordinateur",
            "batterie",
            "bonsoir",
            "salut",
            "comment",
            "allez",
            "va",
            "repete",
            "recherche",
            "redige",
        }
    ),
    "de": frozenset(
        {
            "der",
            "die",
            "das",
            "und",
            "ist",
            "nicht",
            "mit",
            "ein",
            "eine",
            "bitte",
            "danke",
            "wie",
            "geht",
            "es",
            "dir",
            "ich",
            "du",
            "mein",
            "kannst",
            "sprache",
            "computer",
            "akku",
            "hallo",
            "guten",
            "tag",
            "system",
            "wiederhole",
            "recherchiere",
            "schreibe",
        }
    ),
    "it": frozenset(
        {
            "il",
            "lo",
            "gli",
            "che",
            "per",
            "con",
            "una",
            "sono",
            "ciao",
            "grazie",
            "non",
            "come",
            "bene",
            "computer",
            "batteria",
            "sistema",
            "cambiare",
            "lingua",
            "buongiorno",
            "ripeti",
            "cerca",
            "scrivi",
        }
    ),
    "pt": frozenset(
        {
            "os",
            "as",
            "que",
            "para",
            "com",
            "uma",
            "nao",
            "voce",
            "ola",
            "obrigado",
            "como",
            "muito",
            "bom",
            "dia",
            "correio",
            "sistema",
            "bateria",
            "computador",
            "mudar",
            "idioma",
            "tudo",
            "repete",
            "pesquisa",
            "escreva",
        }
    ),
    "nl": frozenset(
        {
            "het",
            "een",
            "van",
            "voor",
            "met",
            "niet",
            "dat",
            "zijn",
            "hallo",
            "bedankt",
            "hoe",
            "wat",
            "goed",
            "morgen",
            "computer",
            "batterij",
            "systeem",
            "veranderen",
            "taal",
            "alsjeblieft",
            "herhaal",
            "onderzoek",
            "schrijf",
        }
    ),
}

_WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
# Emails and URLs must not look like foreign words (e.g. ".com" as Portuguese "com").
_EMAIL_OR_URL_RE = re.compile(r"(?:https?://\S+|www\.\S+|\S+@\S+\.\S+)", re.I)


def _fold(text: str) -> str:
    """Lowercase and strip accents for stopword matching."""
    norm = unicodedata.normalize("NFKD", text.casefold())
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


class LanguageError(ValueError):
    """Invalid language selection or talk-back request."""


@dataclass(frozen=True)
class Language:
    code: str
    name: str


@dataclass(frozen=True)
class TalkBackPlan:
    text: str
    code: str
    name: str
    voice: str
    rate: int
    command: tuple[str, ...]
    spoken: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "text": self.text,
            "code": self.code,
            "name": self.name,
            "voice": self.voice,
            "rate": self.rate,
            "command": list(self.command),
            "spoken": self.spoken,
        }


def _default_catalog_path() -> Path:
    return Path(__file__).resolve().parents[3] / "docs" / "languages-opensky.json"


def load_catalog(path: str | Path | None = None) -> tuple[Language, ...]:
    """Load the language catalog from JSON, falling back to built-in languages."""
    target = Path(path) if path is not None else _default_catalog_path()
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return tuple(Language(code, name) for code, name in _FALLBACK_CATALOG)
    items: list[Language] = []
    seen: set[str] = set()
    if isinstance(raw, list):
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            code = str(entry.get("code", "")).strip().casefold()
            name = str(entry.get("name", "")).strip()
            if code and name and code not in seen:
                seen.add(code)
                items.append(Language(code, name))
    if not items:
        return tuple(Language(code, name) for code, name in _FALLBACK_CATALOG)
    return tuple(items)


def pick(query: str, catalog: tuple[Language, ...] | None = None) -> Language:
    """Resolve a language by code, name, or 'auto'."""
    clean = " ".join(str(query).strip().split())
    if not clean:
        raise LanguageError("Language cannot be empty.")
    lowered = clean.casefold()
    if lowered in {AUTO, "detect", "detect automatically", "automatic"}:
        return Language(AUTO, "Detect automatically")
    items = catalog if catalog is not None else load_catalog()
    for lang in items:
        if lang.code.casefold() == lowered:
            return lang
    for lang in items:
        if lang.name.casefold() == lowered:
            return lang
    for lang in items:
        if lang.name.casefold().startswith(lowered):
            return lang
    raise LanguageError(f"Unknown language {clean!r}. Use a code like 'en', 'es', 'fr', or 'auto'.")


def detect(text: str) -> str:
    """Detect a language code offline using Unicode scripts and stopwords."""
    sample = str(text or "").strip()
    if not sample:
        return "en"
    # Script checks first (unambiguous non-Latin scripts).
    for ch in sample:
        cp = ord(ch)
        if 0x3040 <= cp <= 0x30FF:
            return "ja"
        if 0xAC00 <= cp <= 0xD7AF:
            return "ko"
        if 0x4E00 <= cp <= 0x9FFF:
            return "zh"
        if 0x0600 <= cp <= 0x06FF:
            return "ar"
        if 0x0590 <= cp <= 0x05FF:
            return "he"
        if 0x0900 <= cp <= 0x097F:
            return "hi"
        if 0x0370 <= cp <= 0x03FF:
            return "el"
        if 0x0E00 <= cp <= 0x0E7F:
            return "th"
        if 0x0400 <= cp <= 0x04FF:
            return "ru"
    scrubbed = _EMAIL_OR_URL_RE.sub(" ", sample)
    words = [_fold(w) for w in _WORD_RE.findall(scrubbed)]
    if not words:
        return "en"
    best_code = "en"
    best_score = 0
    for code, stop in _STOPWORDS.items():
        score = sum(1 for w in words if w in stop)
        if score > best_score:
            best_score = score
            best_code = code
    return best_code


def save(data_dir: str | Path, query: str, *, catalog: tuple[Language, ...] | None = None) -> Language:
    """Persist the chosen language in `<data_dir>/language.json`."""
    lang = pick(query, catalog=catalog)
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    payload = {"code": lang.code, "name": lang.name}
    (folder / FILE_NAME).write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return lang


def current(data_dir: str | Path, *, catalog: tuple[Language, ...] | None = None) -> Language:
    """Return the saved language, defaulting to auto-detect."""
    path = Path(data_dir) / FILE_NAME
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        code = str(raw.get("code", AUTO))
        return pick(code, catalog=catalog)
    except (OSError, ValueError, LanguageError):
        return Language(AUTO, "Detect automatically")


def voice_for(code: str, override: str = "") -> str:
    clean_override = " ".join(override.strip().split())
    if clean_override:
        return clean_override
    return DEFAULT_VOICES.get(code.casefold(), DEFAULT_VOICES["en"])


def talk_back(
    text: str,
    *,
    lang: str = AUTO,
    voice: str = "",
    rate: int = 180,
    speak: bool = False,
    catalog: tuple[Language, ...] | None = None,
    runner: Callable[..., object] | None = None,
) -> TalkBackPlan:
    """Build (and optionally speak) a local talk-back reply.

    When `speak=False` (default), returns the planned command without running
    anything. When `speak=True`, executes macOS `say` (no network call).
    """
    clean_text = " ".join(str(text or "").strip().split())
    if not clean_text:
        raise LanguageError("Talk-back text cannot be empty.")
    if rate < 80 or rate > 360:
        raise LanguageError("Speech rate must be between 80 and 360 words per minute.")
    items = catalog if catalog is not None else load_catalog()
    chosen = pick(lang, catalog=items)
    resolved_code = detect(clean_text) if chosen.code == AUTO else chosen.code
    resolved_lang = pick(resolved_code, catalog=items) if resolved_code != chosen.code else chosen
    chosen_voice = voice_for(resolved_lang.code, override=voice)
    cmd = ("say", "-v", chosen_voice, "-r", str(rate), clean_text)
    spoken = False
    if speak:
        if runner is not None:
            runner(list(cmd), check=False)
            spoken = True
        elif sys.platform == "darwin":
            subprocess.run(list(cmd), check=False)
            spoken = True
    return TalkBackPlan(
        text=clean_text,
        code=resolved_lang.code,
        name=resolved_lang.name,
        voice=chosen_voice,
        rate=rate,
        command=cmd,
        spoken=spoken,
    )

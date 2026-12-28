"""Natural, hands-free conversation engine for local extras.

Ties together wake word, a short follow-up listening window (so you do not
have to repeat the wake word on every turn), automatic language detection,
multi-turn context memory, natural spoken phrasing, clarifying questions when
a request is incomplete, and safe action routing.

Hands-free local commands stay offline; explicit web search or recommendation
requests use the free keyless HTTPS search in websearch.py. No paid APIs, keys,
or cloud SDKs.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import comms, diagnostics, language, research, smarthome, voice, wakeword, websearch
from .conversation_i18n import (
    BASE as _T_BASE,
    T as _T,
    diag_reply as _diag_reply,
    lang_name as _lang_name,
    render as _render,
)

HISTORY_FILE = "conversation.json"
MAX_TURNS = 20

# ---------------------------------------------------------------------------
# Intent patterns
# ---------------------------------------------------------------------------
_STOP_RE = re.compile(
    r"^(?:stop|cancel|never ?mind|quiet|hush|shut up|forget it|that'?s all|basta|para|arr[eê]te|\u0430\u0440\u0440\u0435\u0442)\b",
    re.I,
)
_REPEAT_RE = re.compile(
    r"^(?:repeat(?: that)?|say that again|what did you say|come again|again please|repite(?: eso)?|r[eé]p[eè]te|wiederhole|ripeti|repete|herhaal)\b",
    re.I,
)
_SWITCH_LANG_RE = re.compile(
    r"^(?:switch|change|set)(?: the)? language(?: to)?\s+([A-Za-zÀ-ÿ\-]+)|^(?:cambia|change|passe|wechsle|passa|mude|schakel)\b.*?\b(?:a|al|au|zu|all'|para|naar)\s+([A-Za-zÀ-ÿ\-]+)\s*\.?$",
    re.I,
)
_SPEAK_IN_LANG_RE = re.compile(
    r"^(?:say|repeat) (?:that|it) in\s+([A-Za-zÀ-ÿ\-]+)|^di(?:'| )?(?:lo|quello) in\s+([A-Za-zÀ-ÿ\-]+)|^dis(?:-le| le) en\s+([A-Za-zÀ-ÿ\-]+)|^sag (?:das )?auf\s+([A-Za-zÀ-ÿ\-]+)|^dilo in\s+([A-Za-zÀ-ÿ\-]+)|^diga (?:isso )?em\s+([A-Za-zÀ-ÿ\-]+)",
    re.I,
)
_DIAG_RE = re.compile(
    r"(?:how'?s|how is|check)(?: my)? (?:computer|mac|system|battery|disk|memory|ram|health)"
    r"|system status|diagnostics|^battery\??$|^status\??$|^health\??$|^disk\??$"
    r"|c[oó]mo est[aá](?: mi)? (?:computadora|ordenador|sistema|bater[ií]a)"
    r"|comment va (?:mon|le) (?:ordinateur|syst[eè]me)|(?:état|etat) du syst[eè]me|batterie \??$"
    r"|wie geht(?:'s| es)? (?:meinem )?(?:computer|system|akku)|systemstatus|akku \??$"
    r"|come (?:va|sta) (?:il )?(?:computer|sistema)|stato del sistema|batteria \??$"
    r"|como (?:est[aá]) (?:o )?(?:computador|sistema)|status do sistema|bateria \??$",
    re.I,
)
_HOME_RE = re.compile(
    r"^(?:turn (?:on|off)|toggle|run|activate|dim|brighten|switch (?:on|off)|encender|apagar|allumer|[eé]teindre|einschalten|ausschalten|accendi|spegni|ligar|desligar|inschakelen|uitschakelen)\s+(?:the\s+|my\s+|el\s+|la\s+|le\s+|les\s+|den\s+|die\s+|das\s+|il\s+|lo\s+|la\s+|o\s+|a\s+|de\s+|het\s+)?(.+)",
    re.I,
)
_HOME_AGAIN_RE = re.compile(
    r"^(?:do (?:it|that) again|run (?:it|that) again|same again|hazlo otra vez|refais-le|nochmal|fallo di nuovo|fa[zç]a de novo|nog eens)\b",
    re.I,
)
_DRAFT_FULL_RE = re.compile(
    r"^(?:draft|write|compose|redacta|r[eé]dige|entwirf|schreibe|scrivi|escreva|schrijf)\s+(?:an?\s+)?(?:e-?mail|correo|mail|e-mail)\s+(?:to|a|an|à|au|para|aan)\s+(\S+)\s+(?:about|subject|regarding|sobre|sujet|betreff|oggetto|assunto|onderwerp)\s+([^:;,]+?)(?:\s*[:;,]\s*(.*))?$",
    re.I,
)
_DRAFT_TO_ABOUT_RE = re.compile(
    r"^(?:draft|write|compose|redacta|r[eé]dige|entwirf|schreibe|scrivi|escreva|schrijf)\s+(?:an?\s+)?(?:e-?mail|correo|mail|e-mail)\s+(?:to|a|an|à|au|para|aan)\s+(\S+)(?:\s+(?:about|subject|regarding|sobre|sujet|betreff|oggetto|assunto|onderwerp))?\s*[:;,]?\s*$",
    re.I,
)
_DRAFT_START_RE = re.compile(
    r"^(?:draft|write|compose|redacta|r[eé]dige|entwirf|schreibe|scrivi|escreva|schrijf)\s+(?:an?\s+)?(?:e-?mail|correo|mail|e-mail)(?:\s+(?:about|sobre|sujet|betreff|oggetto|assunto|onderwerp)\s+(.+))?\s*[:;,]?\s*$",
    re.I,
)
_RESEARCH_RE = re.compile(
    r"^(?:research|dossier on|brief me on|compile notes on|look into|investiga(?: sobre)?|recherche(?: sur)?|recherchiere(?: zu)?|cerca(?: su)?|pesquise(?: sobre)?|onderzoek(?: naar)?)\s+(.+)",
    re.I,
)
_RESEARCH_EMPTY_RE = re.compile(
    r"^(?:research|look into|do research|investiga|recherche|recherchiere|cerca|pesquise|onderzoek)\s*[:;,]?\s*$",
    re.I,
)
_GREETING_RE = re.compile(
    r"^(?:hi|hello|hey|yo|good (?:morning|afternoon|evening)|what'?s up|whats up|how are you(?: doing)?|how'?s it going|hola|buenos d[ií]as|buenas tardes|qu[eé] tal|bonjour|bonsoir|salut|comment [çc]a va|hallo|guten (?:morgen|tag|abend)|wie geht'?s(?: dir)?|ciao|buongiorno|buonasera|come stai|ol[aá]|bom dia|boa tarde|tudo bem|goedemorgen|goedemiddag|hoe gaat het)"
    r"(?:[\s,!.]*(?:¿)?(?:c[oó]mo est[aá]s|qu[eé] tal|how are you(?: doing)?|how'?s it going|comment [çc]a va|wie geht'?s(?: dir)?|come stai|tudo bem|hoe gaat het))?[\s!,.?¿¡]*$",
    re.I,
)
_THANKS_RE = re.compile(
    r"^(?:thanks|thank you|cheers|appreciate it|nice one|gracias|merci(?: beaucoup)?|danke(?: sch[oö]n)?|grazie(?: mille)?|obrigad[oa]|bedankt)[\s!,.?]*$",
    re.I,
)
_CAPS_RE = re.compile(
    r"^(?:what can you do|what do you do|help(?: me)?|capabilities|commands|qu[eé] puedes hacer|que peux-tu faire|was kannst du(?: tun)?|cosa sai fare|o que voc[eê] pode fazer|wat kun je doen)[\s!,.?]*$",
    re.I,
)
_CONFIRM_RE = re.compile(
    r"^(?:confirm|yes|yeah|yea|yep|yup|do it|run it|go ahead|ok(?:ay)?|sure|correct|affirmative|s[ií]|sí|oui|vas-y|ja|bestätigen|okay|va bene|sim|jo|bevestigen|yes please|please do)\b",
    re.I,
)
_CANCEL_RE = re.compile(r"^(?:no|nope|nah|don'?t|do not|negative|cancel|abort|non|nein|n[aã]o|nee)\b", re.I)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_MD_NOISE_RE = re.compile(r"[`*_#>~]+")
_NORM_RE = re.compile(r"[^\w\s]", re.UNICODE)
_LEAD_NOISE_RE = re.compile(r"^[\W_]+", re.UNICODE)


def _web_request(command: str) -> voice.Request | None:
    """The web search or recommendation request in `command`, if any."""
    request = voice.match(command)
    return request if request is not None and request.kind in ("websearch", "recommend") else None


@dataclass
class Turn:
    role: str  # user | assistant
    text: str
    lang: str
    timestamp: float

    def as_dict(self) -> dict[str, object]:
        return {
            "role": self.role,
            "text": self.text,
            "lang": self.lang,
            "timestamp": self.timestamp,
        }


@dataclass
class ConversationMemory:
    turns: list[Turn] = field(default_factory=list)
    last_reply: str = ""
    last_reply_key: str = ""
    last_reply_args: dict[str, str] = field(default_factory=dict)
    last_lang: str = "en"
    last_intent: str = ""
    last_home_alias: str = ""
    last_topic: str = ""
    last_person: str = ""
    last_interaction_at: float | None = None
    pending: str = ""
    pending_data: dict[str, str] = field(default_factory=dict)
    last_wake_text: str = ""
    last_wake_at: float | None = None

    def record(self, role: str, text: str, lang: str, now: float) -> None:
        clean = " ".join(str(text or "").strip().split())
        if not clean:
            return
        self.turns.append(Turn(role=role, text=clean, lang=lang, timestamp=now))
        if len(self.turns) > MAX_TURNS:
            self.turns = self.turns[-MAX_TURNS:]
        if role == "assistant":
            self.last_reply = clean
        self.last_lang = lang
        self.last_interaction_at = now

    def clear_pending(self) -> None:
        self.pending = ""
        self.pending_data = {}

    def in_followup_window(self, now: float, window_seconds: float) -> bool:
        if self.last_interaction_at is None or window_seconds <= 0:
            return False
        return (now - self.last_interaction_at) <= window_seconds

    def save(self, data_dir: str | Path) -> Path:
        folder = Path(data_dir)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / HISTORY_FILE
        payload = {
            "turns": [t.as_dict() for t in self.turns[-MAX_TURNS:]],
            "last_reply": self.last_reply,
            "last_reply_key": self.last_reply_key,
            "last_reply_args": self.last_reply_args,
            "last_lang": self.last_lang,
            "last_intent": self.last_intent,
            "last_home_alias": self.last_home_alias,
            "last_topic": self.last_topic,
            "last_person": self.last_person,
            "last_interaction_at": self.last_interaction_at,
            "pending": self.pending,
            "pending_data": self.pending_data,
            "last_wake_text": self.last_wake_text,
            "last_wake_at": self.last_wake_at,
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
        return path

    @classmethod
    def load(cls, data_dir: str | Path) -> ConversationMemory:
        path = Path(data_dir) / HISTORY_FILE
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        if not isinstance(raw, dict):
            return cls()

        def _str_map(value: object) -> dict[str, str]:
            if not isinstance(value, dict):
                return {}
            return {str(k): str(v) for k, v in value.items() if isinstance(k, str) and v is not None}

        turns: list[Turn] = []
        for item in raw.get("turns", [])[-MAX_TURNS:]:
            if isinstance(item, dict) and "text" in item:
                turns.append(
                    Turn(
                        role=str(item.get("role", "user")),
                        text=str(item.get("text", "")),
                        lang=str(item.get("lang", "en")),
                        timestamp=float(item.get("timestamp", 0.0)),
                    )
                )
        last_at = raw.get("last_interaction_at")
        last_wake_at = raw.get("last_wake_at")
        return cls(
            turns=turns,
            last_reply=str(raw.get("last_reply", "")),
            last_reply_key=str(raw.get("last_reply_key", "")),
            last_reply_args=_str_map(raw.get("last_reply_args")),
            last_lang=str(raw.get("last_lang", "en")),
            last_intent=str(raw.get("last_intent", "")),
            last_home_alias=str(raw.get("last_home_alias", "")),
            last_topic=str(raw.get("last_topic", "")),
            last_person=str(raw.get("last_person", "")),
            last_interaction_at=float(last_at) if last_at is not None else None,
            pending=str(raw.get("pending", "")),
            pending_data=_str_map(raw.get("pending_data")),
            last_wake_text=str(raw.get("last_wake_text", "")),
            last_wake_at=float(last_wake_at) if last_wake_at is not None else None,
        )


def humanize_for_speech(text: str, *, max_chars: int = 320) -> str:
    """Convert raw text/markdown into a calm, natural spoken sentence."""
    cleaned = _MD_LINK_RE.sub(r"\1", str(text or ""))
    cleaned = _MD_NOISE_RE.sub("", cleaned)
    cleaned = " ".join(cleaned.strip().split())
    if len(cleaned) <= max_chars:
        return cleaned
    clipped = cleaned[:max_chars].rsplit(" ", 1)[0].rstrip((",", ";", ":"))
    return clipped + "."


def _norm_key(text: str) -> str:
    return " ".join(_NORM_RE.sub(" ", str(text or "").casefold()).split())


def _diag_args(report: object) -> dict[str, str]:
    """Collect plain numeric status fields (re-renderable in any reply language)."""
    alerts = tuple(getattr(report, "alerts", ()) or ())
    snap = getattr(report, "snapshot", None)
    args: dict[str, str] = {"alerts": " ".join(str(a) for a in alerts) if alerts else ""}
    if snap is not None:
        args["disk_gb"] = f"{float(getattr(snap, 'disk_free_gb', 0.0)):.0f}"
        mem = getattr(snap, "memory_free_percent", None)
        if mem is not None:
            args["mem"] = f"{float(mem):.0f}"
        load = getattr(snap, "load_1m", None)
        if load is not None:
            args["load"] = f"{float(load):.2f}"
        battery = getattr(snap, "battery_percent", None)
        if battery is not None:
            args["battery"] = str(int(battery))
            args["charging"] = "1" if getattr(snap, "charging", None) else "0"
    return args


@dataclass(frozen=True)
class TurnResult:
    heard: str
    reply: str
    lang: str
    intent: str
    woke: bool
    followup_open: bool
    executed: bool
    talkback: dict[str, object] | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "heard": self.heard,
            "reply": self.reply,
            "lang": self.lang,
            "intent": self.intent,
            "woke": self.woke,
            "followup_open": self.followup_open,
            "executed": self.executed,
            "talkback": self.talkback,
        }


class HandsFreeSession:
    """Coordinates one natural, hands-free conversation turn at a time."""

    def __init__(
        self,
        data_dir: str | Path,
        *,
        followup_seconds: float = 12.0,
        memory: ConversationMemory | None = None,
    ) -> None:
        self.data_dir = Path(data_dir)
        self.followup_seconds = max(0.0, float(followup_seconds))
        self.memory = memory if memory is not None else ConversationMemory.load(self.data_dir)
        wake_cfg = wakeword.load_config(self.data_dir)
        self.wake_phrases = wake_cfg.phrases
        self.cooldown_seconds = float(getattr(wake_cfg, "cooldown_seconds", 2.0))
        self.cooldown = wakeword.Cooldown(seconds=self.cooldown_seconds)

    # -- public entry point -------------------------------------------------
    def handle(
        self,
        transcript: str,
        *,
        require_wake: bool = True,
        speak: bool = False,
        confirm_risky: bool = False,
        now: float | None = None,
        runner: Callable[..., object] | None = None,
    ) -> TurnResult:
        t = time.monotonic() if now is None else float(now)
        raw = " ".join(str(transcript or "").strip().split())
        if not raw:
            return TurnResult("", "", self.memory.last_lang, "empty", False, False, False)

        in_followup = self.memory.in_followup_window(t, self.followup_seconds)
        woke = not require_wake
        command_text = raw
        hit = wakeword.match(raw, phrases=self.wake_phrases)
        if hit is not None:
            command_text = " ".join(hit.command.split())
            # Cooldown only dedupes the *same* wake utterance repeated within the
            # window (mic echo / double trigger). Distinct commands pass instantly.
            key = _norm_key(command_text or raw)
            last_at = self.memory.last_wake_at
            duplicate = (
                last_at is not None
                and self.memory.last_wake_text == key
                and 0.0 <= (t - last_at) < self.cooldown_seconds
            )
            if duplicate:
                return TurnResult(raw, "", self.memory.last_lang, "cooldown", False, in_followup, False)
            self.memory.last_wake_text = key
            self.memory.last_wake_at = t
            woke = True
        elif require_wake and not in_followup:
            return TurnResult(raw, "", self.memory.last_lang, "ignored", False, False, False)
        elif require_wake and in_followup:
            woke = True

        saved_lang = language.current(self.data_dir)
        lang_code = language.detect(command_text or raw) if saved_lang.code == language.AUTO else saved_lang.code
        if lang_code not in _T:
            lang_code = _T_BASE.get(lang_code, "en")  # replies only exist for the 7 templates

        if not command_text:
            reply = _render(lang_code, "listening")
            return self._finish(
                raw, reply, lang_code, "listening", "listening", {}, woke, True, False, speak, runner, t
            )

        command = command_text.strip()
        # Strip leading punctuation/emoji so "¿qué puedes hacer?" / "🔥 hello" still match.
        match_cmd = _LEAD_NOISE_RE.sub("", command) or command
        self.memory.record("user", command, lang_code, t)

        # 1) Stop / cancel conversation ------------------------------------
        if _STOP_RE.match(match_cmd):
            self.memory.clear_pending()
            reply = _render(lang_code, "stop")
            self.memory.last_interaction_at = None
            return self._finish(
                raw, reply, lang_code, "stop", "stop", {}, woke, False, False, speak, runner, t, keep_window=False
            )

        # 2) Repeat the last reply -----------------------------------------
        if _REPEAT_RE.match(match_cmd):
            if self.memory.last_reply:
                return self._finish(
                    raw,
                    self.memory.last_reply,
                    self.memory.last_lang,
                    "repeat",
                    self.memory.last_reply_key,
                    dict(self.memory.last_reply_args),
                    woke,
                    True,
                    False,
                    speak,
                    runner,
                    t,
                )
            reply = _render(lang_code, "nothing_to_repeat")
            return self._finish(
                raw, reply, lang_code, "repeat", "nothing_to_repeat", {}, woke, True, False, speak, runner, t
            )

        # 3) Say that in <language> / switch language ----------------------
        if found := _SPEAK_IN_LANG_RE.fullmatch(match_cmd):
            target_name = next((g for g in found.groups() if g), "")
            return self._speak_last_in(raw, target_name, lang_code, woke, speak, runner, t)

        if found := _SWITCH_LANG_RE.fullmatch(match_cmd):
            target_name = next((g for g in found.groups() if g), "")
            return self._switch_language(raw, target_name, lang_code, woke, speak, runner, t)

        # 4) Pending clarification flows -----------------------------------
        if self.memory.pending:
            if self.memory.pending == "home_confirm":
                if _CONFIRM_RE.match(match_cmd):
                    alias = self.memory.last_home_alias
                    self.memory.clear_pending()
                    if alias:
                        return self._run_home(raw, alias, lang_code, woke, True, speak, runner, t)
                elif _CANCEL_RE.match(match_cmd):
                    self.memory.clear_pending()
                    reply = _render(lang_code, "confirm_no")
                    return self._finish(
                        raw, reply, lang_code, "cancel", "confirm_no", {}, woke, True, False, speak, runner, t
                    )
                else:
                    # Unrelated speech: the confirmation request lapses.
                    self.memory.clear_pending()
            elif self._is_explicit_command(match_cmd):
                # User changed topic mid-question: drop the stale pending prompt.
                self.memory.clear_pending()
            elif _CANCEL_RE.match(match_cmd):
                self.memory.clear_pending()
                reply = _render(lang_code, "confirm_no")
                return self._finish(
                    raw, reply, lang_code, "cancel", "confirm_no", {}, woke, True, False, speak, runner, t
                )
            else:
                return self._consume_pending(raw, command, lang_code, woke, confirm_risky, speak, runner, t)

        # 5) System diagnostics --------------------------------------------
        if _DIAG_RE.search(match_cmd) and _web_request(match_cmd) is None:
            self.memory.clear_pending()
            report = diagnostics.evaluate(diagnostics.collect())
            args = _diag_args(report)
            key = "diag_alert" if args.get("alerts") else "diag_ok"
            reply = _diag_reply(lang_code, args)
            return self._finish(raw, reply, lang_code, "diag", key, args, woke, True, True, speak, runner, t)

        # 6) Smart home ----------------------------------------------------
        if _HOME_AGAIN_RE.match(match_cmd) and self.memory.last_home_alias:
            self.memory.clear_pending()
            return self._run_home(raw, self.memory.last_home_alias, lang_code, woke, confirm_risky, speak, runner, t)

        if found := _HOME_RE.match(match_cmd):
            candidate = found.group(1).strip(" .!?")
            aliases = {a.alias: a for a in smarthome.list_actions(self.data_dir)}
            lowered = candidate.casefold()
            matched_alias = next(
                (k for k in sorted(aliases, key=len, reverse=True) if k.casefold() in lowered),
                None,
            )
            if matched_alias:
                self.memory.clear_pending()
                return self._run_home(raw, matched_alias, lang_code, woke, confirm_risky, speak, runner, t)
            self.memory.clear_pending()
            reply = _render(lang_code, "home_unknown", alias=candidate)
            return self._finish(
                raw,
                reply,
                lang_code,
                "home_unknown",
                "home_unknown",
                {"alias": candidate},
                woke,
                True,
                False,
                speak,
                runner,
                t,
            )

        # 7) Email drafting ------------------------------------------------
        if found := _DRAFT_FULL_RE.match(match_cmd):
            self.memory.clear_pending()
            to_addr = found.group(1).strip(" .,;:")
            subject = found.group(2).strip(" .,;:")
            body = (found.group(3) or "").strip() or f"Quick note regarding {subject}."
            return self._draft_email(raw, to_addr, subject, body, lang_code, woke, speak, runner, t)

        if found := _DRAFT_TO_ABOUT_RE.match(match_cmd):
            self.memory.clear_pending()
            to_addr = found.group(1).strip(" .,;:")
            return self._start_email(raw, to_addr, "", lang_code, woke, speak, runner, t)

        if found := _DRAFT_START_RE.match(match_cmd):
            self.memory.clear_pending()
            subject = (found.group(1) or "").strip(" .,;:")
            return self._start_email(raw, "", subject, lang_code, woke, speak, runner, t)

        # 8) Research ------------------------------------------------------
        if _RESEARCH_EMPTY_RE.match(match_cmd):
            self.memory.clear_pending()
            self.memory.pending = "research_topic"
            reply = _render(lang_code, "ask_research_topic")
            return self._finish(
                raw, reply, lang_code, "research", "ask_research_topic", {}, woke, True, False, speak, runner, t
            )

        if found := _RESEARCH_RE.match(match_cmd):
            self.memory.clear_pending()
            topic = found.group(1).strip(" .!?")
            if not topic:
                self.memory.pending = "research_topic"
                reply = _render(lang_code, "ask_research_topic")
                return self._finish(
                    raw, reply, lang_code, "research", "ask_research_topic", {}, woke, True, False, speak, runner, t
                )
            return self._do_research(raw, topic, command, lang_code, woke, speak, runner, t)

        # 9) Free web search and recommendations ----------------------------
        if (request := _web_request(match_cmd)) is not None:
            self.memory.clear_pending()
            kind = "recommend" if request.kind == "recommend" else "search"
            reply = websearch.spoken_answer(request.query, kind=kind, search_fn=websearch.search)
            self.memory.last_topic = request.query
            return self._finish(raw, reply, lang_code, request.kind, "", {}, woke, True, True, speak, runner, t)

        # 10) Smalltalk ----------------------------------------------------
        if _GREETING_RE.fullmatch(match_cmd):
            reply = _render(lang_code, "greeting")
            return self._finish(raw, reply, lang_code, "greeting", "greeting", {}, woke, True, False, speak, runner, t)

        if _THANKS_RE.fullmatch(match_cmd):
            reply = _render(lang_code, "thanks")
            return self._finish(raw, reply, lang_code, "thanks", "thanks", {}, woke, True, False, speak, runner, t)

        if _CAPS_RE.fullmatch(match_cmd):
            reply = _render(lang_code, "capabilities")
            return self._finish(
                raw, reply, lang_code, "capabilities", "capabilities", {}, woke, True, False, speak, runner, t
            )

        # 11) Fallback chat ------------------------------------------------
        clean_cmd = command if len(command) <= 80 else command[:77].rstrip() + "..."
        self.memory.last_topic = command[:80]
        reply = _render(lang_code, "chat", text=clean_cmd)
        return self._finish(
            raw, reply, lang_code, "chat", "chat", {"text": clean_cmd}, woke, True, False, speak, runner, t
        )

    # -- helpers ------------------------------------------------------------
    def _is_explicit_command(self, command: str) -> bool:
        return bool(
            _DIAG_RE.search(command)
            or _DRAFT_FULL_RE.match(command)
            or _DRAFT_START_RE.match(command)
            or _DRAFT_TO_ABOUT_RE.match(command)
            or _RESEARCH_RE.match(command)
            or _SWITCH_LANG_RE.match(command)
            or _SPEAK_IN_LANG_RE.match(command)
            or _HOME_RE.match(command)
            or _GREETING_RE.fullmatch(command)
            or _CAPS_RE.fullmatch(command)
            or _web_request(command) is not None
        )

    def _speak_last_in(
        self,
        raw: str,
        target_name: str,
        lang_code: str,
        woke: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        try:
            picked = language.pick(target_name)
        except language.LanguageError:
            reply = _render(lang_code, "unknown_lang", target=target_name)
            return self._finish(
                raw,
                reply,
                lang_code,
                "error",
                "unknown_lang",
                {"target": target_name},
                woke,
                True,
                False,
                speak,
                runner,
                t,
            )
        target = picked.code if picked.code in _T else _T_BASE.get(picked.code, "en")
        key = self.memory.last_reply_key
        args = dict(self.memory.last_reply_args)
        if key in ("diag_ok", "diag_alert"):
            reply = _diag_reply(target, args)
            return self._finish(raw, reply, target, "repeat_lang", key, args, woke, True, False, speak, runner, t)
        if key == "switched":
            reply = _render(target, "switched", language=_lang_name(args.get("language_code", target), target))
            return self._finish(raw, reply, target, "repeat_lang", key, args, woke, True, False, speak, runner, t)
        if key:
            reply = _render(target, key, **args)
            return self._finish(raw, reply, target, "repeat_lang", key, args, woke, True, False, speak, runner, t)
        if self.memory.last_reply and self.memory.last_lang == target:
            return self._finish(
                raw, self.memory.last_reply, target, "repeat_lang", "", {}, woke, True, False, speak, runner, t
            )
        if not self.memory.last_reply:
            reply = _render(target, "nothing_to_repeat")
            return self._finish(
                raw, reply, target, "repeat_lang", "nothing_to_repeat", {}, woke, True, False, speak, runner, t
            )
        reply = _render(target, "repeat_in_lang")
        return self._finish(
            raw, reply, target, "repeat_lang", "repeat_in_lang", {}, woke, True, False, speak, runner, t
        )

    def _switch_language(
        self,
        raw: str,
        target_name: str,
        lang_code: str,
        woke: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        try:
            picked = language.save(self.data_dir, target_name)
        except language.LanguageError:
            reply = _render(lang_code, "unknown_lang", target=target_name)
            return self._finish(
                raw,
                reply,
                lang_code,
                "error",
                "unknown_lang",
                {"target": target_name},
                woke,
                True,
                False,
                speak,
                runner,
                t,
            )
        new_code = (
            picked.code
            if picked.code == language.AUTO
            else (picked.code if picked.code in _T else _T_BASE.get(picked.code, "en"))
        )
        reply_lang = lang_code if picked.code == language.AUTO else new_code
        reply = _render(reply_lang, "switched", language=_lang_name(picked.code, reply_lang))
        return self._finish(
            raw,
            reply,
            reply_lang,
            "language_switch",
            "switched",
            {"language_code": picked.code},
            woke,
            True,
            True,
            speak,
            runner,
            t,
        )

    def _start_email(
        self,
        raw: str,
        to_addr: str,
        subject: str,
        lang_code: str,
        woke: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        self.memory.pending_data = {"to": to_addr, "subject": subject}
        if not to_addr:
            self.memory.pending = "email_to"
            reply = _render(lang_code, "ask_email_to")
            key = "ask_email_to"
        elif not subject:
            self.memory.pending = "email_subject"
            reply = _render(lang_code, "ask_email_subject")
            key = "ask_email_subject"
        else:
            self.memory.pending = "email_body"
            reply = _render(lang_code, "ask_email_body")
            key = "ask_email_body"
        return self._finish(raw, reply, lang_code, "draft_email", key, {}, woke, True, False, speak, runner, t)

    def _consume_pending(
        self,
        raw: str,
        command: str,
        lang_code: str,
        woke: bool,
        confirm_risky: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        data = self.memory.pending_data
        kind = self.memory.pending
        if kind == "email_to":
            addr = command.strip(" .,;:")
            if not _EMAIL_RE.match(addr):
                reply = _render(lang_code, "email_bad", addr=addr)
                return self._finish(
                    raw, reply, lang_code, "error", "email_bad", {"addr": addr}, woke, True, False, speak, runner, t
                )
            data["to"] = addr
            self.memory.pending = "email_subject"
            reply = _render(lang_code, "ask_email_subject")
            return self._finish(
                raw, reply, lang_code, "draft_email", "ask_email_subject", {}, woke, True, False, speak, runner, t
            )
        if kind == "email_subject":
            data["subject"] = command.strip(" .,;:")
            self.memory.pending = "email_body"
            reply = _render(lang_code, "ask_email_body")
            return self._finish(
                raw, reply, lang_code, "draft_email", "ask_email_body", {}, woke, True, False, speak, runner, t
            )
        if kind == "email_body":
            self.memory.clear_pending()
            return self._draft_email(
                raw, data.get("to", ""), data.get("subject", ""), command, lang_code, woke, speak, runner, t
            )
        if kind == "research_topic":
            self.memory.clear_pending()
            topic = command.strip(" .!?")
            return self._do_research(raw, topic, command, lang_code, woke, speak, runner, t)
        if kind == "lang_target":
            self.memory.clear_pending()
            return self._switch_language(raw, command.strip(" .!?"), lang_code, woke, speak, runner, t)
        self.memory.clear_pending()
        reply = _render(lang_code, "huh")
        return self._finish(raw, reply, lang_code, "chat", "huh", {}, woke, True, False, speak, runner, t)

    def _draft_email(
        self,
        raw: str,
        to_addr: str,
        subject: str,
        body: str,
        lang_code: str,
        woke: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        try:
            res = comms.draft_email(to_addr, subject, body, data_dir=self.data_dir)
        except comms.CommsError as exc:
            reply = _render(lang_code, "email_bad", addr=to_addr) if not _EMAIL_RE.match(to_addr) else str(exc)
            return self._finish(
                raw, reply, lang_code, "error", "email_bad", {"addr": to_addr}, woke, True, False, speak, runner, t
            )
        self.memory.last_person = to_addr
        self.memory.last_topic = subject
        self.memory.clear_pending()
        summary = " ".join(str(getattr(res, "summary", "Saved draft")).split())
        reply = _render(lang_code, "email_saved", to=to_addr, subject=subject)
        if summary and summary.rstrip(".") not in reply:
            reply = f"{reply} {summary}"
        return self._finish(
            raw,
            reply,
            lang_code,
            "draft_email",
            "email_saved",
            {"to": to_addr, "subject": subject},
            woke,
            True,
            True,
            speak,
            runner,
            t,
        )

    def _do_research(
        self,
        raw: str,
        topic: str,
        command: str,
        lang_code: str,
        woke: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        self.memory.last_topic = topic
        dossier = research.build_dossier(
            topic,
            [research.Source(title="Voice request", content=command, origin="conversation")],
            data_dir=self.data_dir,
        )
        self.memory.clear_pending()
        reply = _render(lang_code, "research_started", topic=dossier.topic)
        return self._finish(
            raw,
            reply,
            lang_code,
            "research",
            "research_started",
            {"topic": str(dossier.topic)},
            woke,
            True,
            True,
            speak,
            runner,
            t,
        )

    def _run_home(
        self,
        raw: str,
        alias: str,
        lang_code: str,
        woke: bool,
        confirm_risky: bool,
        speak: bool,
        runner: Callable[..., object] | None,
        t: float,
    ) -> TurnResult:
        res = smarthome.run_action(self.data_dir, alias, confirm=confirm_risky, runner=runner)
        self.memory.last_home_alias = alias
        if res.get("executed"):
            self.memory.clear_pending()
            reply = _render(lang_code, "home_done", alias=alias)
            return self._finish(
                raw, reply, lang_code, "home", "home_done", {"alias": alias}, woke, True, True, speak, runner, t
            )
        self.memory.pending = "home_confirm"
        reply = _render(lang_code, "home_pending", alias=alias)
        return self._finish(
            raw, reply, lang_code, "home", "home_pending", {"alias": alias}, woke, True, False, speak, runner, t
        )

    def _finish(
        self,
        heard: str,
        reply: str,
        lang_code: str,
        intent: str,
        reply_key: str = "",
        reply_args: dict[str, str] | None = None,
        woke: bool = False,
        followup_open: bool = True,
        executed: bool = False,
        speak: bool = False,
        runner: Callable[..., object] | None = None,
        t: float = 0.0,
        *,
        keep_window: bool = True,
    ) -> TurnResult:
        spoken_text = humanize_for_speech(reply)
        reply_lang = lang_code if lang_code in _T else _T_BASE.get(lang_code, "en")
        self.memory.last_intent = intent
        self.memory.last_reply_key = reply_key
        self.memory.last_reply_args = {str(k): str(v) for k, v in (reply_args or {}).items()}
        if keep_window:
            self.memory.record("assistant", spoken_text, reply_lang, t)
        else:
            self.memory.last_reply = spoken_text
        self.memory.save(self.data_dir)
        plan = language.talk_back(spoken_text, lang=reply_lang, speak=speak, runner=runner)
        return TurnResult(
            heard=heard,
            reply=spoken_text,
            lang=plan.code,
            intent=intent,
            woke=woke,
            followup_open=followup_open,
            executed=executed,
            talkback=plan.as_dict(),
        )

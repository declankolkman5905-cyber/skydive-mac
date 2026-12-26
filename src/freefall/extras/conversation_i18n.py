"""Localized reply templates and language packs for the conversation engine.

Kept separate from `conversation.py` so the core routing logic stays small and
easy to review. Seven reply languages (en/es/fr/de/it/pt/nl); any other code
maps to the closest reply language via `BASE`.

100% local and offline.
"""

from __future__ import annotations

from . import language

# ---------------------------------------------------------------------------
# Localized reply templates (en/es/fr/de/it/pt/nl; anything else falls back to en)
# ---------------------------------------------------------------------------
_T: dict[str, dict[str, str]] = {
    "en": {
        "ack": "Got it.",
        "listening": "Yes? Listening in {language}.",
        "stop": "All right, stepping back.",
        "nothing_to_repeat": "I haven't said anything yet.",
        "switched": "{ack} Switching to {language}.",
        "unknown_lang": "I don't recognize the language {target}.",
        "diag_ok": "{ack} All systems nominal: {details}",
        "diag_alert": "{ack} Heads up: {alerts} Full status: {details}",
        "home_done": "{ack} Ran {alias}.",
        "home_pending": "{ack} {alias} needs a confirmation. Say confirm to run it.",
        "home_unknown": "I don't have a shortcut called {alias} yet.",
        "email_saved": "{ack} Saved a draft to {to} about {subject}. Review it before sending.",
        "email_bad": "That doesn't look like an email address: {addr}.",
        "research_started": "{ack} Research dossier started on {topic}.",
        "chat": "{ack} I heard you say {text}. I can run a workflow, check the system, draft an email, or start a research dossier.",
        "greeting": "Hello. I'm here and ready.",
        "thanks": "Any time.",
        "capabilities": "I can check your Mac, run allowed shortcuts, draft emails without sending, and start research dossiers.",
        "ask_email_to": "Who should I email?",
        "ask_email_subject": "What's the subject?",
        "ask_email_body": "What should the email say?",
        "ask_research_topic": "What topic should I research?",
        "ask_lang_target": "Which language?",
        "confirm_yes": "Confirmed. {action}",
        "confirm_no": "Okay, cancelled.",
        "huh": "Sorry, I didn't catch that.",
        "repeat_in_lang": "{ack} I can't translate offline, but I'm switching to {language}.",
    },
    "es": {
        "ack": "Entendido.",
        "listening": "¿Sí? Escuchando en {language}.",
        "stop": "De acuerdo, me retiro.",
        "nothing_to_repeat": "Todavía no he dicho nada.",
        "switched": "{ack} Cambiando a {language}.",
        "unknown_lang": "No reconozco el idioma {target}.",
        "diag_ok": "{ack} Todo en orden: {details}",
        "diag_alert": "{ack} Atención: {alerts} Estado completo: {details}",
        "home_done": "{ack} Ejecuté {alias}.",
        "home_pending": "{ack} {alias} necesita confirmación. Di confirmar para ejecutarlo.",
        "home_unknown": "Todavía no tengo un atajo llamado {alias}.",
        "email_saved": "{ack} Guardé un borrador para {to} sobre {subject}. Revísalo antes de enviarlo.",
        "email_bad": "Eso no parece una dirección de correo: {addr}.",
        "research_started": "{ack} Dossier de investigación iniciado sobre {topic}.",
        "chat": "{ack} Te escuché decir {text}. Puedo ejecutar un flujo, revisar el sistema, redactar un correo o iniciar un dossier.",
        "greeting": "Hola. Estoy aquí y listo.",
        "thanks": "De nada.",
        "capabilities": "Puedo revisar tu Mac, ejecutar atajos permitidos, redactar correos sin enviarlos e iniciar dossiers.",
        "ask_email_to": "¿A quién debo escribirle?",
        "ask_email_subject": "¿Cuál es el asunto?",
        "ask_email_body": "¿Qué debe decir el correo?",
        "ask_research_topic": "¿Sobre qué tema investigo?",
        "ask_lang_target": "¿Qué idioma?",
        "confirm_yes": "Confirmado. {action}",
        "confirm_no": "Bien, cancelado.",
        "huh": "Perdón, no te entendí.",
        "repeat_in_lang": "{ack} No puedo traducir sin conexión, pero paso al {language}.",
    },
    "fr": {
        "ack": "Compris.",
        "listening": "Oui ? J'écoute en {language}.",
        "stop": "Très bien, je m'efface.",
        "nothing_to_repeat": "Je n'ai encore rien dit.",
        "switched": "{ack} Je passe en {language}.",
        "unknown_lang": "Je ne reconnais pas la langue {target}.",
        "diag_ok": "{ack} Tout est normal : {details}",
        "diag_alert": "{ack} Attention : {alerts} État complet : {details}",
        "home_done": "{ack} J'ai lancé {alias}.",
        "home_pending": "{ack} {alias} demande une confirmation. Dis confirmer pour l'exécuter.",
        "home_unknown": "Je n'ai pas encore de raccourci nommé {alias}.",
        "email_saved": "{ack} Brouillon enregistré pour {to} sur {subject}. Relis-le avant de l'envoyer.",
        "email_bad": "Cela ne ressemble pas à une adresse e-mail : {addr}.",
        "research_started": "{ack} Dossier de recherche lancé sur {topic}.",
        "chat": "{ack} Je t'ai entendu dire {text}. Je peux lancer un flux, vérifier le système, rédiger un e-mail ou ouvrir un dossier.",
        "greeting": "Bonjour. Je suis là et prêt.",
        "thanks": "Avec plaisir.",
        "capabilities": "Je peux vérifier ton Mac, lancer des raccourcis autorisés, rédiger des e-mails sans les envoyer et ouvrir des dossiers.",
        "ask_email_to": "À qui dois-je écrire ?",
        "ask_email_subject": "Quel est l'objet ?",
        "ask_email_body": "Que doit dire l'e-mail ?",
        "ask_research_topic": "Sur quel sujet ?",
        "ask_lang_target": "Quelle langue ?",
        "confirm_yes": "Confirmé. {action}",
        "confirm_no": "D'accord, annulé.",
        "huh": "Pardon, je n'ai pas compris.",
        "repeat_in_lang": "{ack} Je ne peux pas traduire hors ligne, mais je passe en {language}.",
    },
    "de": {
        "ack": "Verstanden.",
        "listening": "Ja? Ich höre in {language} zu.",
        "stop": "Alles klar, ich trete zurück.",
        "nothing_to_repeat": "Ich habe noch nichts gesagt.",
        "switched": "{ack} Ich wechsle zu {language}.",
        "unknown_lang": "Ich kenne die Sprache {target} nicht.",
        "diag_ok": "{ack} Alles in Ordnung: {details}",
        "diag_alert": "{ack} Achtung: {alerts} Vollständiger Status: {details}",
        "home_done": "{ack} {alias} ausgeführt.",
        "home_pending": "{ack} {alias} braucht eine Bestätigung. Sag bestätigen zum Ausführen.",
        "home_unknown": "Ich habe noch keinen Kurzbefehl namens {alias}.",
        "email_saved": "{ack} Entwurf an {to} über {subject} gespeichert. Prüfe ihn vor dem Senden.",
        "email_bad": "Das sieht nicht nach einer E-Mail-Adresse aus: {addr}.",
        "research_started": "{ack} Recherchedossier zu {topic} gestartet.",
        "chat": "{ack} Ich habe {text} gehört. Ich kann einen Ablauf starten, das System prüfen, eine E-Mail entwerfen oder ein Dossier beginnen.",
        "greeting": "Hallo. Ich bin da und bereit.",
        "thanks": "Gern geschehen.",
        "capabilities": "Ich kann deinen Mac prüfen, erlaubte Kurzbefehle starten, E-Mails entwerfen ohne zu senden und Dossiers beginnen.",
        "ask_email_to": "An wen soll ich schreiben?",
        "ask_email_subject": "Wie lautet der Betreff?",
        "ask_email_body": "Was soll in der E-Mail stehen?",
        "ask_research_topic": "Zu welchem Thema?",
        "ask_lang_target": "Welche Sprache?",
        "confirm_yes": "Bestätigt. {action}",
        "confirm_no": "Okay, abgebrochen.",
        "huh": "Entschuldigung, das habe ich nicht verstanden.",
        "repeat_in_lang": "{ack} Ich kann offline nicht übersetzen, wechsle aber zu {language}.",
    },
    "it": {
        "ack": "Capito.",
        "listening": "Sì? Sto ascoltando in {language}.",
        "stop": "Va bene, mi faccio da parte.",
        "nothing_to_repeat": "Non ho ancora detto nulla.",
        "switched": "{ack} Passo all'{language}.",
        "unknown_lang": "Non riconosco la lingua {target}.",
        "diag_ok": "{ack} Tutto a posto: {details}",
        "diag_alert": "{ack} Attenzione: {alerts} Stato completo: {details}",
        "home_done": "{ack} Eseguito {alias}.",
        "home_pending": "{ack} {alias} richiede conferma. Di' conferma per eseguirlo.",
        "home_unknown": "Non ho ancora una scorciatoia chiamata {alias}.",
        "email_saved": "{ack} Bozza salvata per {to} su {subject}. Controllala prima di inviarla.",
        "email_bad": "Non sembra un indirizzo email: {addr}.",
        "research_started": "{ack} Dossier di ricerca avviato su {topic}.",
        "chat": "{ack} Ti ho sentito dire {text}. Posso eseguire un flusso, controllare il sistema, preparare un'email o aprire un dossier.",
        "greeting": "Ciao. Sono qui e pronto.",
        "thanks": "Figurati.",
        "capabilities": "Posso controllare il Mac, avviare scorciatoie consentite, preparare email senza inviarle e aprire dossier.",
        "ask_email_to": "A chi devo scrivere?",
        "ask_email_subject": "Qual è l'oggetto?",
        "ask_email_body": "Cosa deve dire l'email?",
        "ask_research_topic": "Su quale argomento?",
        "ask_lang_target": "Quale lingua?",
        "confirm_yes": "Confermato. {action}",
        "confirm_no": "Va bene, annullato.",
        "huh": "Scusa, non ho capito.",
        "repeat_in_lang": "{ack} Non posso tradurre offline, ma passo all'{language}.",
    },
    "pt": {
        "ack": "Entendido.",
        "listening": "Sim? Estou ouvindo em {language}.",
        "stop": "Tudo bem, vou sair.",
        "nothing_to_repeat": "Ainda não disse nada.",
        "switched": "{ack} Mudando para {language}.",
        "unknown_lang": "Não reconheço o idioma {target}.",
        "diag_ok": "{ack} Tudo em ordem: {details}",
        "diag_alert": "{ack} Atenção: {alerts} Estado completo: {details}",
        "home_done": "{ack} Executei {alias}.",
        "home_pending": "{ack} {alias} precisa de confirmação. Diga confirmar para executar.",
        "home_unknown": "Ainda não tenho um atalho chamado {alias}.",
        "email_saved": "{ack} Rascunho salvo para {to} sobre {subject}. Revise antes de enviar.",
        "email_bad": "Isso não parece um endereço de e-mail: {addr}.",
        "research_started": "{ack} Dossiê de pesquisa iniciado sobre {topic}.",
        "chat": "{ack} Ouvi você dizer {text}. Posso rodar um fluxo, verificar o sistema, escrever um e-mail ou abrir um dossiê.",
        "greeting": "Olá. Estou aqui e pronto.",
        "thanks": "De nada.",
        "capabilities": "Posso verificar seu Mac, rodar atalhos permitidos, escrever e-mails sem enviar e abrir dossiês.",
        "ask_email_to": "Para quem devo escrever?",
        "ask_email_subject": "Qual é o assunto?",
        "ask_email_body": "O que o e-mail deve dizer?",
        "ask_research_topic": "Sobre qual tema?",
        "ask_lang_target": "Qual idioma?",
        "confirm_yes": "Confirmado. {action}",
        "confirm_no": "Tudo bem, cancelado.",
        "huh": "Desculpe, não entendi.",
        "repeat_in_lang": "{ack} Não posso traduzir offline, mas vou mudar para {language}.",
    },
    "nl": {
        "ack": "Begrepen.",
        "listening": "Ja? Ik luister in het {language}.",
        "stop": "Oké, ik trek me terug.",
        "nothing_to_repeat": "Ik heb nog niets gezegd.",
        "switched": "{ack} Ik schakel over naar {language}.",
        "unknown_lang": "Ik herken de taal {target} niet.",
        "diag_ok": "{ack} Alles in orde: {details}",
        "diag_alert": "{ack} Let op: {alerts} Volledige status: {details}",
        "home_done": "{ack} {alias} uitgevoerd.",
        "home_pending": "{ack} {alias} vraagt om bevestiging. Zeg bevestigen om uit te voeren.",
        "home_unknown": "Ik heb nog geen snelkoppeling genaamd {alias}.",
        "email_saved": "{ack} Concept opgeslagen voor {to} over {subject}. Controleer het voor het verzenden.",
        "email_bad": "Dat lijkt geen e-mailadres: {addr}.",
        "research_started": "{ack} Onderzoeksdossier gestart over {topic}.",
        "chat": "{ack} Ik hoorde je zeggen {text}. Ik kan een workflow draaien, het systeem checken, een e-mail opstellen of een dossier starten.",
        "greeting": "Hallo. Ik ben er en klaar.",
        "thanks": "Graag gedaan.",
        "capabilities": "Ik kan je Mac checken, toegestane snelkoppelingen starten, e-mails opstellen zonder te versturen en dossiers starten.",
        "ask_email_to": "Aan wie moet ik schrijven?",
        "ask_email_subject": "Wat is het onderwerp?",
        "ask_email_body": "Wat moet de e-mail zeggen?",
        "ask_research_topic": "Over welk onderwerp?",
        "ask_lang_target": "Welke taal?",
        "confirm_yes": "Bevestigd. {action}",
        "confirm_no": "Oké, geannuleerd.",
        "huh": "Sorry, dat verstond ik niet.",
        "repeat_in_lang": "{ack} Ik kan offline niet vertalen, maar ik schakel over naar het {language}.",
    },
}

# Localized names of the supported reply languages (so replies never mix languages).
_LANG_NAMES: dict[str, dict[str, str]] = {
    "en": {
        "en": "English",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "it": "Italian",
        "pt": "Portuguese",
        "nl": "Dutch",
    },
    "es": {
        "en": "inglés",
        "es": "español",
        "fr": "francés",
        "de": "alemán",
        "it": "italiano",
        "pt": "portugués",
        "nl": "neerlandés",
    },
    "fr": {
        "en": "anglais",
        "es": "espagnol",
        "fr": "français",
        "de": "allemand",
        "it": "italien",
        "pt": "portugais",
        "nl": "néerlandais",
    },
    "de": {
        "en": "Englisch",
        "es": "Spanisch",
        "fr": "Französisch",
        "de": "Deutsch",
        "it": "Italienisch",
        "pt": "Portugiesisch",
        "nl": "Niederländisch",
    },
    "it": {
        "en": "inglese",
        "es": "spagnolo",
        "fr": "francese",
        "de": "tedesco",
        "it": "italiano",
        "pt": "portoghese",
        "nl": "olandese",
    },
    "pt": {
        "en": "inglês",
        "es": "espanhol",
        "fr": "francês",
        "de": "alemão",
        "it": "italiano",
        "pt": "português",
        "nl": "holandês",
    },
    "nl": {
        "en": "Engels",
        "es": "Spaans",
        "fr": "Frans",
        "de": "Duits",
        "it": "Italiaans",
        "pt": "Portugees",
        "nl": "Nederlands",
    },
}


def _lang_name(code: str, reply_lang: str) -> str:
    names = _LANG_NAMES.get(reply_lang, _LANG_NAMES["en"])
    if code in names:
        return names[code]
    try:
        return language.pick(code).name
    except language.LanguageError:
        return code


def _render(lang: str, key: str, **kw: object) -> str:
    table = _T.get(lang, _T["en"])
    template = table.get(key, _T["en"][key])
    args: dict[str, object] = dict(kw)
    if "{ack}" in template:
        args.setdefault("ack", table["ack"])
    if "{language}" in template and "language" not in args:
        args["language"] = _lang_name(lang, lang)
    return template.format(**args)


_DIAG_WORDS: dict[str, dict[str, str]] = {
    "en": {
        "disk": "disk",
        "free": "GB free",
        "memfree": "free",
        "ram": "RAM",
        "load": "load",
        "battery": "battery",
        "charging": "charging",
    },
    "es": {
        "disk": "disco",
        "free": "GB libres",
        "memfree": "libre",
        "ram": "RAM",
        "load": "carga",
        "battery": "batería",
        "charging": "cargando",
    },
    "fr": {
        "disk": "disque",
        "free": "GB libres",
        "memfree": "libre",
        "ram": "RAM",
        "load": "charge",
        "battery": "batterie",
        "charging": "en charge",
    },
    "de": {
        "disk": "Festplatte",
        "free": "GB frei",
        "memfree": "frei",
        "ram": "RAM",
        "load": "Last",
        "battery": "Akku",
        "charging": "lädt",
    },
    "it": {
        "disk": "disco",
        "free": "GB liberi",
        "memfree": "liberi",
        "ram": "RAM",
        "load": "carico",
        "battery": "batteria",
        "charging": "in carica",
    },
    "pt": {
        "disk": "disco",
        "free": "GB livres",
        "memfree": "livre",
        "ram": "RAM",
        "load": "carga",
        "battery": "bateria",
        "charging": "carregando",
    },
    "nl": {
        "disk": "schijf",
        "free": "GB vrij",
        "memfree": "vrij",
        "ram": "RAM",
        "load": "belasting",
        "battery": "batterij",
        "charging": "laadt",
    },
}


def _diag_reply(lang: str, args: dict[str, str]) -> str:
    words = _DIAG_WORDS.get(lang, _DIAG_WORDS["en"])
    bits: list[str] = []
    if args.get("disk_gb"):
        bits.append(f"{words['disk']} {args['disk_gb']} {words['free']}")
    if args.get("mem"):
        bits.append(f"{words['ram']} {args['mem']}% {words['memfree']}")
    if args.get("load"):
        bits.append(f"{words['load']} {args['load']}")
    if args.get("battery"):
        suffix = f" {words['charging']}" if args.get("charging") == "1" else ""
        bits.append(f"{words['battery']} {args['battery']}%{suffix}")
    details = ", ".join(bits) + "." if bits else ""
    key = "diag_alert" if args.get("alerts") else "diag_ok"
    return _render(lang, key, details=details, alerts=args.get("alerts", details))


# Map non-template language codes to the closest available reply language.
_T_BASE: dict[str, str] = {
    "es": "es",
    "fr": "fr",
    "de": "de",
    "it": "it",
    "pt": "pt",
    "nl": "nl",
    "ca": "es",
    "gl": "pt",
    "ro": "it",
    "af": "nl",
}


T = _T
BASE = _T_BASE
lang_name = _lang_name
render = _render
diag_reply = _diag_reply

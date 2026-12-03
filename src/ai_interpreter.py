def _format_score(value):
    return f"{float(value):.1f}".replace(".", ",")


def _short_text(value, max_words):
    text = " ".join(str(value).split())
    words = text.split()
    if len(words) > max_words:
        return " ".join(words[:max_words]).rstrip(".,;:") + "…"
    return text


def _as_items(values):
    if values is None:
        return []
    if isinstance(values, (str, dict)):
        return [values]
    return list(values)


def _action_details(action):
    if isinstance(action, dict):
        name = (
            action.get("name")
            or action.get("title")
            or action.get("label")
            or "Doporučené opatření"
        )
        gain = action.get(
            "increase",
            action.get("gain", action.get("simulated_gain"))
        )
    else:
        name = action
        gain = None

    name = _short_text(name, 8)
    if gain is None:
        return name

    try:
        signed_gain = f"{float(gain):+.1f}".replace(".", ",")
    except (TypeError, ValueError):
        return name
    return f"{name} ({signed_gain} bodu)"


def generate_ai_interpretation(
    overall_score,
    category,
    d1,
    d2,
    d3,
    d4,
    d5,
    red_flags,
    recommendations,
    top_actions,
    simulated_gain
):
    """Vytvoří pravidlový český komentář v rozsahu 150-250 slov.

    top_actions může obsahovat názvy opatření nebo slovníky s klíči
    ``name`` a ``increase`` (případně ``title``/``label`` a ``gain``).
    """
    dimensions = {
        "Finanční stabilita a likvidita": float(d1),
        "Výkonnost a stabilita hospodaření": float(d2),
        "Investice a rozvoj": float(d3),
        "Odolnost obchodního modelu": float(d4),
        "Kontinuita řízení": float(d5),
    }
    strongest_name = max(dimensions, key=dimensions.get)
    weakest_name = min(dimensions, key=dimensions.get)
    strongest_score = _format_score(dimensions[strongest_name])
    weakest_score = _format_score(dimensions[weakest_name])
    score = _format_score(overall_score)
    category_text = _short_text(category, 5)

    if overall_score >= 75:
        resilience_assessment = "vysoké úrovni odolnosti"
    elif overall_score >= 60:
        resilience_assessment = "uspokojivé úrovni odolnosti"
    elif overall_score >= 40:
        resilience_assessment = "zvýšené míře rizika"
    else:
        resilience_assessment = "nízké úrovni odolnosti"

    flags = [
        _short_text(flag, 8)
        for flag in _as_items(red_flags)
    ]
    if flags:
        flag_text = (
            f"Analýza identifikovala {len(flags)} Red Flags: "
            + "; ".join(flags[:2])
            + ". Každý uvedený signál je vhodné ověřit v kontextu "
            "aktuálního provozu a dostupných podkladů."
        )
    else:
        flag_text = (
            "Analýza nezachytila žádné Red Flags. To nevylučuje "
            "provozní nebo tržní rizika, která vstupní data nepokrývají."
        )

    recommendation_items = _as_items(recommendations)
    if recommendation_items:
        recommendation = _short_text(recommendation_items[0], 14)
        recommendation_text = (
            "Za prioritní doporučení lze považovat: "
            f"{recommendation}. Jeho realizaci je vhodné převést "
            "do konkrétního kroku, odpovědnosti a termínu."
        )
    else:
        recommendation_text = (
            "Seznam neobsahuje konkrétní doporučení; vedení by proto "
            "mělo nejprve prověřit nejslabší hodnocenou oblast a určit "
            "vlastní měřitelný krok ke zlepšení."
        )

    action_items = [
        _action_details(action)
        for action in _as_items(top_actions)
    ]
    if action_items:
        actions_text = (
            "Mezi opatření s nejvyšším modelovaným přínosem patří "
            + " a ".join(action_items[:2])
            + ". Jde o scénářové odhady, nikoli o zaručený výsledek; "
            "skutečný dopad závisí na provedení změn a kvalitě vstupů."
        )
    else:
        actions_text = (
            "Pro zadaný profil nejsou dostupná další opatření z "
            "vyhodnocovaného seznamu; případné změny je nutné posoudit "
            "s ohledem na reálné možnosti podniku."
        )

    try:
        gain = float(simulated_gain)
        if gain > 0:
            what_if_text = (
                f"V aktuální What-If simulaci se skóre zvýšilo o "
                f"{_format_score(gain)} bodu."
            )
        elif gain < 0:
            what_if_text = (
                f"V aktuální What-If simulaci se skóre snížilo o "
                f"{_format_score(abs(gain))} bodu."
            )
        else:
            what_if_text = (
                "Aktuální What-If simulace celkové skóre nezměnila."
            )
    except (TypeError, ValueError):
        what_if_text = (
            "Výsledek aktuální What-If simulace nebylo možné číselně "
            "vyhodnotit."
        )

    return (
        f"Celkové skóre odolnosti činí {score} bodu ze 100 a profil "
        f"odpovídá kategorii „{category_text}“, což ukazuje na "
        f"{resilience_assessment}. Jde o orientační "
        "shrnutí současné situace, nikoli o rating ani rozhodnutí o "
        "financování. Výsledek je vhodné číst společně s jednotlivými "
        "dimenzemi a konkrétními signály, protože stejná celková "
        "hodnota může skrývat odlišné silné stránky i zranitelnosti. "
        "Pro vedení proto představuje podklad k diskusi o prioritách, "
        "nikoli samostatný cíl.\n\n"
        f"Nejvyšší hodnocení vykazuje dimenze {strongest_name} "
        f"({strongest_score} bodů); v rámci posuzovaných oblastí jde "
        "o relativně nejpevnější část profilu. Nejslabší je dimenze "
        f"{weakest_name} ({weakest_score} bodů), která může vyžadovat "
        "cílenou pozornost vedení. Rozdíl mezi těmito oblastmi "
        "naznačuje, že další rozvoj by měl zachovat stávající přednosti "
        "a současně řešit slabší místo, nikoli sledovat pouze růst "
        "celkového skóre.\n\n"
        f"{flag_text} {recommendation_text}\n\n"
        f"{what_if_text} {actions_text}"
    )

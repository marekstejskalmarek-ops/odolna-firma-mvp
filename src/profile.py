def calculate_resilience_category(score):

    if score >= 90:
        return "Velmi silná odolnost"

    if score >= 75:
        return "Silná odolnost"

    if score >= 60:
        return "Uspokojivá odolnost"

    if score >= 40:
        return "Zvýšené riziko"

    return "Nízká odolnost"


def determine_benefit(score, red_flags):

    if len(red_flags) > 0:

        return (
            "Nesplněno",
            "Aktivní kritické signály."
        )

    if score >= 75:

        return (
            "Potenciálně splněno",
            "Firma splňuje pracovní hranici pro možný benefit."
        )

    return (
        "Zatím nesplněno",
        "Pro dosažení benefitu je potřeba zlepšit výsledek."
    )
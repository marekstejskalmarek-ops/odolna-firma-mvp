def generate_recommendations(
    d1,
    d2,
    d3,
    d4,
    d5,
    red_flags
):

    recommendations = []

    #
    # Dimenze 1
    #

    if d1 < 60:
        recommendations.append(
            "Posilte likvidní rezervu a zlepšete řízení pracovního kapitálu."
        )

    #
    # Dimenze 2
    #

    if d2 < 60:
        recommendations.append(
            "Zaměřte se na zvýšení provozní ziskovosti a stabilizaci hospodaření."
        )

    #
    # Dimenze 3
    #

    if d3 < 60:
        recommendations.append(
            "Zvažte vyšší investice do rozvoje, digitalizace a inovací."
        )

    #
    # Dimenze 4
    #

    if d4 < 60:
        recommendations.append(
            "Snižte závislost na jednotlivých zákaznících a zvyšte diverzifikaci."
        )

    #
    # Dimenze 5
    #

    if d5 < 60:
        recommendations.append(
            "Připravte plán zastupitelnosti a kontinuity řízení."
        )

    #
    # Red flags
    #

    if any("kapitál" in x.lower() for x in red_flags):
        recommendations.append(
            "Posilte kapitálovou strukturu společnosti."
        )

    if any("likvidita" in x.lower() for x in red_flags):
        recommendations.append(
            "Prověřte krátkodobé závazky a vytvořte finanční rezervu."
        )

    if any("zákazník" in x.lower() for x in red_flags):
        recommendations.append(
            "Rozšiřte zákaznické portfolio a snižte koncentraci tržeb."
        )

    #
    # odstranění duplicit
    #

    recommendations = list(
        dict.fromkeys(recommendations)
    )

    return recommendations[:5]
    
def get_strengths_and_risks(d1, d2, d3, d4, d5):

    dimensions = {
        "Finanční stabilita a likvidita": d1,
        "Výkonnost a stabilita hospodaření": d2,
        "Investice a rozvoj": d3,
        "Odolnost obchodního modelu": d4,
        "Kontinuita řízení": d5
    }

    strengths = []
    risks = []

    for name, score in dimensions.items():

        if score >= 80:
            strengths.append(name)

        if score < 60:
            risks.append(name)

    strongest = max(
        dimensions.items(),
        key=lambda x: x[1]
    )

    weakest = min(
        dimensions.items(),
        key=lambda x: x[1]
    )

    return {
        "strengths": strengths,
        "risks": risks,
        "strongest": strongest,
        "weakest": weakest
    }


def generate_summary(
    overall_score,
    category,
    red_flags_count,
    d1,
    d2,
    d3,
    d4,
    d5
):

    analysis = get_strengths_and_risks(
        d1,
        d2,
        d3,
        d4,
        d5
    )

    strengths = analysis["strengths"]
    risks = analysis["risks"]

    text = ""

    if overall_score >= 75:

        text += (
            "Firma vykazuje vysokou úroveň odolnosti. "
        )

    elif overall_score >= 60:

        text += (
            "Firma vykazuje uspokojivou úroveň odolnosti. "
        )

    elif overall_score >= 40:

        text += (
            "Firma vykazuje zvýšené riziko, zároveň však disponuje oblastmi s potenciálem dalšího rozvoje. "
        )

    else:

        text += (
            "Firma vykazuje nízkou úroveň odolnosti a vyžaduje významná zlepšení. "
        )

    if strengths:

        text += (
            "Silné stránky představují oblasti: "
            + ", ".join(strengths)
            + ". "
        )

    if risks:

        text += (
            "Pozornost by měla být věnována oblastem: "
            + ", ".join(risks)
            + ". "
        )

    if d3 >= 80:

        text += (
            "Pozitivně je hodnocena investiční aktivita a orientace na budoucí rozvoj společnosti. "
        )

    if d5 < 50:

        text += (
            "Významným omezením zůstává kontinuita řízení a závislost na klíčových osobách. "
        )

    text += (
        f"Počet identifikovaných kritických signálů: {red_flags_count}."
    )

    return text
from src.summary import get_strengths_and_risks


def get_score_color(score):

    if score >= 75:
        return "#1e8e3e"

    if score >= 60:
        return "#f4b400"

    if score >= 40:
        return "#ff8f00"

    return "#d93025"


def get_score_icon(score):

    if score >= 75:
        return "🟢"

    if score >= 60:
        return "🟡"

    if score >= 40:
        return "🟠"

    return "🔴"


def build_dimension_analysis(
    d1,
    d2,
    d3,
    d4,
    d5
):

    return get_strengths_and_risks(
        d1,
        d2,
        d3,
        d4,
        d5
    )
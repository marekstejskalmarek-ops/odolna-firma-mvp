from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

from reportlab.lib import colors


def create_pdf_report(
    output_file,
    dataset_name,
    score,
    category,
    summary_text,
    d1,
    d2,
    d3,
    d4,
    d5,
    recommendations,
    red_flags,
    benefit_status,
    benefit_reason,
    radar_image=None
):

    doc = SimpleDocTemplate(output_file)

    styles = getSampleStyleSheet()

    story = []

    #
    # titul
    #

    story.append(
        Paragraph(
            "ODOLNÁ FIRMA",
            styles["Title"]
        )
    )

    story.append(
        Spacer(1, 20)
    )

    story.append(
        Paragraph(
            f"<b>Datová sada:</b> {dataset_name}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Celkové skóre:</b> {score}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Kategorie:</b> {category}",
            styles["Normal"]
        )
    )

    story.append(
        Spacer(1, 20)
    )

    #
    # shrnutí
    #

    story.append(
        Paragraph(
            "Manažerské shrnutí",
            styles["Heading1"]
        )
    )

    story.append(
        Paragraph(
            summary_text,
            styles["BodyText"]
        )
    )

    story.append(
        Spacer(1, 15)
    )

    #
    # radar
    #

    if radar_image:

        try:

            story.append(
                Paragraph(
                    "Radar profilu",
                    styles["Heading1"]
                )
            )

            story.append(
                Image(
                    radar_image,
                    width=400,
                    height=300
                )
            )

            story.append(
                Spacer(1, 15)
            )

        except:

            pass

    #
    # skóre
    #

    story.append(
        Paragraph(
            "Dílčí skóre",
            styles["Heading1"]
        )
    )

    score_table = Table(
        [
            ["Dimenze", "Skóre"],
            ["Finanční stabilita", str(d1)],
            ["Výkonnost", str(d2)],
            ["Investice a rozvoj", str(d3)],
            ["Obchodní model", str(d4)],
            ["Kontinuita řízení", str(d5)]
        ]
    )

    score_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black)
        ])
    )

    story.append(score_table)

    story.append(
        Spacer(1, 20)
    )

    #
    # doporučení
    #

    story.append(
        Paragraph(
            "Doporučení",
            styles["Heading1"]
        )
    )

    for item in recommendations:

        story.append(
            Paragraph(
                f"• {item}",
                styles["BodyText"]
            )
        )

    story.append(
        Spacer(1, 15)
    )

    #
    # red flags
    #

    story.append(
        Paragraph(
            "Red Flags",
            styles["Heading1"]
        )
    )

    if red_flags:

        for item in red_flags:

            story.append(
                Paragraph(
                    f"• {item}",
                    styles["BodyText"]
                )
            )

    else:

        story.append(
            Paragraph(
                "Nebyly identifikovány žádné kritické signály.",
                styles["BodyText"]
            )
        )

    story.append(
        Spacer(1, 15)
    )

    #
    # benefit
    #

    story.append(
        Paragraph(
            "Benefit",
            styles["Heading1"]
        )
    )

    story.append(
        Paragraph(
            benefit_status,
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            benefit_reason,
            styles["BodyText"]
        )
    )

    doc.build(story)

    return output_file
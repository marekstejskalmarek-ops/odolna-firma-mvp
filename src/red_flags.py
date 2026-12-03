def evaluate_red_flags(financial_df, nonfinancial_df):
    """
    Vyhodnocení kritických signálů.
    Vrací seznam nalezených red flags.
    """

    red_flags = []

    #
    # Finanční data 2025
    #

    equity = float(
        financial_df.loc[
            financial_df["metric"] == "equity",
            "2025"
        ].iloc[0]
    )

    current_assets = float(
        financial_df.loc[
            financial_df["metric"] == "current_assets",
            "2025"
        ].iloc[0]
    )

    current_liabilities = float(
        financial_df.loc[
            financial_df["metric"] == "current_liabilities",
            "2025"
        ].iloc[0]
    )

    revenue_2023 = float(
        financial_df.loc[
            financial_df["metric"] == "revenue",
            "2023"
        ].iloc[0]
    )

    revenue_2025 = float(
        financial_df.loc[
            financial_df["metric"] == "revenue",
            "2025"
        ].iloc[0]
    )

    net_2023 = float(
        financial_df.loc[
            financial_df["metric"] == "net_income",
            "2023"
        ].iloc[0]
    )

    net_2024 = float(
        financial_df.loc[
            financial_df["metric"] == "net_income",
            "2024"
        ].iloc[0]
    )

    net_2025 = float(
        financial_df.loc[
            financial_df["metric"] == "net_income",
            "2025"
        ].iloc[0]
    )

    #
    # RF1 - záporný kapitál
    #

    if equity < 0:
        red_flags.append(
            "RF1: Záporný vlastní kapitál"
        )

    #
    # RF2 - kritická likvidita
    #

    if current_liabilities > 0:

        current_ratio = (
            current_assets /
            current_liabilities
        )

        if current_ratio < 0.8:
            red_flags.append(
                "RF2: Kritická likvidita"
            )

    #
    # RF3 - tři ztrátové roky
    #

    if (
        net_2023 < 0
        and net_2024 < 0
        and net_2025 < 0
    ):
        red_flags.append(
            "RF3: Dlouhodobě záporný výsledek"
        )

    #
    # RF4 - propad tržeb
    #

    if revenue_2023 > 0:

        decline = (
            revenue_2023 -
            revenue_2025
        ) / revenue_2023

        if decline > 0.30:
            red_flags.append(
                "RF4: Výrazný pokles tržeb"
            )

    #
    # NeFinanční data
    #

    largest_customer_share = float(
        nonfinancial_df.loc[
            nonfinancial_df["field"]
            == "largest_customer_share",
            "value"
        ].iloc[0]
    )

    owner_dependency = int(
        nonfinancial_df.loc[
            nonfinancial_df["field"]
            == "owner_dependency",
            "value"
        ].iloc[0]
    )

    deputy_exists = str(
        nonfinancial_df.loc[
            nonfinancial_df["field"]
            == "deputy_exists",
            "value"
        ].iloc[0]
    ).lower()

    #
    # RF5 - zákaznická koncentrace
    #

    if largest_customer_share > 60:
        red_flags.append(
            "RF5: Extrémní závislost na zákazníkovi"
        )

    #
    # RF6 - nezastupitelný majitel
    #

    if (
        owner_dependency == 5
        and deputy_exists == "no"
    ):
        red_flags.append(
            "RF6: Úplná závislost na majiteli"
        )

    return red_flags
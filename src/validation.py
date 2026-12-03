import pandas as pd


REQUIRED_METRICS = [
    "revenue",
    "ebit",
    "net_income",
    "total_assets",
    "equity",
    "debt",
    "current_assets",
    "inventory",
    "cash",
    "current_liabilities",
    "capex"
]


def validate_financial_data(df):
    """
    Kontrola povinných finančních dat.
    """

    errors = []

    for metric in REQUIRED_METRICS:

        if metric not in df["metric"].values:
            errors.append(
                f"Chybí metrika: {metric}"
            )

    return errors


def validate_nonfinancial_data(df):
    """
    Kontrola nefinančních vstupů.
    """

    required_fields = [
        "largest_customer_share",
        "customer_count_band",
        "export_share",
        "new_products",
        "digitalization_level",
        "innovation_budget",
        "owner_dependency",
        "succession_plan",
        "management_team",
        "deputy_exists"
    ]

    errors = []

    for field in required_fields:

        if field not in df["field"].values:
            errors.append(
                f"Chybí pole: {field}"
            )

    return errors
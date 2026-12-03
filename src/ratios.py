import pandas as pd


def get_value(df, metric, year):
    """
    Vrátí hodnotu metriky pro zvolený rok.
    """

    return float(
        df.loc[df["metric"] == metric, str(year)].iloc[0]
    )


def current_ratio(current_assets, current_liabilities):
    """
    Current Ratio = Oběžná aktiva / Krátkodobé závazky
    """

    if current_liabilities == 0:
        return None

    return current_assets / current_liabilities


def quick_ratio(current_assets, inventory, current_liabilities):
    """
    Quick Ratio = (Oběžná aktiva - Zásoby) / Krátkodobé závazky
    """

    if current_liabilities == 0:
        return None

    return (current_assets - inventory) / current_liabilities


def equity_ratio(equity, total_assets):
    """
    Equity Ratio = Vlastní kapitál / Aktiva
    """

    if total_assets == 0:
        return None

    return equity / total_assets


def debt_ratio(debt, total_assets):
    """
    Debt Ratio = Dluh / Aktiva
    """

    if total_assets == 0:
        return None

    return debt / total_assets


def ebit_margin(ebit, revenue):
    """
    EBIT Margin = EBIT / Tržby
    """

    if revenue == 0:
        return None

    return ebit / revenue


def net_margin(net_income, revenue):
    """
    Net Margin = Čistý zisk / Tržby
    """

    if revenue == 0:
        return None

    return net_income / revenue


def revenue_growth(revenue_start, revenue_end):
    """
    Růst tržeb mezi prvním a posledním obdobím.
    """

    if revenue_start == 0:
        return None

    return (revenue_end - revenue_start) / revenue_start


def capex_ratio(capex, revenue):
    """
    CAPEX / Revenue
    """

    if revenue == 0:
        return None

    return capex / revenue


def calculate_ratios(df):
    """
    Spočítá všechny ukazatele z roku 2025.
    """

    revenue = get_value(df, "revenue", 2025)
    ebit = get_value(df, "ebit", 2025)
    net_income = get_value(df, "net_income", 2025)

    total_assets = get_value(df, "total_assets", 2025)
    equity = get_value(df, "equity", 2025)

    debt = get_value(df, "debt", 2025)

    current_assets = get_value(df, "current_assets", 2025)
    inventory = get_value(df, "inventory", 2025)

    current_liabilities = get_value(
        df,
        "current_liabilities",
        2025
    )

    capex = get_value(df, "capex", 2025)

    revenue_2023 = get_value(df, "revenue", 2023)
    revenue_2025 = get_value(df, "revenue", 2025)

    ratios = {
        "current_ratio":
            current_ratio(
                current_assets,
                current_liabilities
            ),

        "quick_ratio":
            quick_ratio(
                current_assets,
                inventory,
                current_liabilities
            ),

        "equity_ratio":
            equity_ratio(
                equity,
                total_assets
            ),

        "debt_ratio":
            debt_ratio(
                debt,
                total_assets
            ),

        "ebit_margin":
            ebit_margin(
                ebit,
                revenue
            ),

        "net_margin":
            net_margin(
                net_income,
                revenue
            ),

        "revenue_growth":
            revenue_growth(
                revenue_2023,
                revenue_2025
            ),

        "capex_ratio":
            capex_ratio(
                capex,
                revenue
            )
    }

    return ratios
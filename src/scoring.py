def score_current_ratio(value):
    if value is None:
        return 0

    if value < 0.8:
        return 0
    elif value < 1.0:
        return 25
    elif value < 1.3:
        return 50
    elif value < 1.8:
        return 75

    return 100


def score_quick_ratio(value):
    if value is None:
        return 0

    if value < 0.5:
        return 0
    elif value < 0.8:
        return 25
    elif value < 1.0:
        return 50
    elif value < 1.5:
        return 75

    return 100


def score_equity_ratio(value):
    if value is None:
        return 0

    if value < 0:
        return 0
    elif value < 0.10:
        return 25
    elif value < 0.20:
        return 50
    elif value < 0.35:
        return 75

    return 100


def score_debt_ratio(value):
    if value is None:
        return 0

    if value > 0.80:
        return 0
    elif value > 0.65:
        return 25
    elif value > 0.50:
        return 50
    elif value > 0.35:
        return 75

    return 100


def score_ebit_margin(value):
    if value is None:
        return 0

    if value < 0:
        return 0
    elif value < 0.03:
        return 25
    elif value < 0.07:
        return 50
    elif value < 0.12:
        return 75

    return 100


def score_net_margin(value):
    if value is None:
        return 0

    if value < 0:
        return 0
    elif value < 0.02:
        return 25
    elif value < 0.05:
        return 50
    elif value < 0.10:
        return 75

    return 100


def score_revenue_growth(value):
    if value is None:
        return 0

    if value < -0.20:
        return 0
    elif value < -0.05:
        return 25
    elif value < 0.05:
        return 50
    elif value < 0.20:
        return 75

    return 100


def score_capex_ratio(value):
    if value is None:
        return 0

    if value < 0.01:
        return 0
    elif value < 0.02:
        return 25
    elif value < 0.04:
        return 50
    elif value < 0.08:
        return 75

    return 100


def score_owner_dependency(value):

    mapping = {
        1: 100,
        2: 90,
        3: 75,
        4: 50,
        5: 25
    }

    return mapping.get(
        int(value),
        25
    )


def calculate_dimension_1(ratios):
    values = [
        score_current_ratio(ratios["current_ratio"]),
        score_quick_ratio(ratios["quick_ratio"]),
        score_equity_ratio(ratios["equity_ratio"]),
        score_debt_ratio(ratios["debt_ratio"])
    ]

    return round(sum(values) / len(values), 1)


def calculate_dimension_2(ratios):
    values = [
        score_ebit_margin(ratios["ebit_margin"]),
        score_net_margin(ratios["net_margin"]),
        score_revenue_growth(ratios["revenue_growth"])
    ]

    return round(sum(values) / len(values), 1)


def calculate_overall_score(dimensions):
    return round(sum(dimensions) / len(dimensions), 1)

#
# DIMENZE 3 - Investice a rozvoj
#

def score_yes_no(value):
    value = str(value).lower()

    if value == "yes":
        return 100

    return 25


def score_digitalization(value):
    mapping = {
        1: 0,
        2: 25,
        3: 50,
        4: 75,
        5: 100
    }

    return mapping.get(int(value), 0)


def calculate_dimension_3(
    capex_ratio,
    digitalization_level,
    innovation_budget,
    new_products
):
    values = [
        score_capex_ratio(capex_ratio),
        score_digitalization(digitalization_level),
        score_yes_no(innovation_budget),
        score_yes_no(new_products)
    ]

    return round(sum(values) / len(values), 1)


#
# DIMENZE 4 - Odolnost obchodního modelu
#

def score_customer_concentration(value):

    if value > 70:
        return 0
    elif value > 50:
        return 25
    elif value > 35:
        return 50
    elif value > 20:
        return 75

    return 100


def score_customer_band(value):

    mapping = {
        1: 0,
        2: 25,
        3: 50,
        4: 75,
        5: 100
    }

    return mapping.get(int(value), 0)


def score_export_share(value):

    if value < 5:
        return 25
    elif value < 15:
        return 50
    elif value < 30:
        return 75

    return 100


def calculate_dimension_4(
    largest_customer_share,
    customer_count_band,
    export_share,
    new_products
):

    values = [
        score_customer_concentration(
            largest_customer_share
        ),
        score_customer_band(
            customer_count_band
        ),
        score_export_share(
            export_share
        ),
        score_yes_no(
            new_products
        )
    ]

    return round(sum(values) / len(values), 1)


#
# DIMENZE 5 - Kontinuita řízení
#

def calculate_dimension_5(
    owner_dependency,
    succession_plan,
    management_team,
    deputy_exists
):

    values = [
        score_owner_dependency(
            owner_dependency
        ),
        score_yes_no(
            succession_plan
        ),
        score_yes_no(
            management_team
        ),
        score_yes_no(
            deputy_exists
        )
    ]

    return round(sum(values) / len(values), 1)
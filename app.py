import os
import tempfile

import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from src.ratios import calculate_ratios

from src.scoring import (
    calculate_dimension_1,
    calculate_dimension_2,
    calculate_dimension_3,
    calculate_dimension_4,
    calculate_dimension_5
)

from src.red_flags import evaluate_red_flags

from src.recommendations import (
    generate_recommendations
)

from src.profile import (
    calculate_resilience_category,
    determine_benefit
)

from src.summary import (
    generate_summary,
    get_strengths_and_risks
)

from src.ai_interpreter import (
    generate_ai_interpretation
)

from src.dashboard_helpers import (
    get_score_color,
    get_score_icon,
    build_dimension_analysis
)

from src.pdf_export import (
    create_pdf_report
)

from src.validation import (
    validate_financial_data
)


def calculate_profile_dimensions(ratios, profile):
    return (
        calculate_dimension_1(ratios),
        calculate_dimension_2(ratios),
        calculate_dimension_3(
            ratios["capex_ratio"],
            profile["digitalization_level"],
            profile["innovation_budget"],
            profile["new_products"]
        ),
        calculate_dimension_4(
            profile["largest_customer_share"],
            profile["customer_count_band"],
            profile["export_share"],
            profile["new_products"]
        ),
        calculate_dimension_5(
            profile["owner_dependency"],
            profile["succession_plan"],
            profile["management_team"],
            profile["deputy_exists"]
        )
    )


def calculate_overall_profile_score(dimensions):
    return round(sum(dimensions) / 5, 1)


def calculate_dataset_score(financial_file, profile):
    dataset_df = pd.read_csv(financial_file)
    dataset_ratios = calculate_ratios(dataset_df)
    dimensions = calculate_profile_dimensions(
        dataset_ratios,
        profile
    )
    return calculate_overall_profile_score(dimensions)


def format_ratio(value, format_spec):
    if value is None:
        return "N/A"
    return format(value, format_spec)


st.set_page_config(
    page_title="Odolná firma",
    page_icon="🏢",
    layout="wide"
)

st.markdown(
    """
    <style>
    :root {
        --primary: #0050A0;
        --secondary: #FF6B00;
        --positive: #1E8E3E;
        --risk: #D93025;
        --ink: #172B3F;
        --muted: #627487;
        --surface: #FFFFFF;
        --page: #F7F9FC;
        --line: #DFE6ED;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: var(--page);
    }

    [data-testid="stMain"] .block-container {
        max-width: 100%;
        padding: 2rem 2.25rem 4rem;
    }

    [data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--line);
    }

    h1, h2, h3 {
        color: var(--primary);
        letter-spacing: -0.025em;
    }

    [data-testid="stMarkdownContainer"] h2 {
        margin-top: 2rem;
        margin-bottom: 0.8rem;
    }

    [data-testid="stMetric"],
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"],
    [data-testid="stForm"],
    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"],
    [data-testid="stFileUploader"] {
        border: 1px solid var(--line);
        border-radius: 16px;
        background: var(--surface);
        box-shadow: 0 4px 16px rgba(0, 40, 75, 0.055);
    }

    [data-testid="stMetric"] {
        min-height: 100px;
        padding: 1rem 1.1rem;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--primary);
        font-weight: 700;
    }

    [data-testid="stAlert"] {
        border-radius: 14px;
        box-shadow: 0 3px 12px rgba(0, 40, 75, 0.045);
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 10px;
        border: 1px solid var(--primary);
        background: var(--primary);
        color: white;
        font-weight: 600;
        transition: background-color 150ms ease, color 150ms ease;
    }

    div.stButton > button:hover,
    div.stDownloadButton > button:hover {
        border-color: var(--secondary);
        background: var(--secondary);
        color: white;
    }

    .resilience-hero {
        width: 100%;
        box-sizing: border-box;
        margin: 0.5rem 0 1.8rem;
        padding: 2rem 2.25rem;
        border: 1px solid var(--line);
        border-left: 7px solid var(--score-color);
        border-radius: 20px;
        background: linear-gradient(120deg, #FFFFFF 0%, #F7F9FC 100%);
        box-shadow: 0 12px 32px rgba(0, 40, 75, 0.09);
    }

    .resilience-hero-top,
    .resilience-hero-bottom {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
    }

    .resilience-eyebrow {
        margin: 0 0 0.4rem;
        color: var(--secondary);
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }

    .resilience-hero .resilience-title {
        margin: 0;
        color: var(--primary);
        font-size: clamp(1.35rem, 2.4vw, 2rem);
        font-weight: 750;
        letter-spacing: -0.035em;
    }

    .resilience-subtitle {
        margin: 0.45rem 0 0;
        color: var(--muted);
        font-size: 0.95rem;
    }

    .resilience-score {
        display: flex;
        align-items: baseline;
        gap: 0.35rem;
        white-space: nowrap;
    }

    .resilience-score-value {
        color: var(--score-color);
        font-size: clamp(2.6rem, 5vw, 4.3rem);
        font-weight: 800;
        letter-spacing: -0.07em;
        line-height: 1;
    }

    .resilience-score-max {
        color: var(--muted);
        font-size: 1rem;
        font-weight: 600;
    }

    .resilience-track {
        height: 10px;
        margin: 1.5rem 0 1rem;
        overflow: hidden;
        border-radius: 99px;
        background: #DCE5ED;
    }

    .resilience-track-fill {
        height: 100%;
        border-radius: inherit;
        background: linear-gradient(90deg, var(--primary), var(--score-color));
    }

    .resilience-status {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.6rem;
    }

    .resilience-pill {
        display: inline-flex;
        align-items: center;
        min-height: 30px;
        padding: 0.25rem 0.7rem;
        border: 1px solid var(--line);
        border-radius: 99px;
        background: var(--surface);
        color: var(--ink);
        font-size: 0.82rem;
        font-weight: 650;
    }

    .resilience-pill-positive {
        border-color: rgba(30, 142, 62, 0.25);
        background: rgba(30, 142, 62, 0.07);
        color: var(--positive);
    }

    .resilience-pill-risk {
        border-color: rgba(217, 48, 37, 0.25);
        background: rgba(217, 48, 37, 0.07);
        color: var(--risk);
    }

    .resilience-caption {
        color: var(--muted);
        font-size: 0.85rem;
        font-weight: 600;
    }

    @media (max-width: 640px) {
        [data-testid="stMain"] .block-container {
            padding: 1.2rem 1rem 3rem;
        }

        .resilience-hero {
            padding: 1.25rem;
        }

        .resilience-hero-top {
            align-items: flex-start;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    st.markdown(
        """
        ### Navigace
        - [Přehled](#sekce-prehled)
        - [Výsledek](#sekce-vysledek)
        - [Analýza](#sekce-analyza)
        - [Detail](#sekce-detail)
        - [Doporučení](#sekce-doporuceni)
        - [Data](#sekce-data)
        - [Metodika](#sekce-metodika)
        """
    )

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🏢 Odolná firma")

st.info(
    "Výsledek má orientační charakter.\n"
    "Nejedná se o rating ani úvěrové rozhodnutí."
)

with st.expander("Jak aplikaci používat", expanded=True):
    st.markdown(
        """
        1. **Krok 1** – vyberte modelová nebo vlastní data.
        2. **Krok 2** – nahrajte finanční data.
        3. **Krok 3** – vyplňte nefinanční dotazník.
        4. **Krok 4** – zobrazte profil odolnosti.
        """
    )

# --------------------------------------------------
# REŽIM A VOLBA DATOVÉ SADY
# --------------------------------------------------

data_source = st.radio(
    "Zdroj vstupních dat",
    [
        "1. Modelová data",
        "2. Vlastní data"
    ],
    horizontal=True
)

model_datasets = {
    "Modelová datová sada A - Stabilní": {
        "financial_file": "data/company_a.csv",
        "default_profile": {
            "largest_customer_share": 0,
            "customer_count_band": 5,
            "export_share": 30,
            "new_products": "yes",
            "digitalization_level": 5,
            "innovation_budget": "yes",
            "owner_dependency": 1,
            "succession_plan": "yes",
            "management_team": "yes",
            "deputy_exists": "yes",
        }
    },
    "Modelová datová sada B - Rostoucí": {
        "financial_file": "data/company_b.csv",
        "default_profile": {
            "largest_customer_share": 40,
            "customer_count_band": 3,
            "export_share": 15,
            "new_products": "yes",
            "digitalization_level": 3,
            "innovation_budget": "yes",
            "owner_dependency": 3,
            "succession_plan": "no",
            "management_team": "yes",
            "deputy_exists": "no",
        }
    },
    "Modelová datová sada C - Finančně napjatá": {
        "financial_file": "data/company_c.csv",
        "default_profile": {
            "largest_customer_share": 75,
            "customer_count_band": 1,
            "export_share": 0,
            "new_products": "no",
            "digitalization_level": 1,
            "innovation_budget": "no",
            "owner_dependency": 5,
            "succession_plan": "no",
            "management_team": "no",
            "deputy_exists": "no",
        }
    }
}

if data_source == "1. Modelová data":
    dataset_name = st.selectbox(
        "Vyberte modelovou datovou sadu",
        list(model_datasets.keys())
    )
    selected_model = model_datasets[dataset_name]
    financial_file = selected_model["financial_file"]
    default_profile = selected_model["default_profile"]
else:
    dataset_name = "Vlastní vstupní data"
    default_profile = {
        "largest_customer_share": 18,
        "customer_count_band": 5,
        "export_share": 25,
        "new_products": "yes",
        "digitalization_level": 4,
        "innovation_budget": "yes",
        "owner_dependency": 2,
        "succession_plan": "yes",
        "management_team": "yes",
        "deputy_exists": "yes",
    }

if data_source == "1. Modelová data":
    financial_df = pd.read_csv(financial_file)
else:
    uploaded_financial_file = st.file_uploader(
        "Nahrajte finanční CSV",
        type=["csv"]
    )

    if uploaded_financial_file is None:
        st.info("Nahrajte finanční data ve formátu CSV.")
        st.stop()

    try:
        financial_df = pd.read_csv(uploaded_financial_file)
    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        UnicodeDecodeError
    ):
        st.error("Soubor obsahuje neplatná finanční CSV data.")
        st.stop()

required_financial_columns = ["metric", "2023", "2024", "2025"]
missing_financial_columns = [
    column
    for column in required_financial_columns
    if column not in financial_df.columns
]

if missing_financial_columns:
    st.error(
        "Finanční CSV musí obsahovat sloupce: "
        + ", ".join(required_financial_columns)
        + "."
    )
    st.stop()

financial_validation_errors = validate_financial_data(financial_df)
if financial_validation_errors:
    st.error(
        "Finanční CSV neobsahuje všechny povinné metriky: "
        + "; ".join(financial_validation_errors)
    )
    st.stop()

required_metric_rows = financial_df[
    financial_df["metric"].isin(
        [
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
            "capex",
        ]
    )
]
duplicate_metrics = required_metric_rows.loc[
    required_metric_rows["metric"].duplicated(),
    "metric"
].tolist()
if duplicate_metrics:
    st.error(
        "Finanční CSV obsahuje duplicitní metriky: "
        + ", ".join(sorted(set(duplicate_metrics)))
        + "."
    )
    st.stop()

numeric_financial_values = required_metric_rows[
    ["2023", "2024", "2025"]
].apply(pd.to_numeric, errors="coerce")
if (
    numeric_financial_values.isna().to_numpy().any()
    or numeric_financial_values.isin(
        [float("inf"), float("-inf")]
    ).to_numpy().any()
):
    st.error(
        "Hodnoty finančních metrik pro roky 2023–2025 "
        "musí být platná konečná čísla."
    )
    st.stop()

# --------------------------------------------------
# VSTUPY
# --------------------------------------------------

ratios = calculate_ratios(financial_df)

with st.sidebar:

    st.header("Nefinanční vstupy")

    with st.form("nonfinancial_form"):

        largest_customer_share = st.number_input(
            "Podíl největšího zákazníka (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(default_profile["largest_customer_share"]),
            step=1.0
        )

        customer_count_band = st.slider(
            "Počet zákazníků – pásmo 1 až 5",
            min_value=1,
            max_value=5,
            value=int(default_profile["customer_count_band"])
        )

        export_share = st.number_input(
            "Podíl exportu (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(default_profile["export_share"]),
            step=1.0
        )

        new_products = st.radio(
            "Vyvádí firma nové produkty?",
            options=["yes", "no"],
            index=["yes", "no"].index(
                default_profile["new_products"]
            ),
            horizontal=True
        )

        digitalization_level = st.slider(
            "Úroveň digitalizace 1 až 5",
            min_value=1,
            max_value=5,
            value=int(default_profile["digitalization_level"])
        )

        innovation_budget = st.radio(
            "Má firma inovační rozpočet?",
            options=["yes", "no"],
            index=["yes", "no"].index(
                default_profile["innovation_budget"]
            ),
            horizontal=True
        )

        owner_dependency = st.slider(
            "Závislost na majiteli 1 až 5",
            min_value=1,
            max_value=5,
            value=int(default_profile["owner_dependency"])
        )

        succession_plan = st.radio(
            "Existuje plán nástupnictví?",
            options=["yes", "no"],
            index=["yes", "no"].index(
                default_profile["succession_plan"]
            ),
            horizontal=True
        )

        management_team = st.radio(
            "Existuje manažerský tým?",
            options=["yes", "no"],
            index=["yes", "no"].index(
                default_profile["management_team"]
            ),
            horizontal=True
        )

        deputy_exists = st.radio(
            "Existuje zástupce majitele?",
            options=["yes", "no"],
            index=["yes", "no"].index(
                default_profile["deputy_exists"]
            ),
            horizontal=True
        )

        st.form_submit_button(
            "Přepočítat profil"
        )

nonfinancial_df = pd.DataFrame(
    [
        ["largest_customer_share", largest_customer_share],
        ["customer_count_band", customer_count_band],
        ["export_share", export_share],
        ["new_products", new_products],
        ["digitalization_level", digitalization_level],
        ["innovation_budget", innovation_budget],
        ["owner_dependency", owner_dependency],
        ["succession_plan", succession_plan],
        ["management_team", management_team],
        ["deputy_exists", deputy_exists],
    ],
    columns=["field", "value"]
)

# --------------------------------------------------
# VÝPOČET DIMENZÍ
# --------------------------------------------------

active_profile = {
    "largest_customer_share": largest_customer_share,
    "customer_count_band": customer_count_band,
    "export_share": export_share,
    "new_products": new_products,
    "digitalization_level": digitalization_level,
    "innovation_budget": innovation_budget,
    "owner_dependency": owner_dependency,
    "succession_plan": succession_plan,
    "management_team": management_team,
    "deputy_exists": deputy_exists,
}

d1, d2, d3, d4, d5 = calculate_profile_dimensions(
    ratios,
    active_profile
)
overall_score = calculate_overall_profile_score(
    (d1, d2, d3, d4, d5)
)

# --------------------------------------------------
# PROFIL
# --------------------------------------------------

category = calculate_resilience_category(
    overall_score
)

red_flags = evaluate_red_flags(
    financial_df,
    nonfinancial_df
)

recommendations = generate_recommendations(
    d1,
    d2,
    d3,
    d4,
    d5,
    red_flags
)

benefit_status, benefit_reason = determine_benefit(
    overall_score,
    red_flags
)

summary_text = generate_summary(
    overall_score,
    category,
    len(red_flags),
    d1,
    d2,
    d3,
    d4,
    d5
)

analysis = build_dimension_analysis(
    d1,
    d2,
    d3,
    d4,
    d5
)

strengths = analysis["strengths"]
risks = analysis["risks"]

# --------------------------------------------------
# HERO KARTA
# --------------------------------------------------

st.header("1. Přehled", anchor="sekce-prehled")

score_color = get_score_color(
    overall_score
)

score_icon = get_score_icon(
    overall_score
)
red_flags_pill_class = (
    "resilience-pill-risk"
    if red_flags
    else "resilience-pill-positive"
)
benefit_pill_class = (
    "resilience-pill-positive"
    if benefit_status == "Potenciálně splněno"
    else "resilience-pill-risk"
)

st.markdown(
    f"""
    <div class="resilience-hero" style="--score-color: {score_color};">
        <div class="resilience-hero-top">
            <div>
                <p class="resilience-eyebrow">Profil odolnosti</p>
                <h2 class="resilience-title">{dataset_name}</h2>
                <p class="resilience-subtitle">{score_icon} {category}</p>
            </div>
            <div class="resilience-score">
                <span class="resilience-score-value">{overall_score:.1f}</span>
                <span class="resilience-score-max">/ 100</span>
            </div>
        </div>
        <div class="resilience-track">
            <div class="resilience-track-fill" style="width: {overall_score}%;"></div>
        </div>
        <div class="resilience-hero-bottom">
            <div class="resilience-status">
                <span class="resilience-pill {red_flags_pill_class}">🚨 Red Flags: {len(red_flags)}</span>
                <span class="resilience-pill {benefit_pill_class}">🎁 Benefit: {benefit_status}</span>
            </div>
            <span class="resilience-caption">Celkové skóre odolnosti</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

gauge_fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=overall_score,
        title={"text": "Celkové skóre odolnosti"},
        number={
            "suffix": " / 100",
            "font": {"size": 30, "color": "#0050A0"}
        },
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": "#627487"
            },
            "bar": {
                "color": "#0050A0",
                "thickness": 0.25
            },
            "bgcolor": "#FFFFFF",
            "borderwidth": 1,
            "bordercolor": "#DFE6ED",
            "steps": [
                {"range": [0, 40], "color": "#D93025"},
                {"range": [40, 60], "color": "#FF6B00"},
                {"range": [60, 75], "color": "#FDD835"},
                {"range": [75, 100], "color": "#1E8E3E"}
            ],
            "threshold": {
                "line": {"color": "#0050A0", "width": 4},
                "thickness": 0.75,
                "value": overall_score
            }
        }
    )
)

gauge_fig.update_layout(
    height=280,
    margin={"t": 55, "b": 15, "l": 35, "r": 35},
    paper_bgcolor="rgba(0,0,0,0)",
    font={"color": "#172B3F"}
)

st.plotly_chart(
    gauge_fig,
    width="stretch",
    config={"displayModeBar": False}
)

st.divider()

st.header("2. Výsledek", anchor="sekce-vysledek")

# --------------------------------------------------
# SHRNUTÍ
# --------------------------------------------------

st.subheader("Manažerské shrnutí")

st.info(summary_text)

st.metric(
    "Kategorie odolnosti",
    category
)

st.subheader("Benefit")

if benefit_status == "Potenciálně splněno":
    st.success(benefit_reason)
else:
    st.warning(benefit_reason)

st.divider()

# --------------------------------------------------
# ANALÝZA
# --------------------------------------------------

st.header("3. Analýza", anchor="sekce-analyza")

# --------------------------------------------------
# RADAR
# --------------------------------------------------

st.header("🎯 Radar profilu")

fig = go.Figure()

fig.add_trace(
    go.Scatterpolar(
        r=[
            d1,
            d2,
            d3,
            d4,
            d5
        ],
        theta=[
            "Finanční stabilita",
            "Výkonnost",
            "Investice a rozvoj",
            "Obchodní model",
            "Kontinuita řízení"
        ],
        fill="toself",
        fillcolor="rgba(0,80,160,0.22)",
        mode="lines+markers",
        line=dict(
            color="#0050A0",
            width=4
        ),
        marker=dict(
            color="#FF6B00",
            size=9,
            line=dict(
                color="#FFFFFF",
                width=1
            )
        )
    )
)

fig.update_layout(
    height=650,
    showlegend=False,
    polar=dict(
        radialaxis=dict(
            range=[0, 100],
            visible=True
        )
    )
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.header("📊 Benchmark")

benchmark_scores = {
    name: calculate_dataset_score(
        config["financial_file"],
        config["default_profile"]
    )
    for name, config in model_datasets.items()
}

if data_source == "1. Modelová data":
    benchmark_scores[dataset_name] = overall_score
    highlighted_label = dataset_name
else:
    highlighted_label = "Aktuálně hodnocená data"
    benchmark_scores[highlighted_label] = overall_score

benchmark_labels = list(benchmark_scores.keys())
benchmark_values = list(benchmark_scores.values())
benchmark_colors = [
    "#FF6B00" if label == highlighted_label else "#91A4B5"
    for label in benchmark_labels
]

benchmark_fig = go.Figure(
    go.Bar(
        x=benchmark_values,
        y=benchmark_labels,
        orientation="h",
        marker_color=benchmark_colors,
        text=[f"{score:.1f}" for score in benchmark_values],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Skóre: %{x:.1f}<extra></extra>"
    )
)

benchmark_fig.update_layout(
    height=300,
    showlegend=False,
    xaxis=dict(
        title="Celkové skóre",
        range=[0, 110],
        dtick=25
    ),
    yaxis=dict(
        autorange="reversed"
    ),
    margin=dict(
        l=20,
        r=40,
        t=20,
        b=40
    )
)

st.plotly_chart(
    benchmark_fig,
    width="stretch"
)

st.divider()
st.subheader("What-If simulace")
st.caption(
    "Upravte vybrané předpoklady a porovnejte simulovaný výsledek "
    "s původním profilem. Původní vstupy zůstávají beze změny."
)

what_if_key = dataset_name.replace(" ", "_")

simulation_inputs_left, simulation_inputs_right = st.columns(2)

with simulation_inputs_left:
    simulated_digitalization_level = st.slider(
        "Simulovaná úroveň digitalizace",
        min_value=1,
        max_value=5,
        value=int(active_profile["digitalization_level"]),
        key=f"what_if_{what_if_key}_digitalization_level"
    )

    simulated_owner_dependency = st.slider(
        "Simulovaná závislost na majiteli",
        min_value=1,
        max_value=5,
        value=int(active_profile["owner_dependency"]),
        key=f"what_if_{what_if_key}_owner_dependency"
    )

    simulated_largest_customer_share = st.number_input(
        "Simulovaný podíl největšího zákazníka (%)",
        min_value=0.0,
        max_value=100.0,
        value=float(active_profile["largest_customer_share"]),
        step=1.0,
        key=f"what_if_{what_if_key}_largest_customer_share"
    )

with simulation_inputs_right:
    simulated_succession_plan = st.radio(
        "Simulovaný plán nástupnictví",
        options=["yes", "no"],
        index=["yes", "no"].index(
            active_profile["succession_plan"]
        ),
        horizontal=True,
        key=f"what_if_{what_if_key}_succession_plan"
    )

    simulated_management_team = st.radio(
        "Simulovaný manažerský tým",
        options=["yes", "no"],
        index=["yes", "no"].index(
            active_profile["management_team"]
        ),
        horizontal=True,
        key=f"what_if_{what_if_key}_management_team"
    )

    simulated_deputy_exists = st.radio(
        "Simulovaný zástupce majitele",
        options=["yes", "no"],
        index=["yes", "no"].index(
            active_profile["deputy_exists"]
        ),
        horizontal=True,
        key=f"what_if_{what_if_key}_deputy_exists"
    )

simulated_profile = active_profile.copy()
simulated_profile.update(
    {
        "digitalization_level": simulated_digitalization_level,
        "owner_dependency": simulated_owner_dependency,
        "largest_customer_share": simulated_largest_customer_share,
        "succession_plan": simulated_succession_plan,
        "management_team": simulated_management_team,
        "deputy_exists": simulated_deputy_exists,
    }
)

simulated_dimensions = calculate_profile_dimensions(
    ratios,
    simulated_profile
)
simulated_d3, simulated_d4, simulated_d5 = simulated_dimensions[2:]
simulated_score = calculate_overall_profile_score(
    (d1, d2, simulated_d3, simulated_d4, simulated_d5)
)
score_difference = round(simulated_score - overall_score, 1)

original_state_card, simulated_state_card = st.columns(2)

with original_state_card:
    with st.container(border=True):
        st.subheader("Původní stav")
        st.metric(
            "Celkové skóre",
            f"{overall_score:.1f}"
        )
        dimension_columns = st.columns(3)
        dimension_columns[0].metric("D3", f"{d3:.1f}")
        dimension_columns[1].metric("D4", f"{d4:.1f}")
        dimension_columns[2].metric("D5", f"{d5:.1f}")

with simulated_state_card:
    with st.container(border=True):
        st.subheader("Simulovaný stav")
        st.metric(
            "Celkové skóre",
            f"{simulated_score:.1f}",
            delta=f"{score_difference:+.1f} bodů",
            delta_color="normal"
        )
        dimension_columns = st.columns(3)
        dimension_columns[0].metric("D3", f"{simulated_d3:.1f}")
        dimension_columns[1].metric("D4", f"{simulated_d4:.1f}")
        dimension_columns[2].metric("D5", f"{simulated_d5:.1f}")

st.subheader("Top 3 opatření s nejvyšším dopadem")
st.caption(
    "Každý scénář mění jeden vstup a skóre přepočítává stejnou "
    "logikou jako profil odolnosti."
)

improvement_scenarios = []
current_digitalization = int(active_profile["digitalization_level"])
if current_digitalization < 5:
    improvement_scenarios.append(
        ("Zvýšit digitalizaci o 1 stupeň", "digitalization_level",
         current_digitalization + 1)
    )

current_owner_dependency = int(active_profile["owner_dependency"])
if current_owner_dependency > 1:
    improvement_scenarios.append(
        ("Snížit závislost na majiteli o 1 stupeň", "owner_dependency",
         current_owner_dependency - 1)
    )

current_customer_share = float(
    active_profile["largest_customer_share"]
)
if current_customer_share > 0:
    reduction = min(10.0, current_customer_share)
    improvement_scenarios.append(
        (
            f"Snížit podíl největšího zákazníka o {reduction:g} p. b.",
            "largest_customer_share",
            max(0.0, current_customer_share - 10.0)
        )
    )

for field, action_name in (
    ("succession_plan", "Připravit plán nástupnictví"),
    ("management_team", "Zavést manažerský tým"),
    ("deputy_exists", "Určit zástupce majitele"),
):
    if active_profile[field] != "yes":
        improvement_scenarios.append(
            (action_name, field, "yes")
        )

ranked_improvements = []
for action_name, field, new_value in improvement_scenarios:
    action_profile = active_profile.copy()
    action_profile[field] = new_value
    action_dimensions = calculate_profile_dimensions(
        ratios,
        action_profile
    )
    action_score = calculate_overall_profile_score(
        action_dimensions
    )
    ranked_improvements.append(
        {
            "name": action_name,
            "score": action_score,
            "increase": round(action_score - overall_score, 1)
        }
    )

ranked_improvements.sort(
    key=lambda action: action["increase"],
    reverse=True
)
top_improvements = ranked_improvements[:3]

if top_improvements:
    improvement_columns = st.columns(len(top_improvements))

    for index, (column, action) in enumerate(
        zip(improvement_columns, top_improvements),
        start=1
    ):
        with column:
            with st.container(border=True):
                st.markdown(
                    (
                        f'<div style="color:#1E8E3E;font-weight:700;'
                        f'font-size:0.85rem;margin-bottom:0.5rem;">'
                        f'OPATŘENÍ {index}</div>'
                    ),
                    unsafe_allow_html=True
                )
                st.markdown(f"#### {action['name']}")
                st.metric(
                    "Očekávané zvýšení skóre",
                    f"+{action['increase']:.1f}"
                )
                score_columns = st.columns(2)
                score_columns[0].metric(
                    "Původní skóre",
                    f"{overall_score:.1f}"
                )
                score_columns[1].metric(
                    "Nové skóre",
                    f"{action['score']:.1f}"
                )
else:
    st.info(
        "V dostupných modelových změnách už není pro aktuální "
        "profil další opatření ke zlepšení skóre."
    )

st.subheader("🤖 AI Konzultant")
ai_interpretation = generate_ai_interpretation(
    overall_score=overall_score,
    category=category,
    d1=d1,
    d2=d2,
    d3=d3,
    d4=d4,
    d5=d5,
    red_flags=red_flags,
    recommendations=recommendations,
    top_actions=top_improvements,
    simulated_gain=score_difference
)

with st.container(border=True):
    st.markdown(
        (
            '<div style="color:#0050A0;font-weight:700;'
            'margin-bottom:0.65rem;">🤖 Manažerské vyhodnocení</div>'
        ),
        unsafe_allow_html=True
    )
    st.markdown(ai_interpretation)

# --------------------------------------------------
# SILNÉ STRÁNKY
# --------------------------------------------------

st.header("✅ Silné stránky")

if strengths:

    for item in strengths:
        st.success(item)

else:

    st.info(
        "Nebyly identifikovány výrazně nadprůměrné oblasti."
    )

# --------------------------------------------------
# RIZIKA
# --------------------------------------------------

st.header("⚠️ Rizikové oblasti")

if risks:

    for item in risks:
        st.warning(item)

else:

    st.success(
        "Nebyly identifikovány významné rizikové oblasti."
    )

# --------------------------------------------------
# RED FLAGS
# --------------------------------------------------

st.subheader("Red Flags")

if red_flags:
    for flag in red_flags:
        st.error(flag)
else:
    st.success(
        "Nebyly identifikovány žádné kritické signály."
    )

st.divider()

# --------------------------------------------------
# DÍLČÍ SKÓRE
# --------------------------------------------------

st.header("4. Detail", anchor="sekce-detail")

st.subheader("Dílčí skóre")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Finanční stabilita",
    f"{get_score_icon(d1)} {d1}"
)

c2.metric(
    "Výkonnost",
    f"{get_score_icon(d2)} {d2}"
)

c3.metric(
    "Investice",
    f"{get_score_icon(d3)} {d3}"
)

c4.metric(
    "Obchodní model",
    f"{get_score_icon(d4)} {d4}"
)

c5.metric(
    "Kontinuita řízení",
    f"{get_score_icon(d5)} {d5}"
)

# --------------------------------------------------
# DETAIL DIMENZÍ
# --------------------------------------------------

st.header("🔍 Detail dimenzí")

with st.expander(
    f"{get_score_icon(d1)} Finanční stabilita a likvidita ({d1} bodů)",
    expanded=False
):

    st.markdown("### Vstupní ukazatele")

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "Current Ratio",
            format_ratio(ratios["current_ratio"], ".2f")
        )

        st.metric(
            "Quick Ratio",
            format_ratio(ratios["quick_ratio"], ".2f")
        )

    with c2:

        st.metric(
            "Equity Ratio",
            format_ratio(ratios["equity_ratio"], ".1%")
        )

        st.metric(
            "Debt Ratio",
            format_ratio(ratios["debt_ratio"], ".1%")
        )

    st.caption(
        """
        Hodnocena je schopnost firmy dostát svým závazkům,
        úroveň zadlužení a finanční stabilita.
        """
    )


with st.expander(
    f"{get_score_icon(d2)} Výkonnost a stabilita hospodaření ({d2} bodů)",
    expanded=False
):

    st.markdown("### Vstupní ukazatele")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.metric(
            "EBIT marže",
            format_ratio(ratios["ebit_margin"], ".1%")
        )

    with c2:

        st.metric(
            "Čistá marže",
            format_ratio(ratios["net_margin"], ".1%")
        )

    with c3:

        st.metric(
            "Růst tržeb",
            format_ratio(ratios["revenue_growth"], ".1%")
        )

    st.caption(
        """
        Hodnocena je schopnost firmy vytvářet zisk
        a dlouhodobě růst.
        """
    )


with st.expander(
    f"{get_score_icon(d3)} Investice a rozvoj ({d3} bodů)",
    expanded=False
):

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "CAPEX / Tržby",
            format_ratio(ratios["capex_ratio"], ".1%")
        )

        st.metric(
            "Digitalizace",
            f"{digitalization_level}/5"
        )

    with c2:

        st.metric(
            "Inovační rozpočet",
            innovation_budget.upper()
        )

        st.metric(
            "Nové produkty",
            new_products.upper()
        )

    st.caption(
        """
        Hodnocena je ochota firmy investovat,
        inovovat a připravovat se na budoucí růst.
        """
    )


with st.expander(
    f"{get_score_icon(d4)} Odolnost obchodního modelu ({d4} bodů)",
    expanded=False
):

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "Největší zákazník",
            f"{largest_customer_share:.0f}%"
        )

        st.metric(
            "Počet zákazníků",
            customer_count_band
        )

    with c2:

        st.metric(
            "Export",
            f"{export_share:.0f}%"
        )

        st.metric(
            "Nové produkty",
            new_products.upper()
        )

    st.caption(
        """
        Hodnocena je diverzifikace zákazníků,
        obchodní stabilita a závislost na jednotlivých odběratelích.
        """
    )


with st.expander(
    f"{get_score_icon(d5)} Kontinuita řízení ({d5} bodů)",
    expanded=False
):

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "Závislost na majiteli",
            owner_dependency
        )

        st.metric(
            "Nástupnictví",
            succession_plan.upper()
        )

    with c2:

        st.metric(
            "Management tým",
            management_team.upper()
        )

        st.metric(
            "Zástupce",
            deputy_exists.upper()
        )

    st.caption(
        """
        Hodnocena je schopnost firmy fungovat
        i při výpadku klíčových osob.
        """
    )

# --------------------------------------------------
# DOPORUČENÍ
# --------------------------------------------------

st.divider()

st.header("5. Doporučení", anchor="sekce-doporuceni")

if st.button(
    "📄 Vygenerovat PDF report"
):

    with tempfile.TemporaryDirectory(
        prefix="odolna_firma_"
    ) as report_directory:
        radar_image = os.path.join(
            report_directory,
            "radar.png"
        )
        pdf_file = os.path.join(
            report_directory,
            "odolna_firma_report.pdf"
        )

        fig.write_image(
            radar_image,
            width=1200,
            height=800
        )

        create_pdf_report(
            output_file=pdf_file,
            dataset_name=dataset_name,
            score=overall_score,
            category=category,
            summary_text=summary_text,
            d1=d1,
            d2=d2,
            d3=d3,
            d4=d4,
            d5=d5,
            recommendations=recommendations,
            red_flags=red_flags,
            benefit_status=benefit_status,
            benefit_reason=benefit_reason,
            radar_image=radar_image
        )

        with open(pdf_file, "rb") as pdf:
            pdf_data = pdf.read()

    st.download_button(
        "⬇️ Stáhnout PDF",
        pdf_data,
        file_name="odolna_firma_report.pdf",
        mime="application/pdf"
    )

st.header("💡 Doporučení")

if recommendations:

    for recommendation in recommendations:

        st.info(recommendation)

else:

    st.success(
        "Nebyla vygenerována žádná prioritní doporučení."
    )

# --------------------------------------------------
# FINANČNÍ DATA
# --------------------------------------------------

st.divider()

st.header("6. Data", anchor="sekce-data")

st.header("💰 Finanční údaje")

st.dataframe(
    financial_df,
    width="stretch"
)

# --------------------------------------------------
# NEFINANČNÍ DATA
# --------------------------------------------------

st.header("🏢 Nefinanční údaje")

st.dataframe(
    nonfinancial_df.assign(
        value=nonfinancial_df["value"].astype(str)
    ),
    width="stretch"
)

# --------------------------------------------------
# METODIKA
# --------------------------------------------------

st.divider()

st.header("7. Metodika", anchor="sekce-metodika")

st.markdown(
"""
### Charakter modelu

Model představuje studentskou demonstrační aplikaci
pro orientační posouzení odolnosti podniku.

### Hodnocené oblasti

1. Finanční stabilita a likvidita
2. Výkonnost a stabilita hospodaření
3. Investice a rozvoj
4. Odolnost obchodního modelu
5. Kontinuita řízení

### Upozornění

Výsledek:

- není ratingem společnosti,
- nepředstavuje úvěrové rozhodnutí,
- nepředstavuje investiční doporučení,
- nezakládá nárok na financování,
- nezakládá nárok na benefit.

Pracuje s modelovými daty a pracovními hranicemi,
které by v produkčním prostředí vyžadovaly kalibraci.
"""
)
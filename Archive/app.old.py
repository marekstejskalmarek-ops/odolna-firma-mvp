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
    generate_summary
)

st.set_page_config(
    page_title="Odolná firma",
    layout="wide"
)

st.title("Odolná firma")

st.markdown("""
### Diagnostický profil firmy

Výsledek má indikativní a vzdělávací charakter.
Nenahrazuje úvěrové rozhodnutí,
interní hodnocení banky ani individuální
finanční poradenství.
""")

#
# výběr firmy
#

company = st.selectbox(
    "Vyberte modelovou firmu",
    [
        "Firma A - Stabilní",
        "Firma B - Rostoucí",
        "Firma C - Finančně napjatá"
    ]
)

if company == "Firma A - Stabilní":

    financial_file = "data/company_a.csv"
    nonfinancial_file = "data/company_a_nonfinancial.csv"

elif company == "Firma B - Rostoucí":

    financial_file = "data/company_b.csv"
    nonfinancial_file = "data/company_b_nonfinancial.csv"

else:

    financial_file = "data/company_c.csv"
    nonfinancial_file = "data/company_c_nonfinancial.csv"

financial_df = pd.read_csv(financial_file)
nonfinancial_df = pd.read_csv(nonfinancial_file)

#
# výpočty
#

ratios = calculate_ratios(financial_df)

largest_customer_share = float(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "largest_customer_share",
        "value"
    ].iloc[0]
)

customer_count_band = int(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "customer_count_band",
        "value"
    ].iloc[0]
)

export_share = float(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "export_share",
        "value"
    ].iloc[0]
)

new_products = str(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "new_products",
        "value"
    ].iloc[0]
)

digitalization_level = int(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "digitalization_level",
        "value"
    ].iloc[0]
)

innovation_budget = str(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "innovation_budget",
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

succession_plan = str(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "succession_plan",
        "value"
    ].iloc[0]
)

management_team = str(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "management_team",
        "value"
    ].iloc[0]
)

deputy_exists = str(
    nonfinancial_df.loc[
        nonfinancial_df["field"]
        == "deputy_exists",
        "value"
    ].iloc[0]
)

#
# dimenze
#

d1 = calculate_dimension_1(ratios)

d2 = calculate_dimension_2(ratios)

d3 = calculate_dimension_3(
    ratios["capex_ratio"],
    digitalization_level,
    innovation_budget,
    new_products
)

d4 = calculate_dimension_4(
    largest_customer_share,
    customer_count_band,
    export_share,
    new_products
)

d5 = calculate_dimension_5(
    owner_dependency,
    succession_plan,
    management_team,
    deputy_exists
)

overall_score = round(
    (
        d1 +
        d2 +
        d3 +
        d4 +
        d5
    ) / 5,
    1
)

#
# profil
#

category = calculate_resilience_category(
    overall_score
)

red_flags = evaluate_red_flags(
    financial_df,
    nonfinancial_df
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

benefit_status, benefit_reason = determine_benefit(
    overall_score,
    red_flags
)

#
# dashboard
#

st.header("Výsledkový profil")

if overall_score >= 75:

    score_color = "#1e8e3e"

elif overall_score >= 60:

    score_color = "#f4b400"

elif overall_score >= 40:

    score_color = "#ff8f00"

else:

    score_color = "#d93025"

st.markdown(
    f"""
    <div style="
        padding:25px;
        border-radius:12px;
        background-color:#f8f9fa;
        border-left:10px solid {score_color};
        margin-bottom:20px;
    ">

    <h1 style="margin:0;">
        {overall_score} bodů
    </h1>

    <h3>
        {category}
    </h3>

    <p>
        Kritické signály: <b>{len(red_flags)}</b>
    </p>

    <p>
        Benefit: <b>{benefit_status}</b>
    </p>

    </div>
    """,
    unsafe_allow_html=True
)

st.subheader("Manažerské shrnutí")

st.info(summary_text)

#
# radar
#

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

        fillcolor="rgba(39,110,241,0.35)",

        line=dict(
            color="rgb(39,110,241)",
            width=4
        ),

        marker=dict(
            size=10
        ),

        name="Profil"
    )
)

fig.update_layout(

    height=650,

    polar=dict(

        bgcolor="white",

        radialaxis=dict(
            visible=True,
            range=[0, 100],
            tickvals=[20, 40, 60, 80, 100]
        )
    ),

    margin=dict(
        l=40,
        r=40,
        t=40,
        b=40
    ),

    showlegend=False
)


st.plotly_chart(
    fig,
    use_container_width=True
)

#
# dimenze
#

st.header("Dílčí skóre")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "D1",
    d1
)

c2.metric(
    "D2",
    d2
)

c3.metric(
    "D3",
    d3
)

c4.metric(
    "D4",
    d4
)

c5.metric(
    "D5",
    d5
)

#
# doporučení
#

recommendations = generate_recommendations(
    d1,
    d2,
    d3,
    d4,
    d5,
    red_flags
)

st.header("Prioritní doporučení")

for recommendation in recommendations:

    st.info(
        recommendation
    )

#
# red flags
#

st.header("Kritické signály")

if red_flags:

    for flag in red_flags:

        st.error(flag)

else:

    st.success(
        "Nebyly identifikovány žádné kritické signály."
    )

#
# benefit
#

st.header("Potenciální benefit")

st.write(benefit_reason)

#
# finanční data
#

st.header("Finanční údaje")

st.dataframe(
    financial_df,
    use_container_width=True
)

st.header("Nefinanční údaje")

st.dataframe(
    nonfinancial_df,
    use_container_width=True
)

#
# metodika
#

with st.expander("Metodika a omezení"):

    st.markdown("""
    Model představuje ilustrativní
    studentskou demonstraci.

    Skóre nepředstavuje rating.

    Nezakládá nárok na úvěr.

    Nezakládá nárok na benefit.

    Veškeré hranice jsou pracovní
    a vyžadují budoucí kalibraci.
    """)
    
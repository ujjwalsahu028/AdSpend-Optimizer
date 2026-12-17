from datetime import date
import pandas as pd
import plotly.express as px
import streamlit as st
from src.config import ROOT
from src.database import build, query
from src.data_validation import validate
from src.metrics import report, funnel
from src.insights import actions
from src.waste_detection import review
from src.optimization import defaults
from src.scenarios import compare

st.set_page_config(
    page_title="AdSpend Optimizer", layout="wide", page_icon=":material/monitoring:"
)
pages = [
    "Executive Overview",
    "Campaign Performance",
    "Channel Intelligence",
    "Conversion Funnel",
    "Customer Acquisition",
    "Marketing Waste Detection",
    "Attribution Analysis",
    "Budget Optimizer",
    "Scenario Comparison",
    "SQL Analytics Explorer",
    "Data Quality & Methodology",
]


@st.cache_data(show_spinner="Building and checking the synthetic ledger…")
def snapshot():
    db = build()
    try:
        return query(db), validate(db)
    finally:
        db.close()


@st.cache_data(max_entries=12)
def sql_result(name, margin):
    db = build()
    try:
        return query(db, name, margin)
    finally:
        db.close()


def table(frame, name):
    st.dataframe(frame.round(4), hide_index=True, width="stretch")
    st.download_button(
        "Download " + name.replace("_", " "),
        frame.to_csv(index=False),
        name + ".csv",
        "text/csv",
        on_click="ignore",
    )


def plot(data, x, y, color=None, line=False):
    fig = (px.line if line else px.bar)(
        data,
        x=x,
        y=y,
        color=color,
        color_discrete_sequence=["#09796F", "#345383", "#C07336", "#815999", "#569CAF"],
    )
    fig.update_layout(
        height=330,
        margin=dict(l=5, r=10, t=15, b=10),
        legend=dict(orientation="h", title=None, y=-0.28),
        xaxis_title=None,
        barmode="group",
    )
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def cards(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value, border=True)


def format_metric(value, suffix=""):
    return "—" if pd.isna(value) else f"{value:,.2f}{suffix}"


def planning(data, margin, summary):
    st.info(
        "Hypothetical monthly plan · Assumed response curves. No causal or guaranteed uplift."
    )
    left, right = st.columns(2)
    budget = left.number_input("Monthly budget · SGD", 1, 1000000000, 100000)
    objective = right.selectbox("Maximize", ["contribution", "conversions"])
    st.caption(
        "Enable channels and set spending floors and caps. Expected orders = a × ln(1 + spend / k). Value is SGD per order. Disabled channels receive zero."
    )
    p = st.data_editor(
        defaults(), disabled=["channel"], hide_index=True, key="assumptions"
    )
    try:
        totals, detail = compare(p, data, budget, margin, objective)
    except ValueError as error:
        st.warning(str(error))
        return
    best = totals.iloc[-1]
    cards(
        [
            ("Expected orders", f"{best.conversions:,.1f}"),
            ("Modeled revenue", f"{best.revenue:,.0f}"),
            ("Contribution", f"{best.contribution:,.0f}"),
            (objective.title() + " vs history", f"{best.change_vs_history:+,.1f}"),
        ]
    )
    st.caption(
        "Historical mix rescales full-year shares. Equal uses all five channels. Both use the same assumed curves. Headroom measures unused capacity in SGD."
    )
    if not totals.within_limits.all():
        st.warning(
            "Some reference mixes violate limits. Check within_limits before comparing."
        )
    if summary:
        table(totals, "scenario_totals")
        st.subheader("Sensitivity to weaker response")
        st.caption(
            "Hold each allocation fixed and reduce one channel's expected orders. Compare the resulting contribution with the original plan."
        )
        channel = st.selectbox("Channel under stress", p.channel.tolist())
        haircut = st.slider("Order reduction (%)", 0, 100, 20)
        stress = detail.loc[detail.channel == channel, ["scenario", "revenue"]].rename(
            columns={"revenue": "exposed_sales"}
        )
        stress = totals[["scenario", "contribution", "within_limits"]].merge(
            stress, on="scenario"
        )
        stress["contribution_change"] = -stress.exposed_sales * margin * haircut / 100
        stress["stressed_contribution"] = (
            stress.contribution + stress.contribution_change
        )
        table(stress, "response_sensitivity")
        plot(detail, "channel", "spend", "scenario")
    else:
        plot(detail, "channel", "spend", "scenario")
        table(totals, "scenario_totals")
    delta = best.conversions - totals.iloc[0].conversions
    st.write(
        f"The plan changes volume by {delta:+,.1f} orders against the historical mix. Check fulfillment capacity and test the assumed response before shifting spend."
    )
    table(
        detail.merge(p, on="channel").assign(
            margin=margin, objective=objective, budget=budget
        ),
        "hypothetical_allocations",
    )


def history(data, margin, index):
    period = st.sidebar.date_input(
        "Period",
        (date(2025, 1, 1), date(2025, 12, 31)),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31),
    )
    if len(period) != 2:
        st.info("Choose an end date.")
        return
    mask = data.day.between(*map(str, period))
    for field in ["channel", "campaign", "region", "device", "segment"]:
        selected = st.sidebar.multiselect(field.title(), sorted(data[field].unique()))
        if selected:
            mask &= data[field].isin(selected)
    d = data[mask]
    if d.empty:
        st.info("No active campaign days match. Clear a filter or widen the period.")
        return
    st.caption(
        f"{period[0]} – {period[1]}  ·  {d.campaign.nunique()} campaigns  ·  {len(d):,} active campaign days  ·  Rates shown as fractions"
    )
    campaigns = report(d, "campaign", margin)
    channels = report(d, "channel", margin)
    monthly = report(d, "month", margin).sort_values("month")
    stages = funnel(d)
    with st.sidebar.expander("Review thresholds"):
        minimum = st.number_input("Spend floor", 0, value=1000)
        clicks = st.number_input("Click floor", 1, value=500)
        rate = st.slider("CVR floor (%)", 0.0, 20.0, 2.0) / 100
    flags = review(campaigns, minimum, clicks, rate)
    if index == 0:
        total = report(d.assign(scope="all"), "scope", margin).iloc[0]
        cards(
            [
                ("Spend", f"{total.spend:,.0f}"),
                ("Attributed revenue", f"{total.revenue:,.0f}"),
                ("ROAS", format_metric(total.ROAS, "×")),
                ("Blended CAC", format_metric(total.CAC)),
            ]
        )
        st.subheader("Monthly economics")
        plot(monthly, "month", ["spend", "revenue", "contribution"], line=True)
        st.subheader("Management review")
        st.caption(
            f"{(flags.status == 'Investigate').sum()} campaigns meet the investigation rule. Showing up to three by lowest contribution."
        )
        for message in actions(flags, stages):
            st.markdown(message)
        table(monthly, "monthly_report")
    elif index == 1:
        plot(campaigns.head(10), "campaign", "ROAS")
        table(campaigns, "campaign_ranking")
    elif index == 2:
        plot(channels, "channel", "contribution")
        table(channels, "channel_economics")
        trend = report(d, ["month", "channel"], margin).sort_values("month")
        plot(trend, "month", "CAC", "channel", True)
        table(trend, "channel_months")
    elif index == 3:
        plot(stages, "stage", "volume")
        table(stages, "funnel")
        for message in actions(flags.iloc[:0], stages):
            st.markdown(message)
    elif index == 4:
        st.caption(
            "All spend divided by first recorded buyers. Repeat orders do not earn new acquisition credit."
        )
        plot(channels, "channel", ["acquired", "repeat_orders"])
        table(
            channels[["channel", "spend", "acquired", "repeat_orders", "CAC", "CPA"]],
            "acquisition",
        )
    elif index == 5:
        st.caption(
            "Below either floor, evidence is insufficient. Above both floors, negative contribution or low CVR prompts investigation. Historical loss uses the selected margin. Thresholds are screening heuristics."
        )
        table(
            flags[
                [
                    "campaign",
                    "status",
                    "historical_loss",
                    "spend",
                    "clicks",
                    "CVR",
                    "contribution",
                    "ROAS",
                ]
            ],
            "review_queue",
        )
    else:
        st.caption(
            "Single recorded checkout campaign receives full credit. No earlier journey is observed. Credit does not measure incremental sales."
        )
        cards(
            [
                ("Order credits", f"{d.conversions.sum():,}"),
                ("Ledger purchases", f"{d.purchases.sum():,}"),
            ]
        )
        plot(channels, "channel", "revenue")
        table(channels[["channel", "conversions", "revenue", "ROAS"]], "attribution")


def main():
    st.sidebar.title("AdSpend Optimizer")
    page = st.sidebar.radio("Workspace", pages)
    index = pages.index(page)
    margin = st.sidebar.slider("Contribution margin (%)", 0, 100, 40) / 100
    st.title(page)
    st.caption("Synthetic e-commerce ledger  ·  Jan–Dec 2025  ·  SGD  ·  Seed 2025")
    data, checks = snapshot()
    if index < 7:
        history(data, margin, index)
    elif index < 9:
        planning(data, margin, index == 8)
    elif index == 9:
        questions = {
            "campaign_performance": "Which campaigns lead ROAS within each channel?",
            "channel_roi": "Which channels yield the highest contribution ROI?",
            "acquisition_cost": "Where is blended CAC lowest?",
            "wasted_spend": "Which high-spend campaigns convert poorly?",
            "funnel_analysis": "Where are lead losses largest?",
            "segment_sales": "Which audiences generate the most revenue?",
            "revenue_share": "How concentrated is attributed revenue?",
            "rolling": "How does seven-day efficiency evolve?",
            "declines": "Where has monthly conversion fallen?",
            "loss_review": "Which measured campaigns show a shortfall?",
        }
        name = st.selectbox(
            "Full-year business question", list(questions), format_func=questions.get
        )
        st.code((ROOT / "sql" / (name + ".sql")).read_text(), language="sql")
        table(sql_result(name, margin), name)
    else:
        st.success("Passed · " + ", ".join(checks))
        st.caption(
            f"{len(data):,} daily rows · {data.purchases.sum():,} orders · {data.acquired.sum():,} first purchases"
        )
        for name in ["methodology", "data_dictionary"]:
            st.markdown((ROOT / "docs" / (name + ".md")).read_text(encoding="utf-8"))


main()

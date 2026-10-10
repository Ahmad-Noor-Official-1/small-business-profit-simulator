"""Small Business Profit Simulator

A beginner-friendly Streamlit dashboard for estimating monthly business performance.
All calculations are estimates, not accounting, tax, or investment advice.
"""

import math
from io import BytesIO

import pandas as pd
import streamlit as st


# ----------------------------- Page setup ----------------------------------
st.set_page_config(
    page_title="Small Business Profit Simulator",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.7rem; padding-bottom: 2.5rem;}
      .hero {
        padding: 1.35rem 1.5rem; border-radius: 16px; margin-bottom: 1rem;
        background: linear-gradient(115deg, #102a43 0%, #176b65 100%);
        color: white;
      }
      .hero h1 {color: white; font-size: 2.05rem; margin: 0 0 .35rem 0;}
      .hero p {color: #e5f4f2; margin: 0; font-size: 1rem;}
      .small-note {color: #7b8794; font-size: .86rem;}
      div[data-testid="stMetric"] {border: 1px solid rgba(128,128,128,.22); padding: 14px 16px; border-radius: 12px;}
    </style>
    """,
    unsafe_allow_html=True,
)


def money(value: float) -> str:
    """Format an amount in Pakistani rupees."""
    return f"Rs {value:,.0f}"


def calculate(
    units: float,
    price: float,
    variable_cost: float,
    fixed_cost: float,
) -> dict:
    """Calculate revenue, costs, contribution, profit, and break-even point."""
    revenue = units * price
    variable_total = units * variable_cost
    total_cost = variable_total + fixed_cost
    profit = revenue - total_cost
    contribution_per_unit = price - variable_cost
    break_even_units = (
        math.ceil(fixed_cost / contribution_per_unit)
        if contribution_per_unit > 0
        else None
    )
    margin_pct = (profit / revenue * 100) if revenue > 0 else None
    contribution_margin_pct = (
        contribution_per_unit / price * 100 if price > 0 else None
    )
    return {
        "units": units,
        "price": price,
        "variable_cost": variable_cost,
        "revenue": revenue,
        "variable_total": variable_total,
        "fixed_cost": fixed_cost,
        "total_cost": total_cost,
        "profit": profit,
        "contribution_per_unit": contribution_per_unit,
        "break_even_units": break_even_units,
        "margin_pct": margin_pct,
        "contribution_margin_pct": contribution_margin_pct,
    }


# ------------------------------ Header -------------------------------------
st.markdown(
    """
    <div class="hero">
      <h1>📈 Small Business Profit Simulator</h1>
      <p>Estimate your monthly profit, understand break-even sales, and test business scenarios before making decisions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption("Built for practical planning by small businesses in Pakistan. All figures are entered in Pakistani rupees (PKR).")

# ----------------------------- User inputs ---------------------------------
with st.sidebar:
    st.header("Business setup")
    business_name = st.text_input("Business name", value="My Business", max_chars=60)
    business_type = st.selectbox(
        "Business type",
        ["Retail shop", "Food / drinks", "Online store", "Services", "Manufacturing", "Other"],
    )
    unit_label = st.selectbox(
        "What do you sell?",
        ["Items", "Orders", "Meals", "Cups", "Products", "Jobs", "Bookings", "Other units"],
    )

    st.subheader("Sales assumptions")
    selling_price = st.number_input("Selling price per unit (Rs)", min_value=0.0, value=1000.0, step=50.0)
    variable_cost = st.number_input(
        "Direct cost per unit (Rs)", min_value=0.0, value=550.0, step=25.0,
        help="Cost that grows with each sale, such as product purchase, ingredients, packaging, or delivery.",
    )
    monthly_units = st.number_input("Expected sales per month", min_value=0, value=500, step=10)

    st.subheader("Monthly fixed costs")
    rent = st.number_input("Rent (Rs)", min_value=0.0, value=35000.0, step=1000.0)
    salaries = st.number_input("Salaries / wages (Rs)", min_value=0.0, value=50000.0, step=1000.0)
    utilities = st.number_input("Electricity, gas, internet (Rs)", min_value=0.0, value=12000.0, step=500.0)
    marketing = st.number_input("Marketing (Rs)", min_value=0.0, value=8000.0, step=500.0)
    other_fixed = st.number_input("Other fixed costs (Rs)", min_value=0.0, value=5000.0, step=500.0)
    target_profit = st.number_input("Desired monthly profit (Rs)", min_value=0.0, value=100000.0, step=5000.0)

fixed_cost = rent + salaries + utilities + marketing + other_fixed
base = calculate(monthly_units, selling_price, variable_cost, fixed_cost)

# ----------------------------- Key results ---------------------------------
st.subheader(f"Monthly overview — {business_name.strip() or 'My Business'}")
metric_cols = st.columns(4)
metric_cols[0].metric("Estimated revenue", money(base["revenue"]))
metric_cols[1].metric("Estimated profit / loss", money(base["profit"]), delta="Profit" if base["profit"] >= 0 else "Loss", delta_color="normal")
metric_cols[2].metric("Total monthly costs", money(base["total_cost"]))
metric_cols[3].metric("Net profit margin", f"{base['margin_pct']:.1f}%" if base["margin_pct"] is not None else "—")

if base["contribution_per_unit"] <= 0:
    st.error(
        "Your selling price is not higher than your direct cost per unit. "
        "Each additional sale currently contributes no money toward fixed costs. "
        "Review your price or direct costs before relying on a break-even estimate."
    )
elif base["profit"] < 0:
    st.warning("Your current assumptions show a monthly loss. Use the break-even and scenario tools below to explore changes.")
else:
    st.success("Your current assumptions show a positive monthly profit. Explore the scenarios below to test how resilient it is.")

# ----------------------- Break-even and target sales ------------------------
st.divider()
st.subheader("Break-even and profit target")
be_col, target_col, contribution_col = st.columns(3)
if base["break_even_units"] is None:
    be_col.metric("Break-even sales", "Not achievable at current price/cost")
else:
    be_col.metric(f"Break-even {unit_label.lower()}", f"{base['break_even_units']:,}")

if base["contribution_per_unit"] > 0:
    target_units = math.ceil((fixed_cost + target_profit) / base["contribution_per_unit"])
    target_col.metric(f"Sales for target profit", f"{target_units:,} {unit_label.lower()}")
else:
    target_units = None
    target_col.metric("Sales for target profit", "Review price/cost")
contribution_col.metric("Contribution per unit", money(base["contribution_per_unit"]))

st.caption(
    "Break-even is the estimated number of sales needed to cover fixed and direct costs. "
    "The target-sales figure estimates the volume needed to cover costs and reach your desired monthly profit."
)

# ------------------------------- Charts ------------------------------------
left, right = st.columns([1.3, 1])
with left:
    st.subheader("Revenue versus total cost")
    # Keep the chart readable even if the break-even volume is extremely large.
    chart_limit = max(int(monthly_units * 1.6), 50)
    if base["break_even_units"] is not None and base["break_even_units"] <= max(chart_limit * 2, 1000):
        chart_limit = max(chart_limit, int(base["break_even_units"] * 1.25))
    chart_limit = min(chart_limit, 100000)
    chart_units = sorted(set([0, int(chart_limit * .25), int(chart_limit * .5), int(chart_limit * .75), chart_limit, int(monthly_units)]))
    chart_rows = []
    for qty in chart_units:
        chart_rows.append({
            f"Sales ({unit_label.lower()})": qty,
            "Revenue": qty * selling_price,
            "Total cost": fixed_cost + qty * variable_cost,
        })
    chart_df = pd.DataFrame(chart_rows).set_index(f"Sales ({unit_label.lower()})")
    st.line_chart(chart_df, height=300)
    if base["break_even_units"] is not None and base["break_even_units"] > chart_limit:
        st.caption("Break-even is beyond the chart's displayed sales range; the chart is capped to remain readable.")

with right:
    st.subheader("Monthly fixed-cost breakdown")
    cost_df = pd.DataFrame(
        {"Cost category": ["Rent", "Salaries", "Utilities", "Marketing", "Other"],
         "Monthly amount (Rs)": [rent, salaries, utilities, marketing, other_fixed]}
    ).set_index("Cost category")
    st.bar_chart(cost_df, height=300)
    st.metric("Total fixed costs", money(fixed_cost))

# ----------------------------- Scenario lab --------------------------------
st.divider()
st.subheader("Scenario lab")
st.write("Test how lower sales or higher costs may affect your results. These are planning scenarios, not forecasts.")
scenario_left, scenario_right = st.columns(2)
with scenario_left:
    st.markdown("#### Conservative scenario")
    conservative_sales_change = st.slider("Sales volume change (%)", min_value=-70, max_value=0, value=-25, step=5, key="cons_sales")
    conservative_price_change = st.slider("Selling price change (%)", min_value=-20, max_value=0, value=-5, step=1, key="cons_price")
    conservative_cost_change = st.slider("Direct cost per unit change (%)", min_value=0, max_value=30, value=10, step=1, key="cons_cost")
with scenario_right:
    st.markdown("#### Growth scenario")
    growth_sales_change = st.slider("Sales volume change (%)", min_value=0, max_value=200, value=30, step=5, key="growth_sales")
    growth_price_change = st.slider("Selling price change (%)", min_value=-5, max_value=15, value=0, step=1, key="growth_price")
    growth_cost_change = st.slider("Direct cost per unit change (%)", min_value=-20, max_value=20, value=-5, step=1, key="growth_cost")


def scenario_result(name: str, sales_change: int, price_change: int, cost_change: int) -> dict:
    units = max(0, round(monthly_units * (1 + sales_change / 100)))
    price = max(0.0, selling_price * (1 + price_change / 100))
    unit_cost = max(0.0, variable_cost * (1 + cost_change / 100))
    result = calculate(units, price, unit_cost, fixed_cost)
    result["Scenario"] = name
    result["Sales change"] = f"{sales_change:+d}%"
    result["Price change"] = f"{price_change:+d}%"
    result["Direct cost change"] = f"{cost_change:+d}%"
    return result

conservative = scenario_result("Conservative", conservative_sales_change, conservative_price_change, conservative_cost_change)
current = scenario_result("Current plan", 0, 0, 0)
growth = scenario_result("Growth", growth_sales_change, growth_price_change, growth_cost_change)
scenario_records = [conservative, current, growth]
scenario_table = pd.DataFrame([
    {
        "Scenario": item["Scenario"],
        f"Sales ({unit_label.lower()})": int(item["units"]),
        "Revenue (Rs)": round(item["revenue"], 2),
        "Total costs (Rs)": round(item["total_cost"], 2),
        "Profit / loss (Rs)": round(item["profit"], 2),
        "Net margin (%)": round(item["margin_pct"], 2) if item["margin_pct"] is not None else None,
    }
    for item in scenario_records
])
st.dataframe(
    scenario_table.style.format({
        "Revenue (Rs)": "{:,.0f}", "Total costs (Rs)": "{:,.0f}",
        "Profit / loss (Rs)": "{:,.0f}", "Net margin (%)": "{:.1f}%",
    }),
    use_container_width=True,
    hide_index=True,
)

# --------------------------- Recommendations -------------------------------
st.divider()
st.subheader("Ideas to consider")
recommendations = []
if base["contribution_per_unit"] <= 0:
    recommendations.append("Review pricing and direct costs first: each sale needs a positive contribution toward fixed costs.")
else:
    if base["break_even_units"] is not None and monthly_units < base["break_even_units"]:
        recommendations.append(f"Your current sales estimate is below break-even by about {base['break_even_units'] - monthly_units:,} {unit_label.lower()}. Consider ways to increase sales, improve contribution per sale, or lower fixed costs.")
    else:
        recommendations.append("Your current sales estimate reaches or exceeds break-even. Track actual results each month to check whether the assumptions hold.")
    if base["margin_pct"] is not None and base["margin_pct"] < 10:
        recommendations.append("Your estimated net margin is under 10%. Check whether small increases in price, supplier discounts, or lower waste can improve it without harming demand.")
    if target_units is not None and target_units > monthly_units:
        recommendations.append(f"To reach your target profit at today's price and cost assumptions, estimate roughly {target_units - monthly_units:,} more {unit_label.lower()} per month, or test another combination of pricing and costs.")
if growth["profit"] < current["profit"]:
    recommendations.append("Your growth settings reduce profit. More sales do not always mean more profit; review the changed price and direct cost assumptions.")
if not recommendations:
    recommendations.append("Change one input at a time and compare the scenario results before making a business decision.")
for advice in recommendations:
    st.markdown(f"- {advice}")

# ------------------------- Downloadable report -----------------------------
report_summary = pd.DataFrame([
    {"Metric": "Business name", "Value": business_name.strip() or "My Business"},
    {"Metric": "Business type", "Value": business_type},
    {"Metric": "Sales unit", "Value": unit_label},
    {"Metric": "Expected monthly sales", "Value": int(monthly_units)},
    {"Metric": "Selling price per unit (Rs)", "Value": selling_price},
    {"Metric": "Direct cost per unit (Rs)", "Value": variable_cost},
    {"Metric": "Monthly fixed costs (Rs)", "Value": fixed_cost},
    {"Metric": "Estimated monthly revenue (Rs)", "Value": base["revenue"]},
    {"Metric": "Estimated monthly total costs (Rs)", "Value": base["total_cost"]},
    {"Metric": "Estimated monthly profit/loss (Rs)", "Value": base["profit"]},
    {"Metric": "Net profit margin (%)", "Value": base["margin_pct"] if base["margin_pct"] is not None else "N/A"},
    {"Metric": "Break-even sales (units)", "Value": base["break_even_units"] if base["break_even_units"] is not None else "Not achievable at current price/cost"},
    {"Metric": "Target profit (Rs)", "Value": target_profit},
    {"Metric": "Sales needed for target (units)", "Value": target_units if target_units is not None else "Review price/cost"},
])
report_bytes = BytesIO()
with pd.ExcelWriter(report_bytes, engine="openpyxl") as writer:
    report_summary.to_excel(writer, index=False, sheet_name="Business Summary")
    scenario_table.to_excel(writer, index=False, sheet_name="Scenarios")
    cost_df.reset_index().to_excel(writer, index=False, sheet_name="Fixed Costs")

st.divider()
st.subheader("Export your report")
download_col, explain_col = st.columns([1, 2])
with download_col:
    st.download_button(
        label="Download Excel report",
        data=report_bytes.getvalue(),
        file_name="small_business_profit_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
with explain_col:
    st.markdown("Your report contains the business summary, break-even estimate, scenario comparison, and fixed-cost breakdown.")

st.markdown(
    "<p class='small-note'>Planning tool only. Results depend on the numbers entered and do not automatically include taxes, loan payments, owner withdrawals, depreciation, inventory changes, or other costs unless you include them in your inputs. Validate assumptions with actual records before making financial decisions.</p>",
    unsafe_allow_html=True,
)

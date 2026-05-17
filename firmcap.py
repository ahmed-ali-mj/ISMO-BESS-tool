import streamlit as st
import pandas as pd

st.set_page_config(page_title="Firm Capacity Calculator", layout="wide")

st.title("⚡ VRE + BESS Firm Capacity Calculator")

st.markdown("""
This tool estimates the achievable **firm capacity** from a combination of:

- Variable Renewable Energy (VRE)
  - Solar or Wind
- Battery Energy Storage System (BESS)

The model is simplified and intended for planning-level analysis.
""")

# ---------------------------------------------------
# Sidebar Inputs
# ---------------------------------------------------

st.sidebar.header("Input Parameters")

vre_type = st.sidebar.selectbox(
    "VRE Type",
    ["Solar PV", "Wind"]
)

# Capital Costs
st.sidebar.subheader("Capital Costs")

vre_capex = st.sidebar.number_input(
    "VRE Capital Cost ($/MW)",
    min_value=0,
    value=800000,
    step=10000
)

bess_power_capex = st.sidebar.number_input(
    "BESS Power Cost ($/MW)",
    min_value=0,
    value=350000,
    step=10000
)

bess_energy_capex = st.sidebar.number_input(
    "BESS Energy Cost ($/MWh)",
    min_value=0,
    value=150000,
    step=5000,
    format = "%d"
)


# Installed Capacities
st.sidebar.subheader("Installed Sizes")

vre_size = st.sidebar.number_input(
    "Installed VRE Capacity (MW)",
    min_value=0.0,
    value=100.0,
    step=10.0
)

inverter_size = st.sidebar.number_input(
    "BESS Inverter Size (MW)",
    min_value=0.0,
    value=50.0,
    step=5.0
)

if vre_type == "Solar PV":
    capacity_factor = 0.22
else:
    capacity_factor = 0.45

required_duration = st.sidebar.slider(
    "Required Duration (hours)",
    1,4,2,1
    )
# ---------------------------------------------------
# Calculations
# ---------------------------------------------------

# Average renewable generation
average_vre_output = vre_size * capacity_factor

duration_factor = {1:0.28,2:0.54,3:0.77,4:1}

storage_size = inverter_size*required_duration

firm_capacity = average_vre_output + inverter_size*0.95*duration_factor[required_duration]

# Capital Costs
vre_total_cost = vre_size * vre_capex
bess_total_cost = (
    inverter_size * bess_power_capex
    + storage_size * bess_energy_capex
)

total_project_cost = vre_total_cost + bess_total_cost

cost_per_firm_mw = (
    total_project_cost / firm_capacity
    if firm_capacity > 0 else 0
)

# ---------------------------------------------------
# Main Output
# ---------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Estimated Firm Capacity",
        f"{firm_capacity:.2f} MW"
    )

with col2:
    st.metric(
        "Battery Duration",
        f"{required_duration:.2f} h"
    )

with col3:
    st.metric(
        "Total Project Cost",
        f"${total_project_cost:,.0f}"
    )

# ---------------------------------------------------
# Detailed Results
# ---------------------------------------------------

st.subheader("Detailed Results")

results = pd.DataFrame({
    "Parameter": [
        "VRE Type",
        "Installed VRE Capacity",
        "Average VRE Output",
        "BESS Inverter Size",
        "Battery Energy Capacity",
        "Battery Duration",
        "Estimated Firm Capacity",
        "VRE Capital Cost",
        "BESS Capital Cost",
        "Total Project Cost",
        "Cost per Firm MW"
    ],
    "Value": [
        vre_type,
        f"{vre_size:.2f} MW",
        f"{average_vre_output:.2f} MW",
        f"{inverter_size:.2f} MW",
        f"{storage_size:.2f} MWh",
        f"{required_duration:.2f} h",
        f"{firm_capacity:.2f} MW",
        f"${vre_total_cost:,.0f}",
        f"${bess_total_cost:,.0f}",
        f"${total_project_cost:,.0f}",
        f"${cost_per_firm_mw:,.0f}/MW"
    ]
})

st.dataframe(results, use_container_width=True)

# ---------------------------------------------------
# Notes
# ---------------------------------------------------

st.info("""
### Simplified Assumptions

- Firm capacity is approximated using:
  - average VRE production
  - battery inverter limit
  - battery energy duration
- No chronological dispatch simulation is included
- No degradation or round-trip efficiency losses
- Suitable for conceptual techno-economic studies
""")

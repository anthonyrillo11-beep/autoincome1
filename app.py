import streamlit as st

# --- Bank rules with child tax / ODSP percentages ---
BANK_RULES = {
    "TDAF": {"minSingle": 1800, "minJoint": None, "tdsr": "48%", "pti": "0.18",
             "child_tax_pct": 0.50, "odsp_pct": 1.0, "notes": "Min $1800 single; uses gross monthly"},
    "SDA": {"minSingle": 1750, "minJoint": 3000, "tdsr": "Up to 55%", "pti": None,
            "child_tax_pct": 0.0, "odsp_pct": 1.0, "notes": "Single/Joint thresholds"},
    "IAA": {"minSingle": 1800, "minJoint": None, "tdsr": "48%", "pti": "0.18",
            "child_tax_pct": 0.50, "odsp_pct": 1.0, "notes": "Standard monthly min $1800, max child tax 750"},
    "Santander": {"minSingle": 2500, "minJoint": None, "tdsr": "60% under 6k, 50% over 6k",
                  "pti": "15-17.5%", "child_tax_pct": 0.50, "odsp_pct": 1.0, "notes": "Higher TDSR bands; check income bands"},
    "Auto Capital Canada": {"minSingle": 2200, "minJoint": 4000, "tdsr": "55%/50%", "pti": "0.23",
                            "child_tax_pct": 0.50, "odsp_pct": 1.0, "notes": "Joint thresholds; 6 months employment typically required"},
    "Eden Park": {"minSingle": 2000, "minJoint": None, "tdsr": None, "pti": None,
                  "child_tax_pct": None, "odsp_pct": 1.0, "notes": "Check ODSP/CERB rules in sheet, child tax up to 500"},
    "Lendcare": {"minSingle": 1500, "minJoint": None, "tdsr": None, "pti": None,
                 "child_tax_pct": 1.0, "odsp_pct": 0.0, "notes": "Refer to sheet for special programs"},
    "Iceberg": {"minSingle": 1600, "minJoint": None, "tdsr": None, "pti": None,
                "child_tax_pct": 1.0, "odsp_pct": 1.0, "notes": "Flexible underwriting may apply"},
    "Northlake": {"minSingle": 1800, "minJoint": None, "tdsr": None, "pti": None,
                  "child_tax_pct": 1.0, "odsp_pct": 1.0, "notes": "May depend on LTV"}
}

st.set_page_config(page_title="Auto Income Calculator", layout="centered")
st.title("Auto Income Calculator")

# --- Select Bank ---
bank = st.selectbox("Select lender:", list(BANK_RULES.keys()))
rules = BANK_RULES[bank]

# --- Joint Toggle ---
joint = st.checkbox("Joint application")

# --- Applicant 1 Inputs ---
st.subheader("Applicant 1")
ytd1 = st.number_input("YTD Gross Income:", min_value=0.0, value=0.0, step=100.0)
months1 = st.number_input("Months Worked:", min_value=0.1, max_value=60.0, value=12.0, step=0.25)
child_tax1 = st.number_input("Child Tax Amount:", min_value=0.0, value=0.0, step=50.0)
odsp1 = st.number_input("ODSP Amount:", min_value=0.0, value=0.0, step=50.0)

# --- Applicant 2 Inputs ---
if joint:
    st.subheader("Applicant 2")
    ytd2 = st.number_input("YTD Gross Income (Applicant 2):", min_value=0.0, value=0.0, step=100.0)
    months2 = st.number_input("Months Worked (Applicant 2):", min_value=0.1, max_value=60.0, value=12.0, step=0.25)
    child_tax2 = st.number_input("Child Tax Amount (Applicant 2):", min_value=0.0, value=0.0, step=50.0)
    odsp2 = st.number_input("ODSP Amount (Applicant 2):", min_value=0.0, value=0.0, step=50.0)
else:
    ytd2 = months2 = child_tax2 = odsp2 = 0.0

# --- Helper to calculate monthly income including child tax / ODSP ---
def calc_monthly(ytd, months, child_tax, odsp, rules):
    gross = ytd / months
    # Apply child tax %
    ct_pct = rules.get("child_tax_pct") or 0
    if ct_pct and child_tax > 0:
        if bank == "IAA" and child_tax*ct_pct > 750:
            gross_gov = gross + 750
        else:
            gross_gov = gross + child_tax * ct_pct
    else:
        gross_gov = gross
    # Apply ODSP
    odsp_pct = rules.get("odsp_pct") or 0
    gross_gov += odsp * odsp_pct
    return gross, gross_gov

gross1, gross1_gov = calc_monthly(ytd1, months1, child_tax1, odsp1, rules)
gross2, gross2_gov = calc_monthly(ytd2, months2, child_tax2, odsp2, rules)

gross_total = gross1 + gross2
gross_total_gov = gross1_gov + gross2_gov

# --- Determine Minimum Requirement ---
applicable_min = rules.get('minJoint') if joint and rules.get('minJoint') else rules.get('minSingle')

status = "Meets"
if applicable_min:
    if gross_total < applicable_min * 0.9:
        status = "Fails"
    elif gross_total < applicable_min:
        status = "Borderline"

# --- Display Results ---
st.subheader("Results")
st.write(f"Status: **{status}**")
st.write(f"Applicant 1 Monthly: ${gross1:,.2f}  |  With Gov: ${gross1_gov:,.2f}")
if joint:
    st.write(f"Applicant 2 Monthly: ${gross2:,.2f}  |  With Gov: ${gross2_gov:,.2f}")
    st.write(f"Combined Monthly: ${gross_total:,.2f}  |  With Gov: ${gross_total_gov:,.2f}")
else:
    st.write(f"Combined Monthly: ${gross_total:,.2f}  |  With Gov: ${gross_total_gov:,.2f}")

st.write(f"Required Minimum: ${applicable_min if applicable_min else '—'}")
st.write(f"Notes: {rules.get('notes','')}")
st.write(f"TDSR: {rules.get('tdsr','')}   PTI: {rules.get('pti','')}")

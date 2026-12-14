"""
TB burden and risk toolkit - Streamlit app

Run:
    pip install streamlit pandas numpy
    streamlit run tb_toolkit.py

Tabs:
1. Symptoms + risk factors screening (WHO-style symptom screen)
2. Burden and care cascade (cases, detection gap, CFR, DALYs)
3. Airborne transmission risk (Wells-Riley equation)
4. Population attributable fraction (PAF) of TB risk factors
5. About

Educational purposes only, not a diagnostic tool. Developed by Dr Hadeera.
"""

import math

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="TB Burden & Risk Toolkit",
    page_icon="🫁",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F1F5F9;
    }
    .block-container {
        max-width: 960px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }
    .toolkit-card {
        background: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(15, 23, 42, 0.08);
        overflow: hidden;
        margin-bottom: 1.5rem;
        border: 1px solid #E2E8F0;
    }
    .toolkit-topbar {
        background-color: #1B365D;
        color: #FFFFFF;
        text-align: center;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        padding: 12px 16px;
        text-transform: uppercase;
    }
    .toolkit-body {
        padding: 28px 36px 24px 36px;
    }
    .icon-row {
        display: flex;
        justify-content: center;
        gap: 14px;
        margin-bottom: 14px;
    }
    .icon-circle {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #FFFFFF;
        font-size: 1.15rem;
        font-weight: bold;
    }
    .c-blue { background-color: #1E90FF; }
    .c-amber { background-color: #F59E0B; }
    .c-green { background-color: #10B981; }
    .kicker {
        text-align: center;
        color: #D97706;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .hero-title {
        color: #1E293B;
        font-size: 2rem;
        font-weight: 800;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .hero-sub {
        color: #64748B;
        font-size: 1rem;
        margin-bottom: 16px;
    }
    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 18px;
    }
    .pill {
        background-color: #E0F2FE;
        color: #0284C7;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 5px 14px;
        border-radius: 999px;
    }
    .amber-divider {
        width: 56px;
        height: 3px;
        background-color: #F59E0B;
        border-radius: 2px;
        margin: 14px 0 18px 0;
    }
    .feature-list {
        list-style: none;
        padding: 0;
        margin: 0 0 22px 0;
    }
    .feature-list li {
        color: #334155;
        font-size: 0.95rem;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .bullet-box {
        display: inline-block;
        width: 10px;
        height: 14px;
        border: 2px solid #10B981;
        border-radius: 2px;
        flex-shrink: 0;
    }
    .callout-box {
        background-color: #F8FAFC;
        border-left: 4px solid #F59E0B;
        padding: 12px 16px;
        border-radius: 4px;
        margin-bottom: 14px;
    }
    .callout-label {
        color: #D97706;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        margin-bottom: 3px;
    }
    .callout-text {
        color: #1E293B;
        font-size: 0.92rem;
        font-weight: 600;
    }
    .card-footer {
        display: flex;
        justify-content: space-between;
        border-top: 1px solid #E2E8F0;
        padding: 12px 36px;
        font-size: 0.8rem;
        color: #64748B;
    }
    .card-footer span:last-child {
        color: #0284C7;
        font-weight: 600;
    }
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #1B365D;
        border-radius: 10px;
        padding: 14px 18px;
    }
    button[data-baseweb="tab"] {
        font-weight: 700;
        color: #1B365D;
    }
    </style>

    <div class="toolkit-card">
        <div class="toolkit-topbar">PUBLIC HEALTH & EPIDEMIOLOGY ANALYTICS</div>
        <div class="toolkit-body">
            <div class="icon-row">
                <div class="icon-circle c-blue">🫁</div>
                <div class="icon-circle c-amber">📊</div>
                <div class="icon-circle c-green">🛡️</div>
            </div>
            <div class="kicker">TB EPIDEMIOLOGY & RISK TOOLKIT</div>
            <div class="hero-title">TB Burden &amp; Risk Toolkit</div>
            <div class="hero-sub">Quantitative screening, care cascade, transmission, and PAF modeling</div>
            <div class="pill-row">
                <span class="pill">WHO Symptom Screening</span>
                <span class="pill">Wells-Riley Transmission</span>
                <span class="pill">Population Attributable Fraction</span>
            </div>
            <div class="amber-divider"></div>
            <ul class="feature-list">
                <li><span class="bullet-box"></span>Screen symptoms and clinical risk factors systematically</li>
                <li><span class="bullet-box"></span>Estimate TB burden, detection gaps, CFR, and DALYs</li>
                <li><span class="bullet-box"></span>Model indoor airborne transmission probability (Wells-Riley)</li>
                <li><span class="bullet-box"></span>Calculate individual and combined PAF across risk factors</li>
            </ul>
            <div class="callout-box">
                <div class="callout-label">EDUCATIONAL &amp; RESEARCH TOOLKIT</div>
                <div class="callout-text">Developed by Dr. Hadeera — Follow national TB program guidelines for clinical decisions</div>
            </div>
        </div>
        <div class="card-footer">
            <span>Digital Epidemiology Toolkit</span>
            <span>Not a clinical diagnostic tool</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption("Educational tool. Follow national TB program guidelines for real decisions.")

t1, t2, t3, t4, t5 = st.tabs(
    [
        "Screening",
        "Burden and cascade",
        "Transmission (Wells-Riley)",
        "Risk factors (PAF)",
        "About",
    ]
)

# ------------------------------------------------------------------ TAB 1
with t1:
    st.subheader("Symptoms and risk-factor screen")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**Symptoms**")
        cough = st.checkbox("Cough (any duration; 2+ weeks is classic)", key="s_cough")
        hemo = st.checkbox("Coughing up blood", key="s_hemo")
        fever = st.checkbox("Fever", key="s_fever")
        sweats = st.checkbox("Night sweats", key="s_sweats")
        wloss = st.checkbox("Unintentional weight loss", key="s_wloss")

    with c2:
        st.markdown("**Risk factors**")
        rf = {
            "HIV infection": st.checkbox("HIV infection", key="r_hiv"),
            "Close contact with a TB patient": st.checkbox(
                "Close contact with a TB patient", key="r_contact"
            ),
            "Diabetes": st.checkbox("Diabetes", key="r_dm"),
            "Undernutrition (BMI < 18.5)": st.checkbox(
                "Undernutrition (BMI < 18.5)", key="r_under"
            ),
            "Smoking": st.checkbox("Current smoker", key="r_smoke"),
            "Heavy alcohol use": st.checkbox("Heavy alcohol use", key="r_alc"),
            "Immunosuppression": st.checkbox(
                "Steroids, cancer treatment, transplant, or biologics", key="r_immuno"
            ),
            "Chronic kidney disease / silicosis": st.checkbox(
                "Chronic kidney disease or silicosis", key="r_ckd"
            ),
            "Congregate setting / health worker": st.checkbox(
                "Prison, shelter, crowded housing, or health-care worker", key="r_cong"
            ),
        }

    # Result updates live as boxes are ticked (no button needed)
    n_sym = sum([cough, hemo, fever, sweats, wloss])
    n_rf = sum(rf.values())

    st.markdown("---")
    if n_sym > 0:
        st.error(f"Presumptive TB: {n_sym} symptom(s) present.")
        st.write(
            "Suggested work-up: sputum rapid molecular test "
            "(e.g., Xpert MTB/RIF, which also detects rifampicin resistance), "
            "chest X-ray, and drug resistance testing if positive. "
            "Consider infection-control measures while waiting for results."
        )
        if hemo:
            st.write(
                "Hemoptysis is a red flag for TB. Consider prompt clinical evaluation."
            )
    elif n_rf > 0:
        st.warning("No symptoms, but risk factors are present.")
        st.write(
            "Consider TB infection testing (IGRA or TST) for contacts, "
            "people with HIV, and immunosuppressed patients. If positive "
            "and active TB is ruled out, TB preventive treatment may apply."
        )
    else:
        st.success("No symptoms or listed risk factors. Low screening concern.")

    if n_rf:
        st.write("**Risk factors present:** " + ", ".join(k for k, v in rf.items() if v))
    st.caption("This is a qualitative screen, not a probability.")

# ------------------------------------------------------------------ TAB 2
with t2:
    st.subheader("Population TB burden and care cascade")
    a, b = st.columns(2)

    with a:
        pop = st.number_input(
            "Population", min_value=1, value=1_000_000, step=10_000, key="b_pop"
        )
        inc = st.number_input(
            "Estimated incidence (per 100,000 per year)",
            min_value=0.0,
            value=200.0,
            key="b_inc",
        )
        notified = st.number_input(
            "Cases notified to the program", min_value=0.0, value=1500.0, key="b_not"
        )
        deaths = st.number_input(
            "TB deaths per year", min_value=0.0, value=100.0, key="b_deaths"
        )

    with b:
        cohort = st.number_input(
            "Treatment cohort size", min_value=0.0, value=1400.0, key="b_cohort"
        )
        success = st.number_input(
            "Treatment successes (cured + completed)",
            min_value=0.0,
            value=1200.0,
            key="b_success",
        )
        yll_per_death = st.number_input(
            "Average years of life lost per TB death",
            min_value=0.0,
            value=30.0,
            key="b_yll",
        )
        dw = st.number_input(
            "Disability weight",
            min_value=0.0,
            max_value=1.0,
            value=0.33,
            key="b_dw",
        )
        dur = st.number_input(
            "Average duration of illness (years)",
            min_value=0.0,
            value=0.5,
            key="b_dur",
        )

    est = inc * pop / 100_000

    if success > cohort:
        st.warning("Treatment successes cannot exceed the cohort size.")
    if est > 0 and deaths > est:
        st.warning("Deaths exceed estimated cases; check your inputs.")

    m = st.columns(4)
    m[0].metric("Estimated cases", f"{est:,.0f}")
    if est > 0:
        m[1].metric("Case detection ratio", f"{notified / est:.0%}")
        m[2].metric("Missing cases", f"{max(est - notified, 0):,.0f}")
        m[3].metric("Case fatality", f"{deaths / est:.1%}")

    n = st.columns(3)
    n[0].metric("TB mortality per 100,000", f"{deaths / pop * 100_000:.1f}")
    if cohort > 0:
        n[1].metric("Treatment success", f"{success / cohort:.0%}")

    yll = deaths * yll_per_death
    yld = est * dw * dur
    n[2].metric("DALYs (YLL + YLD)", f"{yll + yld:,.0f}")
    st.write(
        f"YLL = {yll:,.0f}  |  YLD = {yld:,.0f}  |  "
        f"DALYs per 100,000 = {(yll + yld) / pop * 100_000:,.1f}"
    )
    st.caption(
        "WHO End TB targets: 80% fewer cases and 90% fewer deaths by 2030 vs 2015. "
        "Treatment success of 90% or more for drug-susceptible TB is a common benchmark."
    )

# ------------------------------------------------------------------ TAB 3
with t3:
    st.subheader("Airborne transmission risk: Wells-Riley equation")
    st.write("P(infection) = 1 - exp(-I * q * p * t / Q)")
    x, y = st.columns(2)

    with x:
        n_inf = st.number_input(
            "Infectious people in the room (I)", min_value=1, value=1, key="w_I"
        )
        q = st.number_input(
            "Quanta generation rate (per hour, q)",
            min_value=0.01,
            value=1.25,
            help="Highly variable: roughly 1 for a typical TB patient, "
            "much higher for super spreaders or procedures like intubation.",
            key="w_q",
        )
        p = st.number_input(
            "Breathing rate of a susceptible person (m3/hour, p)",
            min_value=0.1,
            value=0.5,
            key="w_p",
        )

    with y:
        t = st.number_input(
            "Exposure time (hours, t)",
            min_value=0.1,
            max_value=24.0,
            value=1.0,
            key="w_t",
        )
        vol = st.number_input("Room volume (m3)", min_value=5.0, value=100.0, key="w_vol")
        ach = st.number_input(
            "Air changes per hour (ACH)", min_value=0.1, value=2.0, key="w_ach"
        )

    Q = ach * vol  # ventilation rate, m3/hour
    risk = 1 - math.exp(-n_inf * q * p * t / Q)
    st.metric("Infection probability for one exposed person", f"{risk:.1%}")

    sweep = np.array([0.5, 1, 2, 4, 6, 12, 20])
    curve = pd.DataFrame(
        {"ACH": sweep, "risk": 1 - np.exp(-n_inf * q * p * t / (sweep * vol))}
    ).set_index("ACH")
    st.line_chart(curve)
    st.caption(
        "More ventilation lowers risk. WHO suggests 12 ACH for new "
        "airborne-isolation rooms. Masks and UV-C add further protection."
    )

# ------------------------------------------------------------------ TAB 4
with t4:
    st.subheader("Population attributable fraction (PAF)")
    st.write(
        "PAF = p(RR-1) / (1 + p(RR-1)), where p = prevalence of the factor "
        "and RR = relative risk of TB. Replace the placeholder values below "
        "with figures from your own data or a published source."
    )

    default = pd.DataFrame(
        {
            "Risk factor": ["Factor A", "Factor B", "Factor C"],
            "Prevalence (0-1)": [0.05, 0.01, 0.02],
            "Relative risk": [10.0, 3.0, 2.0],
        }
    )
    tb1 = st.data_editor(
        default, num_rows="dynamic", width="stretch", key="paf_editor"
    )

    # Results update live as the table is edited (no button needed)
    d = tb1.dropna().copy()
    if d.empty:
        st.warning("Enter at least one complete row.")
    elif (
        not d["Prevalence (0-1)"].between(0, 1).all()
        or (d["Relative risk"] < 1).any()
    ):
        st.error(
            "Prevalence must be between 0 and 1, and relative risk must be at least 1."
        )
    else:
        pr, rr = d["Prevalence (0-1)"], d["Relative risk"]
        d["PAF"] = pr * (rr - 1) / (1 + pr * (rr - 1))
        combined = 1 - (1 - d["PAF"]).prod()
        st.dataframe(d.assign(PAF=d["PAF"].map("{:.1%}".format)), width="stretch")
        st.metric("Combined PAF (assumes independent factors)", f"{combined:.1%}")

    st.caption(
        "Overlapping risk factors mean the true combined PAF is usually "
        "lower than this independent estimate."
    )

# ------------------------------------------------------------------ TAB 5
with t5:
    st.subheader("About")
    st.write(
        "This toolkit supports TB screening, burden estimation, airborne "
        "transmission modeling, and risk factor analysis. It was developed "
        "in Python with Streamlit by Dr Hadeera for educational use only."
    )
    st.write("It is not a diagnostic tool and has not been clinically validated.")
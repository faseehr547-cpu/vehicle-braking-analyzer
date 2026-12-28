import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="Vehicle Braking Performance Analyzer",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"

ROAD_CONDITIONS = {
    "Dry Road": {"mu": 0.70, "description": "Higher assumed tyre-road grip."},
    "Wet Road": {"mu": 0.40, "description": "Reduced assumed grip due to a wet surface."},
    "Slippery Road": {"mu": 0.20, "description": "Low assumed grip; stopping distance increases."},
}
G = 9.81

# ------------------------------------------------------------
# STYLING
# ------------------------------------------------------------
st.markdown("""
<style>
    .stApp { background: #f5f7fb; }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    .hero {
        padding: 2.1rem 2rem;
        border-radius: 18px;
        background: linear-gradient(115deg, #10243a 0%, #174d70 58%, #287b91 100%);
        color: white;
        margin-bottom: 1rem;
    }
    .hero h1 { color: white; font-size: clamp(2rem, 4vw, 3.2rem); margin-bottom: .5rem; }
    .hero p { color: #e5eef5; font-size: 1.05rem; margin-bottom: .25rem; }
    .section-card {
        background: white; padding: 1.15rem 1.25rem; border-radius: 14px;
        border: 1px solid #e5eaf0; margin-bottom: .7rem;
    }
    .small-muted { color: #64748b; font-size: .9rem; }
    .metric-note { color: #64748b; font-size: .82rem; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e5eaf0; padding: 1rem;
        border-radius: 13px;
    }
    section[data-testid="stSidebar"] { background: #edf2f7; }
    .footer { color: #64748b; font-size: .82rem; text-align: center; padding: 1.2rem 0; }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------
def show_branding():
    left, right = st.columns([1, 1])
    uet_logo = ASSET_DIR / "uet_logo.png"
    aec_logo = ASSET_DIR / "automotive_engineering_centre_logo.png"
    with left:
        if uet_logo.exists():
            st.image(str(uet_logo), width=112)
        else:
            st.markdown("**UET LAHORE**")
            st.caption("UET logo file can be added in assets/")
    with right:
        if aec_logo.exists():
            st.image(str(aec_logo), width=112)
        else:
            st.markdown("**AUTOMOTIVE ENGINEERING CENTRE**")
            st.caption("Centre logo file can be added in assets/")

def calculate(speed_kmh, reaction_time, mu):
    v = speed_kmh / 3.6
    reaction_distance = v * reaction_time
    braking_distance = (v ** 2) / (2 * mu * G)
    return reaction_distance, braking_distance, reaction_distance + braking_distance

def result_table(speed, reaction_time):
    rows = []
    for condition, values in ROAD_CONDITIONS.items():
        rd, bd, td = calculate(speed, reaction_time, values["mu"])
        rows.append({
            "Road condition": condition,
            "Assumed friction coefficient (μ)": values["mu"],
            "Reaction distance (m)": round(rd, 2),
            "Braking distance (m)": round(bd, 2),
            "Total stopping distance (m)": round(td, 2),
        })
    return pd.DataFrame(rows)

def page_heading(title, subtitle=None):
    st.title(title)
    if subtitle:
        st.caption(subtitle)
    st.divider()

# ------------------------------------------------------------
# SESSION STATE + SIDEBAR
# ------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "Welcome"

st.sidebar.markdown("## 🚗 Braking Analyzer")
st.sidebar.caption("Automotive Engineering Project")
pages = [
    "Welcome",
    "Dashboard",
    "Road Condition Analysis",
    "Reaction Time Analysis",
    "Compare & Explore",
    "Methodology & About",
]
selected_page = st.sidebar.radio(
    "APPLICATION MENU",
    pages,
    index=pages.index(st.session_state.page) if st.session_state.page in pages else 0,
)
st.session_state.page = selected_page

st.sidebar.divider()
st.sidebar.markdown("### Vehicle parameters")
speed = st.sidebar.slider("Vehicle speed (km/h)", 20, 200, 100, 5)
reaction_time = st.sidebar.slider("Driver reaction time (s)", 0.5, 3.0, 1.5, 0.1)
selected_road = st.sidebar.selectbox("Selected road condition", list(ROAD_CONDITIONS.keys()))
st.sidebar.caption("The same parameters are used across the analysis pages.")
st.sidebar.divider()
st.sidebar.caption("Model assumptions: level road • constant μ • constant reaction time")

# Global selected-condition results
mu_selected = ROAD_CONDITIONS[selected_road]["mu"]
rd, bd, td = calculate(speed, reaction_time, mu_selected)
all_results = result_table(speed, reaction_time)

# ------------------------------------------------------------
# WELCOME PAGE
# ------------------------------------------------------------
if selected_page == "Welcome":
    show_branding()
    st.markdown("""
    <div class="hero">
        <p>UNIVERSITY ENGINEERING PROJECT</p>
        <h1>Welcome to Vehicle Braking Analyzer</h1>
        <p>Explore how speed, driver reaction time and road friction influence
        a vehicle's stopping distance.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Introduction")
    st.write(
        "Braking performance is a fundamental part of vehicle safety and "
        "automotive engineering. A vehicle does not stop instantly when the "
        "driver applies the brakes: it first travels during the driver's "
        "reaction interval and then travels while decelerating."
    )
    st.write(
        "The Vehicle Braking Performance Analyzer is an educational tool that "
        "estimates reaction distance, braking distance and total stopping "
        "distance using a simplified physics-based model. It also allows the "
        "user to explore how assumed road-surface friction and reaction time "
        "change the results."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="section-card"><h3>01 · Road conditions</h3><p>Explore dry, wet and slippery road assumptions separately.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="section-card"><h3>02 · Reaction time</h3><p>Study how driver response time affects stopping distance.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="section-card"><h3>03 · Graphical analysis</h3><p>Compare calculated distances with interactive charts and tables.</p></div>', unsafe_allow_html=True)

    st.subheader("Project group")
    g1, g2 = st.columns(2)
    g1.info("**Faseeh ur Rehman**\n\n2025-AU-13")
    g2.info("**Muhammad Bilal**\n\n2025-AU-36")

    st.markdown("### Ready to begin?")
    st.write("Use the button below or choose a section from the application menu.")
    if st.button("Let's start with our calculations  →", type="primary", use_container_width=True):
        st.session_state.page = "Dashboard"
        st.rerun()

# ------------------------------------------------------------
# DASHBOARD
# ------------------------------------------------------------
elif selected_page == "Dashboard":
    page_heading("Analysis Dashboard", "A snapshot of the selected vehicle and road parameters.")
    st.info(f"Current scenario: **{speed} km/h** · **{reaction_time:.1f} s** reaction time · **{selected_road}** (μ = {mu_selected:.2f})")
    a, b, c = st.columns(3)
    a.metric("Reaction distance", f"{rd:.2f} m")
    b.metric("Braking distance", f"{bd:.2f} m")
    c.metric("Total stopping distance", f"{td:.2f} m")

    st.subheader("Stopping distance by road condition")
    fig = px.bar(
        all_results, x="Road condition", y="Total stopping distance (m)",
        color="Road condition", text="Total stopping distance (m)",
        title=f"Total stopping distance at {speed} km/h",
    )
    fig.update_traces(texttemplate="%{text:.1f} m", textposition="outside")
    fig.update_layout(showlegend=False, yaxis_title="Distance (m)", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Current scenario breakdown")
    breakdown = pd.DataFrame({
        "Distance component": ["Reaction distance", "Braking distance"],
        "Distance (m)": [rd, bd],
    })
    fig2 = px.pie(breakdown, names="Distance component", values="Distance (m)",
                  hole=0.48, title="Contribution to total stopping distance")
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(all_results, use_container_width=True, hide_index=True)

# ------------------------------------------------------------
# ROAD CONDITION ANALYSIS
# ------------------------------------------------------------
elif selected_page == "Road Condition Analysis":
    page_heading("Road Condition Analysis", "Each road condition is examined separately using its assumed friction coefficient.")
    st.write("Choose a road condition below. The graph shows how estimated stopping distance changes as vehicle speed increases.")
    condition_tabs = st.tabs(list(ROAD_CONDITIONS.keys()))
    speed_range = np.arange(20, 201, 5)

    for tab, (condition, values) in zip(condition_tabs, ROAD_CONDITIONS.items()):
        with tab:
            mu = values["mu"]
            st.markdown(f"### {condition}")
            st.write(f"**Assumed friction coefficient:** μ = {mu:.2f}")
            st.caption(values["description"])
            curve = []
            for s in speed_range:
                r, b, total = calculate(float(s), reaction_time, mu)
                curve.append({"Speed (km/h)": s, "Reaction distance (m)": r,
                              "Braking distance (m)": b, "Total stopping distance (m)": total})
            curve_df = pd.DataFrame(curve)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=curve_df["Speed (km/h)"], y=curve_df["Reaction distance (m)"],
                                     mode="lines", name="Reaction distance"))
            fig.add_trace(go.Scatter(x=curve_df["Speed (km/h)"], y=curve_df["Braking distance (m)"],
                                     mode="lines", name="Braking distance"))
            fig.add_trace(go.Scatter(x=curve_df["Speed (km/h)"], y=curve_df["Total stopping distance (m)"],
                                     mode="lines", name="Total stopping distance", line=dict(width=4)))
            fig.update_layout(title=f"{condition}: distance vs speed",
                              xaxis_title="Vehicle speed (km/h)", yaxis_title="Distance (m)",
                              hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)

            r_now, b_now, t_now = calculate(speed, reaction_time, mu)
            m1, m2, m3 = st.columns(3)
            m1.metric("Reaction distance", f"{r_now:.2f} m")
            m2.metric("Braking distance", f"{b_now:.2f} m")
            m3.metric("Total stopping distance", f"{t_now:.2f} m")

            st.markdown("**Calculated values at the selected speed**")
            st.dataframe(pd.DataFrame([{
                "Speed (km/h)": speed, "Reaction time (s)": reaction_time,
                "Friction coefficient (μ)": mu, "Reaction distance (m)": round(r_now, 2),
                "Braking distance (m)": round(b_now, 2), "Total stopping distance (m)": round(t_now, 2)
            }]), use_container_width=True, hide_index=True)

# ------------------------------------------------------------
# REACTION TIME ANALYSIS
# ------------------------------------------------------------
elif selected_page == "Reaction Time Analysis":
    page_heading("Reaction Time Analysis", "Examine how driver reaction time changes the distance travelled before braking begins.")
    st.write(
        "Reaction distance increases linearly with reaction time when vehicle speed is held constant. "
        "The braking-distance estimate remains unchanged in this simplified model when road friction and speed are fixed."
    )
    reaction_values = np.round(np.arange(0.5, 3.01, 0.1), 1)
    rows = []
    for rt in reaction_values:
        r, b, total = calculate(speed, float(rt), mu_selected)
        rows.append({"Reaction time (s)": rt, "Reaction distance (m)": r,
                     "Braking distance (m)": b, "Total stopping distance (m)": total})
    reaction_df = pd.DataFrame(rows)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=reaction_df["Reaction time (s)"], y=reaction_df["Reaction distance (m)"],
                             mode="lines+markers", name="Reaction distance"))
    fig.add_trace(go.Scatter(x=reaction_df["Reaction time (s)"], y=reaction_df["Braking distance (m)"],
                             mode="lines", name="Braking distance"))
    fig.add_trace(go.Scatter(x=reaction_df["Reaction time (s)"], y=reaction_df["Total stopping distance (m)"],
                             mode="lines+markers", name="Total stopping distance", line=dict(width=4)))
    fig.update_layout(title=f"Effect of reaction time at {speed} km/h on {selected_road.lower()}",
                      xaxis_title="Driver reaction time (s)", yaxis_title="Distance (m)",
                      hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Selected reaction-time result")
    r_now, b_now, t_now = calculate(speed, reaction_time, mu_selected)
    m1, m2, m3 = st.columns(3)
    m1.metric("Reaction distance", f"{r_now:.2f} m")
    m2.metric("Braking distance", f"{b_now:.2f} m")
    m3.metric("Total stopping distance", f"{t_now:.2f} m")

    st.subheader("Reaction-time data")
    st.dataframe(reaction_df.round(2), use_container_width=True, hide_index=True)
    st.download_button("Download reaction-time data (CSV)",
                       reaction_df.to_csv(index=False).encode("utf-8"),
                       file_name="reaction_time_analysis.csv", mime="text/csv")

# ------------------------------------------------------------
# COMPARE & EXPLORE
# ------------------------------------------------------------
elif selected_page == "Compare & Explore":
    page_heading("Compare & Explore", "Compare all road assumptions at the selected speed and reaction time.")
    st.subheader("Road-condition comparison")
    st.dataframe(all_results, use_container_width=True, hide_index=True)

    fig = px.bar(all_results, x="Road condition",
                 y=["Reaction distance (m)", "Braking distance (m)"],
                 barmode="group", title="Reaction and braking distance by road condition")
    fig.update_layout(xaxis_title="", yaxis_title="Distance (m)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Explore a custom speed range")
    low, high = st.slider("Speed range (km/h)", 20, 200, (40, 140), 5)
    custom_speeds = np.arange(low, high + 1, 5)
    custom_rows = []
    for s in custom_speeds:
        for condition, values in ROAD_CONDITIONS.items():
            r, b, total = calculate(float(s), reaction_time, values["mu"])
            custom_rows.append({"Speed (km/h)": s, "Road condition": condition,
                                "Total stopping distance (m)": total})
    custom_df = pd.DataFrame(custom_rows)
    fig2 = px.line(custom_df, x="Speed (km/h)", y="Total stopping distance (m)",
                   color="Road condition", markers=True,
                   title="Total stopping distance across road conditions")
    st.plotly_chart(fig2, use_container_width=True)
    st.download_button("Download road comparison (CSV)",
                       all_results.to_csv(index=False).encode("utf-8"),
                       file_name="road_condition_comparison.csv", mime="text/csv")

# ------------------------------------------------------------
# METHODOLOGY & ABOUT
# ------------------------------------------------------------
elif selected_page == "Methodology & About":
    page_heading("Methodology & About", "The equations, assumptions and project information behind the estimates.")
    st.subheader("Working principle")
    st.write("The model divides total stopping distance into two components: reaction distance and braking distance.")
    st.latex(r"v_{m/s} = \frac{v_{km/h}}{3.6}")
    st.latex(r"d_r = v t_r")
    st.latex(r"d_b = \frac{v^2}{2\mu g}")
    st.latex(r"d_t = d_r + d_b")
    st.write("Where:")
    st.markdown("""
    - **v** = vehicle speed in metres per second
    - **tᵣ** = driver reaction time in seconds
    - **μ** = assumed tyre-road friction coefficient
    - **g** = gravitational acceleration (9.81 m/s²)
    - **dᵣ, dᵦ, dₜ** = reaction, braking and total stopping distances
    """)

    st.subheader("Illustrative road assumptions")
    st.dataframe(pd.DataFrame([
        {"Road condition": name, "Assumed μ": data["mu"]}
        for name, data in ROAD_CONDITIONS.items()
    ]), use_container_width=True, hide_index=True)
    st.caption("These coefficients are illustrative model inputs, not universal measured values for every road or tyre.")

    st.subheader("Model assumptions and limitations")
    st.markdown("""
    **Assumptions**
    - Level, straight road.
    - Constant friction coefficient during braking.
    - Constant driver reaction time.
    - Simplified braking model with no explicit brake-system dynamics.

    **Limitations**
    - Actual stopping distance depends on tyres, tyre pressure, brake condition, vehicle load, road texture, water, gradient, temperature, ABS and many other factors.
    - The application does not measure road friction or use physical sensors.
    - Results are theoretical estimates for learning and comparison, not a safety guarantee or substitute for vehicle testing.
    """)

    st.subheader("Project group")
    st.write("**Faseeh ur Rehman** — 2025-AU-13  \n**Muhammad Bilal** — 2025-AU-36")
    st.write("**Project:** Vehicle Braking Performance Analyzer")
    st.write("**Academic context:** Automotive Engineering")

st.markdown('<div class="footer">Vehicle Braking Performance Analyzer · Educational engineering model · Verify assumptions before interpreting results.</div>', unsafe_allow_html=True)

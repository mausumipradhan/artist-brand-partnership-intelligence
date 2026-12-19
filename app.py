
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Artist × Brand Partnership Intelligence",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# FILE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_FILE = BASE_DIR / "Chaar_Diwaari_Brand_Opportunity_Database.xlsx"

# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>
    .stApp {
        background-color: #080F1E;
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] {
        background-color: #101B30;
        border-right: 1px solid #263752;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    .hero {
        background: linear-gradient(110deg, #142B50, #173D68, #10243F);
        padding: 32px;
        border-radius: 16px;
        border: 1px solid #31547C;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 34px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #B9CBE3;
        font-size: 15px;
    }

    .metric-card {
        background: #14223A;
        border: 1px solid #2A4263;
        padding: 20px;
        border-radius: 13px;
        min-height: 115px;
    }

    .metric-label {
        color: #A8B9D0;
        font-size: 13px;
    }

    .metric-value {
        color: #FFFFFF;
        font-size: 29px;
        font-weight: 700;
        margin-top: 7px;
    }

    .section-heading {
        color: #EAF2FF;
        font-size: 21px;
        font-weight: 650;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    .info-card {
        background: #14223A;
        border: 1px solid #2A4263;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #263752;
        border-radius: 10px;
    }

    .stButton > button {
        background: #2563EB;
        color: white;
        border: none;
        border-radius: 8px;
    }

    .stButton > button:hover {
        background: #1D4ED8;
        color: white;
    }

    h1, h2, h3 {
        color: #F1F5F9;
    }

    p, label {
        color: #CBD5E1;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def style_chart(fig, height=400):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="#101B30",
        plot_bgcolor="#101B30",
        font=dict(color="#E2E8F0"),
        margin=dict(l=20, r=20, t=45, b=25),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#CBD5E1")
        )
    )
    return fig


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def clean_text(value):
    if pd.isna(value):
        return "Not specified"
    return str(value)


def load_data():
    if not EXCEL_FILE.exists():
        st.error(
            "Excel workbook not found. Please place "
            "Chaar_Diwaari_Brand_Opportunity_Database.xlsx "
            "in the same folder as app.py."
        )
        st.stop()

    try:
        brand_df = pd.read_excel(
            EXCEL_FILE,
            sheet_name="Brand Database"
        )

        score_df = pd.read_excel(
            EXCEL_FILE,
            sheet_name="Compatibility Scoring"
        )

        top_df = pd.read_excel(
            EXCEL_FILE,
            sheet_name="Top Brand Opportunities"
        )

        return brand_df, score_df, top_df

    except Exception as e:
        st.error(f"Unable to read the Excel workbook: {e}")
        st.stop()


# ============================================================
# LOAD WORKBOOK DATA
# ============================================================

brands, scores, top = load_data()

# Remove completely empty rows
brands = brands.dropna(how="all").copy()
scores = scores.dropna(how="all").copy()
top = top.dropna(how="all").copy()

# Clean column names
brands.columns = brands.columns.astype(str).str.strip()
scores.columns = scores.columns.astype(str).str.strip()
top.columns = top.columns.astype(str).str.strip()

# Validate required columns
required_brand_columns = [
    "Brand Name",
    "Brand Category"
]

required_score_columns = [
    "Brand Name",
    "Artist–Brand Alignment",
    "Audience Relevance",
    "Music / Culture Connection",
    "Campaign Potential",
    "Brand Accessibility"
]

for column in required_brand_columns:
    if column not in brands.columns:
        st.error(f"Missing column in Brand Database: {column}")
        st.stop()

for column in required_score_columns:
    if column not in scores.columns:
        st.error(f"Missing column in Compatibility Scoring: {column}")
        st.stop()


# ============================================================
# CALCULATE COMPATIBILITY SCORES
# ============================================================

criteria = [
    "Artist–Brand Alignment",
    "Audience Relevance",
    "Music / Culture Connection",
    "Campaign Potential",
    "Brand Accessibility"
]

weights = [0.25, 0.20, 0.20, 0.20, 0.15]

for column in criteria:
    scores[column] = pd.to_numeric(
        scores[column],
        errors="coerce"
    )

scores["Weighted Score"] = sum(
    scores[column].fillna(0) * weight
    for column, weight in zip(criteria, weights)
)

scores["Compatibility %"] = (
    scores["Weighted Score"] / 5 * 100
).round(1)

scores["Final Priority"] = scores["Compatibility %"].apply(
    lambda value:
        "High" if value >= 80
        else "Medium" if value >= 60
        else "Low"
)

# Keep only one score record per brand
scores = scores.drop_duplicates(
    subset=["Brand Name"],
    keep="first"
)


# ============================================================
# COMBINE BRAND AND SCORE DATA
# ============================================================

brand_view = brands.drop(
    columns=["Compatibility %", "Final Priority"],
    errors="ignore"
).merge(
    scores[
        [
            "Brand Name",
            "Weighted Score",
            "Compatibility %",
            "Final Priority"
        ]
    ],
    on="Brand Name",
    how="left"
)

brand_view["Compatibility %"] = pd.to_numeric(
    brand_view["Compatibility %"],
    errors="coerce"
)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("## 🎧 ARTIST INTELLIGENCE")
st.sidebar.caption("CHAAR DIWAARI × BRAND PARTNERSHIPS")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Brand Explorer",
        "Compatibility Analytics",
        "Brand Comparison",
        "Top Opportunities",
        "Campaign Strategy"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown("### PROJECT INFORMATION")
st.sidebar.caption("Artist: Chaar Diwaari")
st.sidebar.caption("Project: Artist × Brand Partnership Intelligence")
st.sidebar.caption("Type: Independent Portfolio Project")
st.sidebar.caption("Year: 2026")

st.sidebar.markdown("---")
st.sidebar.caption(
    "This is an independent speculative portfolio project. "
    "It does not represent an actual partnership or endorsement."
)



# ============================================================
# PAGE 1: OVERVIEW — EXECUTIVE DASHBOARD
# ============================================================

if page == "Overview":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:3px;">EXECUTIVE DASHBOARD · 2026</p>
        <h1>Artist × Brand Partnership Intelligence</h1>
        <p>
            A data-driven assessment of potential commercial
            partnerships for Chaar Diwaari, combining artist
            positioning, brand research and strategic compatibility.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # KPI CALCULATIONS
    total_brands = len(brands)

    high_priority = (
        brand_view["Final Priority"] == "High"
    ).sum()

    average_score = brand_view[
        "Compatibility %"
    ].mean()

    total_categories = brands[
        "Brand Category"
    ].nunique()

    # KPI CARDS
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("BRANDS ANALYSED", total_brands)

    with col2:
        metric_card("HIGH-PRIORITY BRANDS", high_priority)

    with col3:
        metric_card(
            "AVERAGE COMPATIBILITY",
            f"{average_score:.1f}%"
        )

    with col4:
        metric_card("BRAND CATEGORIES", total_categories)

    st.markdown("---")

    # TOP OPPORTUNITIES
    st.markdown(
        '<div class="section-heading">Top Strategic Opportunities</div>',
        unsafe_allow_html=True
    )

    top_five = (
        brand_view.sort_values(
            "Compatibility %",
            ascending=False
        )
        .head(5)
        .copy()
    )

    top_five["Compatibility %"] = (
        top_five["Compatibility %"].round(1)
    )

    st.dataframe(
        top_five[
            [
                "Brand Name",
                "Brand Category",
                "Compatibility %",
                "Final Priority"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    # CATEGORY ANALYSIS
    st.markdown(
        '<div class="section-heading">Brand Category Analysis</div>',
        unsafe_allow_html=True
    )

    category_analysis = (
        brand_view.groupby("Brand Category")
        .agg(
            Average_Compatibility=("Compatibility %", "mean"),
            Brand_Count=("Brand Name", "count")
        )
        .reset_index()
    )

    category_analysis["Average_Compatibility"] = (
        category_analysis["Average_Compatibility"].round(1)
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            category_analysis.sort_values(
                "Average_Compatibility",
                ascending=True
            ),
            x="Average_Compatibility",
            y="Brand Category",
            orientation="h",
            text="Average_Compatibility",
            color="Average_Compatibility",
            color_continuous_scale=["#3978F6", "#35C6D8"],
            labels={
                "Average_Compatibility": "Average Compatibility (%)",
                "Brand Category": ""
            }
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Average Compatibility (%)",
            yaxis_title=""
        )

        st.plotly_chart(
            style_chart(fig, 430),
            use_container_width=True
        )

    with col2:

        priority_data = (
            brand_view["Final Priority"]
            .value_counts()
            .reindex(["High", "Medium", "Low"])
            .fillna(0)
            .reset_index()
        )

        priority_data.columns = [
            "Priority",
            "Number of Brands"
        ]

        fig = px.pie(
            priority_data,
            names="Priority",
            values="Number of Brands",
            hole=0.62,
            color="Priority",
            color_discrete_map={
                "High": "#22C55E",
                "Medium": "#F59E0B",
                "Low": "#64748B"
            }
        )

        fig.update_traces(
            textposition="inside",
            textinfo="label+value"
        )

        st.plotly_chart(
            style_chart(fig, 430),
            use_container_width=True
        )

    st.markdown("---")

    # AUTOMATED STRATEGIC INSIGHT
    st.markdown(
        '<div class="section-heading">Strategic Insight</div>',
        unsafe_allow_html=True
    )

    best_brand = brand_view.loc[
        brand_view["Compatibility %"].idxmax()
    ]

    best_category = category_analysis.loc[
        category_analysis["Average_Compatibility"].idxmax()
    ]

    st.markdown(
        f"""
        <div class="info-card">
            <h3>Highest-Rated Brand</h3>
            <h2 style="color:#67D8FF;">
                {best_brand['Brand Name']}
            </h2>
            <p>
                Compatibility score:
                <b>{best_brand['Compatibility %']:.1f}%</b>
            </p>
            <p>
                The highest-rated brand category is
                <b>{best_category['Brand Category']}</b>,
                with an average compatibility score of
                <b>{best_category['Average_Compatibility']:.1f}%</b>.
            </p>
            <p>
                These results represent strategic estimates from
                the project's weighted scoring framework, not
                confirmed commercial opportunities.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    # METHODOLOGY
    st.markdown(
        '<div class="section-heading">Scoring Methodology</div>',
        unsafe_allow_html=True
    )

    methodology = pd.DataFrame({
        "Evaluation Criterion": [
            "Artist–Brand Alignment",
            "Audience Relevance",
            "Music / Culture Connection",
            "Campaign Potential",
            "Brand Accessibility"
        ],
        "Weight": [
            "25%",
            "20%",
            "20%",
            "20%",
            "15%"
        ]
    })

    st.dataframe(
        methodology,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Each criterion is rated on a 1–5 scale. "
        "The weighted result is converted into a percentage. "
        "The model reflects independent strategic judgement "
        "using publicly available information."
    )

    st.info(
        "Data limitation: Precise artist audience demographics, "
        "actual brand budgets, internal decision-makers and "
        "partnership availability have not been independently "
        "verified. Scores should be interpreted as research-based "
        "estimates rather than measured outcomes."
    )

# ============================================================
# PAGE 2: BRAND EXPLORER
# ============================================================

elif page == "Brand Explorer":

    st.title("Brand Explorer")

    st.caption(
        "Explore the researched brands, their positioning "
        "and potential partnership opportunities."
    )

    category_options = sorted(
        brands["Brand Category"].dropna().unique().tolist()
    )

    selected_category = st.selectbox(
        "Select Brand Category",
        ["All Categories"] + category_options
    )

    search_term = st.text_input(
        "Search for a Brand",
        placeholder="Enter a brand name..."
    )

    filtered = brand_view.copy()

    if selected_category != "All Categories":
        filtered = filtered[
            filtered["Brand Category"] == selected_category
        ]

    if search_term:
        filtered = filtered[
            filtered["Brand Name"].str.contains(
                search_term,
                case=False,
                na=False
            )
        ]

    st.markdown(
        f"**{len(filtered)} brands found**"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader("Brand Profile")

    available_brands = sorted(
        filtered["Brand Name"].dropna().unique().tolist()
    )

    if available_brands:

        selected_brand = st.selectbox(
            "Choose a Brand",
            available_brands
        )

        profile = filtered[
            filtered["Brand Name"] == selected_brand
        ].iloc[0]

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Brand Information")

            st.markdown(
                f"""
                <div class="info-card">
                    <h3>{clean_text(profile.get("Brand Name"))}</h3>
                    <p><b>Category:</b> {clean_text(profile.get("Brand Category"))}</p>
                    <p><b>Website:</b> {clean_text(profile.get("Official Website"))}</p>
                    <p><b>Priority:</b> {clean_text(profile.get("Final Priority"))}</p>
                    <p><b>Compatibility:</b> {clean_text(profile.get("Compatibility %"))}%</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:
            st.markdown("### Artist–Brand Fit")

            st.write(
                clean_text(profile.get("Artist–Brand Fit"))
            )

            st.markdown("### Potential Partnership Idea")

            st.write(
                clean_text(profile.get("Potential Partnership Idea"))
            )

        st.markdown("### Brand Positioning")

        st.write(
            clean_text(profile.get("Brand Positioning"))
        )

        st.markdown("### Relevant Music / Culture Activity")

        st.write(
            clean_text(profile.get("Relevant Music / Culture Activity"))
        )

        st.markdown("### Research Source")

        source = profile.get("Research Source")

        if pd.notna(source):
            st.write(str(source))
        else:
            st.write("No source recorded.")

    else:
        st.info("No brands match your current filters.")

    st.markdown("---")

    st.download_button(
        "Download Filtered Brand Database",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_brand_database.csv",
        mime="text/csv"
    )


# ============================================================
# PAGE 3: COMPATIBILITY ANALYTICS
# ============================================================

elif page == "Compatibility Analytics":

    st.title("Compatibility Analytics")

    st.caption(
        "Evaluate the strategic compatibility of each brand "
        "across five weighted criteria."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Average Compatibility",
            f"{brand_view['Compatibility %'].mean():.1f}%"
        )

    with col2:
        st.metric(
            "Highest Compatibility",
            f"{brand_view['Compatibility %'].max():.1f}%"
        )

    st.markdown("### Brand Compatibility Ranking")

    ranking = brand_view.sort_values(
        "Compatibility %",
        ascending=False
    )

    fig = px.bar(
        ranking,
        x="Compatibility %",
        y="Brand Name",
        orientation="h",
        color="Compatibility %",
        text="Compatibility %",
        color_continuous_scale=["#2563EB", "#22D3EE"]
    )

    fig.update_layout(
        yaxis=dict(categoryorder="total ascending"),
        xaxis_title="Compatibility (%)",
        yaxis_title="",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig, 750),
        use_container_width=True
    )

    st.markdown("### Scoring Criteria Breakdown")

    criteria_data = scores[criteria].mean().reset_index()

    criteria_data.columns = [
        "Scoring Criterion",
        "Average Score"
    ]

    fig = px.bar(
        criteria_data,
        x="Scoring Criterion",
        y="Average Score",
        text="Average Score",
        color="Average Score",
        color_continuous_scale=["#2563EB", "#22D3EE"]
    )

    fig.update_layout(
        yaxis=dict(range=[0, 5]),
        xaxis_title="",
        yaxis_title="Average Score (out of 5)",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig, 400),
        use_container_width=True
    )

    st.markdown("### Compatibility Score Table")

    st.dataframe(
        brand_view[
            [
                "Brand Name",
                "Brand Category",
                "Weighted Score",
                "Compatibility %",
                "Final Priority"
            ]
        ].sort_values(
            "Compatibility %",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "The compatibility scores are strategic estimates based "
        "on the project's five scoring criteria. They are not "
        "measured audience overlap, actual campaign performance "
        "or confirmation of brand accessibility."
    )


# ============================================================
# PAGE 4: BRAND COMPARISON
# ============================================================

elif page == "Brand Comparison":

    st.title("Brand Comparison")

    st.caption(
        "Compare selected brands across the five compatibility criteria."
    )

    available_brands = sorted(
        scores["Brand Name"].dropna().unique().tolist()
    )

    selected_brands = st.multiselect(
        "Select brands to compare",
        available_brands,
        default=available_brands[:3]
    )

    if selected_brands:

        comparison = scores[
            scores["Brand Name"].isin(selected_brands)
        ].copy()

        comparison["Compatibility %"] = comparison[
            "Compatibility %"
        ].round(1)

        st.markdown("### Compatibility Comparison")

        fig = px.bar(
            comparison,
            x="Brand Name",
            y="Compatibility %",
            color="Brand Name",
            text="Compatibility %"
        )

        fig.update_layout(
            xaxis_title="",
            yaxis_title="Compatibility (%)",
            showlegend=False
        )

        st.plotly_chart(
            style_chart(fig, 400),
            use_container_width=True
        )

        st.markdown("### Five-Criteria Comparison")

        fig = go.Figure()

        for _, row in comparison.iterrows():

            fig.add_trace(
                go.Scatterpolar(
                    r=[row[column] for column in criteria],
                    theta=criteria,
                    fill="toself",
                    name=row["Brand Name"]
                )
            )

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 5]
                )
            ),
            showlegend=True
        )

        st.plotly_chart(
            style_chart(fig, 550),
            use_container_width=True
        )

        st.markdown("### Detailed Comparison")

        st.dataframe(
            comparison[
                ["Brand Name"] + criteria + [
                    "Compatibility %",
                    "Final Priority"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Select at least one brand to compare.")


# ============================================================
# PAGE 5: TOP OPPORTUNITIES
# ============================================================

elif page == "Top Opportunities":

    st.title("Top Brand Opportunities")

    st.caption(
        "A strategic shortlist of the strongest potential "
        "brand partnership opportunities."
    )

    # --------------------------------------------------------
    # FIXED COMPATIBILITY MERGE
    # --------------------------------------------------------

    if "Brand Name" in top.columns:

        # Use calculated compatibility scores as the source of truth.
        top_scores = (
            scores[["Brand Name", "Compatibility %"]]
            .drop_duplicates(subset=["Brand Name"])
        )

        # Remove the existing percentage column from the shortlist.
        # This prevents duplicate Compatibility % columns after merging.
        chart_data = top.drop(
            columns=["Compatibility %"],
            errors="ignore"
        ).merge(
            top_scores,
            on="Brand Name",
            how="left"
        )

        chart_data["Compatibility %"] = pd.to_numeric(
            chart_data["Compatibility %"],
            errors="coerce"
        )

        # Sort by compatibility score.
        chart_data = chart_data.sort_values(
            "Compatibility %",
            ascending=True
        )

        st.markdown("### Opportunity Ranking")

        fig = px.bar(
            chart_data,
            x="Compatibility %",
            y="Brand Name",
            orientation="h",
            color="Compatibility %",
            text=(
                chart_data["Compatibility %"]
                .round(1).astype(str) + "%"
            ),
            color_continuous_scale=["#3978F6", "#35C6D8"]
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Compatibility (%)",
            yaxis_title=""
        )

        st.plotly_chart(
            style_chart(fig, 480),
            use_container_width=True
        )

        st.markdown("### Shortlisted Brands")

        display_columns = [
            column for column in [
                "Rank",
                "Brand Name",
                "Brand Category",
                "Compatibility %",
                "Strategic Partnership Opportunity",
                "Reason for Selection"
            ]
            if column in chart_data.columns
        ]

        st.dataframe(
            chart_data[display_columns].sort_values(
                "Compatibility %",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Top Opportunities",
            data=chart_data.to_csv(index=False).encode("utf-8"),
            file_name="top_brand_opportunities.csv",
            mime="text/csv"
        )

    else:
        st.error(
            "The Top Brand Opportunities sheet must contain "
            "a Brand Name column."
        )


# ============================================================
# PAGE 6: CAMPAIGN STRATEGY
# ============================================================

elif page == "Campaign Strategy":

    st.title("Campaign Strategy")

    st.caption(
        "A hypothetical brand campaign concept developed "
        "for Chaar Diwaari."
    )

    st.markdown("""
    <div class="hero">
        <h1>RED BULL × CHAAR DIWAARI</h1>
        <p>HYPOTHETICAL BRAND PARTNERSHIP & CAMPAIGN STRATEGY</p>
        <h2 style="color:#67D8FF;">BEYOND THE ORDINARY</h2>
        <p><b>Break the Pattern. Create Your Own.</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Campaign Overview")

    st.write(
        "Beyond the Ordinary is a proposed artist-led campaign "
        "that explores creative experimentation, individuality "
        "and unconventional musical expression. The concept "
        "connects Chaar Diwaari's distinctive creative identity "
        "with Red Bull's association with music and youth culture."
    )

    st.markdown("### Campaign Objectives")

    objectives = [
        "Build a distinctive connection between the artist and brand.",
        "Create engaging music-led digital content.",
        "Strengthen cultural relevance among young audiences.",
        "Encourage music discovery and audience participation."
    ]

    for item in objectives:
        st.markdown(f"- {item}")

    st.markdown("### Proposed Campaign Execution")

    phases = [
        {
            "Phase": "Phase 1 – Concept Development",
            "Description": "Creative direction, campaign planning and artist collaboration."
        },
        {
            "Phase": "Phase 2 – Content Production",
            "Description": "Production of a hero film, performance content and behind-the-scenes material."
        },
        {
            "Phase": "Phase 3 – Digital Launch",
            "Description": "Distribution through relevant digital and social media platforms."
        },
        {
            "Phase": "Phase 4 – Audience Engagement",
            "Description": "Community interaction, content amplification and campaign evaluation."
        }
    ]

    for phase in phases:
        st.markdown(
            f"""
            <div class="info-card">
                <h4>{phase['Phase']}</h4>
                <p>{phase['Description']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### Proposed Campaign Deliverables")

    deliverables = [
        "Artist-led hero campaign film",
        "Exclusive experimental music performance",
        "Behind-the-scenes content",
        "Short-form social media videos",
        "Campaign photography and visual assets",
        "Digital distribution and promotional content"
    ]

    for item in deliverables:
        st.markdown(f"- {item}")

    st.markdown("### Proposed Campaign KPIs")

    kpis = pd.DataFrame({
        "Performance Area": [
            "Reach",
            "Video Views",
            "Watch Time",
            "Engagement",
            "Music Discovery",
            "Brand Engagement"
        ],
        "Measurement": [
            "Campaign reach and impressions",
            "Total video views",
            "Average watch time and completion rate",
            "Likes, comments, shares and saves",
            "Playlist activity and music-related engagement",
            "Brand mentions and campaign interactions"
        ]
    })

    st.dataframe(
        kpis,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Strategic Considerations")

    considerations = [
        "Artist participation and management approval would be required.",
        "Music, image and content usage rights must be secured.",
        "Brand integration should preserve the artist's creative identity.",
        "Campaign budget and production feasibility require validation.",
        "Performance targets should be established using campaign-specific data."
    ]

    for item in considerations:
        st.markdown(f"- {item}")

    st.markdown("---")

    st.info(
        "Disclaimer: This is an independent speculative portfolio "
        "project. It is not authorised, commissioned, sponsored or "
        "approved by Red Bull, Chaar Diwaari, the artist's management "
        "or any associated organisation. No actual partnership, "
        "agreement or endorsement is implied."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#8295B0; padding:10px;">
        ARTIST × BRAND PARTNERSHIP INTELLIGENCE |
        CHAAR DIWAARI |
        INDEPENDENT PORTFOLIO PROJECT · 2026
    </div>
    """,
    unsafe_allow_html=True
)

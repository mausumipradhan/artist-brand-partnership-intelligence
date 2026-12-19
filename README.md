
# Artist × Brand Partnership Intelligence

### A Strategic Research and Analytics Project on Chaar Diwaari

## Project Overview

Artist × Brand Partnership Intelligence is an independent portfolio project that explores potential commercial partnership opportunities for Indian hip-hop artist Chaar Diwaari.

The project combines brand research, strategic compatibility scoring, business analysis and interactive data visualisation to identify and evaluate potential artist–brand collaborations.

## Business Objective

To develop a structured framework for evaluating potential brand partnerships using:

- Artist–brand alignment
- Audience relevance
- Music and cultural connection
- Campaign potential
- Brand accessibility

## Key Features

- Research database covering 25 brands across multiple categories.
- Weighted brand compatibility scoring model.
- Strategic ranking of potential partnership opportunities.
- Interactive Streamlit dashboard.
- Brand exploration and filtering.
- Five-criteria brand comparison with radar charts.
- Top opportunity analysis.
- Hypothetical Red Bull × Chaar Diwaari campaign strategy.

## Technology Stack

- Python
- Pandas
- Streamlit
- Plotly
- Excel
- OpenPyXL

## Project Structure

```text
Artist_Brand_Intelligence_Dashboard/
│
├── app.py
├── Chaar_Diwaari_Brand_Opportunity_Database.xlsx
├── requirements.txt
└── README.md
```

## Compatibility Scoring Methodology

Each brand is evaluated on five criteria using a 1–5 scale.

| Criterion | Weight |
|---|---:|
| Artist–Brand Alignment | 25% |
| Audience Relevance | 20% |
| Music / Culture Connection | 20% |
| Campaign Potential | 20% |
| Brand Accessibility | 15% |

The weighted score is converted into a compatibility percentage.

The scoring framework represents independent strategic judgement, not measured audience overlap or confirmed partnership potential.

## Running the Dashboard

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project folder:

```bash
cd Artist_Brand_Intelligence_Dashboard
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Important Data Limitations

- Artist audience demographics are not assumed or fabricated.
- Compatibility scores are research-based strategic estimates.
- Brand accessibility does not imply direct access to internal decision-makers.
- Campaign concepts are hypothetical and require relevant approvals.

## Disclaimer

This is an independent speculative portfolio project created for educational and professional demonstration purposes.

It is not authorised, commissioned, sponsored or endorsed by Chaar Diwaari, the artist's management, Red Bull or any other brand mentioned.

No actual partnership or commercial agreement is implied.
## Dashboard Preview

### 1. Project Overview
![Dashboard Overview](screenshots/overview.png)

### 2. Brand Explorer
![Brand Explorer](screenshots/brand_explorer.png)

### 3. Compatibility Analytics
![Compatibility Analytics](screenshots/compatibility-analytics.png)

### 4. Top Brand Opportunities
![Top Brand Opportunities](screenshots/top-opportunities.png)

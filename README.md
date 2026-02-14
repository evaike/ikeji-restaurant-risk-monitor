# Restaurant Profit Leakage & Risk Monitor

A real-time operational intelligence dashboard for multi-branch restaurant businesses.

## Overview

This dashboard helps restaurant owners and managers identify profit leakage through:
- Food cost anomalies and spikes
- Inventory variance tracking (wastage/theft signals)
- Unusual transaction patterns (voids/refunds)
- Staff-level risk scoring
- Branch performance comparison

## Features

- **Executive Summary**: High-level overview of operational risks
- **Risk Scoring**: Automated severity classification (High/Medium/Low)
- **Daily Trend Analysis**: Revenue, food cost %, and inventory variance
- **Operational Alerts**: Real-time flagging of unusual patterns
- **Branch Performance**: Side-by-side comparison of all locations
- **Staff Risk Leaderboard**: Identify unusual activity patterns

## Demo Data

This demonstration uses 6 months of simulated multi-branch restaurant data with realistic anomalies:
- Branch B: Food cost spike in November (supplier/portion issue)
- Branch A: Increased inventory variance in December (shrinkage)
- Specific staff members: Unusual void activity patterns

## Technology Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **Data Generation**: Faker (demo purposes)

## Local Development

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Generate demo data:
   ```bash
   python generate_data.py
   ```
4. Run the dashboard:
   ```bash
   streamlit run app.py
   ```

## Deployment

This app is deployed on Streamlit Community Cloud and is accessible via the live demo link.

## Use Cases

Perfect for:
- Multi-branch restaurant groups
- QSR (Quick Service Restaurant) chains
- Food & beverage operations
- Hospitality management companies

## Contact

Built for demonstration purposes. For production deployment inquiries, contact Ikeji Analytics.

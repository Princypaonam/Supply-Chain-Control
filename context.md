# Project Context: Supply Chain Control Tower V5.0 (Ultimate)

## Goal
A complete AI Supply Chain Control Tower predicting demands, optimizing inventory (EOQ/ROP), predicting supply chain risks, offering actionable AI explanations, and running What-If scenarios.

## Tech Stack
- **Backend API**: FastAPI + Scikit-Learn
- **Supply Chain Logic**: Custom Inventory Engine (EOQ, Safety Stock) + Temporal Distribution (S-Curve)
- **Frontend UI**: HTML, Cinematic CSS, Vanilla JS, Chart.js

## Current State
- [x] V5.0 Ultimate Complete.
- [x] KPI Dashboard with Chart.js Graphs and Inventory Metrics implemented.
- [x] AI Explanatory Agent and Risk Scorer active.
- [x] "What-If" Scenario Simulator active.

To run the Version 3 project, a user should:
1. `pip install -r requirements.txt`
2. `python src/generate_mock_data.py`
3. `python src/train_model.py`
4. `python src/api.py`
5. Open `frontend/index.html` in a web browser.

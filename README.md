# Small Business Profit Simulator

A Streamlit dashboard that helps small business owners in Pakistan estimate monthly revenue, costs, profit, break-even sales, and possible outcomes under conservative and growth scenarios.

## Features

- Monthly revenue, total costs, profit/loss, and net profit margin
- Break-even sales estimate and sales volume needed for a target profit
- Revenue-versus-cost chart and fixed-cost breakdown
- Conservative, current-plan, and growth scenarios
- Downloadable Excel report with a summary, scenarios, and fixed costs
- Pakistani rupee (PKR) inputs and simple recommendations

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate` instead of the macOS/Linux command.

## Deploy

Push `app.py`, `requirements.txt`, and `README.md` to a GitHub repository. On Streamlit Community Cloud, create a new app, select the repository and branch, set the main file path to `app.py`, and deploy.

## How the main calculations work

- **Revenue** = number of sales × selling price per sale
- **Variable costs** = number of sales × direct cost per sale
- **Total costs** = variable costs + fixed monthly costs
- **Profit/loss** = revenue − total costs
- **Break-even sales** = fixed costs ÷ contribution per sale, rounded up to a whole sale
- **Contribution per sale** = selling price − direct cost per sale

If direct cost per sale is equal to or above the selling price, a normal break-even point cannot be achieved without changing the assumptions.

## Limitations

This is a planning estimate, not accounting, tax, legal, or investment advice. Tax, loan payments, depreciation, stock changes, owner drawings, and other costs are not automatically included unless the user enters them in the cost assumptions.

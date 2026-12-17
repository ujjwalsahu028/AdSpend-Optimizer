# AdSpend Optimizer

**Detect Marketing Waste, Analyze Campaign ROI, and Optimize Marketing Budget Allocation**

A growing e-commerce team has SGD 100,000 to allocate next month. Which campaigns deserve investigation, and how should the team split spend when an extra dollar buys progressively fewer orders?

This Python 3.12 portfolio project connects a synthetic order ledger to ten SQL analyses, an interactive Streamlit workspace and a constrained SciPy allocation model. All figures are simulated or hypothetical. No real customer records, client results or validated uplift are represented.

## Start with the evidence

The reproducible 2025 snapshot contains 75 campaigns, 21,117 active campaign-days, 69,229 orders and 18,174 first purchases across Google Search, Google Display, Meta Ads, TikTok Ads and Email.

|Historical measure|Synthetic result|
|---|---:|
|Spend|SGD 1,089,295.03|
|Attributed sales|SGD 8,026,700.44|
|ROAS|7.37×|
|Blended acquisition cost|SGD 59.94|
|Campaigns meeting the default review rule|46 of 75|

Start in Executive Overview. Open Marketing Waste Detection and raise the click floor to see how evidence changes. Compare acquisition cost with repeat orders before interpreting high ROAS. Review flags prioritize investigation and do not estimate recoverable dollars.

## A separate planning exercise

The following monthly comparison uses a 40% pre-marketing margin and the illustrative channel curves in [optimization.py](src/optimization.py). Historical mix means the full year's spend shares rescaled to the same monthly budget. All three default splits satisfy the limits.

|Hypothetical mix|Expected orders|Modeled sales (SGD)|Contribution after spend (SGD)|
|---|---:|---:|---:|
|Historical shares|5,070.1|511,678|104,671|
|Equal|5,022.8|506,941|102,777|
|Contribution optimum|5,155.3|546,477|118,591|

The modeled difference of SGD 13,920 depends on assumptions. Try maximizing orders, disabling Email or reducing a channel's order response in Scenario Comparison. Check the feasibility column before interpreting any gap.

For channel i at spend b, expected conversions are **a × ln(1 + b/k)**. Maximize total conversions or margin times modeled sales less total spend. Spending must sum to the fixed budget and remain inside eligible channel limits. SciPy solves for a common marginal return using a bracketed scalar root. Remaining cents go to the highest feasible marginal gains. See [derivation, assumptions and caveats](docs/methodology.md).

## Run locally

From this repository root with Python 3.12 installed, create and activate a virtual environment.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

On macOS or Linux use `python3.12 -m venv .venv` and `source .venv/bin/activate`. Then run

~~~sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

The app generates, checks and caches its in-memory snapshot on first use. No credentials or preloaded files are required. For an optional standalone database run `python -m scripts.initialize_database`. This regenerates and replaces data/marketing.db. The app always builds from source, so changes to that file do not affect reports.

## Engineering walkthrough

1. [Generator](src/data_generation.py) uses seeded NumPy draws for targeting, pacing, seasonality, saturation and customer reuse. [Data dictionary](docs/data_dictionary.md) defines grain and keys.
2. [SQLite schema](sql/schema.sql) enforces funnel order and relationships. Sales aggregate before joining to prevent duplicate spend. Validation checks coverage, purchases and earliest orders.
3. [SQL Explorer](sql/) answers ten business questions covering channel ROI, campaign ranks, CAC, funnel losses, review candidates, segment sales, revenue shares, seven-day trends, monthly declines and contribution shortfalls. Run the files in the app or bind `:margin` to 0.4 in a SQLite client.
4. [Pandas reports](src/metrics.py) compute ratios of totals for CTR, CPC, CPM, CVR, CPL, CPA, CAC, ROAS and ROI. Undefined rates stay missing. Attribution assigns all value to the recorded checkout campaign because no prior path exists.
5. [Streamlit](app.py) provides seven filterable historical sections, two planning views, SQL exploration and quality notes. Historical filters apply only to historical sections. SQL and planning use the full snapshot. Plotly charts and CSV exports support review.

## Reproduce the notebook analyses

Use Streamlit for interactive filtering and planning. The notebooks preserve the full-year evidence, SQL reasoning and mathematical checks behind those decisions. GitHub can display the saved outputs without a running server.

1. [Marketing EDA](notebooks/01_marketing_eda.ipynb) checks grain, missingness and extreme days, then separates calendar effects from spend per active campaign-day in six charts.
2. [Campaign performance](notebooks/02_campaign_performance.ipynb) answers five management questions, reconciles channel economics with SQL and investigates conversion declines across complete months.
3. [Budget optimization](notebooks/03_budget_optimization.ipynb) explains marginal allocation, checks feasibility, compares objectives and reoptimizes after changes to floors, caps and demand.

From the repository root in the activated Python 3.12 environment, run

~~~sh
python -m pip install -r requirements-notebooks.txt
python -m scripts.execute_notebooks
python -m jupyterlab
~~~

The runner launches two independent kernels per notebook and saves executed outputs after exact agreement. For interactive work, open the files in JupyterLab with the project kernel and run from the top. The shared loader reads data/marketing.db in read-only mode if present and compares its daily facts with the Streamlit generator. If missing, the same generator builds an in-memory database. Regenerate a stale local export with the initialization command above. Notebook dependencies stay outside the dashboard installation.

## Verify

~~~sh
python -m pip check
python -m pytest -q
python -m ruff check .
python -m compileall -q app.py src tests scripts
python -m scripts.smoke
~~~

The smoke command starts a temporary loopback server and closes it after the health probe. AppTest runs the views and exercises controls. Solver tests include exhaustive two-channel comparisons and randomized marginal checks. GitHub Actions runs checks on pushes and pull requests.

## Streamlit Community Cloud

In [Community Cloud](https://share.streamlit.io/), create an app from the public repository `ujjwalsahu028/AdSpend-Optimizer`. Select `main`, set the entry point to `app.py` and choose Python 3.12 under Advanced settings. No secrets are required. After deployment, check the build logs and verify the executive view, planner and CSV exports on a cold start.

## Where this model stops

Campaign targeting is fixed. Customers start with no prior history. Channels can overlap in reality. Descriptive attribution and arbitrary review thresholds cannot establish causality. Assumed independent curves omit auction dynamics and carryover. A full-spend constraint can force low-return purchases. Next steps include refund-aware cohorts, randomized spend experiments, uncertainty intervals and a budget ceiling that allows unspent funds.

[Business case](docs/business_case.md) · [Architecture](docs/architecture.md) · [Interview guide](docs/interview_guide.md)

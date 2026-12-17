# Measurement notes

### Simulation

Seed 2025 drives NumPy's default generator. Fifteen campaigns per channel have random launch and closing dates with two always active per channel. Campaign-level devices, regions and audience tiers keep the dataset compact but confound comparisons. Daily cap utilization varies with random pacing, a sinusoid, weekend demand and a November–December promotion. Spend is capped and rounded to cents.

Poisson clicks depend on spend and lognormal CPC. Additional nonclick impressions use channel CTR assumptions. Binomial thinning generates leads and checkouts. A campaign quality draw, calendar demand and log(1+x)/x with x equal to spend divided by SGD 50 dampen checkout probability at high spend. Every checkout creates one positive lognormal order with tier-specific median SGD 65, 105 or 175. First order seeds the customer pool. Later orders use channel-specific new-buyer probabilities or sample uniformly from prior customers. No prior-year customer base exists, biasing acquisition counts. These assumptions describe a fictional population.

### Accounting and triage

The sole observed campaign receives one conversion and the full order value. There is no reliable path for multi-touch attribution. Revenue excludes subsequent returns and tax adjustments. CAC uses all selected spend divided by first purchases in the selection. Contribution equals revenue times the chosen pre-marketing margin less spend. ROI divides that contribution by spend. Other costs, customer lifetime value and organic substitution are outside scope.

Aggregate counts before dividing. CTR divides clicks by impressions. CVR divides purchases by clicks. CPC, CPL and CPA divide spend by clicks, leads and purchases respectively. CPM scales cost per impression by 1,000. ROAS divides sales by spend. Missing denominators remain blank.

Historical loss means negative contribution under the selected margin, even on small samples. The independent investigation rule requires both spend and click floors and either loss or CVR below threshold. Defaults are SGD 1,000, 500 clicks and 2%. This is a workload heuristic, not a significance test. SQL review queries retain those fixed cutoffs. Partial periods, selection bias and multiple comparisons limit interpretation.

### Hypothetical monthly plan

Each row assumes a conversions scale a, half-initial-slope spend k in SGD and constant SGD value per order. Values are illustrative inputs independent of the daily generator. They have no fitted confidence intervals. Channels stand alone and all campaigns within an enabled channel are pooled. Disable unavailable channels. Positive floors enforce presence. Caps constrain concentration.

Maximize the sum of w log(1+b/k) subject to box bounds and exact total B. For volume w=a. For positive common margin, w=a times value since scaling by margin and subtracting B preserve order. At zero margin all splits tie on contribution and volume breaks ties. Derivative w/(k+b) decreases, so optimal spend is clip(w/λ−k, floor, cap). SciPy brentq solves the continuous budget equation. Floor allocations to cents then assign remaining cents by highest feasible marginal gain. Baselines are continuous shares for comparison. Feasibility flags check channel bounds including exclusions.

Historical mix scales annual spend shares to B. Equal splits B across all five. Both are evaluated on the same assumed curves, even if unavailable. Compare feasible plans first. The opportunity cost of requiring full deployment can be material when incremental contribution is negative. No causal uplift, carryover, auction interaction or forecast accuracy is implied.

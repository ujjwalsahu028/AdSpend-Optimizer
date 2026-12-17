# Interview guide

### Business and measurement
1. **What decision does this support?** Where to investigate weak economics and how to split a fixed monthly budget under explicit assumptions.
2. **Why might high ROAS lose money?** At 40% margin a 2× ROAS returns only 80 cents of contribution per ad dollar.
3. **Is contribution net profit?** No. Overhead, financing and tax are outside the model.
4. **Why blended CAC?** Spend lacks a reliable prospecting split. Retention-heavy channels can look expensive per new customer.
5. **How is repeat demand handled?** Only the earliest ledger order earns acquisition credit. Later purchases still earn revenue credit.
6. **Why can Email look exceptional?** Low delivery costs and selection of existing customers can inflate attributed returns.
7. **How would you prove incrementality?** Randomize eligible audiences into exposure and holdout groups, track contamination and compare outcomes by assignment.
8. **When would you pause a campaign?** Check tracking, conversion lag, volume and marginal economics first. A review flag alone is insufficient.

### SQL and data contracts
9. **What is the reporting grain?** One active campaign per calendar day.
10. **Why aggregate orders first?** Joining raw purchases repeats spend once per purchase.
11. **How are zero-order days preserved?** Left join daily sales and coalesce missing additive totals.
12. **Why NULLIF?** Zero exposure leaves a rate undefined.
13. **Why dense rank?** Equal ratios share a position without skipping the next rank.
14. **What does LAG compare?** The prior observed campaign month. Launch and closing months may be partial.
15. **Is a seven-row frame seven days?** Only because active dates are contiguous and unique. Initial windows are shorter.
16. **Which indexes help?** Day and campaign keys group sales. Customer plus order supports earliest-order lookup.
17. **Why integer cents?** Ledger sums stay exact. Display ratios and modeled values use floating point.
18. **Why deferred references?** Customers reference first orders while orders reference customers. Commit validates the completed graph.
19. **What detects an incomplete load?** Coverage, foreign keys and per-day order reconciliation catch different failures.

### Optimization
20. **Why logarithms?** Positive first derivative and negative second derivative encode saturation.
21. **What does k mean?** Spend where marginal conversions halve from their initial level.
22. **Why does equalizing marginal returns work?** Moving money between two interior channels improves value until their derivatives agree. Concavity makes these conditions sufficient.
23. **Why can spend be dropped from the objective?** Every feasible split spends exactly the same amount.
24. **When is the problem infeasible?** Budget lies outside the sum of eligible floors and caps.
25. **Why can the optimized plan trail history?** The historical mix may violate limits. Realized outcomes also differ from assumed responses.
26. **How would you estimate response?** Randomized spend levels across comparable regions, uncertainty intervals, saturation checks and holdout validation.
27. **How do objectives differ?** Conversion volume weights each order equally. Contribution weights by order value and margin.
28. **How would you model activation costs?** Add binary decisions and use a mixed-integer formulation with a piecewise linear approximation.

### Architecture and limitations
29. **Why SQLite?** Small read-heavy snapshots need no service. Concurrent production ingestion would justify a managed database.
30. **How do you prevent filter leakage?** Compute first purchases on full history before slicing and explicitly scope planning separately.
31. **Why avoid forecasting here?** A model could simply learn the generator. No observed market validates it.
32. **What would change with real data?** Add consent-aware identity resolution, deduplication, refunds, late events, currency rules and freshness checks.

### Notebook review

33. **How do you detect hidden notebook state?** Run cells in order twice in fresh kernels and compare saved outputs.
34. **Why keep high-revenue outliers?** The IQR rule screens unusual values. Reconciled orders and multiple price tiers give reasons to retain them.
35. **Why divide monthly spend by active campaign-days?** Monthly totals also reflect launch dates, closures and month length. Normalizing exposes changes in daily pacing.
36. **Why filter months after LAG?** Filtering first can turn a nonadjacent month into the previous observation.
37. **What does tightening a cap cost?** Compare optimal contribution under both feasible sets while holding the curves and budget fixed.
38. **Why does demand sensitivity need a different interpretation?** Changing a response parameter changes expected sales even at unchanged spend. Reoptimization adds a second effect.
39. **Can matching notebook and dashboard outputs validate the model?** Agreement catches data and implementation drift. Shared assumptions still need external validation.

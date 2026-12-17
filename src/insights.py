def actions(reviewed, stages):
    for row in reviewed[reviewed.status == "Investigate"].head(3).itertuples():
        yield f"**{row.campaign}** spent SGD {row.spend:,.0f} at {row.CVR:.2%} click conversion and SGD {row.contribution:,.0f} contribution. Check tracking and landing-page fit before scaling. Margin and audience mix affect this screen."
    thin = reviewed[reviewed.status == "Insufficient evidence"]
    if len(thin):
        yield f"**{len(thin)} campaigns** fall below a review floor, covering SGD {thin.spend.sum():,.0f}. Their efficiency is uncertain. Extend the window before reallocating."
    post = stages.iloc[2:].dropna()
    if len(post):
        row = post.loc[post.retention.idxmin()]
        yield f"**{row.stage.title()}** retain {row.retention:.1%} of the preceding stage, the weakest post-click transition. Inspect device-level friction. Counts alone cannot identify the cause."

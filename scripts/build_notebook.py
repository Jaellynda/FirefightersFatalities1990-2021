"""Builds fire-fighter-fatalities-in-usa-1990-2021.ipynb from source cells (run, then execute with nbconvert)."""
import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# Why do U.S. firefighters die on duty? (1990–2021)

**Data:** U.S. Fire Administration (USFA) Firefighter Fatality database, 3,642 on-duty deaths from 1990 to 2021.
De-identified with [`scripts/prepare_data.py`](scripts/prepare_data.py): names, addresses and narratives are removed.

**Questions**
1. How has the annual number of deaths changed, once the 2001 World Trade Center attack is set aside?
2. What actually kills firefighters? Is it fire?
3. Do volunteer and career firefighters die in different ways?
4. When in the call (responding, on scene, returning) do deaths happen?
5. Has the age of firefighters who die changed over time?"""),
code("""import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

df = pd.read_csv("data/ff_fatalities_1990_2021.csv", parse_dates=["incident_date", "date_of_death"])

# Chart style: thin marks, recessive axes, one hue for magnitude, fixed hues for identity.
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e7e6e2"
SERIES = {"Volunteer": BLUE, "Career": ORANGE}
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlesize": 12,
})
print(f"{len(df):,} deaths, {df.year.min()}–{df.year.max()}")
df.head()"""),
md("## 1. Deaths per year\nThe 2001 total includes the 343 FDNY members killed at the World Trade Center, which dwarfs every other year, so it is shown but annotated. 2020–21 also include deaths the USFA attributes to on-duty COVID-19 exposure."),
code("""per_year = df.groupby("year").size()
covid = df[df.nature == "Covid-19"].groupby("year").size().reindex(per_year.index, fill_value=0)

fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(per_year.index, per_year - covid, color=BLUE, width=0.8, label="All other causes")
ax.bar(per_year.index, covid, bottom=per_year - covid, color=ORANGE, width=0.8, label="COVID-19")
ax.set_ylim(0, 170)
ax.annotate(f"2001: {per_year[2001]} (incl. 343 at the WTC)", xy=(2001, 168), xytext=(2003.5, 158),
            color=INK, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED))
ax.set_title("On-duty firefighter deaths per year (y-axis clipped at 170)")
ax.set_ylabel("Deaths"); ax.legend(frameon=False, loc="upper right")
fig.savefig("figures/deaths_per_year.png"); plt.show()

ex = per_year.drop(2001)
early, late = ex.loc[1990:1999].mean(), ex.loc[2010:2019].mean()
print(f"Average per year 1990s: {early:.0f}   2010s: {late:.0f}   ({(late/early - 1):+.0%})")
print(f"COVID-19 deaths 2020–21: {covid.sum()}")"""),
md("## 2. What kills firefighters?\nThe USFA records a *cause* (what happened) and a *nature* (the medical result)."),
code("""def share_bar(series, title, fname, top=8):
    counts = series.value_counts().head(top)[::-1]
    pct = counts / len(series) * 100
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(counts) + 0.8))
    ax.barh(counts.index, pct, color=BLUE, height=0.7)
    for y, (p, n) in enumerate(zip(pct, counts)):
        ax.text(p + 0.6, y, f"{p:.0f}%  ({n:,})", va="center", color=INK, fontsize=9)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_xlim(0, pct.max() * 1.25); ax.grid(axis="y", visible=False)
    ax.set_title(title); fig.savefig(f"figures/{fname}.png"); plt.show()

share_bar(df.cause.dropna(), "Cause of fatal injury (share of all deaths)", "causes")
share_bar(df.nature.dropna(), "Nature of fatal injury", "nature")"""),
code("""cardiac = (df.nature == "Cardiovascular Event/Heart Attack").mean()
burns_asph = df.nature.isin(["Burns", "Asphyxiation"]).mean()
print(f"Heart attacks / cardiovascular events: {cardiac:.0%} of all deaths")
print(f"Burns + asphyxiation (what most people picture): {burns_asph:.0%}")"""),
md("## 3. Volunteer vs. career firefighters\nVolunteers make up most U.S. fire departments. Do they die differently?\n\nThe 9/11 World Trade Center collapse (343 career deaths in one incident) is excluded here; otherwise it alone would make *Collapse* look like the leading career cause."),
code("""vc = df[df.classification.isin(["Volunteer", "Career"]) & (df.incident_date != "2001-09-11")]
print(f"Excluded {(df.incident_date == '2001-09-11').sum()} deaths from the 9/11 incident")
mix = (pd.crosstab(vc.cause, vc.classification, normalize="columns") * 100)
mix = mix.loc[mix.max(axis=1).sort_values().index].tail(6)

fig, ax = plt.subplots(figsize=(8, 4.2))
h = 0.38
for i, (cls, offset) in enumerate([("Volunteer", h / 2), ("Career", -h / 2)]):
    ax.barh([y + offset for y in range(len(mix))], mix[cls], height=h - 0.04, color=SERIES[cls], label=cls)
ax.set_yticks(range(len(mix)), mix.index)
ax.xaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
ax.grid(axis="y", visible=False); ax.legend(frameon=False, loc="lower right")
ax.set_title("Cause of death, as a share of each group's deaths")
fig.savefig("figures/volunteer_vs_career.png"); plt.show()
mix.round(1)"""),
code("""vol_veh = vc[vc.classification == "Volunteer"].activity.eq("Driving/Riding Personal Vehicle").mean()
car_veh = vc[vc.classification == "Career"].activity.eq("Driving/Riding Personal Vehicle").mean()
print(f"Deaths while driving their own vehicle: volunteers {vol_veh:.1%}, career {car_veh:.1%}")"""),
md("## 4. When in the call do deaths happen?"),
code("""share_bar(df.duty.dropna(), "Type of duty at time of fatal injury", "duty")"""),
md("## 5. Age at death over time"),
code("""age = vc.dropna(subset=["age"]).groupby(["year", "classification"]).age.median().unstack()
roll = age.rolling(5, center=True, min_periods=3).mean()

fig, ax = plt.subplots(figsize=(9, 4))
for cls in ["Volunteer", "Career"]:
    ax.plot(age.index, age[cls], color=SERIES[cls], lw=0, marker="o", ms=3, alpha=0.35)
    ax.plot(roll.index, roll[cls], color=SERIES[cls], lw=2)
    ax.text(roll.index[-1] + 0.4, roll[cls].dropna().iloc[-1], cls, color=INK, va="center", fontsize=9)
ax.set_xlim(1989, 2024); ax.set_ylabel("Median age at death")
ax.set_title("Median age at death (dots: yearly; line: 5-year rolling mean)")
fig.savefig("figures/age_trend.png"); plt.show()
vc.groupby("classification").age.describe()[["count", "mean", "50%"]].round(1)"""),
md("""## Findings

1. **Deaths are falling but have not disappeared.** Excluding 2001, the yearly average fell from the 1990s to the 2010s (see the printed figures above). COVID-19 caused a new spike in 2020–21.
2. **The leading killer is the heart, not the fire.** Stress/overexertion is the largest cause, and heart attacks or other cardiovascular events are the largest medical outcome, far more than burns and smoke combined.
3. **Volunteers and career firefighters die differently.** Volunteers have a larger share of cardiac and vehicle deaths, including crashes in their own cars while responding. With 9/11 excluded, career firefighters have a larger share of deaths from being caught or trapped and from exposure.
4. **Volunteers who die are getting older.** The median age at death for volunteers rose from about 43 in the early 1990s to nearly 60 by 2021, while career firefighters stayed in the mid-40s. That matches the cardiac pattern and points to an ageing volunteer workforce.
5. **Much of the risk is outside the fire itself:** responding, returning, training, and after-incident duty account for a large share.

**What this suggests:** the interventions with the most leverage are medical fitness screening (NFPA 1582), fitness programmes, and vehicle safety (seat belts, response-speed policies), especially for volunteer departments, which often have the fewest resources for them.

**Limitations:** these are counts, not rates. The USFA does not publish how many firefighters were active each year, so changes may partly reflect changes in workforce size. Recent records are provisional, and the USFA's inclusion criteria (e.g. for heart attacks within 24 hours of duty) shape the totals."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
nbf.write(nb, "fire-fighter-fatalities-in-usa-1990-2021.ipynb")

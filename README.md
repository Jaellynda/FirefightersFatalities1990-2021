# Why do U.S. firefighters die on duty? (1990–2021)

An analysis of **3,642 on-duty firefighter deaths** recorded by the U.S. Fire Administration (USFA) from 1990 to 2021. The aim is to find which risks are largest and most preventable, and how they differ between volunteer and career firefighters.

➡️ **[Read the analysis notebook](fire-fighter-fatalities-in-usa-1990-2021.ipynb)**

![Deaths per year](figures/deaths_per_year.png)

## Key findings

| | |
|---|---|
| **The heart, not the fire** | Heart attacks and other cardiovascular events cause **40%** of deaths. Burns and asphyxiation together cause **13%**. "Stress/overexertion" is the leading cause at 43%. |
| **Slow decline** | Excluding 2001, deaths averaged ~100 a year in the 1990s and ~90 in the 2010s (−11%). COVID-19 added **99 deaths** in 2020–21. |
| **Volunteers vs. career** | Stress/overexertion causes 54% of volunteer deaths vs. 41% of career deaths. Volunteers die more often in vehicle crashes, and 8.3% die driving their own car to or from a call (vs. 1.7% of career firefighters). Career firefighters die more often caught or trapped (16% vs. 6%) or from exposure. |
| **An ageing volunteer workforce** | The median age at death for volunteers rose from about 43 to nearly 60 over the period, while career firefighters stayed in the mid-40s. |
| **Beyond the fireground** | 41% of deaths happen on the scene of a fire. The rest occur while responding, training, on other duties, or after an incident. |

<p>
<img src="figures/causes.png" width="49%" alt="Cause of fatal injury">
<img src="figures/volunteer_vs_career.png" width="49%" alt="Cause by volunteer vs career">
</p>

![Median age at death](figures/age_trend.png)

### What this suggests

The interventions with the most leverage are **cardiac health**, through medical screening (NFPA 1582) and fitness programmes, and **vehicle safety**: seat belts, response-speed policies, and guidance for volunteers driving their own vehicles. These matter most for volunteer departments, which serve most U.S. communities and often have the fewest resources.

## Method

1. **Data:** downloaded from the USFA [Firefighter Fatalities database](https://apps.usfa.fema.gov/firefighter-fatalities/) (public CSV export).
2. **Cleaning ([`scripts/prepare_data.py`](scripts/prepare_data.py)):** repairs malformed quoting in the export, parses dates, keeps deaths dated 1990–2021, and groups wildland and part-time classifications.
3. **De-identification:** names, department addresses, memorial-fund details, and free-text narratives are dropped. The analysis needs none of them, and the narratives often name the deceased.
4. **Analysis ([notebook](fire-fighter-fatalities-in-usa-1990-2021.ipynb)):** descriptive statistics and charts. The volunteer-vs-career comparison excludes the 9/11 World Trade Center collapse (346 deaths from one incident), which would otherwise make "Collapse" look like the leading career cause.

## Reproduce

```bash
pip install -r requirements.txt
# optional: refresh the data from the USFA export
python scripts/prepare_data.py path/to/usfa_export.csv
jupyter nbconvert --to notebook --execute --inplace fire-fighter-fatalities-in-usa-1990-2021.ipynb
```

`scripts/build_notebook.py` regenerates the notebook from source.

## Limitations

- **Counts, not rates.** The USFA does not publish annual workforce size alongside fatalities, so a change in deaths may partly reflect a change in the number of firefighters.
- **Inclusion criteria matter.** The USFA counts some deaths that happen hours after duty (for example, heart attacks within 24 hours), which shapes the cardiac totals.
- Recent records are marked provisional by the USFA and may change.

## Next steps

- Join with NFPA workforce estimates to compute death *rates* for volunteers vs. career firefighters
- State-level analysis normalised by population or number of departments
- Text analysis of the incident narratives (kept out of this repo because they name people) to find contributing factors

## Data dictionary

| Column | Meaning |
|---|---|
| `age`, `rank` | Age at death and rank |
| `classification` / `classification_group` | Volunteer, Career, Wildland, Part-Time/Paid-on-Call, Industrial |
| `incident_date`, `date_of_death`, `year` | When the injury occurred and when death occurred |
| `cause` | What happened (e.g. Stress/Overexertion, Struck By, Caught or Trapped) |
| `nature` | Medical result (e.g. Cardiovascular Event/Heart Attack, Trauma, Asphyxiation) |
| `activity`, `duty`, `emergency` | What the firefighter was doing and whether it was an emergency |
| `property_type`, `state` | Where the incident happened and the department's state |

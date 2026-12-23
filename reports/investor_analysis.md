# U.S. wind-energy investor screening

**Reference year:** 2021  
**Universe:** 70,808 turbine records; 70,195 with known installation year  
**Known capacity:** 128,273.76 MW at 92.26% turbine-capacity coverage

This is a historical deployment and asset-screening analysis. It is not a
valuation model and does not estimate IRR, NPV, payback, revenue, or current
market conditions after 2021.

## Executive takeaways

1. **Texas is the dominant scale market.** It has 17,439 turbines (24.63%)
   and 34,586.80 MW of known capacity (26.96%), almost three times Iowa's
   known capacity.
2. **Iowa and Texas form the strongest deployment tier** in the transparent
   state screen. Iowa scores 86.0 and Texas 83.0 out of 100; Oklahoma, Kansas,
   and Illinois follow. Iowa edges Texas because of stronger recent share,
   manufacturer diversification, and data/linkage quality, not because it is
   larger.
3. **Deployment is geographically concentrated.** The top five states by
   known capacity—Texas, Iowa, Oklahoma, Kansas, and Illinois—hold 54.44% of
   known capacity.
4. **Manufacturer exposure is highly concentrated.** GE Wind, Vestas, and
   the Siemens Gamesa family together account for 87.12% of total known
   capacity. The manufacturer-family HHI is 2,895 on a 0–10,000 scale.
5. **California is the clear repowering-exposure market.** It has 3,847
   turbines aged at least 15 years at 2021 and 3,313 aged at least 20 years;
   54.81% of its known-year fleet is at least 20 years old. Its median
   installation year is 1999.
6. **Technology scale increased sharply.** Median turbine capacity rose from
   1,000 kW in 2000–2004 to 2,800 kW in 2020–2021, while median rotor diameter
   rose from 57 m to 127 m. Median specific power fell from about 380 W/m² to
   223 W/m².
7. **2021 capacity must not be read as a collapse.** The register contains
   4,713 turbines installed in 2021, but only 46.9% have known turbine
   capacity. The 6,501.9 MW known-capacity figure is therefore materially
   incomplete.

![Annual deployment](figures/annual_deployment.svg)

## Historical deployment

The largest installation-count year is **2012**, with 6,768 turbines and
13,070.8 MW of known capacity. The largest known-capacity year is **2020**,
with 6,592 turbines and 17,286.5 MW known at 94.5% capacity coverage.

Deployment was cyclical rather than smooth: 5,701 turbines in 2009, 6,768 in
2012, only 600 in 2013, then a recovery to 4,301 in 2015 and 6,592 in 2020.
The data alone do not establish the policy or market causes of those swings.

Recent deployment remains substantial. From 2017 through 2021 the register
contains 21,087 turbines. Their known capacity is 47,311.9 MW, but coverage
is only 85.6%, driven mainly by incomplete 2021 attributes.

## State screen

The deployment score is a percentile composite among 23 states with at least
500 turbines: 35% known-capacity scale, 35% 2017–2021 momentum, 15%
manufacturer diversification, and 15% data/linkage quality. It is a screening
device, not an investment rating.

| Rank | State | Score | Turbines | Known MW | Capacity coverage | 2017–2021 share |
|---:|---|---:|---:|---:|---:|---:|
| 1 | IA | 86.0 | 6,148 | 11,780.5 | 97.1% | 36.3% |
| 2 | TX | 83.0 | 17,439 | 34,586.8 | 95.7% | 34.7% |
| 3 | OK | 70.5 | 4,905 | 9,767.6 | 92.9% | 30.8% |
| 4 | KS | 70.1 | 3,919 | 7,318.8 | 92.4% | 35.1% |
| 5 | IL | 66.7 | 3,462 | 6,373.8 | 93.8% | 31.7% |
| 6 | CO | 60.5 | 2,863 | 4,875.3 | 95.6% | 31.2% |
| 7 | MN | 60.2 | 2,687 | 4,537.1 | 99.5% | 19.3% |
| 8 | NM | 59.0 | 1,894 | 2,838.3 | 73.6% | 64.6% |

New Mexico, Missouri, South Dakota, and Nebraska have very high recent
shares, but smaller installed bases and weaker capacity/EIA coverage or higher
manufacturer concentration. They are momentum candidates for due diligence,
not yet scale markets on Texas/Iowa terms.

![State known capacity](figures/state_known_capacity.svg)

![Deployment versus repowering](figures/deployment_vs_repowering.svg)

## Manufacturer exposure

| Manufacturer family | Turbines | Share of known-manufacturer count | Known MW | Share of total known MW | Median year | 2017–2021 share |
|---|---:|---:|---:|---:|---:|---:|
| GE Wind | 29,137 | 44.71% | 55,183.9 | 43.02% | 2012 | 27.0% |
| Vestas | 16,259 | 24.95% | 33,729.2 | 26.29% | 2015 | 40.4% |
| Siemens Gamesa family | 10,155 | 15.58% | 22,845.4 | 17.81% | 2012 | 22.5% |
| Nordex | 1,591 | 2.44% | 5,083.4 | 3.96% | 2018 | 75.6% |
| Mitsubishi | 2,620 | 4.02% | 3,351.2 | 2.61% | 2008 | 0.0% |
| Suzlon | 1,316 | 2.02% | 2,644.0 | 2.06% | 2009 | 0.0% |

The installed base is therefore exposed primarily to three manufacturer
families. Nordex is much smaller but has a younger, larger-turbine fleet:
75.6% of its known-year turbines were installed in 2017–2021 and its mean
known turbine capacity is about 3,195 kW. Mitsubishi and Suzlon fleets in
this snapshot are older and show no 2017–2021 installations.

Manufacturer labels are historical labels as supplied. The Siemens Gamesa
family is a transparent name-based grouping of Siemens, Gamesa, and Siemens
Gamesa; it is not a reconstruction of ownership in every year.

![Manufacturer exposure](figures/manufacturer_known_capacity_share.svg)

## Vintage, retrofit, and repowering exposure

Median fleet age at 2021 is 9 years. There are:

- **10,728 turbines aged at least 15 years** (15.15% of all records), with
  9,519.94 MW known at 83.92% capacity coverage.
- **5,791 turbines aged at least 20 years** (8.18%), with 2,443.74 MW known
  at 71.30% coverage.
- **8,235 turbines aged at least 15 years and not flagged as retrofitted.**
- **4,694 turbines aged at least 15 years with known capacity no greater
  than 1,000 kW**, a cleaner small-old-turbine screening pool.

California dominates every old-fleet definition. Washington, Texas, Iowa,
Minnesota, and Oregon follow in the repowering-exposure screen, but for
different reasons: Washington and Oregon have older fleets and weak recent
deployment; Texas and Iowa combine large absolute old fleets with continuing
deployment; Minnesota sits between those patterns.

Retrofits are concentrated in the 2000–2009 fleet: 35.57% of the 2000–2004
cohort and 23.24% of the 2005–2009 cohort are flagged as retrofitted, versus
0.18% of the pre-2000 cohort. That pattern should be investigated before
assuming the oldest California fleet is economically repowerable; age alone
does not establish site quality, grid access, permits, ownership, operating
status, or remaining life.

![Vintage cohorts](figures/vintage_cohorts.svg)

## Technology evolution

| Cohort | Turbines | Known MW | Capacity coverage | Median kW | Median rotor | Median specific power |
|---|---:|---:|---:|---:|---:|---:|
| ≤1999 | 3,849 | 726.2 | 56.8% | 108 | 19.4 m | 380 W/m² |
| 2000–2004 | 3,823 | 4,075.1 | 100.0% | 1,000 | 57 m | 380 W/m² |
| 2005–2009 | 17,004 | 28,386.9 | 99.6% | 1,500 | 82 m | 322 W/m² |
| 2010–2014 | 16,333 | 31,072.9 | 99.6% | 1,800 | 91 m | 287 W/m² |
| 2015–2019 | 17,881 | 40,222.3 | 98.8% | 2,100 | 110 m | 228 W/m² |
| 2020–2021 | 11,305 | 23,788.4 | 74.6% | 2,800 | 127 m | 223 W/m² |

The investment implication is that turbine count is a weakening proxy for
capacity over time. Newer cohorts add far more MW per turbine and use larger
rotors per kW. Any repowering case must model replacement count, spacing,
grid capacity, and production explicitly rather than assume one-for-one
replacement.

![Technology evolution](figures/technology_evolution.svg)

## Sensitivity to the old complete-case subset

Using only the supplied cleaned subset would materially distort the story:

- 2021 installations fall from 4,713 to 2,209.
- California turbines fall from 6,065 to 3,536; its share falls from 8.57%
  to 5.48%.
- The age-20-plus share falls from 8.25% to 5.26%.
- Known capacity barely changes, from 128,273.76 MW to 128,094.31 MW,
  because most excluded rows were already missing capacity.

That last point is important: the complete-case file is least misleading for
known-capacity totals and most misleading for counts, geography, vintage, and
recent deployment.

## Screening conclusions

**Scale/deployment diligence:** Texas and Iowa first; Oklahoma, Kansas, and
Illinois next. New Mexico, Missouri, South Dakota, and Nebraska merit a
momentum check with updated post-2021 data and better attribute coverage.

**Repowering diligence:** California first by a wide margin, then Washington,
Oregon, Minnesota, and the old sub-fleets inside Texas and Iowa. Kern County,
California, is the largest county by known capacity in the register
(3,221.3 MW) and has a median installation year of 1989, making it an obvious
geographic starting point for asset-level verification.

**Manufacturer-risk diligence:** any portfolio drawn from this fleet is
primarily a GE Wind / Vestas / Siemens Gamesa exposure. Service capability,
parts availability, model-specific reliability, and counterparty status need
current verification, especially for older Mitsubishi, Suzlon, NEG Micon,
Enron, Bonus, and other legacy fleets.

**Required next data:** post-2021 installations and retirements, operating
status, generation/capacity factor, realized price and contract terms,
interconnection and curtailment, land/permit status, CAPEX/OPEX, financing,
tax-credit eligibility, and ownership. Without those fields, this analysis
can rank where to look; it cannot rank expected returns.

## Reproducibility

Run from the project root:

```bash
python src/data_preparation.py
python src/investor_analysis.py
```

Tables are written to `data/processed/analysis_tables/` and figures to
`reports/figures/`.

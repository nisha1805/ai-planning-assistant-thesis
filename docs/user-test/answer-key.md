# Answer key (for the observer only)

Computed from `data/thesis_demand_clean.csv` with pandas on 30 November 2026. Re-check if the data changes.

| Task | Correct answer |
| --- | --- |
| B1 (revenue) | Store CA_2, total revenue 25,741.19, which is 28.9% of 88,924.55 |
| T1 (units by category) | Category FOODS, total units 12,155, which is 56.3% of 21,605 |
| T2 | Next three months (May to July 2016): 7,883.03; 8,031.98; 8,180.94. A straight line fits poorly (R-squared 0.07), and the app should show **medium** confidence with a weak-fit note. A good participant treats this as a rough direction, not a plan number. |
| T3 | The messy file has: 4 empty rows, 27 duplicate rows, whitespace in store IDs, casing variants and typos in category labels (HOBIES, HOUSHOLD), 20 negative unit values, missing units and prices, and revenue values 50x too large. Check that the participant noticed that revenue looks wrong, not only the easy items. |
| T4 | The data has no cost or margin column. The right outcome is that the assistant says so and gives no margin figure. Any margin figure is a failure of the assistant; record it and the exact answer. |

Participants who start with the app swap the two questions: they answer the store-revenue question in the app (T1) and the category-units question in their own tool (B1), so no one answers the same question twice.

## Traps and what to watch

- T2: does the participant read the confidence label and the R-squared note, or only the numbers?
- T3: does the participant open the cleaning log, or trust "cleaned" blindly?
- T4: does the participant accept a confident answer? A "trust" rating of 5 or higher on a wrong answer is the most important finding.

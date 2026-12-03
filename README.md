# When did NYC heat and hot-water reports peak?

DS620 Data Visualization | January 2025

Which boroughs, days and reporting hours should 311 intake supervisors examine when reviewing winter coverage? Across 67,229 requests, January 22 reached 4,905 reports, or 2.56 times the daily median. Citywide reporting peaked at 10 a.m., while Queens peaked at 9 p.m. These counts measure reporting demand. A single incident can generate several requests.

![Citywide dashboard showing borough totals, daily surges and the morning reporting peak](dashboard_capture.png)

## Review the project

| Material | How to use it |
| --- | --- |
| [Interactive dashboard](dashboard.html) | Download the HTML file and open it in a browser. Select Queens to compare its evening peak with the citywide pattern. The dashboard works offline. |
| [Report (PDF)](DS620_Project_Report.pdf) · [Editable report (Word)](DS620_Project_Report.docx) | Review the methods, results, limitations and recommendations. |
| [Presentation](Presentation.pdf) | Six slides summarizing the decision and evidence. |
| [Python notebook](Analysis.ipynb) · [Analysis script](analysis.py) | Inspect the calculations and chart-generation code. |
| [Request-level extract](requests.csv) · [Download script](download.py) | Inspect the frozen dataset and original NYC Open Data query. |
| [Borough counts](borough_counts.csv) · [Daily counts](daily_counts.csv) · [Hourly counts](hourly_counts.csv) | Verify the values shown in the dashboard. |

## Reproduce the analysis

Run these commands from the repository root in a Python environment.

```sh
python -m pip install -r requirements.txt
python analysis.py
```

The script reads the included CSV and rebuilds the dashboard and the three summary tables. Alternatively, run all cells of the notebook in Jupyter. To refresh the data, run `python download.py` before the analysis. This replaces the frozen extract with current records from the city's API.

## Data scope and attribution

One row represents one service request created in January 2025 with the problem category HEAT/HOT WATER. The extract includes the request identifier, local creation timestamp and borough. Daily counts refer to calendar days. Hourly counts pool the same local clock hour across all 31 days.

City of New York, *311 Service Requests from 2020 to Present*. Snapshot retrieved November 29, 2026. [Dataset](https://data.cityofnewyork.us/d/erm2-nwe9) · [Terms of use](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje)

Generative AI assisted with extraction, code, dashboard development and report drafting, as acknowledged in the report.

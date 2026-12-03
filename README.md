# CEO Business Intelligence Dashboard (Streamlit + D3.js)

An interactive dashboard that answers the five questions in the CEO Interactive Business Intelligence brief.

- **Python (Streamlit + pandas)** reads the Excel file, recalculates every derived field, applies the filters and writes the answers.
- **D3.js** draws every chart, with hover details, toggles and live redrawing when a filter changes.

## How to run it

You need Python 3.9 or newer.

```bash
cd ceo_dashboard
pip install -r requirements.txt
streamlit run app.py
```

The dashboard opens in your browser at http://localhost:8501. An internet connection is needed, because D3.js and the font load from a CDN.

**To share it online (free):** put this folder in a GitHub repository, sign in at share.streamlit.io, choose the repository and set the main file to `app.py`. You get a public link you can send to your professor.

## Files

| File | What it does |
|---|---|
| `app.py` | Loads the data, filters, calculations, page layout, answers and recommendations |
| `charts.js` | The D3.js chart library: 12 chart functions |
| `data/CEO_Interactive_Business_Intelligence_Dataset.xlsx` | The dataset (Business Data sheet) |
| `requirements.txt` | Python packages to install |
| `.streamlit/config.toml` | Colours and font for the page |

## How Python and D3 work together

1. `app.py` reads the Business Data sheet with pandas and recalculates gross profit, total cost, operating profit, margins and marketing efficiency. It doesn't rely on the Excel formulas.
2. The sidebar filters (region, product, months) select the rows to use.
3. For each chart, Python builds a small JSON table and calls `d3_chart("<chart name>", data, ...)`.
4. `d3_chart` embeds a small HTML page that loads D3.js and `charts.js`, then calls the matching chart function, for example `CH.waterfall("c", data, options)`.

## Which chart answers which question

Chart choices follow the course's chart-selection guide: match the chart to the question.

| Question in the brief | Purpose | Charts used |
|---|---|---|
| 1. Compare regional revenue | Comparison, composition | Sorted bar chart with average line; stacked bar (switchable to 100%) |
| 2. Examine product margins | Comparison, distribution | Grouped bar (gross / operating margin); 100% stacked bar of cost per SGD 100; histogram of monthly margins; companion table |
| 3. Marketing and revenue association | Relationship | Scatter plot (48 rows); bubble chart by region (area = revenue); note that association is not causation |
| 4. Monthly trends | Trend over time, explaining change | Line chart (revenue vs total cost); waterfall (January to June profit bridge); heatmap with legend |
| 5. Management actions | Prioritisation, target vs actual | Pareto chart of losses; bullet chart of marketing vs target; break-even tool (waterfall); recommendations |

Design rules applied from the guide:

- Every chart title states the finding, not just the subject.
- Bar axes start at zero, and there are no 3D effects.
- No dual-axis charts. The Pareto chart's percentage axis is tied to the same total, so the scales can't mislead.
- Colours stay consistent everywhere: Product A is always blue and Product B always orange, with red reserved for losses.
- The heatmap uses a diverging colour scale with a legend.
- Units (SGD, %) are shown, and correlation is never presented as causation.

## Using different data

The sidebar has an upload box. Any Excel file with a "Business Data" sheet in the same layout (Month, Region, Product, Units Sold, Revenue, Marketing, Cost of Goods, Operating Cost) refreshes the whole dashboard.

## Limitations

The data is synthetic and covers six months only, so it can't show seasonality. Every unit sells at SGD 1,000, so units and revenue move together. The break-even tool holds units sold constant, which makes it a best case.

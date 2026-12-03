"""CEO Interactive Business Intelligence Dashboard

Streamlit (Python) reads the Excel file, applies the filters and does every
calculation. D3.js (charts.js) draws the charts inside the page.

Run:  streamlit run app.py
"""
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
DATA_NAME = "CEO_Interactive_Business_Intelligence_Dataset.xlsx"


def find_data_file():
    """Find the dataset: data/<name>, then <name> next to app.py, then any .xlsx
    in the project that has a 'Business Data' sheet."""
    for path in (HERE / "data" / DATA_NAME, HERE / DATA_NAME):
        if path.exists():
            return path
    for path in sorted(HERE.glob("*.xlsx")) + sorted(HERE.glob("*/*.xlsx")):
        try:
            if "Business Data" in pd.ExcelFile(path).sheet_names:
                return path
        except Exception:
            continue
    return None


if not (HERE / "charts.js").exists():
    st.error("charts.js is missing. Upload charts.js to the same folder as app.py.")
    st.stop()
CHARTS_JS = (HERE / "charts.js").read_text(encoding="utf-8")
DATA_FILE = find_data_file()

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
REGIONS = ["Singapore", "Malaysia", "Indonesia", "Thailand"]
PRODUCTS = ["A", "B"]
COL_A, COL_B = "#257de0", "#f47230"
PRODUCT_KEYS = [["A", "Product A", COL_A], ["B", "Product B", COL_B]]
LEGEND_AB = [[COL_A, "Product A", "sq"], [COL_B, "Product B", "sq"]]

st.set_page_config(page_title="CEO Business Dashboard", layout="wide")

# --------------------------------------------------------------------------
# Page style
# --------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600;7..72,700&display=swap');
html, body, [class*="css"], .stMarkdown, .stMetric {font-family: Literata, Georgia, serif;}
.block-container {padding-top: 2rem; max-width: 1280px;}
h1, h2, h3 {font-family: Literata, Georgia, serif !important; letter-spacing: -0.01em;}
.hero {background:#0b4f8a; color:#fff; padding:22px 28px; border-radius:10px; margin-bottom:8px;}
.hero h1 {color:#fff; font-size:2rem; line-height:1.1; margin:0 0 10px 0; padding:0;}
.hero p {margin:0; font-size:1.05rem; opacity:.95; max-width:70ch;}
.hero .kick {font-size:.9rem; opacity:.85; margin-bottom:8px;}
.qn {color:#0b4f8a; font-weight:600; font-size:.95rem; margin:0;}
.answer {border-left:4px solid #0b4f8a; background:#f4f6f8; padding:12px 16px; border-radius:0 8px 8px 0; font-size:1.02rem; margin:4px 0 18px 0;}
.ct {font-weight:600; font-size:1.05rem; margin:6px 0 0 0;}
.cs {color:#5b616e; font-size:.9rem; margin:0 0 4px 0;}
.caution {border-left:4px solid #c1121f; background:#fdf2f3; padding:10px 14px; border-radius:0 8px 8px 0; font-size:.95rem;}
.rec h4 {margin:0 0 4px 0; font-size:1.05rem;}
.rec {border-top:2px solid #10131a; padding-top:10px; margin-bottom:16px;}
.stTabs [role="tablist"] {gap: 4px; flex-wrap: wrap;}
.stTabs [role="tab"] {padding: 8px 14px !important; background:#f4f6f8; border-radius: 8px 8px 0 0;}
.stTabs [role="tab"] p {font-size: 1rem;}
.stTabs [role="tab"][aria-selected="true"] {background:#0b4f8a;}
.stTabs [role="tab"][aria-selected="true"] p {color:#fff !important;}
div[data-testid="stMetricValue"] {font-size:1.45rem;}
</style>
""",
    unsafe_allow_html=True,
)

CHART_CSS = """
html,body{margin:0;overflow:hidden}
body{font:14px/1.45 Literata,Georgia,serif;color:#10131a;background:#fff}
svg{display:block;overflow:visible}
svg text{font-family:Literata,Georgia,serif;font-size:13px;fill:#10131a}
.ax text{fill:#5b616e}.ax line{stroke:#e3e5ea}
.lab{paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}
text.small,.small{font-size:12px}
.inbar{fill:#fff;font-size:12px;font-weight:600}
.seg{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 8px}
.seg button{font:inherit;font-size:13px;min-height:34px;padding:4px 12px;border-radius:7px;border:1px solid #d5d9df;background:#fff;color:#10131a;cursor:pointer}
.seg button[aria-pressed=true]{background:#10131a;color:#fff;border-color:#10131a}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;color:#5b616e;margin-top:6px}
.legend i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.tip{position:fixed;pointer-events:none;z-index:9;background:#10131a;color:#fff;font-size:13px;line-height:1.45;padding:7px 10px;border-radius:6px;max-width:250px;opacity:0;transition:opacity .1s}
"""


def d3_chart(kind: str, data, height: int = 340, **opts):
    """Render one D3 chart from charts.js inside the Streamlit page."""
    opts["h"] = height
    extra = 20  # a little spare room so the frame never needs scrollbars
    if kind in ("stacked",) or opts.get("toggles"):
        extra += 46
    if opts.get("legend"):
        extra += 28
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600&display=swap" rel="stylesheet">
<style>{CHART_CSS}</style></head><body><div id="c"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>
<script>{CHARTS_JS}</script>
<script>CH.{kind}("c", {json.dumps(data)}, {json.dumps(opts)});</script>
</body></html>"""
    if hasattr(st, "iframe"):  # newer Streamlit
        st.iframe(html, height=height + extra)
    else:  # older Streamlit
        import streamlit.components.v1 as components
        components.html(html, height=height + extra)


def table(data, **kw):
    """st.dataframe that stretches to the column width on old and new Streamlit."""
    try:
        st.dataframe(data, hide_index=True, width="stretch", **kw)
    except Exception:
        st.dataframe(data, hide_index=True, use_container_width=True, **kw)


def chart_title(title: str, sub: str = ""):
    st.markdown(f'<p class="ct">{title}</p>' + (f'<p class="cs">{sub}</p>' if sub else ""), unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
@st.cache_data
def load(file_bytes: bytes) -> pd.DataFrame:
    raw = pd.read_excel(io.BytesIO(file_bytes), sheet_name="Business Data")
    df = raw.iloc[:, :8].copy()
    df.columns = ["month", "region", "product", "units", "rev", "mkt", "cogs", "opex"]
    df = df.dropna(subset=["month", "region", "product"])
    # Recalculate every derived field here rather than trusting Excel formulas.
    df["gp"] = df.rev - df.cogs
    df["tc"] = df.mkt + df.cogs + df.opex
    df["nop"] = df.rev - df.tc
    df["gm"] = df.gp / df.rev
    df["om"] = df.nop / df.rev
    df["me"] = df.rev / df.mkt
    df["segment"] = df.region + " " + df["product"]
    df["m_idx"] = df.month.map({m: i for i, m in enumerate(MONTHS)})
    return df


def tot(d: pd.DataFrame) -> pd.Series:
    s = d[["units", "rev", "mkt", "cogs", "opex", "gp", "tc", "nop"]].sum()
    s["gm"], s["om"], s["me"] = s.gp / s.rev, s.nop / s.rev, s.rev / s.mkt
    return s


def money(v, dp=None):
    a, s = abs(v), "−" if v < 0 else ""
    if a >= 1e6:
        return f"{s}SGD {a / 1e6:.{2 if dp is None else dp}f}M"
    if a >= 1e3:
        return f"{s}SGD {a / 1e3:.{0 if dp is None else dp}f}k"
    return f"{s}SGD {a:.0f}"


def kmoney(v):
    """Short money for the headline figures: SGD 16.6M or SGD 982k."""
    if abs(v) >= 1e7:
        return money(v, 1)
    return money(v, 2) if abs(v) >= 1e6 else money(v, 0)


def pct(v, dp=1):
    return f"{'−' if v < 0 else ''}{abs(v) * 100:.{dp}f}%"


# --------------------------------------------------------------------------
# Sidebar: data source and filters
# --------------------------------------------------------------------------
st.sidebar.header("Filters")
st.sidebar.caption("These apply to every tab.")
upload = st.sidebar.file_uploader("Use a different Excel file (optional)", type=["xlsx"])
if upload is None and DATA_FILE is None:
    st.warning(
        "The Excel dataset was not found. Upload CEO_Interactive_Business_Intelligence_Dataset.xlsx to the repository "
        "(in a folder called data, or next to app.py), or use the upload box in the sidebar."
    )
    st.stop()
df_all = load(upload.getvalue() if upload else DATA_FILE.read_bytes())

region_pick = st.sidebar.selectbox("Region", ["All regions"] + REGIONS)
product_pick = st.sidebar.radio("Product", ["Both", "A", "B"], horizontal=True)
m_from, m_to = st.sidebar.select_slider("Months", options=MONTHS, value=("Jan", "Jun"))
st.sidebar.caption(
    "Region highlights that region in charts that compare regions, and filters the rest. "
    "Product and months filter every chart."
)

hl = None if region_pick == "All regions" else region_pick
i0, i1 = MONTHS.index(m_from), MONTHS.index(m_to)
months = MONTHS[i0 : i1 + 1]
df = df_all[df_all.m_idx.between(i0, i1)]
if product_pick != "Both":
    df = df[df["product"] == product_pick]
dfr = df if hl is None else df[df.region == hl]  # region-filtered
products = PRODUCTS if product_pick == "Both" else [product_pick]
keys = [k for k in PRODUCT_KEYS if k[0] in products]
legend = [l for l, k in zip(LEGEND_AB, PRODUCT_KEYS) if k[0] in products]
scope = ("All regions" if hl is None else hl) + ", " + ("both products" if product_pick == "Both" else f"product {product_pick}") + f", {m_from}–{m_to}"

# Whole-business facts used in the headline and answers (not affected by filters)
T = tot(df_all)
jan, jun = tot(df_all[df_all.month == "Jan"]), tot(df_all[df_all.month == "Jun"])
by_region = df_all.groupby("region").apply(tot).loc[REGIONS]
by_product = df_all.groupby("product").apply(tot)
by_seg = df_all.groupby(["region", "product"]).apply(tot)

# --------------------------------------------------------------------------
# Headline
# --------------------------------------------------------------------------
st.markdown(
    f"""<div class="hero"><div class="kick">CEO dashboard · four regions, products A and B · January to June · all values in SGD</div>
<h1>Sales grew {pct(jun.rev / jan.rev - 1, 0)}, but the monthly loss grew {pct(jun.nop / jan.nop - 1, 0)} because costs rose faster</h1>
<p>Revenue reached {money(T.rev, 1)} over six months, yet the business lost {money(-T.nop)}. Gross margin held at {pct(T.gm, 0)}, but marketing and operating
costs together take {pct((T.mkt + T.opex) / T.rev, 0)} of every sale. Each tab answers one of the five questions in the brief.</p></div>""",
    unsafe_allow_html=True,
)

K = tot(dfr)
first, last = tot(dfr[dfr.month == m_from]), tot(dfr[dfr.month == m_to])
show_delta = m_from != m_to
st.caption(f"Showing: {scope}. Changes compare {m_to} with {m_from}.")
c = st.columns(6)
c[0].metric("Revenue", kmoney(K.rev), f"{(last.rev / first.rev - 1) * 100:+.1f}%" if show_delta else None)
c[1].metric("Gross margin", pct(K.gm), f"{(last.gm - first.gm) * 100:+.1f} pts" if show_delta else None)
c[2].metric("Marketing", kmoney(K.mkt), f"{(last.mkt / first.mkt - 1) * 100:+.1f}%" if show_delta else None, delta_color="inverse")
c[3].metric("Operating cost", kmoney(K.opex), f"{(last.opex / first.opex - 1) * 100:+.1f}%" if show_delta else None, delta_color="inverse")
c[4].metric("Operating profit", kmoney(K.nop), f"margin {pct(K.om)}", delta_color="off")
c[5].metric("Revenue ÷ marketing", f"{K.me:.2f}", f"{last.me - first.me:+.2f}" if show_delta else None)

tab_over, tab1, tab2, tab3, tab4, tab5, tab_data = st.tabs([
    "Overview", "1. Regional revenue", "2. Product margins", "3. Marketing and revenue",
    "4. Monthly trends", "5. Actions and break-even", "Data"])

# --------------------------------------------------------------------------
# Q1 Regional revenue
# --------------------------------------------------------------------------
with tab1:
    reg_rev = by_region.rev.sort_values(ascending=False)
    reg_growth = {r: tot(df_all[(df_all.region == r) & (df_all.month == "Jun")]).rev / tot(df_all[(df_all.region == r) & (df_all.month == "Jan")]).rev - 1 for r in REGIONS}
    top, bottom = reg_rev.index[0], reg_rev.index[-1]
    a_share = {r: by_seg.loc[(r, "A")].rev / by_region.loc[r].rev for r in REGIONS}

    st.markdown('<p class="qn">Question 1 of 5 · Compare regional revenue</p>', unsafe_allow_html=True)
    st.header("How does revenue compare across the four regions?")
    st.markdown(
        f"""<div class="answer"><b>Answer:</b> {top} leads with {money(reg_rev[top])}, {pct(reg_rev[top] / T.rev, 0)} of all sales, and grew fastest
({pct(reg_growth[top])} from January to June). {bottom} is the smallest market at {money(reg_rev[bottom])} ({pct(reg_rev[bottom] / T.rev, 0)}) and grew the slowest
({pct(reg_growth[bottom])}). Product A brings in {pct(min(a_share.values()), 0)}–{pct(max(a_share.values()), 0)} of each region's revenue.</div>""",
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2, gap="large")
    with col1:
        r1 = df.groupby("region").apply(tot)
        lead = r1.rev.idxmax()
        chart_title(f"{lead} brings in the most revenue", "Bar chart · revenue by region, sorted, with the average marked")
        d3_chart("bar", [{"label": r, "value": float(r1.loc[r].rev), "extra": f"{pct(r1.loc[r].rev / r1.rev.sum())} of revenue"} for r in REGIONS],
                 height=300, fmt="money", avg=True, highlight=hl, name="Revenue")
    with col2:
        chart_title("Product A is the larger part of revenue in every region", "Stacked bar · revenue by region split by product; switch to % to compare the mix")
        d3_chart("stacked", [{"label": r, "total": float(df[df.region == r].rev.sum()),
                              "parts": {p: float(df[(df.region == r) & (df["product"] == p)].rev.sum()) for p in products}} for r in REGIONS],
                 height=300, keys=keys, highlight=hl, legend=legend)


# --------------------------------------------------------------------------
# Q2 Product margins
# --------------------------------------------------------------------------
with tab2:
    A, B = by_product.loc["A"], by_product.loc["B"]
    unit_cost = {p: by_product.loc[p].cogs / by_product.loc[p].units for p in PRODUCTS}
    loss_rows = int((df_all.nop < 0).sum())
    b_loss_rows = int(((df_all["product"] == "B") & (df_all.nop < 0)).sum())

    st.markdown('<p class="qn">Question 2 of 5 · Examine product margins</p>', unsafe_allow_html=True)
    st.header("How do the margins of Product A and Product B compare?")
    st.markdown(
        f"""<div class="answer"><b>Answer:</b> Product A keeps {pct(A.gm)} of its revenue as gross profit, against {pct(B.gm)} for B. Both sell at SGD 1,000 a unit,
but B costs more to make: SGD {unit_cost['B']:.0f} a unit against SGD {unit_cost['A']:.0f} for A. After marketing and operating costs, A is close to break-even
({pct(A.om)}), while B loses {pct(-B.om)} of its revenue. Of the 48 monthly results (one for each region, product and month), {loss_rows} were losses, including every single month of Product B.</div>""",
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2, gap="large")
    with col1:
        chart_title("Product A has the higher margin in every region", "Grouped bar · margin by region and product; switch between gross and operating margin")
        rows = []
        for r in REGIONS:
            for p in products:
                s = tot(df[(df.region == r) & (df["product"] == p)])
                rows.append({"group": r, "key": p, "gm": float(s.gm), "om": float(s.om)})
        d3_chart("grouped", rows, height=330, groups=REGIONS, keys=keys, highlight=hl,
                 toggles=[["gm", "Gross margin"], ["om", "Operating margin"]], legend=legend)
    with col2:
        chart_title("Product B's costs exceed its revenue in every region", "100% stacked bar · cost per SGD 100 of revenue; past the dashed line the segment loses money")
        rows = []
        s = tot(df)
        rows.append({"label": "All selected", "c": float(s.cogs / s.rev * 100), "m": float(s.mkt / s.rev * 100), "o": float(s.opex / s.rev * 100), "om": float(s.om)})
        for r in REGIONS:
            for p in products:
                s = tot(df[(df.region == r) & (df["product"] == p)])
                rows.append({"label": f"{r} {p}", "region": r, "c": float(s.cogs / s.rev * 100), "m": float(s.mkt / s.rev * 100), "o": float(s.opex / s.rev * 100), "om": float(s.om)})
        d3_chart("costStack", rows, height=330, highlight=hl,
                 legend=[["#9aa1ad", "Cost of goods", "sq"], ["#c1121f", "Marketing", "sq"], ["#d3d7de", "Operating cost", "sq"]])

    col1, col2 = st.columns(2, gap="large")
    with col1:
        n_loss = int((dfr.nop < 0).sum())
        chart_title(f"{n_loss} of {len(dfr)} monthly results were losses", "Histogram · operating margin for each region, product and month, grouped in 10-point bands")
        d3_chart("hist", [{"v": float(v), "k": k} for v, k in zip(dfr.om, dfr["product"])], height=280, keys=keys, bin=0.1,
                 xLabel="Operating margin", yLabel="Number of monthly results", unit="monthly results", legend=legend)
    with col2:
        chart_title("Margin table", "The figures behind the charts: revenue in SGD, gross and operating margin")
        tbl = df.groupby(["region", "product"]).apply(tot).reset_index()
        tbl = tbl[["region", "product", "rev", "gm", "om"]].rename(columns={"region": "Region", "product": "Prod.", "rev": "Revenue", "gm": "Gross", "om": "Operating"})
        table(tbl.style.format({"Revenue": "{:,.0f}", "Gross": "{:.1%}", "Operating": "{:.1%}"}), height=330)


# --------------------------------------------------------------------------
# Q3 Marketing and revenue
# --------------------------------------------------------------------------
with tab3:
    r_all = float(np.corrcoef(df_all.mkt, df_all.rev)[0, 1])
    seg_r = df_all.groupby("segment").apply(lambda g: np.corrcoef(g.mkt, g.rev)[0, 1])
    reg_r = float(np.corrcoef(by_region.mkt, by_region.rev)[0, 1])
    mkt_g, rev_g = jun.mkt / jan.mkt - 1, jun.rev / jan.rev - 1
    gp_per_mkt = (jun.gp - jan.gp) / (jun.mkt - jan.mkt)

    st.markdown('<p class="qn">Question 3 of 5 · Investigate the marketing and revenue association</p>', unsafe_allow_html=True)
    st.header("Is marketing spend associated with revenue?")
    st.markdown(
        f"""<div class="answer"><b>Answer:</b> Only weakly, and the picture changes depending on how you look at it. Across all 48 rows the correlation is just {r_all:.2f}.
Within each segment, marketing and revenue rose together over time (correlation {seg_r.min():.2f} to {seg_r.max():.2f}), but marketing grew {pct(mkt_g, 0)} while
revenue grew {pct(rev_g, 0)}: each extra SGD 1 of marketing came with only SGD {gp_per_mkt:.2f} of extra gross profit. Across regions the link runs the other
way (correlation {str(round(reg_r, 2)).replace("-", "−")}): the regions that spend most on marketing have the lowest sales.</div>""",
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2, gap="large")
    with col1:
        chart_title(f"Revenue and marketing are only weakly linked (r = {r_all:.2f})", "Scatter plot · each point is one region, product and month; hover for details")
        d3_chart("scatter", [{"x": float(r.mkt), "y": float(r.rev), "k": r["product"], "region": r.region, "month": r.month} for _, r in df.iterrows()],
                 height=340, keys=keys, highlight=hl, xLabel="Marketing spend (SGD)", yLabel="Revenue (SGD)",
                 legend=[l for l in [[COL_A, "Product A (circle)", "dot"], [COL_B, "Product B (square)", "sq"]] if l[1][8] in products])
    with col2:
        chart_title("Regions that spend more on marketing earn lower margins", "Bubble chart · bubble area shows revenue")
        rr = df.groupby("region").apply(tot)
        d3_chart("bubble", [{"label": r, "x": float(rr.loc[r].mkt / rr.loc[r].rev), "y": float(rr.loc[r].om), "size": float(rr.loc[r].rev)} for r in REGIONS],
                 height=340, highlight=hl, xLabel="Marketing as % of revenue", yLabel="Operating margin",
                 legend=[["#0b4f8a", "Profit", "dot"], ["#c1121f", "Loss", "dot"]])
    st.markdown(
        '<div class="caution"><b>Read with care:</b> these charts show association, not cause. Marketing and sales both rose steadily over time, '
        "so this data cannot show whether marketing drove sales. Pricing, seasonality and market conditions may also play a part. "
        "Testing campaigns against a control market would measure their real effect.</div>",
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# Q4 Monthly trends
# --------------------------------------------------------------------------
with tab4:
    st.markdown('<p class="qn">Question 4 of 5 · Analyse monthly trends</p>', unsafe_allow_html=True)
    st.header("What are the monthly trends?")
    seg_change = df_all.pivot_table(index="segment", columns="month", values="om")
    n_worse = int((seg_change["Jun"] < seg_change["Jan"]).sum())
    st.markdown(
        f"""<div class="answer"><b>Answer:</b> Monthly revenue rose {pct(rev_g, 0)}, from {money(jan.rev)} in January to {money(jun.rev)} in June, but total cost rose
{pct(jun.tc / jan.tc - 1, 0)}, from {money(jan.tc)} to {money(jun.tc)}. The monthly loss widened from {money(-jan.nop)} to {money(-jun.nop)}, and operating margin
fell in {"all 8 segments" if n_worse == 8 else f"{n_worse} of the 8 segments"}. The extra revenue added {money(jun.gp - jan.gp)} of gross profit, but marketing rose {money(jun.mkt - jan.mkt)} and
operating cost {money(jun.opex - jan.opex)}.</div>""",
        unsafe_allow_html=True,
    )
    mt = dfr.groupby("m_idx").apply(tot).reindex(range(i0, i1 + 1))
    col1, col2 = st.columns(2, gap="large")
    with col1:
        chart_title("Costs are rising faster than revenue", "Line chart · monthly revenue and total cost; the shaded gap is the operating loss")
        d3_chart("lines", {"x": months, "series": [
            {"name": "Total cost", "color": "#c1121f", "values": [float(v) for v in mt.tc]},
            {"name": "Revenue", "color": "#0b4f8a", "values": [float(v) for v in mt.rev]}],
            "extra": [f"Operating profit {money(v)}" for v in mt.nop]},
            height=320, gap=["Revenue", "Total cost"])
    with col2:
        f0, f1 = mt.iloc[0], mt.iloc[-1]
        chart_title(f"Why the loss changed from {m_from} to {m_to}", "Waterfall chart · each bar is one driver of the change in monthly operating profit")
        if m_from == m_to:
            st.info("Choose a range of at least two months to see the waterfall.")
        else:
            d3_chart("waterfall", [
                {"label": f"{m_from}\nprofit", "value": float(f0.nop), "total": True},
                {"label": "Revenue\ngrowth", "value": float(f1.rev - f0.rev)},
                {"label": "Cost of\ngoods", "value": float(-(f1.cogs - f0.cogs))},
                {"label": "Marketing", "value": float(-(f1.mkt - f0.mkt))},
                {"label": "Operating\ncost", "value": float(-(f1.opex - f0.opex))},
                {"label": f"{m_to}\nprofit", "value": float(f1.nop), "total": True}],
                height=320, legend=[["#0b4f8a", "Increase", "sq"], ["#c1121f", "Decrease", "sq"], ["#7a1d24", "Profit level", "sq"]])

    segs = [f"{r} {p}" for r in REGIONS for p in products]
    chart_title(f"Operating margin fell from January to June in {n_worse} of 8 segments" if n_worse < 8 else "Operating margin fell from January to June in every segment", "Heatmap · operating margin by segment and month; red is a loss, blue is a profit")
    d3_chart("heat", {"rows": segs, "cols": months,
                      "cells": [{"r": r.segment, "c": r.month, "v": float(r.om), "rev": float(r.rev), "nop": float(r.nop)} for _, r in df.iterrows()]},
             height=60 + 34 * len(segs), highlight=hl)


# --------------------------------------------------------------------------
# Q5 Management actions
# --------------------------------------------------------------------------
with tab5:
    st.markdown('<p class="qn">Question 5 of 5 · Recommend management actions</p>', unsafe_allow_html=True)
    st.header("What should management do?")
    losses = by_seg[by_seg.nop < 0].nop.abs().sort_values(ascending=False)
    top3 = losses.iloc[:3]
    b_share = -by_product.loc["B"].nop / -T.nop
    target = float(by_region.loc["Singapore"].mkt / by_region.loc["Singapore"].rev)
    cap_saving = float(np.clip(df_all.mkt - target * df_all.rev, 0, None).sum())
    st.markdown(
        f"""<div class="answer"><b>Answer:</b> Act first where the losses are: Product B accounts for {pct(b_share, 0)} of the {money(-T.nop)} loss, and three
segments ({", ".join(f"{r} {p}" for r, p in top3.index)}) cause {pct(top3.sum() / losses.sum(), 0)} of all losses. Fix Product B's cost or price, cap marketing at
Singapore's {pct(target)} of revenue, and hold operating costs flat. No single step closes the gap; together they turn the six months into a small profit.</div>""",
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2, gap="large")
    with col1:
        seg_tot = df.groupby("segment").apply(tot)
        loss_items = [{"label": s, "short": s.replace("Singapore", "SG").replace("Malaysia", "MY").replace("Indonesia", "ID").replace("Thailand", "TH"),
                       "value": float(-v)} for s, v in seg_tot.nop.items() if v < 0]
        if loss_items:
            srt = sorted(loss_items, key=lambda d: -d["value"])
            cum, n80 = 0, 0
            for it in srt:
                if cum < 0.8 * sum(d["value"] for d in srt):
                    n80 += 1
                cum += it["value"]
            chart_title(f"{n80} of {len(srt)} loss-making segments cause 80% of the losses",
                        "Pareto chart · loss by segment, largest first, with the cumulative share")
            d3_chart("pareto", loss_items, height=320)
        else:
            chart_title("No segment made a loss in this selection")
    with col2:
        chart_title(f"Thailand and Indonesia spend far above Singapore's {pct(target)}", "Bullet chart · marketing as % of revenue against a target of Singapore's level")
        rr = df.groupby("region").apply(tot)
        d3_chart("bullet", [{"label": r, "actual": float(rr.loc[r].mkt / rr.loc[r].rev), "target": target} for r in REGIONS],
                 height=260, highlight=hl, max=0.4, bands=[[target, "#eef1f4"], [0.25, "#dfe3e8"], [0.4, "#cdd2d9"]],
                 legend=[["#0b4f8a", "Within target", "sq"], ["#c1121f", "Above target", "sq"], ["#10131a", "Target", "sq"]])

    st.subheader("Break-even tool")
    st.caption("Re-runs the last six months for the whole business with the levers below. Units sold are held constant, so this is a best case: "
               "a price rise or a marketing cut could cost some sales.")
    p1, p2 = st.columns([1, 1.25], gap="large")
    with p1:
        cap = st.slider("Marketing ceiling (% of revenue)", 10.0, 40.0, 40.0, 0.5, format="%.1f%%",
                        help=f"No segment spends more than this share of its revenue on marketing. Singapore runs at {pct(target)}. 40% means no ceiling.") / 100
        price_b = st.slider("Product B price change", 0, 20, 0, 1, format="+%d%%",
                            help=f"Product B costs {pct(B.cogs / B.rev)} of its price to make, against {pct(A.cogs / A.rev)} for A.") / 100
        opex_chg = st.slider("Operating cost change", -20, 10, 0, 1, format="%d%%", help="Operating cost rose 15% from January to June.") / 100
        st.caption(f"Try the combined plan: ceiling {target * 100:.1f}%, Product B price +10%, operating cost −10%.")
    with p2:
        s_rev = (df_all.rev * np.where(df_all["product"] == "B", 1 + price_b, 1)).sum()
        s_mkt = np.minimum(df_all.mkt, cap * df_all.rev).sum()
        s_opex = (df_all.opex * (1 + opex_chg)).sum()
        s_nop = s_rev - s_mkt - df_all.cogs.sum() - s_opex
        st.metric("Six-month operating profit", money(s_nop), f"{money(s_nop - T.nop)} better than actual" if abs(s_nop - T.nop) > 1 else None)
        d3_chart("waterfall", [
            {"label": "Actual\nprofit", "value": float(T.nop), "total": True},
            {"label": "Marketing\nsaved", "value": float(T.mkt - s_mkt)},
            {"label": "Product B\nprice", "value": float(s_rev - T.rev)},
            {"label": "Operating\ncost", "value": float(T.opex - s_opex)},
            {"label": "Scenario\nprofit", "value": float(s_nop), "total": True}], height=260)

    st.subheader("Recommendations")
    sg_me, th_me = by_region.loc["Singapore"].me, by_region.loc["Thailand"].me
    th_ms = by_region.loc["Thailand"].mkt / by_region.loc["Thailand"].rev
    seg_nop = by_seg.nop
    profitable = seg_nop[seg_nop > 0].sort_values(ascending=False)
    recs = [
        ("1. Fix the economics of Product B first",
         f"Product B lost {money(-by_product.loc['B'].nop)}, {pct(b_share, 0)} of the total loss, and it lost money in every region and every month. "
         f"Both products sell at SGD 1,000 a unit, but B costs SGD {unit_cost['B']:.0f} to make against SGD {unit_cost['A']:.0f} for A. "
         f"Renegotiate B's supply cost or redesign it, and test a price rise of 5–10%. If B cannot reach a positive operating margin within one or two "
         f"quarters, scale it back first in Indonesia ({pct(by_seg.loc[('Indonesia', 'B')].om, 0)}) and Thailand ({pct(by_seg.loc[('Thailand', 'B')].om, 0)})."),
        ("2. Cap marketing as a share of revenue",
         f"Singapore spends {pct(target)} of revenue on marketing and earns SGD {sg_me:.2f} for every SGD 1. Thailand spends {pct(th_ms)} and earns "
         f"SGD {th_me:.2f}. Capping every segment at Singapore's level would have saved about {money(cap_saving)} over six months, provided sales held. "
         "Start with Thailand and Indonesia."),
        ("3. Stop automatic marketing increases",
         f"Monthly marketing rose {pct(mkt_g, 0)} ({money(jun.mkt - jan.mkt)}) while revenue rose {pct(rev_g, 0)}, adding only "
         f"{money(jun.gp - jan.gp)} of gross profit. Fund new spending only for campaigns tested against a control market."),
        ("4. Hold operating costs flat while sales catch up",
         f"Operating cost grew {pct(jun.opex / jan.opex - 1, 0)} against {pct(rev_g, 0)} revenue growth and takes {pct(T.opex / T.rev, 0)} of revenue. "
         "Freeze headcount and fixed overheads in the loss-making segments until margins recover."),
        ("5. Protect and grow the profitable segments",
         " and ".join(f"{r} {p} ({money(v)})" for (r, p), v in profitable.items())
         + f" are the only segments in profit, and Singapore grew fastest ({pct(reg_growth['Singapore'])}). "
         "Give them first call on stock, sales effort and any marketing budget freed up."),
        ("6. Set targets and track them monthly",
         "Agree targets for Product B's margin, marketing share and operating cost, and review them each month on this dashboard. "
         "Before relying on these estimates, collect more data: a longer period, prices and discounts, sales channels and campaign-level spend."),
    ]
    rc = st.columns(3, gap="large")
    for i, (h, t) in enumerate(recs):
        rc[i % 3].markdown(f'<div class="rec"><h4>{h}</h4>{t}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data and notes
# --------------------------------------------------------------------------
with tab_data:
    st.header("The data behind the dashboard")
    out_cols = {"month": "Month", "region": "Region", "product": "Product", "units": "Units Sold", "rev": "Revenue (SGD)", "mkt": "Marketing (SGD)",
                "cogs": "Cost of Goods (SGD)", "opex": "Operating Cost (SGD)", "gp": "Gross Profit (SGD)", "gm": "Gross Margin (%)",
                "tc": "Total Cost (SGD)", "nop": "Net Operating Profit (SGD)", "om": "Operating Margin (%)", "me": "Marketing Efficiency"}
    shown = dfr[list(out_cols)].rename(columns=out_cols)
    st.caption(f"{len(shown)} of {len(df_all)} rows match the filters ({scope}). Derived fields are recalculated from the raw columns.")
    table(shown.style.format({c: "{:,.0f}" for c in out_cols.values() if "(SGD)" in c} | {"Gross Margin (%)": "{:.1%}", "Operating Margin (%)": "{:.1%}", "Marketing Efficiency": "{:.2f}"}), height=420)
    d1, d2 = st.columns(2)
    d1.download_button("Download these rows as CSV", shown.to_csv(index=False).encode("utf-8"), "business_data_filtered.csv", "text/csv")
    d2.download_button("Download all 48 rows as CSV", df_all[list(out_cols)].rename(columns=out_cols).to_csv(index=False).encode("utf-8"), "business_data.csv", "text/csv")
    st.subheader("Definitions and limits")
    st.markdown(
        "- **Source:** CEO Interactive Business Intelligence Dataset (synthetic), Business Data sheet: 48 rows, six months × four regions × two products. All values in SGD.\n"
        "- **Gross profit** = revenue − cost of goods. **Total cost** = marketing + cost of goods + operating cost. **Operating profit** = revenue − total cost.\n"
        "- **Marketing efficiency** = revenue ÷ marketing. It describes an association; it does not show that marketing caused sales.\n"
        "- Every unit sells at SGD 1,000, so units and revenue move together. Six months is too short to show seasonality."
    )


# --------------------------------------------------------------------------
# Overview (written last because it summarises the other tabs)
# --------------------------------------------------------------------------
with tab_over:
    st.header("Key findings")
    st.caption("A one-line answer to each question in the brief. Open the numbered tab for the charts and detail.")
    findings = [
        ("1. Regional revenue", f"{top} leads with {pct(reg_rev[top] / T.rev, 0)} of sales and the fastest growth; {bottom} is smallest and slowest."),
        ("2. Product margins", f"Product A keeps {pct(A.gm, 0)} as gross profit, B only {pct(B.gm, 0)}. B loses money in every region and month."),
        ("3. Marketing and revenue", f"Weak link overall (r = {r_all:.2f}). Marketing grew {pct(mkt_g, 0)} while revenue grew {pct(rev_g, 0)}."),
        ("4. Monthly trends", f"Sales rose {pct(rev_g, 0)}, but the monthly loss widened from {money(-jan.nop)} to {money(-jun.nop)}."),
        ("5. Actions", f"Fix Product B ({pct(b_share, 0)} of the loss), cap marketing at {pct(target)} of revenue, hold operating costs flat."),
    ]
    fc = st.columns(5, gap="medium")
    for col, (h, t) in zip(fc, findings):
        col.markdown(f'<div class="rec"><h4>{h}</h4>{t}</div>', unsafe_allow_html=True)

    o1, o2 = st.columns([1.4, 1], gap="large")
    with o1:
        P_ = tot(dfr)
        chart_title(f"Where the revenue goes: {money(P_.rev, 1)} in, {money(P_.nop)} operating {'loss' if P_.nop < 0 else 'profit'}",
                    f"Waterfall chart · six-month profit and loss for {scope}")
        d3_chart("waterfall", [
            {"label": "Revenue", "value": float(P_.rev), "total": True},
            {"label": "Cost of\ngoods", "value": float(-P_.cogs)},
            {"label": "Gross\nprofit", "value": float(P_.gp), "total": True},
            {"label": "Marketing", "value": float(-P_.mkt)},
            {"label": "Operating\ncost", "value": float(-P_.opex)},
            {"label": "Operating\nprofit", "value": float(P_.nop), "total": True}], height=330)
    with o2:
        st.subheader("How to use this dashboard")
        st.markdown(
            "- **Filters** in the sidebar (region, product, months) apply to every tab.\n"
            "- Choosing a **region** highlights it in charts that compare regions and filters the others.\n"
            "- **Hover** over any chart for exact figures. Some charts have buttons to switch view.\n"
            "- The **break-even tool** in tab 5 lets you test the recommended actions.\n"
            "- The **Data** tab shows the rows behind every chart and lets you download them."
        )

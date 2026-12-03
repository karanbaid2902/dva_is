/* D3 chart library for the CEO dashboard.
   Each chart is a function CH.<name>(elementId, data, options).
   Python (app.py) prepares the data; these functions only draw. */
window.CH = (function () {
  const P = {
    ink: "#10131a", mute: "#5b616e", rule: "#e3e5ea", bg: "#ffffff",
    A: "#257de0", B: "#f47230", gain: "#0b4f8a", loss: "#c1121f",
    grey: "#b8bec8", dark: "#4a5260", cogs: "#9aa1ad", opex: "#d3d7de", mkt: "#c1121f"
  };

  // ---------- formatting ----------
  const money = (v, dp) => {
    const a = Math.abs(v), s = v < 0 ? "−" : "";
    if (a >= 1e6) return s + "SGD " + (a / 1e6).toFixed(dp ?? 2) + "M";
    if (a >= 1e3) return s + "SGD " + (a / 1e3).toFixed(dp ?? 0) + "k";
    return s + "SGD " + a.toFixed(0);
  };
  const short = v => {
    const a = Math.abs(v), s = v < 0 ? "−" : "";
    if (a >= 1e6) return s + (a / 1e6).toFixed(a >= 1e7 ? 0 : 1) + "M";
    if (a >= 1e3) return s + (a / 1e3).toFixed(0) + "k";
    return s + a.toFixed(0);
  };
  const pct = (v, dp = 1) => (v < 0 ? "−" : "") + Math.abs(v * 100).toFixed(dp) + "%";
  const FMT = { money, short, pct, pct0: v => pct(v, 0), num: v => v.toFixed(2) };
  const signed = (f, v) => (v > 0 ? "+" : "") + f(v);

  // ---------- tooltip ----------
  const tip = d3.select("body").append("div").attr("class", "tip");
  const show = (e, html) => {
    tip.html(html).style("opacity", 1);
    const t = tip.node(), W = document.body.clientWidth;
    let x = e.clientX + 14;
    if (x + t.offsetWidth > W - 4) x = e.clientX - t.offsetWidth - 14;
    let y = e.clientY - t.offsetHeight - 10;
    if (y < 4) y = e.clientY + 16;
    tip.style("left", Math.max(4, x) + "px").style("top", y + "px");
  };
  const hide = () => tip.style("opacity", 0);
  const hover = (sel, html) => sel.on("pointermove", (e, d) => show(e, html(d))).on("pointerleave", hide);

  // ---------- shared frame: toggle buttons, figure, legend, redraw on resize ----------
  function mount(id, o, draw) {
    const root = d3.select("#" + id);
    const state = { view: o.toggles ? o.toggles[0][0] : null };
    if (o.toggles) {
      root.append("div").attr("class", "seg").selectAll("button").data(o.toggles).join("button")
        .attr("type", "button").text(d => d[1]).on("click", (e, d) => { state.view = d[0]; paint(); });
    }
    const fig = root.append("div").attr("class", "fig").style("height", (o.h || 340) + "px");
    if (o.legend) {
      root.append("div").attr("class", "legend").html(o.legend.map(([c, l, sh]) =>
        `<span><i style="background:${c};${sh === "dot" ? "border-radius:50%" : ""}"></i>${l}</span>`).join(""));
    }
    const svg = fig.append("svg");
    function paint() {
      root.selectAll(".seg button").attr("aria-pressed", d => d[0] === state.view);
      const W = fig.node().clientWidth, H = fig.node().clientHeight;
      if (!W) return;
      svg.attr("width", W).attr("height", H);
      svg.selectAll("*").remove();
      hide();
      draw(svg, W, H, state.view);
    }
    // Redraw only when the size really changes, once per frame. This stops a
    // resize loop (scrollbar appears -> chart narrows -> scrollbar goes -> ...).
    let lastW = -1, lastH = -1, queued = false;
    new ResizeObserver(() => {
      const W = Math.round(fig.node().clientWidth), H = Math.round(fig.node().clientHeight);
      if (W === lastW && H === lastH) return;
      lastW = W; lastH = H;
      if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; paint(); }); }
    }).observe(fig.node());
  }

  const gridX = (svg, x, top, bottom, ticks, f) => svg.append("g").attr("class", "ax")
    .attr("transform", `translate(0,${bottom})`)
    .call(d3.axisBottom(x).ticks(ticks).tickSize(-(bottom - top)).tickFormat(f))
    .call(g => g.select(".domain").remove());
  const gridY = (svg, y, left, right, ticks, f) => svg.append("g").attr("class", "ax")
    .attr("transform", `translate(${left},0)`)
    .call(d3.axisLeft(y).ticks(ticks).tickSize(-(right - left)).tickFormat(f))
    .call(g => g.select(".domain").remove());
  const text = (g, x, y, t, cls = "lab") => g.append("text").attr("class", cls).attr("x", x).attr("y", y).text(t);

  // ===== 1. Ranked bar chart with average reference line =====
  function bar(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const f = FMT[o.fmt || "money"], d = data.slice().sort((a, b) => b.value - a.value);
      const m = { t: 22, r: 74, b: 26, l: 92 };
      const x = d3.scaleLinear([0, d3.max(d, v => v.value) * 1.05], [m.l, W - m.r]).nice();
      const y = d3.scaleBand(d.map(v => v.label), [m.t, H - m.b]).padding(0.32);
      gridX(svg, x, m.t, H - m.b, W < 480 ? 3 : 5, short);
      const accent = o.highlight || d[0].label;
      hover(svg.append("g").selectAll("rect").data(d).join("rect")
        .attr("x", x(0)).attr("y", v => y(v.label)).attr("height", y.bandwidth())
        .attr("width", v => x(v.value) - x(0)).attr("rx", 3)
        .attr("fill", v => v.label === accent ? P.gain : P.grey),
        v => `<b>${v.label}</b><br>${o.name || "Value"}: ${f(v.value)}${v.extra ? "<br>" + v.extra : ""}`);
      svg.append("g").selectAll("text").data(d).join("text").attr("x", m.l - 8)
        .attr("y", v => y(v.label) + y.bandwidth() / 2).attr("dy", "0.35em").attr("text-anchor", "end")
        .attr("font-weight", v => v.label === accent ? 600 : 400).text(v => v.label);
      svg.append("g").selectAll("text").data(d).join("text").attr("class", "lab")
        .attr("x", v => x(v.value) + 6).attr("y", v => y(v.label) + y.bandwidth() / 2).attr("dy", "0.35em")
        .text(v => f(v.value));
      if (o.avg) {
        const avg = d3.mean(d, v => v.value);
        svg.append("line").attr("x1", x(avg)).attr("x2", x(avg)).attr("y1", m.t - 6).attr("y2", H - m.b)
          .attr("stroke", P.ink).attr("stroke-dasharray", "4 3");
        text(svg, x(avg), m.t - 10, "Average " + f(avg)).attr("text-anchor", "middle").attr("class", "lab small");
      }
    });
  }

  // ===== 2. Stacked bar: composition, switchable to 100% =====
  function stacked(id, data, o) {
    mount(id, { ...o, toggles: [["abs", "SGD"], ["pct", "% of total"]] }, (svg, W, H, view) => {
      const keys = o.keys, d = data.slice().sort((a, b) => b.total - a.total);
      const m = { t: 8, r: view === "abs" ? 74 : 16, b: 26, l: 92 };
      const val = (r, k) => view === "pct" ? r.parts[k] / r.total : r.parts[k];
      const x = d3.scaleLinear([0, view === "pct" ? 1 : d3.max(d, r => r.total) * 1.04], [m.l, W - m.r]).nice();
      const y = d3.scaleBand(d.map(r => r.label), [m.t, H - m.b]).padding(0.32);
      gridX(svg, x, m.t, H - m.b, W < 480 ? 3 : 5, view === "pct" ? v => Math.round(v * 100) + "%" : short);
      d.forEach(r => {
        let acc = 0;
        const dim = o.highlight && o.highlight !== r.label;
        keys.forEach(([k, label, color], i) => {
          const v = val(r, k), x0 = x(acc), x1 = x(acc + v);
          acc += v;
          const g = svg.append("g").attr("opacity", dim ? 0.3 : 1);
          hover(g.append("rect").datum(r).attr("x", x0).attr("y", y(r.label)).attr("height", y.bandwidth())
            .attr("width", Math.max(0, x1 - x0 - (i < keys.length - 1 ? 2 : 0))).attr("rx", 3).attr("fill", color),
            () => `<b>${r.label}, ${label}</b><br>${money(r.parts[k], 2)} (${pct(r.parts[k] / r.total)} of ${r.label})`);
          if (x1 - x0 > 56) text(g, (x0 + x1) / 2, y(r.label) + y.bandwidth() / 2, view === "pct" ? pct(v, 0) : short(v), "inbar")
            .attr("dy", "0.35em").attr("text-anchor", "middle");
        });
        text(svg, m.l - 8, y(r.label) + y.bandwidth() / 2, r.label, "").attr("dy", "0.35em").attr("text-anchor", "end")
          .attr("opacity", o.highlight && o.highlight !== r.label ? 0.4 : 1);
        if (view === "abs") text(svg, x(r.total) + 6, y(r.label) + y.bandwidth() / 2, money(r.total, 2)).attr("dy", "0.35em");
      });
    });
  }

  // ===== 3. Grouped bar: margins by region and product =====
  function grouped(id, data, o) {
    mount(id, o, (svg, W, H, view) => {
      const groups = o.groups, keys = o.keys;
      const vals = data.map(r => r[view]);
      const m = { t: 8, r: 64, b: 26, l: 92 };
      const lo = Math.min(0, d3.min(vals)), hi = Math.max(0, d3.max(vals));
      const x = d3.scaleLinear([lo * 1.08, hi * 1.08], [m.l, W - m.r]).nice();
      const y0 = d3.scaleBand(groups, [m.t, H - m.b]).paddingInner(0.28);
      const y1 = d3.scaleBand(keys.map(k => k[0]), [0, y0.bandwidth()]).padding(0.08);
      gridX(svg, x, m.t, H - m.b, W < 480 ? 3 : 5, v => Math.round(v * 100) + "%");
      svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", P.ink);
      const col = Object.fromEntries(keys.map(k => [k[0], k[2]]));
      const on = r => (!o.highlight || o.highlight === r.group);
      hover(svg.append("g").selectAll("rect").data(data).join("rect")
        .attr("x", r => Math.min(x(0), x(r[view]))).attr("width", r => Math.max(1, Math.abs(x(r[view]) - x(0))))
        .attr("y", r => y0(r.group) + y1(r.key)).attr("height", y1.bandwidth()).attr("rx", 3)
        .attr("fill", r => col[r.key]).attr("opacity", r => on(r) ? 1 : 0.3),
        r => `<b>${r.group}, product ${r.key}</b><br>Gross margin ${pct(r.gm)}<br>Operating margin ${pct(r.om)}`);
      svg.append("g").selectAll("text").data(data).join("text").attr("class", "lab")
        .attr("x", r => r[view] < 0 ? x(r[view]) - 5 : x(r[view]) + 5).attr("text-anchor", r => r[view] < 0 ? "end" : "start")
        .attr("y", r => y0(r.group) + y1(r.key) + y1.bandwidth() / 2).attr("dy", "0.35em")
        .attr("opacity", r => on(r) ? 1 : 0.4).text(r => r.key + " " + pct(r[view]));
      svg.append("g").selectAll("text").data(groups).join("text").attr("x", 0).attr("y", g => y0(g) + y0.bandwidth() / 2)
        .attr("dy", "0.35em").attr("font-weight", 600).attr("opacity", g => !o.highlight || o.highlight === g ? 1 : 0.4).text(g => g);
    });
  }

  // ===== 4. 100% cost stack: where each SGD 100 of revenue goes =====
  function costStack(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const parts = [["c", "Cost of goods", P.cogs], ["m", "Marketing", P.mkt], ["o", "Operating cost", P.opex]];
      const m = { t: 22, r: 52, b: 26, l: 96 };
      const max = d3.max(data, r => r.c + r.m + r.o);
      const x = d3.scaleLinear([0, Math.max(110, max * 1.02)], [m.l, W - m.r]);
      const y = d3.scaleBand(data.map(r => r.label), [m.t, H - m.b]).padding(0.25);
      gridX(svg, x, m.t, H - m.b, W < 480 ? 3 : 6, v => v);
      data.forEach(r => {
        const dim = o.highlight && r.region && r.region !== o.highlight;
        const g = svg.append("g").attr("opacity", dim ? 0.3 : 1);
        let acc = 0;
        parts.forEach(([k, , c], i) => {
          g.append("rect").attr("x", x(acc)).attr("y", y(r.label)).attr("height", y.bandwidth())
            .attr("width", Math.max(0, x(acc + r[k]) - x(acc) - (i < 2 ? 2 : 0))).attr("rx", 2).attr("fill", c);
          acc += r[k];
        });
        hover(g.append("rect").datum(r).attr("x", m.l).attr("y", y(r.label)).attr("width", W - m.l - m.r).attr("height", y.bandwidth()).attr("fill", "transparent"),
          r => `<b>${r.label}</b><br>Per SGD 100 of revenue:<br>Cost of goods ${r.c.toFixed(1)}<br>Marketing ${r.m.toFixed(1)}<br>Operating cost ${r.o.toFixed(1)}<br>Operating margin <b>${pct(r.om)}</b>`);
        text(g, m.l - 8, y(r.label) + y.bandwidth() / 2, r.label, "").attr("dy", "0.35em").attr("text-anchor", "end").attr("font-weight", r.region ? 400 : 600);
        text(g, W - m.r + 6, y(r.label) + y.bandwidth() / 2, pct(r.om, 0), "").attr("dy", "0.35em").style("fill", r.om < 0 ? P.loss : P.gain).attr("font-weight", 600);
      });
      svg.append("line").attr("x1", x(100)).attr("x2", x(100)).attr("y1", m.t - 4).attr("y2", H - m.b).attr("stroke", P.ink).attr("stroke-width", 1.5).attr("stroke-dasharray", "4 3");
      text(svg, x(100), m.t - 9, "Revenue = 100").attr("text-anchor", "middle").attr("class", "lab small");
    });
  }

  // ===== 5. Histogram, stacked by product =====
  function hist(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const bw = o.bin || 0.1, keys = o.keys;
      const lo = Math.floor(d3.min(data, d => d.v) / bw) * bw, hi = Math.ceil(d3.max(data, d => d.v) / bw + 1e-9) * bw;
      const edges = d3.range(lo, hi + bw / 2, bw);
      const bins = edges.slice(0, -1).map((e, i) => {
        const inBin = data.filter(d => d.v >= e - 1e-9 && (d.v < edges[i + 1] - 1e-9 || (i === edges.length - 2 && d.v <= edges[i + 1])));
        return { x0: e, x1: edges[i + 1], counts: keys.map(k => inBin.filter(d => d.k === k[0]).length), n: inBin.length };
      });
      const m = { t: 22, r: 12, b: 40, l: 40 };
      const x = d3.scaleLinear([lo, hi], [m.l, W - m.r]);
      const y = d3.scaleLinear([0, d3.max(bins, b => b.n) * 1.1], [H - m.b, m.t]).nice();
      gridY(svg, y, m.l, W - m.r, 4, d3.format("d"));
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${H - m.b})`)
        .call(d3.axisBottom(x).tickValues(edges.filter((e, i) => W > 480 || i % 2 === 0)).tickFormat(v => Math.round(v * 100) + "%"))
        .call(g => g.select(".domain").attr("stroke", P.ink));
      text(svg, (m.l + W - m.r) / 2, H - 4, o.xLabel || "", "small").attr("text-anchor", "middle").style("fill", P.mute);
      bins.forEach(b => {
        let acc = 0;
        keys.forEach(([k, label, c], i) => {
          const n = b.counts[i];
          if (!n) return;
          hover(svg.append("rect").datum(b).attr("x", x(b.x0) + 1).attr("width", x(b.x1) - x(b.x0) - 2)
            .attr("y", y(acc + n)).attr("height", y(acc) - y(acc + n) - (acc ? 1 : 0)).attr("fill", c),
            () => `<b>${Math.round(b.x0 * 100)}% to ${Math.round(b.x1 * 100)}%</b><br>${keys.map((kk, j) => kk[1] + ": " + b.counts[j]).join("<br>")}<br>Total: ${b.n} ${o.unit || "rows"}`);
          acc += n;
        });
      });
      if (lo < 0 && hi > 0) {
        svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t - 6).attr("y2", H - m.b).attr("stroke", P.ink).attr("stroke-dasharray", "4 3");
        text(svg, x(0), m.t - 10, "Break-even").attr("text-anchor", "middle").attr("class", "lab small");
      }
      text(svg, m.l, 12, o.yLabel || "Count", "small").style("fill", P.mute);
    });
  }

  // ===== 6. Scatter plot =====
  function scatter(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const m = { t: 22, r: 16, b: 42, l: 52 };
      const xe = d3.extent(data, d => d.x), ye = d3.extent(data, d => d.y);
      const x = d3.scaleLinear([xe[0] * 0.9, xe[1] * 1.05], [m.l, W - m.r]).nice();
      const y = d3.scaleLinear([ye[0] * 0.9, ye[1] * 1.05], [H - m.b, m.t]).nice();
      gridX(svg, x, m.t, H - m.b, W < 480 ? 4 : 6, short);
      gridY(svg, y, m.l, W - m.r, 5, short);
      text(svg, (m.l + W - m.r) / 2, H - 4, o.xLabel, "small").attr("text-anchor", "middle").style("fill", P.mute);
      text(svg, m.l - 44, 12, o.yLabel, "small").style("fill", P.mute);
      const col = Object.fromEntries(o.keys.map(k => [k[0], k[2]]));
      const shape = Object.fromEntries(o.keys.map((k, i) => [k[0], i ? d3.symbolSquare : d3.symbolCircle]));
      const on = d => !o.highlight || o.highlight === d.region;
      const pts = data.slice().sort((a, b) => on(a) - on(b));
      hover(svg.append("g").selectAll("path").data(pts).join("path")
        .attr("transform", d => `translate(${x(d.x)},${y(d.y)})`)
        .attr("d", d => d3.symbol(shape[d.k], on(d) && o.highlight ? 110 : 70)())
        .attr("fill", d => col[d.k]).attr("stroke", P.bg).attr("stroke-width", 1.5).attr("opacity", d => on(d) ? 0.95 : 0.18),
        d => `<b>${d.region} ${d.k}, ${d.month}</b><br>Marketing ${money(d.x)}<br>Revenue ${money(d.y)}<br>Revenue per SGD 1: ${(d.y / d.x).toFixed(2)}`);
      if (o.note) text(svg, W - m.r - 4, m.t + 4, o.note, "lab small").attr("text-anchor", "end").attr("dy", "0.7em");
    });
  }

  // ===== 7. Bubble chart (area = size) =====
  function bubble(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const m = { t: 30, r: 30, b: 42, l: 52 };
      const r = d3.scaleSqrt([0, d3.max(data, d => d.size)], [0, Math.min(W, H) / 13]);
      const xe = d3.extent(data, d => d.x), ye = d3.extent(data, d => d.y);
      const x = d3.scaleLinear([xe[0] - 0.04, xe[1] + 0.04], [m.l, W - m.r]).nice();
      const y = d3.scaleLinear([Math.min(ye[0] - 0.06, -0.05), Math.max(ye[1] + 0.06, 0.05)], [H - m.b, m.t]).nice();
      gridX(svg, x, m.t, H - m.b, W < 480 ? 3 : 5, v => Math.round(v * 100) + "%");
      gridY(svg, y, m.l, W - m.r, 5, v => Math.round(v * 100) + "%");
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", P.ink);
      text(svg, W - m.r, y(0) - 6, "Break-even", "lab small").attr("text-anchor", "end");
      text(svg, (m.l + W - m.r) / 2, H - 4, o.xLabel, "small").attr("text-anchor", "middle").style("fill", P.mute);
      text(svg, m.l - 44, 12, o.yLabel, "small").style("fill", P.mute);
      const g = svg.append("g").selectAll("g").data(data.slice().sort((a, b) => b.size - a.size)).join("g")
        .attr("transform", d => `translate(${x(d.x)},${y(d.y)})`).attr("opacity", d => !o.highlight || o.highlight === d.label ? 1 : 0.3);
      hover(g.append("circle").attr("r", d => r(d.size)).attr("fill", d => d.y < 0 ? P.loss : P.gain).attr("fill-opacity", 0.75).attr("stroke", P.bg).attr("stroke-width", 2),
        d => `<b>${d.label}</b><br>Marketing ${pct(d.x)} of revenue<br>Operating margin ${pct(d.y)}<br>Revenue ${money(d.size, 2)}`);
      g.append("text").attr("class", "lab").attr("x", d => r(d.size) + 6).attr("dy", "0.35em").attr("font-weight", 600).text(d => d.label);
      if (o.note) text(svg, m.l + 4, m.t - 14, o.note, "lab small");
    });
  }

  // ===== 8. Line chart (optional shaded gap between two series) =====
  function lines(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const xs = data.x, S = data.series;
      const m = { t: 18, r: W < 480 ? 74 : 96, b: 28, l: 52 };
      const all = S.flatMap(s => s.values);
      const lo = d3.min(all), hi = d3.max(all), pad = (hi - lo) * 0.15 || hi * 0.1;
      const x = d3.scalePoint(xs, [m.l, W - m.r]);
      const y = d3.scaleLinear(o.zero ? [0, hi * 1.1] : [lo - pad, hi + pad], [H - m.b, m.t]).nice();
      gridY(svg, y, m.l, W - m.r, 5, o.fmt === "pct" ? v => Math.round(v * 100) + "%" : short);
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).tickSize(0).tickPadding(10)).call(g => g.select(".domain").remove());
      const f = FMT[o.fmt || "money"];
      if (o.gap) {
        const [a, b] = o.gap.map(n => S.find(s => s.name === n));
        svg.append("path").datum(xs.map((v, i) => i)).attr("fill", P.loss).attr("fill-opacity", 0.12)
          .attr("d", d3.area().x(i => x(xs[i])).y0(i => y(b.values[i])).y1(i => y(a.values[i])));
        const i = xs.length - 1, gapV = a.values[i] - b.values[i];
        if (Math.abs(y(a.values[i]) - y(b.values[i])) > 24 && xs.length > 1)
          text(svg, x(xs[Math.max(0, i - 1)]), (y(a.values[i]) + y(b.values[i])) / 2, (gapV < 0 ? "Loss " : "Profit ") + money(Math.abs(gapV)) + " in " + xs[i])
            .attr("text-anchor", "middle").attr("dy", "0.35em").attr("font-weight", 600).style("fill", P.loss);
      }
      S.forEach(s => {
        svg.append("path").datum(s.values).attr("fill", "none").attr("stroke", s.color).attr("stroke-width", s.width || 2.5)
          .attr("d", d3.line().x((v, i) => x(xs[i])).y(v => y(v)));
        svg.append("g").selectAll("circle").data(s.values).join("circle").attr("cx", (v, i) => x(xs[i])).attr("cy", v => y(v)).attr("r", 3.5).attr("fill", s.color).attr("stroke", P.bg).attr("stroke-width", 1.5);
        text(svg, x(xs[xs.length - 1]) + 8, y(s.values[s.values.length - 1]), s.name).attr("dy", "0.35em").attr("font-weight", s.bold ? 600 : 400);
      });
      const hl = svg.append("line").attr("stroke", P.mute).attr("y1", m.t).attr("y2", H - m.b).style("opacity", 0);
      svg.append("rect").attr("x", m.l - 20).attr("width", W - m.l - m.r + 40).attr("height", H).attr("fill", "transparent")
        .on("pointermove", e => {
          const [px] = d3.pointer(e), i = d3.minIndex(xs, v => Math.abs(x(v) - px));
          hl.attr("x1", x(xs[i])).attr("x2", x(xs[i])).style("opacity", 1);
          show(e, `<b>${xs[i]}</b><br>` + S.map(s => `${s.name}: ${f(s.values[i])}`).join("<br>") + (data.extra ? "<br>" + data.extra[i] : ""));
        }).on("pointerleave", () => { hl.style("opacity", 0); hide(); });
    });
  }

  // ===== 9. Heatmap with diverging scale and legend =====
  function heat(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const m = { t: 22, r: 8, b: 46, l: W < 480 ? 86 : 104 };
      const x = d3.scaleBand(data.cols, [m.l, W - m.r]).padding(0.06);
      const y = d3.scaleBand(data.rows, [m.t, H - m.b]).padding(0.08);
      const lim = o.limit || 0.55;
      const col = d3.scaleDiverging([-lim, 0, lim], d3.interpolateRdBu);
      svg.append("g").selectAll("text").data(data.cols).join("text").attr("x", c => x(c) + x.bandwidth() / 2).attr("y", 14).attr("text-anchor", "middle").style("fill", P.mute).text(c => c);
      const on = r => !o.highlight || r.startsWith(o.highlight);
      svg.append("g").selectAll("text").data(data.rows).join("text").attr("x", 0).attr("y", r => y(r) + y.bandwidth() / 2).attr("dy", "0.35em").attr("opacity", r => on(r) ? 1 : 0.35).text(r => r);
      const c = svg.append("g").selectAll("g").data(data.cells).join("g").attr("transform", d => `translate(${x(d.c)},${y(d.r)})`).attr("opacity", d => on(d.r) ? 1 : 0.25);
      c.append("rect").attr("width", x.bandwidth()).attr("height", y.bandwidth()).attr("rx", 3).attr("fill", d => col(Math.max(-lim, Math.min(lim, d.v))));
      c.append("text").attr("x", x.bandwidth() / 2).attr("y", y.bandwidth() / 2).attr("dy", "0.35em").attr("text-anchor", "middle")
        .style("fill", d => Math.abs(d.v) > lim * 0.55 ? "#fff" : P.ink).style("font-size", W < 480 ? "11px" : "13px").text(d => Math.round(d.v * 100) + "%");
      hover(c, d => `<b>${d.r}, ${d.c}</b><br>Revenue ${money(d.rev)}<br>Operating profit <b>${money(d.nop)}</b><br>Operating margin ${pct(d.v)}`);
      // legend
      const lw = Math.min(280, W - m.l - m.r), lx = m.l, ly = H - 26;
      const defs = svg.append("defs").append("linearGradient").attr("id", id + "g");
      d3.range(0, 1.01, 0.1).forEach(t => defs.append("stop").attr("offset", t).attr("stop-color", col(-lim + 2 * lim * t)));
      svg.append("rect").attr("x", lx).attr("y", ly).attr("width", lw).attr("height", 10).attr("rx", 2).attr("fill", `url(#${id}g)`);
      const ls = d3.scaleLinear([-lim, lim], [lx, lx + lw]);
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${ly + 10})`).call(d3.axisBottom(ls).tickValues([-0.5, -0.25, 0, 0.25, 0.5].filter(t => Math.abs(t) <= lim)).tickSize(4).tickFormat(v => Math.round(v * 100) + "%")).call(g => g.select(".domain").remove());
      text(svg, lx + lw + 10, ly + 9, "Operating margin", "small").style("fill", P.mute);
    });
  }

  // ===== 10. Waterfall: start, changes, end =====
  function waterfall(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const wf = v => {
        const a = Math.abs(v), s = v < 0 ? "−" : "";
        return a >= 1e6 ? s + (a / 1e6).toFixed(2) + "M" : a >= 1e3 ? s + Math.round(a / 1e3) + "k" : s + Math.round(a);
      };
      let run = 0;
      const steps = data.map(s => {
        if (s.total) { run = s.value; return { ...s, a: 0, b: s.value }; }
        const a = run; run += s.value; return { ...s, a, b: run };
      });
      const m = { t: 24, r: 10, b: 44, l: 54 };
      const vals = steps.flatMap(s => [s.a, s.b]).concat(0);
      const lo = d3.min(vals), hi = d3.max(vals), pad = (hi - lo) * 0.14 || 1;
      const y = d3.scaleLinear([lo < 0 ? lo - pad : 0, hi > 0 ? hi + pad : pad * 0.5], [H - m.b, m.t]).nice();
      const x = d3.scaleBand(steps.map(s => s.label), [m.l, W - m.r]).padding(0.28);
      gridY(svg, y, m.l, W - m.r, 5, short);
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", P.ink);
      const color = s => s.total ? (s.value < 0 ? "#7a1d24" : "#08365e") : (s.value >= 0 ? P.gain : P.loss);
      steps.forEach((s, i) => {
        if (i < steps.length - 1) svg.append("line").attr("x1", x(s.label) + x.bandwidth()).attr("x2", x(steps[i + 1].label))
          .attr("y1", y(s.b)).attr("y2", y(s.b)).attr("stroke", P.mute).attr("stroke-dasharray", "3 3");
      });
      const zero = s => !s.total && Math.abs(s.value) < 0.5;
      hover(svg.append("g").selectAll("rect").data(steps.filter(s => !zero(s))).join("rect").attr("x", s => x(s.label)).attr("width", x.bandwidth())
        .attr("y", s => Math.min(y(s.a), y(s.b))).attr("height", s => Math.max(3, Math.abs(y(s.a) - y(s.b)))).attr("rx", 3).attr("fill", color),
        s => `<b>${s.label.replace("\n", " ")}</b><br>${s.total ? money(s.value) : signed(money, s.value)}${s.note ? "<br>" + s.note : ""}`);
      // value labels: above a bar that ends higher, below one that ends lower; totals by their far end
      svg.append("g").selectAll("text").data(steps).join("text").attr("class", "lab").attr("text-anchor", "middle")
        .attr("x", s => x(s.label) + x.bandwidth() / 2)
        .attr("y", s => {
          if (zero(s)) return y(s.a) - 7;
          const down = s.total ? s.value < 0 : s.value < 0;
          return down ? Math.max(y(s.a), y(s.b)) + 15 : Math.min(y(s.a), y(s.b)) - 7;
        })
        .attr("font-weight", s => s.total ? 600 : 400).style("font-size", W < 480 ? "11px" : "13px")
        .style("fill", s => zero(s) ? P.mute : P.ink)
        .text(s => zero(s) ? "no change" : s.total ? wf(s.value) : (s.value > 0 ? "+" : "") + wf(s.value));
      const lab = svg.append("g").selectAll("text").data(steps).join("text").attr("text-anchor", "middle")
        .attr("y", H - m.b + 18).style("font-size", W < 480 ? "11px" : "13px");
      lab.each(function (s) {
        s.label.split("\n").forEach((t, i) => d3.select(this).append("tspan").attr("x", x(s.label) + x.bandwidth() / 2).attr("dy", i ? "1.15em" : 0).text(t));
      });
    });
  }

  // ===== 11. Pareto: sorted bars + cumulative share, on one aligned scale =====
  function pareto(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const d = data.slice().sort((a, b) => b.value - a.value), total = d3.sum(d, v => v.value);
      let c = 0; d.forEach(v => { c += v.value; v.cum = c; });
      const m = { t: 20, r: 44, b: 46, l: 52 };
      const x = d3.scaleBand(d.map(v => v.label), [m.l, W - m.r]).padding(0.25);
      const y = d3.scaleLinear([0, total], [H - m.b, m.t]);
      gridY(svg, y, m.l, W - m.r, 5, short);
      svg.append("g").attr("class", "ax").attr("transform", `translate(${W - m.r},0)`)
        .call(d3.axisRight(y).tickValues([0, .2, .4, .6, .8, 1].map(t => t * total)).tickSize(0).tickPadding(6).tickFormat(v => Math.round(v / total * 100) + "%"))
        .call(g => g.select(".domain").remove());
      hover(svg.append("g").selectAll("rect").data(d).join("rect").attr("x", v => x(v.label)).attr("width", x.bandwidth())
        .attr("y", v => y(v.value)).attr("height", v => y(0) - y(v.value)).attr("rx", 3)
        .attr("fill", (v, i) => v.cum - v.value < total * 0.8 ? P.loss : P.grey),
        v => `<b>${v.label}</b><br>Loss ${money(v.value)}<br>${pct(v.value / total)} of all losses<br>Cumulative ${pct(v.cum / total)}`);
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(total * 0.8)).attr("y2", y(total * 0.8)).attr("stroke", P.mute).attr("stroke-dasharray", "4 3");
      text(svg, m.l + 4, y(total * 0.8) - 6, "80% of losses", "lab small");
      svg.append("path").datum(d).attr("fill", "none").attr("stroke", P.ink).attr("stroke-width", 2)
        .attr("d", d3.line().x(v => x(v.label) + x.bandwidth() / 2).y(v => y(v.cum)));
      svg.append("g").selectAll("circle").data(d).join("circle").attr("cx", v => x(v.label) + x.bandwidth() / 2).attr("cy", v => y(v.cum)).attr("r", 4).attr("fill", P.ink).attr("stroke", P.bg).attr("stroke-width", 1.5);
      const lab = svg.append("g").selectAll("text").data(d).join("text").attr("text-anchor", "middle").attr("y", H - m.b + 16).style("font-size", W < 520 ? "11px" : "13px");
      lab.each(function (v) {
        const parts = W < 520 ? [v.short || v.label] : v.label.split(" ");
        parts.forEach((t, i) => d3.select(this).append("tspan").attr("x", x(v.label) + x.bandwidth() / 2).attr("dy", i ? "1.15em" : 0).text(t));
      });
      svg.append("g").selectAll("text.v").data(d).join("text").attr("class", "lab small").attr("text-anchor", "middle")
        .attr("x", v => x(v.label) + x.bandwidth() / 2).attr("y", v => y(v.value) - 6)
        .text(v => short(v.value));
    });
  }

  // ===== 12. Bullet chart: actual against target (lower is better) =====
  function bullet(id, data, o) {
    mount(id, o, (svg, W, H) => {
      const m = { t: 20, r: 60, b: 26, l: 92 };
      const max = o.max || d3.max(data, d => d.actual) * 1.2;
      const x = d3.scaleLinear([0, max], [m.l, W - m.r]);
      const y = d3.scaleBand(data.map(d => d.label), [m.t, H - m.b]).padding(0.3);
      const bands = o.bands; // [[upper, colour, label]]
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(5).tickSize(0).tickPadding(8).tickFormat(v => Math.round(v * 100) + "%")).call(g => g.select(".domain").remove());
      data.forEach(d => {
        const g = svg.append("g").attr("opacity", !o.highlight || o.highlight === d.label ? 1 : 0.35);
        let lo = 0;
        bands.forEach(([up, c]) => { g.append("rect").attr("x", x(lo)).attr("width", x(up) - x(lo)).attr("y", y(d.label)).attr("height", y.bandwidth()).attr("fill", c); lo = up; });
        const bh = y.bandwidth() * 0.4;
        hover(g.append("rect").datum(d).attr("x", x(0)).attr("width", x(d.actual) - x(0)).attr("y", y(d.label) + (y.bandwidth() - bh) / 2).attr("height", bh)
          .attr("fill", d.actual > d.target ? P.loss : P.gain),
          d => `<b>${d.label}</b><br>Marketing: ${pct(d.actual)} of revenue<br>Target: ${pct(d.target)}<br>${d.actual > d.target ? "Above target by " + pct(d.actual - d.target) : "Within target"}`);
        g.append("line").attr("x1", x(d.target)).attr("x2", x(d.target)).attr("y1", y(d.label) + 2).attr("y2", y(d.label) + y.bandwidth() - 2).attr("stroke", P.ink).attr("stroke-width", 3);
        text(g, m.l - 8, y(d.label) + y.bandwidth() / 2, d.label, "").attr("dy", "0.35em").attr("text-anchor", "end");
        text(g, W - m.r + 6, y(d.label) + y.bandwidth() / 2, pct(d.actual), "").attr("dy", "0.35em").attr("font-weight", 600).style("fill", d.actual > d.target ? P.loss : P.gain);
      });
      text(svg, x(data[0].target), m.t - 6, "Target " + pct(data[0].target), "lab small").attr("text-anchor", "middle");
    });
  }

  return { bar, stacked, grouped, costStack, hist, scatter, bubble, lines, heat, waterfall, pareto, bullet, P };
})();

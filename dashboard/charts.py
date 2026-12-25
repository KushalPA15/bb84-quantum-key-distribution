"""
charts.py - Altair chart builders for the dashboard.

Every function takes plain Python data produced by the simulator and returns
an Altair chart. No simulation happens here.
"""

import altair as alt
import numpy as np
import pandas as pd

BLUE, ORANGE, GREEN, RED, GREY = "#257de0", "#f47230", "#2da44e", "#cf222e", "#8c959f"


def bit_strip(rows, title):
    """Grid of coloured cells: one row per named bit array, one column per
    position. `rows` is a list of (name, values, kind) with kind 'bit',
    'basis', 'flag' (True = highlight) or 'eve' (-1 = not intercepted)."""
    records = []
    for name, values, kind in rows:
        for i, v in enumerate(values):
            v = int(v)
            if kind == "basis":
                label = "Z" if v == 0 else "X"
            elif kind == "flag":
                label = "yes" if v else "no"
            elif kind == "eve":
                label = "-" if v < 0 else str(v)
            else:
                label = str(v)
            records.append({"row": name, "position": i, "value": label})
    df = pd.DataFrame(records)
    n = len(rows[0][1])
    colour = alt.Color(
        "value:N", legend=alt.Legend(title=None, orient="bottom"),
        scale=alt.Scale(
            domain=["0", "1", "Z", "X", "yes", "no", "-"],
            range=["#dbe9fb", BLUE, "#ffe1cc", ORANGE, RED, "#f6f8fa",
                   "#ffffff"]))
    base = alt.Chart(df).encode(
        x=alt.X("position:O", title="Position",
                axis=alt.Axis(labels=n <= 64, ticks=False)),
        y=alt.Y("row:N", title=None, sort=[r[0] for r in rows]),
    )
    chart = base.mark_rect(stroke="white", strokeWidth=1).encode(
        color=colour, tooltip=["row", "position", "value"])
    if n <= 48:
        chart = chart + base.mark_text(fontSize=10).encode(text="value:N")
    return chart.properties(title=title, height=28 * len(rows) + 10,
                            width="container")


def qber_gauge(sample_qber, true_qber, theory_qber, threshold):
    """Horizontal band showing the measured QBER against the abort limit."""
    top = max(0.3, sample_qber + 0.05, true_qber + 0.05)
    zones = pd.DataFrame([
        {"start": 0, "end": threshold, "zone": "Accept region"},
        {"start": threshold, "end": top, "zone": "Abort region"},
    ])
    bg = alt.Chart(zones).mark_rect(opacity=0.22).encode(
        x=alt.X("start:Q", title="QBER", axis=alt.Axis(format="%"),
                scale=alt.Scale(domain=[0, top])),
        x2="end:Q",
        color=alt.Color("zone:N", scale=alt.Scale(
            domain=["Accept region", "Abort region"], range=[GREEN, RED]),
            legend=alt.Legend(title=None, orient="bottom")),
    )
    marks = pd.DataFrame([
        {"marker": "Sample QBER (public estimate)", "qber": sample_qber},
        {"marker": "True QBER (simulation only)", "qber": true_qber},
        {"marker": "Theory", "qber": theory_qber},
    ])
    ticks = alt.Chart(marks).mark_tick(thickness=4, size=46).encode(
        x="qber:Q",
        color=alt.Color("marker:N", scale=alt.Scale(
            range=["#191919", BLUE, GREY]),
            legend=alt.Legend(title=None, orient="bottom")),
        tooltip=["marker", alt.Tooltip("qber:Q", format=".2%")],
    )
    rule = alt.Chart(pd.DataFrame({"t": [threshold]})).mark_rule(
        strokeDash=[5, 3], color=RED, size=2).encode(x="t:Q")
    return alt.layer(bg, rule, ticks).resolve_scale(color="independent") \
        .properties(height=70, width="container")


def key_comparison(alice, bob_before, bob_after, limit=128):
    """Alice's key vs Bob's key before and after error correction, with
    error positions highlighted."""
    n = min(limit, len(alice))
    a, b0, b1 = alice[:n], bob_before[:n], bob_after[:n]
    return bit_strip([
        ("Alice", a, "bit"),
        ("Bob before", b0, "bit"),
        ("Error before?", a != b0, "flag"),
        ("Bob after", b1, "bit"),
        ("Error after?", a != b1, "flag"),
    ], f"First {n} bits entering error correction")


def stage_bars(stage_lengths):
    df = pd.DataFrame({"stage": list(stage_lengths),
                       "bits": list(stage_lengths.values())})
    bars = alt.Chart(df).mark_bar(color=BLUE).encode(
        x=alt.X("stage:N", sort=list(df["stage"]), title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=160)),
        y=alt.Y("bits:Q", title="Bits"),
        tooltip=["stage", "bits"],
    )
    text = bars.mark_text(dy=-8).encode(text="bits:Q")
    return (bars + text).properties(height=280, width="container",
                                    title="Key length after each stage")


def reduction_waterfall(steps):
    """steps: list of (label, bits_removed) starting with ('Qubits sent', n)."""
    level = steps[0][1]
    records = [{"step": steps[0][0], "start": 0, "end": level,
                "kind": "Start", "bits": level}]
    for label, removed in steps[1:]:
        removed = min(max(0.0, float(removed)), level)
        records.append({"step": label, "start": level - removed, "end": level,
                        "kind": "Removed", "bits": round(removed, 1)})
        level -= removed
    records.append({"step": "Final key", "start": 0, "end": level,
                    "kind": "Final", "bits": round(level, 1)})
    df = pd.DataFrame(records)
    order = list(df["step"])
    bars = alt.Chart(df).mark_bar().encode(
        y=alt.Y("step:N", sort=order, title=None,
                axis=alt.Axis(labelLimit=220)),
        x=alt.X("start:Q", title="Bits"), x2="end:Q",
        color=alt.Color("kind:N", scale=alt.Scale(
            domain=["Start", "Removed", "Final"], range=[GREY, ORANGE, BLUE]),
            legend=None),
        tooltip=["step", "bits"],
    )
    text = alt.Chart(df).mark_text(align="left", dx=4).encode(
        y=alt.Y("step:N", sort=order), x="end:Q", text="bits:Q")
    return (bars + text).properties(height=260, width="container",
                                    title="Where the bits go")


def agreement_bars(before, after):
    rows = [{"stage": "Before hashing", "agreement": before}]
    if after is not None:
        rows.append({"stage": "After hashing", "agreement": after})
    df = pd.DataFrame(rows)
    bars = alt.Chart(df).mark_bar(size=60).encode(
        x=alt.X("stage:N", title=None, axis=alt.Axis(labelAngle=0),
                sort=list(df["stage"])),
        y=alt.Y("agreement:Q", title="Eve's bits matching Alice",
                scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
        color=alt.Color("stage:N", scale=alt.Scale(
            domain=["Before hashing", "After hashing"],
            range=[ORANGE, BLUE]), legend=None),
        tooltip=[alt.Tooltip("agreement:Q", format=".1%")],
    )
    text = bars.mark_text(dy=-8).encode(
        text=alt.Text("agreement:Q", format=".1%"))
    rule = alt.Chart(pd.DataFrame({"y": [0.5]})).mark_rule(
        strokeDash=[4, 3], color=GREY).encode(y="y:Q")
    return (bars + text + rule).properties(height=260, width="container")


def toeplitz_heatmap(matrix):
    rows, cols = matrix.shape
    df = pd.DataFrame([{"row": i, "col": j, "bit": int(matrix[i, j])}
                       for i in range(rows) for j in range(cols)])
    return alt.Chart(df).mark_rect(stroke="white", strokeWidth=0.5).encode(
        x=alt.X("col:O", axis=None), y=alt.Y("row:O", axis=None),
        color=alt.Color("bit:N", scale=alt.Scale(domain=[0, 1],
                                                 range=["#f6f8fa", BLUE]),
                        legend=None),
    ).properties(height=rows * 14, width="container")


def measured_vs_theory(df, x, y, theory, x_title, y_title, series=None,
                       threshold=None, x_format="%", y_format="%"):
    """Measured points with 95% error bars, theory line, optional limit."""
    colour = alt.Color(f"{series}:N", title=None,
                       legend=alt.Legend(orient="bottom")) \
        if series else alt.value(BLUE)
    x_enc = alt.X(f"{x}:Q", title=x_title, axis=alt.Axis(format=x_format))
    layers = []
    if theory:
        enc = {"x": x_enc, "y": alt.Y(f"{theory}:Q", title=y_title),
               "color": colour if series else alt.value(GREY)}
        layers.append(alt.Chart(df).mark_line(strokeDash=[6, 3],
                                              opacity=0.7).encode(**enc))
    if "margin_95" in df:
        d = df.assign(lo=(df[y] - df["margin_95"]).clip(lower=0),
                      hi=df[y] + df["margin_95"])
        layers.append(alt.Chart(d).mark_errorbar().encode(
            x=x_enc, y=alt.Y("lo:Q", title=y_title), y2="hi:Q",
            color=colour))
    layers.append(alt.Chart(df).mark_point(filled=True, size=80).encode(
        x=x_enc,
        y=alt.Y(f"{y}:Q", title=y_title, axis=alt.Axis(format=y_format)),
        color=colour, tooltip=list(df.columns)))
    if threshold is not None:
        layers.append(alt.Chart(pd.DataFrame({"t": [threshold]})).mark_rule(
            strokeDash=[5, 3], color=RED).encode(y="t:Q"))
    return alt.layer(*layers).properties(height=320, width="container")


def bits_to_hex(bits):
    bits = np.asarray(bits, dtype=np.uint8)
    if bits.size == 0:
        return ""
    pad = (-bits.size) % 8
    return np.packbits(np.concatenate([bits, np.zeros(pad, np.uint8)])) \
        .tobytes().hex()

"""Plotly-Abbildungen (Achsen gesperrt, Stil der Seite). Stücklisten sind Graphen mit der Tiefe senkrecht: Low-Level-Code von oben (0) nach unten."""

import plotly.graph_objects as go

import sle_constants as C
from sle_evaluation import ganz
from sle_struktur import vaeter

_SCHRIFT = dict(size=12)


def _layout(fig, height, **kw):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)", font=_SCHRIFT, **kw)
    return fig


def build_dag(bom, code, wege, mit_mengen=True):
    """Stückliste als Graph: y = Low-Level-Code (Tiefe senkrecht), Teile mit mehreren Vätern in der Warnfarbe. Für höchstens DAG_ZEICHNUNG_MAX Teile."""
    n = len(bom.kids)
    ebenen = {}
    for p in range(n):
        ebenen.setdefault(code[p], []).append(p)
    pos = {}
    for l, ps in ebenen.items():
        for i, p in enumerate(ps):
            pos[p] = (i - (len(ps) - 1) / 2, -l)
    nv = vaeter(bom)
    ex, ey = [], []
    for p in range(n):
        for ch, _q in bom.kids[p]:
            ex += [pos[p][0], pos[ch][0], None]
            ey += [pos[p][1], pos[ch][1], None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color=C.COLOR_OTHER, width=1.2), hoverinfo="skip", showlegend=False))
    if mit_mengen:
        for p in range(n):
            for ch, q in bom.kids[p]:
                if q > 1:
                    fig.add_annotation(x=(pos[p][0] + pos[ch][0]) / 2, y=(pos[p][1] + pos[ch][1]) / 2, text=str(q), showarrow=False, font=dict(size=10),
                                       bgcolor="rgba(255,255,255,0.88)")
    geteilt = [p for p in range(n) if len(nv[p]) > 1]
    einzeln = [p for p in range(n) if len(nv[p]) <= 1]
    for ps, farbe, name in ((einzeln, C.COLOR_ONE, "ein Vater (oder Enderzeugnis)"), (geteilt, C.COLOR_SHARED, "mehrere Väter")):
        if not ps:
            continue
        fig.add_trace(go.Scatter(
            x=[pos[p][0] for p in ps], y=[pos[p][1] for p in ps], mode="markers+text", text=[bom.names[p] for p in ps], textposition="top center", name=name,
            marker=dict(size=16, color=farbe), customdata=[[code[p], wege[p], len(nv[p])] for p in ps],
            hovertemplate="%{text}<br>Low-Level-Code %{customdata[0]}<br>Wege %{customdata[1]}<br>Väter %{customdata[2]}<extra></extra>",
            selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
        ))
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, autorange=True)
    return _layout(fig, 170 + 70 * (max(ebenen) + 1), legend=dict(orientation="h", y=-0.02))


def build_levels(bom, code, wege):
    """Teile und Besuche je Low-Level-Code (logarithmische Achse): wo die Besuche den Teilen davonlaufen."""
    stufen = sorted(set(code))
    teile = [sum(1 for p in range(len(bom.kids)) if code[p] == s) for s in stufen]
    besuche = [float(sum(wege[p] for p in range(len(bom.kids)) if code[p] == s)) for s in stufen]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=stufen, y=teile, name="Teile (Einheiten)", marker_color=C.COLOR_LINE))
    fig.add_trace(go.Bar(x=stufen, y=besuche, name="Besuche naiv", marker_color=C.COLOR_SHARED))
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=1.12))
    fig.update_xaxes(title_text="Low-Level-Code (Stufe)", dtick=1, fixedrange=True)
    fig.update_yaxes(title_text="Anzahl je Stufe (log)", type="log", fixedrange=True)
    return _layout(fig, 300)


def build_faktoren(zellen):
    """Faktor größter durch kleinster Median der Besuche über rho je Zelle (c, L), logarithmisch."""
    namen = [f"c = {z['c']}, L = {z['L']}" for z in zellen]
    fig = go.Figure(go.Bar(x=namen, y=[z["faktor"] for z in zellen], marker_color=C.COLOR_LINE, text=[f"{z['faktor']:.1f}".replace(".", ",") for z in zellen], textposition="outside"))
    fig.update_yaxes(title_text="Faktor über rho (log)", type="log", fixedrange=True, range=[0, 1.9])
    fig.update_xaxes(fixedrange=True)
    return _layout(fig, 300)


def build_zerlegung(zeilen):
    """Faktor über rho je Variante des Generators (Abschalten je einer Eigenschaft), logarithmisch."""
    fig = go.Figure(go.Bar(y=[z["variante"] for z in zeilen][::-1], x=[z["faktor"] for z in zeilen][::-1], orientation="h", marker_color=C.COLOR_ONE,
                           text=[f"{z['faktor']:.1f}".replace(".", ",") for z in zeilen][::-1], textposition="outside"))
    fig.update_xaxes(title_text="Faktor größter ÷ kleinster Median der Besuche über rho (log)", type="log", fixedrange=True, range=[-0.1, 2.6])
    fig.update_yaxes(fixedrange=True, automargin=True)
    return _layout(fig, 60 + 38 * len(zeilen))


def build_besuche_gegen_einheiten(besuche, einheiten):
    """Zwei Balken in einer Zähleinheit je Balken: Besuche naiv und Einheiten DAG (logarithmisch); zeigt nur die Größenordnung."""
    fig = go.Figure(go.Bar(x=["Besuche naiv", "Einheiten DAG"], y=[float(besuche), float(einheiten)], marker_color=[C.COLOR_SHARED, C.COLOR_LINE],
                           text=[ganz(besuche) if besuche < 10 ** 12 else f"{besuche:.2e}", ganz(einheiten)], textposition="outside"))
    fig.update_yaxes(type="log", fixedrange=True, title_text="Anzahl (log)")
    fig.update_xaxes(fixedrange=True)
    return _layout(fig, 260)

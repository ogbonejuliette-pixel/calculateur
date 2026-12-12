from __future__ import annotations

import re

import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import sympy as sp
from flask import Flask, render_template_string, request

app = Flask(__name__)
X = sp.Symbol("x")
SAFE_POLYNOMIAL = re.compile(r"^[0-9xX+\-*/().^\s]+$")

PAGE = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gestionnaire de polynômes</title>
<style>
:root{color-scheme:dark;--bg:#101419;--panel:#1a222b;--muted:#9eacba;--blue:#3498db;--orange:#e67e22;--green:#2ecc71}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#f4f7fa;font:16px system-ui,Segoe UI,sans-serif}
main{max-width:1200px;margin:28px auto;padding:0 18px}.heading{margin-bottom:20px}.heading p,.hint{color:var(--muted)}
h1{margin:0 0 6px;font-size:clamp(1.6rem,4vw,2.3rem)}h2{font-size:1.1rem;margin:0 0 14px}
.grid{display:grid;grid-template-columns:minmax(280px,390px) minmax(0,1fr);gap:18px}.panel{background:var(--panel);border:1px solid #2a3540;border-radius:12px;padding:18px;margin-bottom:18px}
label{display:block;font-size:.9rem;color:#cfdae4;margin:10px 0 5px}input,select{width:100%;padding:10px 11px;border:1px solid #42505e;border-radius:7px;background:#111820;color:white;font:inherit}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.buttons{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}button{border:0;border-radius:7px;background:var(--blue);color:white;padding:10px 13px;font-weight:650;font-size:.9rem;cursor:pointer}button:hover{filter:brightness(1.12)}button.secondary{background:#465462}button.green{background:#189b69}button.purple{background:#8652a5}
.polys{display:grid;grid-template-columns:1fr 1fr;gap:10px}.poly{padding:14px;border-radius:9px;background:#111820;overflow-wrap:anywhere}.poly b{display:block;margin-bottom:6px}.p{color:var(--blue)}.q{color:var(--orange)}.result{white-space:pre-wrap;line-height:1.55;color:#e7edf2}.notice{background:#482b1d;color:#ffd5b8;padding:12px;border-radius:8px;margin-bottom:16px}.chart{min-height:350px}.hint{font-size:.85rem}
@media(max-width:820px){.grid{grid-template-columns:1fr}.chart{min-height:300px}}
</style></head><body><main>
<header class="heading"><h1>Gestionnaire de polynômes</h1><p>Construis P(x) et Q(x), effectue les opérations et visualise leurs courbes.</p></header>
{% if error %}<div class="notice">{{ error }}</div>{% endif %}
<div class="grid"><section>
<form method="post" class="panel"><h2>Polynômes</h2>
<label for="p">P(x)</label><input id="p" name="p" value="{{ p }}" placeholder="x**3 - 5*x + 2" required>
<label for="q">Q(x)</label><input id="q" name="q" value="{{ q }}" placeholder="2*x + 1" required>
<p class="hint">Utilise x, les nombres, +, -, *, /, les parenthèses et ** pour les puissances (ex. x**3 - 5*x + 2).</p>
<h2 style="margin-top:20px">Ajouter un monôme</h2><div class="two"><div><label for="target">Modifier</label><select id="target" name="target"><option value="p">P(x)</option><option value="q">Q(x)</option></select></div><div><label for="coeff">Coefficient</label><input id="coeff" name="coeff" value="2"></div></div>
<label for="degree">Degré</label><input id="degree" name="degree" type="number" min="0" max="30" value="1">
<div class="buttons"><button class="green" name="action" value="add">Ajouter le monôme</button></div>
<h2 style="margin-top:22px">Opérations</h2><div class="buttons">
<button name="action" value="sum">P + Q</button><button name="action" value="sub">P − Q</button><button name="action" value="mul">P × Q</button><button name="action" value="div">Division euclidienne</button>
</div>
<div class="two" style="margin-top:15px"><div><label for="point">Évaluer en x =</label><input id="point" name="point" value="2"></div><div><label for="a">Borne a</label><input id="a" name="a" value="-2"></div></div>
<label for="b">Borne b</label><input id="b" name="b" value="2">
<div class="buttons"><button class="purple" name="action" value="integral_p">Intégrale de P</button><button class="purple" name="action" value="integral_q">Intégrale de Q</button><button name="action" value="evaluate">Évaluer P et Q</button><button class="secondary" name="action" value="analyse">Analyser P</button></div>
</form></section><section>
<div class="panel"><h2>Polynômes actuels</h2><div class="polys"><div class="poly"><b class="p">P(x)</b>{{ p_display }}</div><div class="poly"><b class="q">Q(x)</b>{{ q_display }}</div></div></div>
{% if result %}<div class="panel"><h2>Résultat</h2><div class="result">{{ result }}</div></div>{% endif %}
<div class="panel"><h2>Graphique</h2><div class="chart">{{ chart|safe }}</div></div>
</section></div></main></body></html>"""


def parse_polynomial(value: str) -> sp.Expr:
    value = value.strip().replace("^", "**")
    if not value or not SAFE_POLYNOMIAL.fullmatch(value):
        raise ValueError("Formule invalide. Utilise uniquement x, des nombres et les opérateurs autorisés.")
    expr = sp.sympify(value, locals={"x": X})
    if expr.free_symbols - {X}:
        raise ValueError("La seule variable autorisée est x.")
    if not sp.Poly(expr, X).is_univariate:
        raise ValueError("Saisis un polynôme en x.")
    return sp.expand(expr)


def make_chart(p: sp.Expr, q: sp.Expr) -> str:
    xs = np.linspace(-5, 5, 401)
    fig = go.Figure()
    for expr, label, color in ((p, "P(x)", "#3498db"), (q, "Q(x)", "#e67e22")):
        fn = sp.lambdify(X, expr, modules="numpy")
        ys = np.asarray(fn(xs))
        if ys.ndim == 0:
            ys = np.full_like(xs, ys.item(), dtype=float)
        ys = np.asarray(ys, dtype=float)
        ys[~np.isfinite(ys)] = np.nan
        ys[np.abs(ys) > 1e6] = np.nan
        fig.add_trace(go.Scatter(x=xs, y=ys, name=label, mode="lines", line={"color": color, "width": 3}))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1a222b", plot_bgcolor="#111820", margin={"l": 45, "r": 15, "t": 10, "b": 40}, legend={"orientation": "h"}, xaxis_title="x", yaxis_title="y", height=390)
    fig.update_xaxes(zeroline=True, zerolinecolor="#687582", gridcolor="#29333d")
    fig.update_yaxes(zeroline=True, zerolinecolor="#687582", gridcolor="#29333d")
    return pio.to_html(fig, full_html=False, include_plotlyjs="cdn", config={"responsive": True})


@app.route("/", methods=["GET", "POST"])
def index():
    p_text = request.form.get("p", "3*x**2 + 5*x - 2")
    q_text = request.form.get("q", "0")
    result = ""
    error = ""
    try:
        p, q = parse_polynomial(p_text), parse_polynomial(q_text)
        action = request.form.get("action", "")
        if request.method == "POST":
            if action == "add":
                coeff = parse_polynomial(request.form.get("coeff", "0"))
                degree = int(request.form.get("degree", "0"))
                if degree < 0 or degree > 30 or coeff.free_symbols:
                    raise ValueError("Le coefficient doit être numérique et le degré compris entre 0 et 30.")
                target = request.form.get("target", "p")
                if target == "q":
                    q = sp.expand(q + coeff * X**degree)
                    q_text = str(q)
                else:
                    p = sp.expand(p + coeff * X**degree)
                    p_text = str(p)
                result = f"Monôme ajouté : {sp.sstr(coeff * X**degree)}"
            elif action == "sum":
                result = f"P(x) + Q(x) = {sp.sstr(sp.expand(p + q))}"
            elif action == "sub":
                result = f"P(x) − Q(x) = {sp.sstr(sp.expand(p - q))}"
            elif action == "mul":
                result = f"P(x) × Q(x) = {sp.sstr(sp.expand(p * q))}"
            elif action == "div":
                if q == 0:
                    raise ValueError("La division par le polynôme nul est impossible.")
                quotient, remainder = sp.div(p, q, domain="QQ")
                result = f"Quotient = {quotient}\nReste = {remainder}"
            elif action == "evaluate":
                point = sp.sympify(request.form.get("point", "0"))
                if point.free_symbols:
                    raise ValueError("Le point d’évaluation doit être numérique.")
                result = f"P({point}) = {p.subs(X, point)}\nQ({point}) = {q.subs(X, point)}"
            elif action in ("integral_p", "integral_q"):
                expr, name = (p, "P") if action == "integral_p" else (q, "Q")
                primitive = sp.integrate(expr, X)
                a, b = sp.sympify(request.form.get("a", "-2")), sp.sympify(request.form.get("b", "2"))
                if a.free_symbols or b.free_symbols:
                    raise ValueError("Les bornes d’intégration doivent être numériques.")
                exact = sp.integrate(expr, (X, a, b))
                result = f"Primitive de {name} : {primitive} + C\nIntégrale sur [{a}, {b}] : {exact} ≈ {sp.N(exact, 6)}"
            elif action == "analyse":
                roots = sp.solve(p, X)
                critical = sp.solve(sp.diff(p, X), X)
                result = f"Racines de P : {roots}\nDérivée : {sp.diff(p, X)}\nPoints critiques (abscisses) : {critical}"
    except Exception as exc:
        error = str(exc) if isinstance(exc, ValueError) else f"Impossible d’effectuer le calcul : {exc}"
        p, q = sp.Integer(0), sp.Integer(0)
        try:
            p = parse_polynomial(p_text)
        except Exception:
            p_text = "0"
        try:
            q = parse_polynomial(q_text)
        except Exception:
            q_text = "0"
    return render_template_string(PAGE, p=p_text, q=q_text, p_display=sp.sstr(p), q_display=sp.sstr(q), result=result, error=error, chart=make_chart(p, q))


if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

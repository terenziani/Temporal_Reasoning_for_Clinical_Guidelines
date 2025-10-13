
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from pathlib import Path
import math
import json
from itertools import zip_longest
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from collections import defaultdict
from json import JSONDecodeError
import matplotlib.transforms as mtransforms



# --- helper: conversione sicura a float ---
def to_float_or_none(v):
    """Restituisce float(v) se numerico, altrimenti None."""
    try:
        f = float(v)
        if np.isnan(f):
            return None
        return f
    except Exception:
        return None


def _load_defaultdict_list(json_path: Path) -> defaultdict:
    """
    Carica un dict {str(key): [float,...]} da JSON e lo rende defaultdict(list) con chiavi numeriche:
      - '123'     -> 123 (int)
      - '123.0'   -> 123 (int)
      - '123.45'  -> 123.45 (float)
    Se file mancante/vuoto/illeggibile -> defaultdict(list) vuoto.
    """
    dd = defaultdict(list)
    if not json_path.exists() or json_path.stat().st_size == 0:
        return dd
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f) or {}
    except (JSONDecodeError, OSError):
        return dd

    if not isinstance(data, dict):
        return dd

    for k, v in data.items():
        # prova a interpretare la chiave come numero
        try:
            kf = float(k)
        except (TypeError, ValueError):
            continue

        # se è "quasi intero" (es. 145.0) -> int, altrimenti float
        if math.isclose(kf, round(kf), rel_tol=0.0, abs_tol=1e-9):
            key = int(round(kf))
        else:
            key = kf

        # normalizza i valori a lista di float
        if isinstance(v, list):
            dd[key].extend(float(x) for x in v)
        elif isinstance(v, (int, float)):
            dd[key].append(float(v))
        # altrimenti ignora
    return dd




# --- path setup  ---
_here = Path(__file__).resolve()
_project_root = next((p.parent for p in _here.parents if p.name == "src"), Path.cwd())
_total_times_dir = _project_root / "total_times"
_total_times_dir.mkdir(parents=True, exist_ok=True)


DOWNLOAD_PATH = _total_times_dir / "download_times.json"
OPTIMIZE_PATH = _total_times_dir / "optimize_times.json"
STORE_PATH = _total_times_dir / "store_times.json"


# --- carico il dizionario: {x: [y1, y2, ...]} ---
dizionario_download_times = _load_defaultdict_list(DOWNLOAD_PATH)
dizionario_optim_times    = _load_defaultdict_list(OPTIMIZE_PATH)
dizionario_store_times    = _load_defaultdict_list(STORE_PATH)



rows = []

# Considero solo le chiavi (x) presenti in TUTTI e 3 i dizionari
common_keys = (
    set(dizionario_download_times.keys())
    & set(dizionario_optim_times.keys())
    & set(dizionario_store_times.keys())
)
common_keys = sorted(common_keys, key=float)

for k in common_keys:
    x_val = float(k)
    down_list  = dizionario_download_times.get(k, []) or []
    opt_list   = dizionario_optim_times.get(k, []) or []
    store_list = dizionario_store_times.get(k, []) or []

    # Allinea per run (indice)
    for d, o, s in zip_longest(down_list, opt_list, store_list, fillvalue=None):
        d = to_float_or_none(d)
        o = to_float_or_none(o)
        s = to_float_or_none(s)

        # Usa solo se tutti e tre i valori esistono e sono numerici
        if (d is None) or (o is None) or (s is None):
            continue

        y_tot = d + o + s
        rows.append((x_val, y_tot))

# --- DataFrame finale con i punti validi ---
df = pd.DataFrame(rows, columns=["x", "y"]).sort_values("x").reset_index(drop=True)

print(f"Numero totale di x considerate: {len(common_keys)}")
print(f"Numero totale di osservazioni: {len(df)}")


####################################################################################################################################
####################################################################################################################################
####################################################################################################################################
# --- Modello polinomiale di grado 3 (stile R) ---

intercetta_nulla=True  #se voglio considerare il modello con intercetta nulla o meno

if intercetta_nulla==True:
    model = smf.ols("y ~ 0 + x + I(x**2) + I(x**3) ", data=df).fit() #forzo l'intercetta a essere 0
else:
    model = smf.ols("y ~ x + I(x**2) + I(x**3) ", data=df).fit()

print(model.summary())

####################################################################################################################################
####################################################################################################################################
####################################################################################################################################


# --- Curva di regressione + scatter ---
x_pred = np.linspace(df["x"].min(), df["x"].max(), 200)
df_pred = pd.DataFrame({"x": x_pred})
y_pred = model.predict(df_pred)

'''
plt.scatter(df["x"], df["y"], label="Observations", alpha=0.6)
plt.plot(x_pred, y_pred, color="red", label="Prediction with Polynomial linear regression")
plt.grid(True)
plt.legend()
plt.show()
'''




# --- METRICHE ---
r2 = model.rsquared
r2_text = f"R² = {r2:.3f}"
r2_pct = f"Explained variance = {r2*100:.1f}%"
n_obs = f"Total observations = {len(df)}"
regressori= f"N° of regressors = {model.df_model:.0f}"
dg_freedom = f"N° degrees of freedom = {model.df_resid:.0f}"


# ----- TABELLA COEFFICIENTI (senza CI) -----
# --- tabella coefficienti ---

coef_table = (
    pd.concat([
        model.params.rename("Coef"),
        model.bse.rename("Std Err"),
        model.pvalues.rename("P>|t|"),
    ], axis=1)
    .reset_index()
    .rename(columns={"index": ""})
)

# --- figura e assi (due colonne uguali) ---
fig, (ax_plot, ax_table) = plt.subplots(1, 2, figsize=(10, 5), gridspec_kw={'width_ratios': [1.5, 0.9]})

# --- GRAFICO A SINISTRA ---
ax_plot.scatter(df["x"], df["y"], label="Observations", alpha=0.6)
ax_plot.plot(x_pred, y_pred, color="red", label="Polynomial fit")
ax_plot.grid(True, linestyle="--", alpha=0.7)
ax_plot.legend()


# --- TABELLA A DESTRA ---
ax_table.axis("off")

# testo sopra la tabella
y_start_titolo = 1 # compreso tra 0 e 1 con 0: parte da bordo inferiore e 1: parte da margine superiore
y_start=0.65  # compreso tra 0 e 1 con 0: parte da bordo inferiore e 1: parte da margine superiore
x_start=0.03
line_spacing = 0.06
ax_table.text(x_start, y_start, "Polynomial Regression Summary", fontsize=10, fontweight="bold", transform=ax_table.transAxes)
ax_table.text(x_start, y_start - line_spacing, r2_text, fontsize=10, transform=ax_table.transAxes)
ax_table.text(x_start, y_start - 2*line_spacing, r2_pct, fontsize=10, transform=ax_table.transAxes)
ax_table.text(x_start, y_start - 3*line_spacing, n_obs, fontsize=10, transform=ax_table.transAxes)
ax_table.text(x_start, y_start - 4*line_spacing, regressori, fontsize=10, transform=ax_table.transAxes)
ax_table.text(x_start, y_start - 5*line_spacing, dg_freedom, fontsize=10, transform=ax_table.transAxes)


'''
# tabella coefficienti
table = ax_table.table(
    cellText=coef_table.round(6).values.tolist(),
    colLabels=coef_table.columns,
    loc="upper left",
    cellLoc="left"
)
'''
#nomi scritti matematicamente
coef_table[""] = coef_table[""].replace({
    "I(x ** 2)": "x²",
    "I(x ** 3)": "x³"
})
# tabella coefficienti
table = ax_table.table(
    cellText=coef_table.round(6).values.tolist(),
    colLabels=coef_table.columns,
    loc="upper left",
    cellLoc="left"
)

# 🔹 forza il rendering LaTeX-like in tutte le celle
for key, cell in table.get_celld().items():
    cell.get_text().set_fontproperties("DejaVu Sans")  # supporta simboli
    cell.get_text().set_usetex(False)                   # usa mathtext di Matplotlib


table.scale(1, 1.5)
table.auto_set_font_size(False)
table.set_fontsize(9)



plt.tight_layout()
plt.show()

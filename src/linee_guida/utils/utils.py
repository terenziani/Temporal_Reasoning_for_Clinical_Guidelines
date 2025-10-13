import random
import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline



def composition(low1,low2,up1,up2):
    if low1[1]== 1 and low2[1] == 1:
        lower_bound= [low1[0]+low2[0],1]
    else:
        lower_bound= [low1[0]+low2[0],0]
    
    if up1[1]== 1 and up2[1] == 1:
        upper_bound= [up1[0]+up2[0],1]
    else:
        upper_bound= [up1[0]+up2[0],0]
    
    return [[float(lower_bound[0]), int(lower_bound[1])],
                [float(upper_bound[0]), int(upper_bound[1])]]







def intersection(low1,low2,up1,up2):
    #lowerbound 
    if max(low1[0],low2[0])==low1[0] and low1[0]!=low2[0]:
        lower_bound=low1
    
    elif max(low1[0],low2[0])==low2[0] and low1[0]!=low2[0]:
        lower_bound=low2
    
    else: #sono uguali
        lower_bound=[low1[0],min(low1[1],low2[1])]


    #upperbound
    if min(up1[0],up2[0])==up1[0] and up1[0]!=up2[0]:
        upper_bound=up1
    
    elif min(up1[0],up2[0])==up2[0] and up1[0]!=up2[0]:
        upper_bound=up2
    
    else: #sono uguali
        upper_bound=[up1[0],min(up1[1],up2[1])]

    
    #check intervallo ammissibile
    if lower_bound[0]<upper_bound[0]:
        return [[float(lower_bound[0]), int(lower_bound[1])],
                [float(upper_bound[0]), int(upper_bound[1])]]
    elif lower_bound[0]==upper_bound[0]:
        if lower_bound[1]==1 and upper_bound[1]==1:
            return [[float(lower_bound[0]), int(lower_bound[1])],
                [float(upper_bound[0]), int(upper_bound[1])]]
        else:
            return 'Not Ammissible'
    else:
        return 'Not Ammissible'



def inclusione(a_low,b_incluso_low,a_sup,b_incluso_sup):
    'sono tutti tensori con [val,incl/escl]'
    'verifico se b è incluso in a'
    'verifico se a include b'

    if b_incluso_low[0] < a_low[0] or ( b_incluso_low[0]== a_low[0] and (b_incluso_low[1]==1 and a_low[1]==0)):    
        return 'Not included'
    
    if b_incluso_sup[0]>a_sup[0] or (b_incluso_sup[0]==a_sup[0] and (b_incluso_sup[1]==1 and a_sup[1]==0)):
        return 'Not included'

    return 'Included'





def check_admissibility_range(tensore1,tensore2):
    '''
    vengono date in input due celle simmetriche rispetto alla diagonale della matrice di adiacenza

    tensore1= lower_bound del range
    tensore2= opposto dell'upper bound del range

    restituisce 'Not Ammissibile' oppure None

    '''
    lower= tensore1[0]
    upper= - tensore2[0]

    if upper < lower:
        return 'Not Ammissibile'
    
    if upper == lower and (tensore1[1]!=1 or tensore2[1]!=1) :
        return 'Not Ammissibile'
    

def _to_pos_int(x, what):
        """
        Converte x in float, verifica che sia un intero "di fatto" (es. 2.0 ok, 2.5 no),
        poi lo restituisce come int Python > 0. Solleva ValueError con messaggio mirato.
        """
        try:
            f = float(x)
        except Exception:
            raise ValueError(f"{what}: '{x}' non è un numero valido.")
        if not f.is_integer():
            raise ValueError(f"{what}: '{x}' non è un intero valido (es. 3.5 non ammesso).")
        v = int(f)
        if v <= 0:
            raise ValueError(f"{what}: '{x}' deve essere > 0.")
        return v


def _clean_label(s):
    """Pulisce etichette tipo "['Onco_osi']" -> Onco_osi, rimuove quote e parentesi quadre."""
    if s is None:
        return ""
    s = str(s).strip()
    # togli parentesi quadre e apici singoli/doppi ai lati
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1].strip()
    if (s.startswith("'") and s.endswith("'")) or (s.startswith('"') and s.endswith('"')):
        s = s[1:-1].strip()
    return s


def _parse_cella(val):
    """Parsa una cella 'v1, v2' in una tupla (float(v1), float(v2))."""
    v1, v2 = val.split(",")
    return float(v1), float(v2)




def calcola_numero_nodi(lista_n_azioni_per_lg, int_numero_pazienti_per_lg):
    sum=0
    for elem in lista_n_azioni_per_lg:
        sum=sum+elem*2+1
    sum=sum*int_numero_pazienti_per_lg 
    sum=sum+1
    return sum



def _mean_or_nan(seq):
    return (sum(seq) / len(seq)) if seq else float("nan")

def plot_times(dizionario_download_times, dizionario_optim_times, dizionario_store_times):
    # Prepara i dati (ordinati per chiave)
    def prep(d):
        ks = sorted(d.keys())
        xs = [f"{k}^2" for k in ks]             # etichette ascissa con notazione ^2
        ys = [_mean_or_nan(d[k]) for k in ks]   # media dei tempi per chiave
        return xs, ys

    # 1) Download
    xs, ys = prep(dizionario_download_times)
    plt.figure()
    plt.plot(xs, ys, marker='o')
    plt.title("Tempo medio di download per numero nodi (n^2)")
    plt.xlabel("Numero nodi (n^2)")
    plt.ylabel("Tempo medio (s)")
    plt.grid(True)
    plt.tight_layout()

    # 2) Ottimizzazione
    xs, ys = prep(dizionario_optim_times)
    plt.figure()
    plt.plot(xs, ys, marker='o')
    plt.title("Tempo medio di ottimizzazione per numero nodi (n^2)")
    plt.xlabel("Numero nodi (n^2)")
    plt.ylabel("Tempo medio (s)")
    plt.grid(True)
    plt.tight_layout()

    # 3) Salvataggio (store)
    xs, ys = prep(dizionario_store_times)
    plt.figure()
    plt.plot(xs, ys, marker='o')
    plt.title("Tempo medio di salvataggio per numero nodi (n^2)")
    plt.xlabel("Numero nodi (n^2)")
    plt.ylabel("Tempo medio (s)")
    plt.grid(True)
    plt.tight_layout()




def plot_times_combined(
    dizionario_download_times,
    dizionario_optim_times,
    dizionario_store_times,
    line_widths=None,   # es: [2.0, 2.0, 2.0, 2.5] # [download/store, optimize, spline, total]
    colors=None,         # es: ["C0", "C1", "C2", "C3"]
    x_ticks=None #passare
):
    # Unione delle chiavi presenti in almeno uno dei dizionari
    ks = sorted(set(dizionario_download_times.keys())
                | set(dizionario_optim_times.keys())
                | set(dizionario_store_times.keys()))
    print(ks)
    xs = [f"{k}" for k in ks]
    # x numerico: n^2 per la spline/plot
    x_num = np.array([k for k in ks], dtype=float)
    xs_labels = [f"{k}" for k in ks]  # SOLO etichette asse

    # Medie per serie
    # Medie per serie -> converto in NumPy array
    ys_down  = np.array([_mean_or_nan(dizionario_download_times.get(k, [])) for k in ks], dtype=float)
    ys_opt   = np.array([_mean_or_nan(dizionario_optim_times.get(k, []))     for k in ks], dtype=float)
    ys_store = np.array([_mean_or_nan(dizionario_store_times.get(k, []))      for k in ks], dtype=float)
    ys_io = ys_down+ys_store

    
    #pulizia dati per poter calcolare la spline cubica
    # ys_opt contiene le medie dei tempi di ottimizzazione; può avere NaN
    mask = ~np.isnan(ys_opt)   # mask è un array booleano: True dove il valore NON è NaN
    x_fit = x_num[mask]        # prendi solo le x corrispondenti a valori validi
    y_fit = ys_opt[mask]       # prendi solo le y valide (senza NaN)
    
    '''
    #previsione con spline cubica dei tempi di ottimizzazione
    cs = None
    if len(x_fit) >= 4 and np.all(np.diff(x_fit) > 0): #servono almeno 4 punti per poter calcolare la spline cubica
        # extrapolate=True per permettere np.arange(0,1000); metti False se non vuoi valori fuori range
        cs = CubicSpline(x_fit, y_fit, bc_type='natural', extrapolate=True)
        x_pred = np.linspace(0, np.max(x_num), num=100, endpoint=True)  # 100 punti da 0 a max(x_num) inclusi
        y_pred = cs(x_pred)
    else:
        x_pred = None
        y_pred = None
    '''

    # Somma componenti ignorando NaN (total time)
    ys_total = []
    for a, b, c in zip(ys_down, ys_opt, ys_store):
        parts = [v for v in (a, b, c) if not math.isnan(v)]
        ys_total.append(sum(parts) if parts else float("nan"))

    # Gestione parametri opzionali
    if line_widths is None: line_widths = [None, None, None, None]
    if colors is None:      colors      = [None, None, None, None]
    if len(line_widths) != 4 or len(colors) != 4:
        raise ValueError("line_widths e colors devono essere liste di 5 elementi (o None).")

    # Plot unico
    plt.figure()

    plt.plot(x_num, ys_io,  marker='o', label="I/O time",
            linewidth=line_widths[0] or None, color=colors[0] or None)

    plt.plot(x_num, ys_opt,   marker='o', label="TEMPORAL REASONING",
            linewidth=line_widths[1] or None, color=colors[1] or None)

    '''
    if cs is not None:
        plt.plot(x_pred, y_pred, label="cubic spline prediction for opt_time", 
                linestyle="--",linewidth=line_widths[2] or None, color=colors[2] or None)
    '''


    # totale
    ys_total = np.array([sum(v for v in (a,b,c) if not math.isnan(v))
                        if any(not math.isnan(v) for v in (a,b,c)) else float('nan')
                        for a,b,c in zip(ys_down, ys_opt, ys_store)], dtype=float)

    plt.plot(x_num, ys_total, marker='o', label="total time",
            linewidth=line_widths[3] or None, color=colors[3] or None)

    
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    # --- tick personalizzati sui punti dei dati ---
    if x_ticks is not None:
        if len(x_ticks) != len(x_num):
            raise ValueError(f"x_ticks deve avere {len(x_num)} elementi (uno per ciascun punto).")
        # etichette testuali in corrispondenza dei tuoi x_num
        plt.xticks(ticks=x_num, labels=[str(v) for v in x_ticks], rotation=0)
    else:
        # fallback: tick regolari ogni 50 (come avevi)
        step = 50
        max_k = int(np.floor(np.max(x_num)))
        ks = np.arange(0, max_k + 1, step)
        plt.xticks(ticks=ks, labels=[str(k) for k in ks])

    '''
    return cs
    '''



def plot_times_queries(x, y_nec, y_pos, x_ticks=None, lw_nec=2, lw_pos=2, c_nec=None, c_pos=None):
    # un solo grafico con due linee
    plt.plot(x, y_nec, marker='o', linewidth=lw_nec, color=c_nec, label='NEC query')
    plt.plot(x, y_pos, marker='o', linewidth=lw_pos, color=c_pos, label='POSS query')

    # niente titolo e niente label degli assi
    plt.title("")
    plt.xlabel(None)
    plt.ylabel(None)

    # x-ticks: se li passi, li uso; altrimenti metto quelli in x
    if x_ticks is not None:
        plt.xticks(x, [str(int(v)) for v in x])
    else:
        plt.xticks(x, [str(v) for v in x])

    # y-ticks di default (non tocco nulla)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()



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
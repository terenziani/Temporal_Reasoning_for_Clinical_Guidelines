import numpy as np
from services.print_matrice import *
import pandas as pd
import numpy as np
from time import perf_counter
import random

import json
from pathlib import Path
from collections import defaultdict
from json import JSONDecodeError


def crea_adiax_matrix_SCMMN( elenco_matrix_template, elenco_RT_colonne, 
                            elenco_RT_righe,elenco_labels_pazienti,
                            print_matrix=0):
    
    n_pazienti=len(elenco_labels_pazienti)
    n_nodi_per_paz= [len(sub) for sub in elenco_labels_pazienti]
    nodi_tot= sum(n_nodi_per_paz) +1 #Devo aggiungere RT globale

    matrix = np.empty((nodi_tot, nodi_tot, 2), dtype=float)
    matrix[:,:,0]= - np.inf
    matrix[:,:,1]= 0
    matrix[0,0]= [0,1]

    cum = 1
    for i in range(0,n_pazienti):
        n_i=n_nodi_per_paz[i]
        start = cum
        end = cum + n_i

        #check dimensioni
        assert elenco_matrix_template[i].shape == (n_i, n_i, 2)
        assert elenco_RT_righe[i].shape == (1, n_i, 2)
        assert elenco_RT_colonne[i].shape == (n_i, 1, 2)

        #costruzione adiax_matrix
        matrix[start:end,start:end,:]= elenco_matrix_template[i]
        matrix[0:1, start:end, :]=elenco_RT_righe[i]
        matrix[start:end, 0:1, :]=elenco_RT_colonne[i]
        
        cum=end

    if print_matrix==1:
        print('PRINT DELL\'ADIAX MATRIX PRE FLOYD WARSHALL')
        pretty_print_tensor(
                matrix,
                labels=None,
                titolo="Adiax matrix (prima di Floyd-Warshall)"
            )

    return matrix















##################################################################
#Utils

def genera_nome_persona(n):
    """
    Genera una lista di n nomi casuali.
    """
    elenco_nomi=[]
    nomi = ["Luca", "Marco", "Giulia", "Sara", "Paolo",
            "Francesca", "Giorgio", "Anna", "Matteo", "Laura"]
    for i in range(0,n):
        elenco_nomi.append(random.choice(nomi))
    return elenco_nomi



def append_tempo_scmmn(n_pazienti: int, time_tot: float,
                       cartella: str = "SCMMN_results",
                       base_filename: str = "tempi_creazione_SCMMN_",
                       k="1"):
    """
    Appende time_tot alla lista associata alla chiave n_pazienti in un JSON persistente.
    Se la chiave non esiste, la crea.
    Il file non viene mai azzerato: si legge, si aggiorna, si riscrive.
    """
    # root progetto = padre di 'src'
    here = Path(__file__).resolve()
    project_root = next((p.parent for p in here.parents if p.name == "src"), Path.cwd())

    out_dir = project_root / cartella
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / f"{base_filename}_k_{k}.json"

    # carica dati esistenti
    data = defaultdict(list)
    if json_path.exists() and json_path.stat().st_size > 0:
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                for k, v in loaded.items():
                    # normalizza in lista di float
                    if isinstance(v, list):
                        data[k].extend(float(x) for x in v)
                    elif isinstance(v, (int, float)):
                        data[k].append(float(v))
        except (JSONDecodeError, OSError, ValueError, TypeError):
            # file corrotto/illeggibile -> riparti da vuoto (non crasha)
            data = defaultdict(list)

    # aggiorna: in JSON le chiavi sono stringhe
    key = str(int(n_pazienti))
    data[key].append(float(time_tot))

    # salva
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(dict(data), f, indent=2)

    return json_path


def salva_row_example(new_row: np.ndarray, labels: list, filename: str,
                      cartella: str = "SCMMN_results"):
    # root progetto
    here = Path(__file__).resolve()
    project_root = next((p.parent for p in here.parents if p.name == "src"), Path.cwd())
    out_dir = project_root / cartella
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{filename}.xlsx"

    # new_row: (1, n, 2)
    if new_row.ndim != 3 or new_row.shape[0] != 1 or new_row.shape[1] != len(labels) or new_row.shape[2] != 2:
        raise ValueError("new_row deve avere shape (1, n, 2) con n=len(labels).")

    # costruisci df 1xN con stringhe "v0, v1"
    df = pd.DataFrame(
        [[f"{new_row[0, j, 0]:.1f}, {new_row[0, j, 1]:.1f}" for j in range(len(labels))]],
        index=["RT_row"],
        columns=labels
    )
    df.to_excel(out_path, engine="openpyxl")
    return out_path


def salva_col_example(new_col: np.ndarray, labels: list, filename: str,
                      cartella: str = "SCMMN_results"):
    # root progetto
    here = Path(__file__).resolve()
    project_root = next((p.parent for p in here.parents if p.name == "src"), Path.cwd())
    out_dir = project_root / cartella
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{filename}.xlsx"

    # new_col: (n, 1, 2)
    if new_col.ndim != 3 or new_col.shape[1] != 1 or new_col.shape[0] != len(labels) or new_col.shape[2] != 2:
        raise ValueError("new_col deve avere shape (n, 1, 2) con n=len(labels).")

    # costruisci df Nx1 con stringhe "v0, v1"
    df = pd.DataFrame(
        [[f"{new_col[i, 0, 0]:.1f}, {new_col[i, 0, 1]:.1f}"] for i in range(len(labels))],
        index=labels,
        columns=["RT_col"]
    )
    df.to_excel(out_path, engine="openpyxl")
    return out_path






##################################################################################


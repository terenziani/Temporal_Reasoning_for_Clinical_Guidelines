from utils.utils import _parse_cella, _clean_label
import pandas as pd
import numpy as np
import os
import csv
import math
import json
from pathlib import Path
from collections import defaultdict
from json import JSONDecodeError
import ast

def leggi_excel_lg(path_excel):
    """
    Legge un file Excel nel formato:
      - prima riga: etichette colonne (nomi azioni), con la cella A1 come angolo vuoto/intestazione
      - prima colonna: etichette righe
      - celle: stringhe tipo "v1, v2" (oppure coppie) da convertire in (n, n, 2)

    Ritorna:
        labels (list[str]) con nome_azione_nome_lg, 
        matrix (np.ndarray shape (n, n, 2))
    """
    # carico il foglio principale (primo foglio)
    df = pd.read_excel(path_excel, engine="openpyxl", header=0, index_col=0)


    # etichette (colonne)
    raw_labels = list(df.columns)
    labels = [_clean_label(x) for x in raw_labels]

    n = len(labels)
    matrix = np.empty((n, n, 2), dtype=float)

    # itera righe/colonne rispettando l'ordine delle labels
    for i, rlab in enumerate(df.index):
        for j, clab in enumerate(df.columns):
            v1, v2 = _parse_cella(df.iloc[i, j])
            matrix[i, j, 0] = v1
            matrix[i, j, 1] = v2
    
    

    return labels, matrix




def leggi_cartella_lg(folder):
    """
    Legge tutti i file .xlsx nella cartella e ritorna un dict:
      { filename: (labels, matrix) }
    """
    dict = {}
    for fname in os.listdir(folder): #scorre tutti i file della folder fornita
        
        #lavoriamo solo sui file excel (su quelli non excel non facciamo nulla)
        if not fname.lower().endswith(".xlsx"):
            continue
        #costruisco il path assoluto
        path = os.path.join(folder, fname)
        try:
            #leggo il file usando la funzione leggi_excel_lg, e salvo i return dentro ad un dizionario
            labels, mat = leggi_excel_lg(path)
            dict[os.path.splitext(fname)[0]] = (labels, mat)
        except Exception as e:
            print(f"⚠️  Skip '{fname}': {e}")
    return dict



def leggi_elenco_istanze(folder, filename="elenco_istanze.csv"):
    """
    Legge un file elenco_istanze.csv dentro la cartella `folder`
    e ritorna tre liste parallele:
      - list_lg    (nomi delle linee guida)
      - list_names (nomi delle persone)
      - list_t0    (valori di t0 come interi)
    """
    path_file = os.path.join(folder, filename)
    list_lg, list_names, list_t0 = [], [], []

    with open(path_file, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # salto intestazione
        for row in reader:
            lg, name, t0 = row
            list_lg.append(lg)
            list_names.append(name)
            list_t0.append(int(t0))  # converto in int

    return list_lg, list_names, list_t0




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





def lettura_times_queries(filename: str, base_folder: str = "total_times_queries"):
    """
    Legge un file in cui i dati sono salvati a blocchi:
        test
        <riga vuota>
        [lista_ascisse]
        [lista_ordinate_1]
        <riga vuota>
        [lista_ordinate_2]
        <riga vuota>
        ...

    Ritorna:
        (lista_ascisse: list[float|int], elenco_lista_ordinate: list[list[float]])
    """
    # trova la root di progetto (padre di 'src'); fallback a CWD
    try:
        here = Path(__file__).resolve()
    except NameError:
        here = Path.cwd().resolve()
    project_root = next((p.parent for p in here.parents if p.name == "src"), here)
    path = project_root / base_folder / filename

    if not path.exists():
        raise FileNotFoundError(f"File non trovato: {path}")

    lista_ascisse = None
    elenco_lista_ordinate = []

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            s = raw.strip()
            if not s:
                continue  # salta righe vuote
            # prova a interpretare la riga come lista Python
            try:
                obj = ast.literal_eval(s)
            except Exception:
                # es: riga 'test' -> ignora
                continue
            if not isinstance(obj, list):
                continue

            # normalizza numeri
            def _to_num(v):
                try:
                    fv = float(v)
                    # se è intero "di fatto", rendilo int per le ascisse più pulite
                    return int(fv) if fv.is_integer() else fv
                except Exception:
                    return v

            parsed = [_to_num(x) for x in obj]

            if lista_ascisse is None:
                lista_ascisse = parsed
            else:
                # per le ordinate vogliamo float
                elenco_lista_ordinate.append([float(x) for x in parsed])

    # se non trovata nemmeno la prima lista, ritorna vuoti
    if lista_ascisse is None:
        lista_ascisse = []

    return lista_ascisse, elenco_lista_ordinate
import os
import csv
import pandas as pd
import numpy as np
import shutil
from pathlib import Path
import json
from pathlib import Path
from collections import defaultdict

from services.print_matrice import flatten_actions
from utils.utils import _clean_label

def salva_lg_excel(lista_lg, test_index, base_folder="lg_tests", sep=", "):
    """
    Salva le matrici optim_matrix di una lista di oggetti L_G_ in file Excel (.xlsx),
    dentro una cartella dedicata al test: lg_test_<i>.

    - La cartella viene creata se non esiste.
    - Se la cartella esiste già, prima elimina tutti i file al suo interno.
    - Ogni file avrà nome corrispondente a lg.name_L_G_ + ".xlsx".
    - Ogni cella contiene 'val1, val2'.
    """
    

    # Nome della cartella per questo test
    folder = os.path.join(base_folder, f"lg_test_{test_index}")
    os.makedirs(folder, exist_ok=True)

    # PULIZIA: elimina i file già presenti nella cartella
    for f in os.listdir(folder):
        file_path = os.path.join(folder, f)
        if os.path.isfile(file_path):
            os.remove(file_path)

    # Per ogni linea guida creo un file Excel
    for lg in lista_lg:
        matrix = lg.optim_matrix
        m, _, d = matrix.shape
        if d != 2:
            raise ValueError(f"La matrice di {lg.name_L_G_} deve avere ultima dimensione = 2")

        flat_actions = flatten_actions(lg.action_names)
        
        labels = [f"Rt"] + [f"{act}" for act in flat_actions]
        

        dati = []
        for i in range(m):
            row = []
            for j in range(m):
                v1, v2 = matrix[i, j]
                row.append(f"{v1}{sep}{v2}")
            dati.append(row)

        df = pd.DataFrame(dati, columns=labels, index=labels)

        filename = os.path.join(folder, f"{_clean_label(lg.name_L_G_)}.xlsx")
        df.to_excel(filename, engine="openpyxl")

        print(f"✅ Matrice salvata in '{filename}'")








def salva_elenco_istanze(righe, test_index, base_folder="lg_tests", filename="elenco_istanze.csv"):
    """
    Salva un elenco di istanze (linea guida, persona, t0) in un file CSV
    dentro alla cartella lg_test_<i>.

    Parametri:
        righe (list[list]): lista di triplette [nome_lg, nome_persona, t0]
        test_index (int): indice del test (cartella lg_test_<i>)
        base_folder (str): cartella principale dove creare le cartelle dei test (default: ".")
        filename (str): nome del file di output (default: "elenco_istanze.csv")
    """
    # percorso cartella test
    cartella_test = os.path.join(base_folder, f"lg_test_{test_index}")
    os.makedirs(cartella_test, exist_ok=True)

    path_file = os.path.join(cartella_test, filename)

    # scrittura CSV separato da virgola
    with open(path_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["linea_guida", "persona", "t0"])  # intestazione
        writer.writerows(righe)

    print(f"✅ File '{filename}' salvato in '{cartella_test}'")







def salva_matrice_ottima( matrix,labels, i, cartella="optim_matrix_tests"):
    """
    Salva su Excel una matrice (n,n,2) con etichette di riga/colonna = labels.
    Ogni cella è una stringa "v1, v2" (con 1 decimale).
    File: <root>/<cartella>/optim_matrix_test_{i}.xlsx
    dove <root> è il padre di 'src' (cartella sorella di _optim_matrix_tests).
    """
    # Controlli base
    if not isinstance(matrix, np.ndarray) or matrix.ndim != 3 or matrix.shape[2] != 2:
        raise ValueError("matrix deve essere un np.ndarray shape (n, n, 2).")
    n = len(labels)
    if matrix.shape[0] != n or matrix.shape[1] != n:
        raise ValueError("Dimensioni di matrix e labels non coerenti.")

    # Trova la root del progetto (padre di 'src'); fallback a CWD
    project_root = Path(__file__).resolve().parents[
    next(i for i,p in enumerate(Path(__file__).resolve().parents) if p.name == "src")].parent

    out_dir = (project_root / cartella)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"optim_matrix_test_{i}.xlsx"

    # Costruisci il DataFrame con celle "v1, v2" (1 decimale)
    df = pd.DataFrame(
        [[f"{matrix[r, c, 0]:.1f}, {matrix[r, c, 1]:.1f}" for c in range(n)] for r in range(n)],
        index=labels,
        columns=labels,
    )

    # Scrivi su Excel (prima cella in alto a sinistra resterà vuota come nello screenshot)
    df.to_excel(out_path, engine="openpyxl")

    

    

def _save_defaultdict_list(json_path: Path, d: defaultdict):
    """Salva defaultdict(list) come JSON {str(key): [float,...]} con indentazione."""
    # Converte le chiavi in stringa per compatibilità JSON
    payload = {str(k): list(v) for k, v in d.items()}
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def append_test_block(path: Path, elenco_numero_domande, tempi):
    """
    Aggiunge in fondo al file un blocco:
    test
    <riga vuota>
    [lista_domande]
    [lista_tempi]
    <riga vuota>
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write("test\n\n")
        f.write(f"{list(elenco_numero_domande)}\n")
        f.write(f"{list(tempi)}\n")
        f.write("\n")
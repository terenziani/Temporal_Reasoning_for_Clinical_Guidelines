import  pandas as pd
import numpy as np


def flatten_actions(action_names):
    # caso 1: lista vuota
    if not action_names:
        return []
    
    # caso 2: lista semplice di stringhe
    if all(isinstance(x, str) for x in action_names):
        return list(action_names)
    
    # caso 3: lista di liste di stringhe
    if all(isinstance(x, list) for x in action_names):
        return [item for sub in action_names for item in sub]
    
    # caso misto → solleva errore
    raise ValueError("Formato non valido: deve essere lista di stringhe o lista di liste di stringhe")



def pretty_print_tensor(M, labels=None, titolo=""):
    # Controlli base
    if not isinstance(M, np.ndarray) or M.ndim != 3 or M.shape[2] != 2:
        print("Forma matrice inattesa: atteso (n, n, 2).")
        return

    n = M.shape[0]


    # Estrai i due canali
    values = M[..., 0]
    states = M[..., 1]

    # DataFrame
    df_values = pd.DataFrame(values, index=labels, columns=labels)
    df_states = pd.DataFrame(states, index=labels, columns=labels)

    if titolo:
        print(titolo)

    print("Matrice dei valori:")
    print(df_values)
    print("\nMatrice stati (0 = aperto, 1 = chiuso):")
    print(df_states)



def combina(liste_azioni, nomi=None, t0s=None, lg_names=None):
    
    """
    Combina una lista di liste di azioni con nomi di persone, tempi t0 e linee guida.
    Se uno qualsiasi degli altri input (nomi, t0s, lg_names) è mancante o contiene None,
    l'elemento corrispondente viene omesso dal nome finale.

    Esempio:
      liste_azioni = [["a","b"], ["c","d"]]
      nomi = ["marco", "pippo"]
      t0s = [10, 20]
      lg_names = ["Gastro_ite", "Neuro_osi"]

    -> ["a_Gastro_ite_marco_10", "b_Gastro_ite_marco_10",
        "c_Neuro_osi_pippo_20", "d_Neuro_osi_pippo_20"]
    """

    from utils.utils import _clean_label
        
    n = len(liste_azioni)
    
    # Default: se mancano, crea liste di None
    nomi = nomi or [None] * n
    t0s = t0s or [None] * n
    lg_names = lg_names or [None] * n

    # Controllo consistenza
    if not (len(liste_azioni) == len(nomi) == len(t0s) == len(lg_names)):
        raise ValueError("Tutte le liste devono avere la stessa lunghezza.")

    risultati = []
    
    for sotto, nome, t0, lg in zip(liste_azioni, nomi, t0s, lg_names):
        # Pulizia esplicita e leggibile
        nome = _clean_label(nome)
        t0 = _clean_label(t0)
        lg = _clean_label(lg)

        for elem in sotto:
            elem = _clean_label(elem)
            parti = []
            if elem:
                parti.append(elem)
            if lg:
                parti.append(lg)
            if nome:
                parti.append(nome)
            if t0:
                parti.append(str(t0))
            
            risultati.append("_".join(parti))
    return risultati

import random


def check_genera_test(
    n_test, n_lg_per_test, n_azioni_per_lg, n_paz_per_lg,
    min_lg, max_lg, min_azioni, max_azioni, _to_pos_int
):
    """
    Esegue controlli e normalizzazioni sugli input di genera_test.
    Restituisce tuple normalizzate: (n_lg_per_test, n_azioni_per_lg, n_paz_per_lg).
    """

    # ---------- validazioni base ----------
    if not isinstance(n_test, int) or n_test <= 0:
        raise ValueError("n_test deve essere un intero positivo.")
    if min_lg <= 0 or max_lg <= 0 or min_lg > max_lg:
        raise ValueError("Intervallo LG per test non valido: assicurati che 0 < min_lg <= max_lg.")
    if min_azioni <= 0 or max_azioni <= 0 or min_azioni > max_azioni:
        raise ValueError("Intervallo azioni non valido: assicurati che 0 < min_azioni <= max_azioni.")

    # ---------- n_lg_per_test ----------
    if n_lg_per_test is None:
        n_lg_per_test = [random.randint(min_lg, max_lg) for _ in range(n_test)]
    else:
        if len(n_lg_per_test) != n_test:
            raise ValueError("Lunghezza di n_lg_per_test diversa da n_test.")
        n_lg_per_test = [_to_pos_int(x, f"n_lg_per_test[{i}]") for i, x in enumerate(n_lg_per_test)]
    
    # ---------- n_paz_per_lg ----------
    if n_paz_per_lg is None:
        n_paz_per_lg = [1 for _ in range(n_test)]   # default: 1 paziente per LG
    else:
        if not isinstance(n_paz_per_lg, list) or len(n_paz_per_lg) != n_test:
            raise ValueError("n_paz_per_lg deve essere una lista di lunghezza n_test.")
        n_paz_per_lg = [_to_pos_int(x, f"n_paz_per_lg[{i}]") for i, x in enumerate(n_paz_per_lg)]

    # ---------- n_azioni_per_lg ----------
    if n_azioni_per_lg is None:
        n_azioni_per_lg = [
            [random.randint(min_azioni, max_azioni) for _ in range(n_lg_per_test[i])]
            for i in range(n_test)
        ]
    else:
        if not isinstance(n_azioni_per_lg, list) or len(n_azioni_per_lg) != n_test:
            raise ValueError("n_azioni_per_lg deve essere una lista di liste di lunghezza n_test.")
        n_azioni_norm = []
        for i, sub in enumerate(n_azioni_per_lg):
            if not isinstance(sub, list):
                raise ValueError(f"n_azioni_per_lg[{i}] deve essere una lista.")
            if len(sub) != n_lg_per_test[i]:
                raise ValueError(
                    f"n_azioni_per_lg[{i}] ha lunghezza {len(sub)}, "
                    f"ma n_lg_per_test[{i}] richiede {n_lg_per_test[i]} elementi."
                )
            sub_norm = [_to_pos_int(x, f"n_azioni_per_lg[{i}][{j}]") for j, x in enumerate(sub)]
            n_azioni_norm.append(sub_norm)
        n_azioni_per_lg = n_azioni_norm

    return n_lg_per_test, n_azioni_per_lg, n_paz_per_lg




def format_infeasibility_report(
    k, j, i,
    matrice_annotazione_modifiche,
    elenco_coppie_azioni,
    elenco_coppie_index,
    lower_domanda,  # es. [val, flag]
    upper_domanda   # es. [val, flag]
) -> str:
    """
    Costruisce una stringa che spiega la prima NON ammissibilità riscontrata su (k,j)/(j,k),
    includendo tutte le domande che hanno contribuito a modificare quelle celle.
    Assunzioni:
      - matrice_annotazione_modifiche è lista-di-liste: matrice_annotazione_modifiche[r][c] -> list[modifiche]
      - ogni 'modifica' ha forma:
            [[azione_i, azione_j], [low, flag], [idx_i, idx_j], [num_domanda]]
    """
    

    # contributi registrati su entrambe le celle
    contrib_kj = matrice_annotazione_modifiche[k][j]
    contrib_jk = matrice_annotazione_modifiche[j][k]

    # dedup per numero di domanda, mantenendo l'ordine di apparizione
    seen = set()
    mods = []
    for m in (contrib_kj + contrib_jk):
        try:
            num = m[3][0]  # [i+1]
        except Exception:
            # struttura inattesa: salta
            continue
        if num not in seen:
            seen.add(num)
            mods.append(m)

    # formatter compatto per i contributi
    def _fmt(m):
        # m = [[azione_i, azione_j], [low, flag], [idx_i, idx_j], [num_domanda]]
        (ai, aj), (low, flag), (ii, jj), (num,) = m
        return f"D{num}: {ai} vs {aj}, req≥{low} (flag={flag}), idx=({ii},{jj})"

    msg = (
        "Query NECESSARIA NEGATIVA.\n"
        f"Prima incompatibilità su indici ({k},{j}) / ({j},{k}).\n"
        f"Domanda trigger D{i+1}: {elenco_coppie_azioni[i][0]} vs {elenco_coppie_azioni[i][1]}, "
        f"range richiesto = [{lower_domanda[0]}, {upper_domanda[0]}], "
        f"indici = ({elenco_coppie_index[i][0]},{elenco_coppie_index[i][1]}).\n"
        "Hanno contribuito (in ordine): "
        + (", ".join(_fmt(m) for m in mods) if mods else "—")
    )
    return msg
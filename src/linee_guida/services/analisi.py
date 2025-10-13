from domain.cammino_minimo import cammino_minimo
from time import perf_counter


def lettura_e_creazione_singolo_test(
    dictionary: dict,
    list_names_lg: list,
    list_names_persone: list,
    list_t0: list
):
    """
    dictionary: { filename: (labels, matrix) }
        - labels: lista di nomi azioni per quella LG
        - matrix: matrice (ad es. lista di liste o np.array)
    list_names_lg: lista di filename (chiavi del dizionario), in ordine
    list_names_persone: lista persone (stessa lunghezza di list_names_lg)
    list_t0: lista t0 (stessa lunghezza di list_names_lg)

    Ritorna:
        matrix_ottima, labels
    """
    #check
    ####################################################################################################################
    if not (len(list_names_lg) == len(list_names_persone) == len(list_t0)):
        raise ValueError("Le liste list_names_lg, list_names_persone e list_t0 devono avere la stessa lunghezza.")
    ####################################################################################################################

    soluzione = cammino_minimo()

    list_matrix_lg = []
    list_actions_names_total = []  # lista di liste, ogni sottolista contiene i labels della suddetta linea guida

    for lg_name in list_names_lg:
        if lg_name not in dictionary:
            raise KeyError(f"Chiave '{lg_name}' non presente nel dizionario.")
        labels, matrix = dictionary[lg_name]  # formato fisso: (labels, matrix)
        list_actions_names_total.append(labels)
        list_matrix_lg.append(matrix)

    # costruzione adiax_matrix
    soluzione.create_adiax_matrix(elenco_matrici_lg=list_matrix_lg, elenco_t0=list_t0)

    #ottimizzazione e calcolo tempi
    print(f'Inizio ottimizzazione...')
    _tic = perf_counter()
    soluzione.optimize()
    time_for_optimization= perf_counter() - _tic
    print(f'Fine ottimizzazione. \nTempo ottimizzazione: {time_for_optimization}s')


    # rappresentazione finale (niente stampa)
    matrix_ottima, labels = soluzione._repr_self(
        stampa=0,
        elenco_nomi_azioni=list_actions_names_total,
        elenco_persone=list_names_persone,
        elenco_t0=list_t0,
        elenco_nomi_lg=list_names_lg
    )

    return matrix_ottima, labels, time_for_optimization
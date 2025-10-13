from domain.L_G_ import L_G_
from domain.cammino_minimo import cammino_minimo
from pathlib import Path
import string
import random
import shutil
import os


def genera_action_names(n, seed=None):
    """
    Genera n etichette alfabetiche casuali in stile Excel-like,
    comprese tra 'A' e 'ZZ'.

    Parametri:
        n (int): numero di etichette da generare
        seed (int|None): seed per la generazione casuale

    Ritorna:
        list[str]: lista di etichette alfabetiche casuali (es. ['F', 'AA', 'Z', 'BY', ...])
    """
    if seed is not None:
        random.seed(seed)

    labels = set() #garantisce che non ci siano label uguali
    lettere = string.ascii_uppercase  # "A"..."Z"

    # generiamo finché non abbiamo n etichette uniche
    while len(labels) < n:
        lunghezza = random.choice([1, 2])  # può essere una lettera o due lettere
        label = ''.join(random.choice(lettere) for _ in range(lunghezza))
        labels.add(label)

    return list(labels)


def genera_lg_name(n):
    """
    Genera casualmente nomi per una linea guida medica combinando prefissi e suffissi.

    Parametri:
        n : numero di nomi che voglio generare

    Ritorna:
        list : lista di n nomi di linee guida in formato prefisso_suffisso
    """
    prefissi = ["Neuro", "Cardio", "Gastro", "Hepato", "Pulmo", 
                "Dermato", "Osteo", "Psycho", "Endo", "Onco"]
    suffissi = ["ite", "osi", "oma", "emia", "opatia", 
                "algia", "ite cronica", "ite acuta", "disfunzione", "anomalia"]
    
    names=[]

    for i in range(0,n):
        names.append(random.choice(prefissi) + "_" + random.choice(suffissi))

    return names



def genera_nome_persona(seed=None):
    """
    Genera un nome completo casuale (Nome Cognome).
    Usa due liste statiche di nomi e cognomi.
    """
    if seed is not None:
        random.seed(seed)

    nomi = ["Luca", "Marco", "Giulia", "Sara", "Paolo",
            "Francesca", "Giorgio", "Anna", "Matteo", "Laura"]
    cognomi = ["Rossi", "Bianchi", "Verdi", "Ferrari", "Esposito",
               "Russo", "Romano", "Conti", "Colombo", "Fontana"]

    return random.choice(nomi) + " " + random.choice(cognomi)










def genera_action_per_label(n, start_min=0, start_max=20, delta_min=1, delta_max=10, seed=None):
    """
    Genera i valori temporali per n azioni, etichettate con A, B, C, ecc.

    Ogni azione è rappresentata da 6 valori:
      [L_start, M_start, L_end, M_end, L_duration, M_duration]
    
    Dove:
      - L_start <= M_start
      - L_end = L_start + L_duration (> L_start)
      - M_end = M_start + M_duration (> M_start)

    Parametri:
        n (int): numero di azioni da generare
        start_min (int): minimo per i valori di start
        start_max (int): massimo per i valori di start
        delta_min (int): minimo per la durata
        delta_max (int): massimo per la durata
        seed (int|None): seed per rendere la generazione ripetibile

    Ritorna:
        dict[str, list[int]]: dizionario con chiave = etichetta (A, B, ...) e
                              valore = lista [L_start, M_start, L_end, M_end, L_dur, M_dur]
    """
    if seed is not None:
        random.seed(seed)

    labels = genera_action_names(n)
    out = {}

    for lab in labels:
        # generazione di L_start e M_start (con vincolo L_start <= M_start)
        L_start = random.randint(start_min, start_max)
        M_start = random.randint(L_start, start_max)

        # generazione delle durate
        L_dur = random.randint(delta_min, delta_max)
        M_dur = random.randint(L_dur, delta_max)

        # calcolo dei tempi di fine
        L_end = L_start + L_dur
        M_end = M_start + M_dur

        # salvo i valori
        out[lab] = [L_start, M_start, L_end, M_end, L_dur, M_dur]

    return out



def genera_lg(n_lg, list_n_azioni_linea_guida=None, *,
              min_azioni=1, max_azioni=10, seed=None):
    from utils.utils import _to_pos_int
    """
    Genera n_lg linee guida (oggetti L_G_), ciascuna con un certo numero di azioni.

    - Se list_n_azioni_linea_guida è None, viene generata una lista di lunghezza n_lg
      con numeri interi casuali (anche ripetibili) nell'intervallo [min_azioni, max_azioni].
    - Se list_n_azioni_linea_guida è fornita, deve avere lunghezza n_lg.

    Parametri:
        n_lg (int): numero di linee guida da generare.
        list_n_azioni_linea_guida (list[int]|None): numero azioni per ciascuna LG.
        min_azioni (int): minimo di azioni (usato solo se la lista è None).
        max_azioni (int): massimo di azioni (usato solo se la lista è None).
        seed (int|None): seed per rendere la generazione riproducibile.

    Ritorna:
        list[L_G_]: elenco con n_lg oggetti L_G_ completi di azioni.
    """

    #check compatibilità
    ##################################################################################################################################
    # Se è stato fornito un seed, lo imposto per rendere la generazione casuale riproducibile
    if seed is not None:
        random.seed(seed)

    # --- Validazioni di base ---
    # n_lg deve essere un intero positivo
    if not isinstance(n_lg, int) or n_lg <= 0:
        raise ValueError("n_lg deve essere un intero positivo.")

    # L'intervallo [min_azioni, max_azioni] deve avere senso
    if min_azioni <= 0 or max_azioni <= 0 or min_azioni > max_azioni:
        raise ValueError("Intervallo azioni non valido: assicurati che 0 < min_azioni <= max_azioni.")

    # --- Gestione della lista di numero azioni per ogni LG ---
    if list_n_azioni_linea_guida is None:
        # Caso 1: non è stata passata → la creo casualmente
        # Creo una lista di n_lg numeri interi casuali tra min_azioni e max_azioni
        list_n_azioni_linea_guida = [random.randint(min_azioni, max_azioni) for _ in range(n_lg)]
    else:
    # Caso 2: lista fornita dall'utente

        # Deve avere la stessa lunghezza di n_lg
        if len(list_n_azioni_linea_guida) != n_lg:
            raise ValueError("Dimensioni azioni per LG e numero linee guida non compatibili.")

        # Normalizzo i valori con _to_pos_int (accetta int, float interi tipo 2.0, numpy.int, ecc.)
        list_n_azioni_linea_guida = [
            _to_pos_int(x, f"list_n_azioni_linea_guida[{i}]")
            for i, x in enumerate(list_n_azioni_linea_guida)
        ]
    ##################################################################################################################################à

    #generazione vera e propria
    
    elenco_lg = []
    
    for i in range(n_lg):
        # Nome della LG (casuale)
        nome_linea_guida = genera_lg_name(1)

        # Crea l'oggetto L_G_
        lg = L_G_(nome_linea_guida)

        # Genera le azioni come dict { 'A': [...], 'B': [...], ... }
        n_azioni = list_n_azioni_linea_guida[i]
        azioni = genera_action_per_label(n_azioni)

        # Aggiunge ogni azione alla linea guida
        for nome, valori in azioni.items():
            lg.add_action(nome, valori)

        lg.optimize()
        elenco_lg.append(lg)

    return elenco_lg





def genera_test(n_test, n_lg_per_test=None, n_azioni_per_lg=None, n_paz_per_lg=None,
                min_lg=1, max_lg=5,
                min_azioni=1, max_azioni=10,
                min_val_t0=0, max_val_t0=200,
                seed=None, 
                base_folder="lg_tests"):
    
    '''
    Genera n_test cartelle (lg_test_i).  
    Ogni cartella contiene:
    - un file Excel per ogni linea guida (matrice ottimizzata),
    - un CSV "elenco_istanze.csv" con righe [nome_LG, persona, t0].

    Per ogni test:
    • il numero di LG deriva da n_lg_per_test (o random tra min_lg/max_lg),
    • le azioni per ciascuna LG da n_azioni_per_lg (o random tra min_azioni/max_azioni),
    • per ogni LG vengono creati n_paz_per_lg pazienti, ognuno con nome e t0 random.

    Parametri principali:
    n_test            → quanti test generare
    n_lg_per_test     → lista num. LG per test
    n_azioni_per_lg   → lista di liste num. azioni per LG
    n_paz_per_lg      → lista num. pazienti per LG
    min/max_lg, min/max_azioni, min/max_val_t0, seed
    '''
    from utils.utils import _to_pos_int,_clean_label
    from utils.check import check_genera_test
    from adapters.creazione_csv import salva_lg_excel,salva_elenco_istanze

    # all'inizio svuoto tutta la cartella base
    if os.path.exists(base_folder):
        shutil.rmtree(base_folder)
    os.makedirs(base_folder, exist_ok=True)

    # Svuota la cartella delle matrici ottime
    # versione robusta: cartella sorella di 'src'
    here = Path(__file__).resolve()
    project_root = next((p.parent for p in here.parents if p.name == "src"), Path.cwd())
    optim_dir = project_root / "optim_matrix_tests"

    shutil.rmtree(optim_dir, ignore_errors=True)
    optim_dir.mkdir(parents=True, exist_ok=True)

    # Check
    ##############################################################################################################################
    # ---------- seed opzionale ----------
    if seed is not None:
        random.seed(seed)

    # check + normalizzazione
    n_lg_per_test, n_azioni_per_lg, n_paz_per_lg = check_genera_test(
                                                                    n_test, n_lg_per_test, n_azioni_per_lg, n_paz_per_lg,
                                                                    min_lg, max_lg, min_azioni, max_azioni, _to_pos_int
                                                                    )
    

    #######################################################################################################################################################

    for i in range(0,n_test):
       
        
        elenco_linee_guida_del_test= genera_lg(n_lg=n_lg_per_test[i], list_n_azioni_linea_guida=n_azioni_per_lg[i], min_azioni=min_azioni, max_azioni=max_azioni,seed=None)

        salva_lg_excel(elenco_linee_guida_del_test,i) #salvo le matrici ottimizzate in file excel

        righe_istanze = []  # conterrà [nome_lg, nome_persona, t0] per questo test

        for elem in elenco_linee_guida_del_test:
            nome_lg=_clean_label(elem.name_L_G_)
            for j in range(0,n_paz_per_lg[i]):
                nome_persona=genera_nome_persona()
                t0=random.randint(min_val_t0, max_val_t0)
                righe_istanze.append([nome_lg, nome_persona, t0])

            
        salva_elenco_istanze(righe_istanze, test_index=i)
        



'''
def genera_dati_tests(n_test, seed=42):
    from utils.utils import calcola_numero_nodi
    """
    Genera dati per n_test con buona diversità di 'nodi' distribuendo i test su 4 fasce:
      Small, Medium, Large, X-Large.
    Ritorna:
      n_lg_per_test      : list[int]
      n_paz_per_lg       : list[int]
      n_azioni_per_lg    : list[list[int]]
      num_nodi           : list[int]  (calcolati con calcola_numero_nodi)

    Parametri fascia (range inclusivi):
      Small : LG 1-3,  Paz 1-2,  Azioni 1-3
      Medium: LG 3-5,  Paz 2-3,  Azioni 3-6
      Large : LG 4-6,  Paz 3-5,  Azioni 5-8
      XLarge: LG 5-8,  Paz 5-8,  Azioni 7-10
    """
    random.seed(seed)

    tiers = [
    ((1, 3), (1, 2), (1, 3)),   # Small
    ((3, 5), (2, 3), (3, 6)),   # Medium
    ((4, 6), (3, 5), (5, 8)),   # Large
    ((5, 7), (5, 6), (7, 9)),   # X-Large (cap a ~800 nodi max)
    ]

    # Quanti test per fascia (ripartizione quasi uniforme)
    base, rem = divmod(n_test, len(tiers))
    per_tier = [base + (1 if i < rem else 0) for i in range(len(tiers))]

    n_lg_per_test, n_paz_per_lg, n_azioni_per_lg, num_nodi = [], [], [], []

    for (lg_rng, paz_rng, az_rng), n_this_tier in zip(tiers, per_tier):
        lg_lo, lg_hi = lg_rng
        p_lo, p_hi   = paz_rng
        a_lo, a_hi   = az_rng

        for _ in range(n_this_tier):
            n_lg  = random.randint(lg_lo, lg_hi)
            paz   = random.randint(p_lo, p_hi)
            azioni = [random.randint(a_lo, a_hi) for _ in range(n_lg)]

            n_lg_per_test.append(n_lg)
            n_paz_per_lg.append(paz)
            n_azioni_per_lg.append(azioni)
            num_nodi.append(calcola_numero_nodi(azioni, paz))
    for i in range(len(num_nodi)):
        print(f"test {i:02d}: LG={n_lg_per_test[i]}, paz={n_paz_per_lg[i]}, azioni={n_azioni_per_lg[i]} -> nodi={num_nodi[i]}")

    return n_lg_per_test, n_paz_per_lg, n_azioni_per_lg

    '''
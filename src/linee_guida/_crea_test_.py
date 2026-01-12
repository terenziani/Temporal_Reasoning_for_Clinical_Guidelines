import pandas as pd
import numpy as np
from time import perf_counter

import json
from pathlib import Path
from collections import defaultdict
from json import JSONDecodeError

from domain.L_G_ import L_G_
from services.generazione_istanze import *
from services.print_matrice import pretty_print_tensor
from utils.utils import check_admissibility_range, calcola_numero_nodi
from adapters.creazione_csv import *
from adapters.creazione_csv import _save_defaultdict_list

from adapters.lettura_csv import *
from adapters.lettura_csv import _load_defaultdict_list

from services.analisi import lettura_e_creazione_singolo_test
from collections import defaultdict



# -----------------------------------------------------------------------------
# Persistenza tempi:
# - I file JSON vivono in <root>/total_times come sorella di 'src'
# - All'avvio: se i file non esistono o sono vuoti/illeggibili -> dizionari vuoti
#   altrimenti carico in defaultdict(list) convertendo le chiavi a int.
# - Durante i test: aggiorno i dizionari (append dei tempi per chiave = num. nodi)
# - A fine run: salvo i dizionari su JSON (chiavi come stringhe, valori = liste)
# -----------------------------------------------------------------------------


# Individua la root di progetto (padre di 'src'); fallback alla CWD
_here = Path(__file__).resolve()
_project_root = next((p.parent for p in _here.parents if p.name == "src"), Path.cwd())
_total_times_dir = _project_root / "total_times"
_total_times_dir.mkdir(parents=True, exist_ok=True)

DOWNLOAD_PATH = _total_times_dir / "download_times.json"
OPTIMIZE_PATH = _total_times_dir / "optimize_times.json"
STORE_PATH = _total_times_dir / "store_times.json"



# --- Inizio script/run: carico (o inizializzo) i 2 dizionari persistenti ---
dizionario_download_times = _load_defaultdict_list(DOWNLOAD_PATH)
dizionario_optim_times    = _load_defaultdict_list(OPTIMIZE_PATH)
dizionario_store_times    = _load_defaultdict_list(STORE_PATH)


n_test= 1                                   #es: 3
n_lg_per_test=[1]                         #es: [2,4,3]
n_paz_per_lg=[17]                          #es: [6,1,3]
n_azioni_per_lg=[ [10]  ]         #es: [[4,7], [5,4,7,6],[1,3,1]]



'''
n_test= 2                                   #es: 3
n_lg_per_test=[2,3]                         #es: [2,4,3]
n_paz_per_lg=[4,5]                          #es: [6,1,3]
n_azioni_per_lg=[ [7,5], [4,8,3]  ]         #es: [[4,7], [5,4,7,6],[1,3,1]]
'''

'''
n_test = 4
n_lg_per_test = [3,3,3,3]
n_paz_per_lg = [2,2,2,2]
n_azioni_per_lg = [[5,1,1],[1,2,4],[3,2,3],[2,3,2]]

# Incremento di 1 ovunque
n_paz_per_lg  = [x + 7 for x in n_paz_per_lg]
n_azioni_per_lg = [[x + 6 for x in sub] for sub in n_azioni_per_lg]

print(n_lg_per_test)
print(n_paz_per_lg)
print(n_azioni_per_lg)
'''


'''
#test random automatici
n_test=5
n_lg_per_test, n_paz_per_lg, n_azioni_per_lg = genera_dati_tests(n_test, seed=31415)
'''

'''
#n_az_=8
n_lg_=4
n_test = 5
n_lg_per_test = list(n_lg_*np.ones(n_test))
n_paz_per_lg = list(n_lg_*np.ones(n_test))
n_azioni_per_lg = [[4,4,4,4],[8,8,8,8],[12,12,12,12],[16,16,16,16],[20,20,20,20]]
print(n_lg_per_test)
print(n_paz_per_lg)
print(n_azioni_per_lg)
'''
'''
n_lg_=4
n_test = 10
n_lg_per_test = list(n_lg_*np.ones(n_test))
n_paz_per_lg = list(n_lg_*np.ones(n_test))
n_azioni_per_lg = [[4,4,4,4] for _ in range(n_test)]
'''


genera_test(n_test=n_test, n_lg_per_test=n_lg_per_test,n_azioni_per_lg=n_azioni_per_lg,n_paz_per_lg=n_paz_per_lg)


'''
# Per la lista di test che lancio, salvo i valori
# ogni entrata è il test i-esimo
elenco_time_download=[]
elenco_time_optim=[]
elenco_time_store=[]
elenco_optim_matrix=[]
elenco_labels=[]
numero_nodi_per_test=[] #NB!! stiamo salvando la radice quadrata del numero di nodi
#print(f'il numero di nodi del test è {numero_nodi_per_test[0]} x {numero_nodi_per_test[0]} = {numero_nodi_per_test[0]**2}')
'''



print(n_test, n_lg_per_test,n_azioni_per_lg,n_paz_per_lg)
#faccio un test per volta
for i in range(0,n_test):
    
    numero_nodi_del_test_corrente=calcola_numero_nodi(lista_n_azioni_per_lg=n_azioni_per_lg[i],int_numero_pazienti_per_lg=n_paz_per_lg[i])    
    print(numero_nodi_del_test_corrente)
    #download
    _tic=  perf_counter()

    dictionary = leggi_cartella_lg(f"lg_tests/lg_test_{i}") 
    list_lg,list_names,list_t0= leggi_elenco_istanze(f"lg_tests/lg_test_{i}")
    
    print(f'list_lg={list_lg}')
    print(f'list_names={list_names}')
    print(f'list_t0={list_t0}')
    for lg_name, (labels, _) in dictionary.items():
        print(f"Linea guida dentro dictionary (chiave): {lg_name}")
        print(f'labels dentro a dictionary{labels}')

    time_download= perf_counter()- _tic

    #analisi
    matrix_ottima, labels, time_for_optimization=lettura_e_creazione_singolo_test(dictionary=dictionary,
        list_names_lg=list_lg,
        list_names_persone=list_names,
        list_t0=list_t0)
    
    #print(labels)

    #upload file con matrice ottima
    _tac=  perf_counter()
    salva_matrice_ottima( matrix=matrix_ottima,labels=labels, i=i)
    time_store= perf_counter()- _tac

    '''
    #append nelle liste
    elenco_time_download.append(time_download)
    elenco_time_optim.append(time_for_optimization)
    elenco_time_store.append(time_store)
    elenco_optim_matrix.append(matrix_ottima)
    elenco_labels.append(labels)
    numero_nodi_per_test.append(numero_nodi_del_test_corrente)
    '''

    #aggiorno i tempi nei dizionari
    dizionario_download_times[numero_nodi_del_test_corrente].append(time_download)
    dizionario_optim_times[numero_nodi_del_test_corrente].append(time_for_optimization)
    dizionario_store_times[numero_nodi_del_test_corrente].append(time_store)

#salvo lo stato aggiornato sui due file JSON ---
_save_defaultdict_list(DOWNLOAD_PATH, dizionario_download_times)
_save_defaultdict_list(OPTIMIZE_PATH, dizionario_optim_times)
_save_defaultdict_list(STORE_PATH, dizionario_store_times)


# '''
# pretty_print_tensor(M=elenco_optim_matrix[0], labels=elenco_labels[0], titolo="")
# '''

import pandas as pd
import numpy as np
from time import perf_counter
import random 
import json
from pathlib import Path
from collections import defaultdict
from json import JSONDecodeError

from domain.L_G_ import L_G_
from services.generazione_istanze import *
from services.analisi_SCMMN import*
from services.print_matrice import pretty_print_tensor
from utils.utils import check_admissibility_range, calcola_numero_nodi
from adapters.creazione_csv import *
from adapters.creazione_csv import _save_defaultdict_list

from adapters.lettura_csv import *
from adapters.lettura_csv import _load_defaultdict_list

from services.analisi import lettura_e_creazione_singolo_test
from services.floyd_warshall import floyd_warshall
from collections import defaultdict



# Individua la root di progetto (padre di 'src'); fallback alla CWD
_here = Path(__file__).resolve()
_project_root = next((p.parent for p in _here.parents if p.name == "src"), Path.cwd())
_total_times_dir = _project_root / "total_times"
_total_times_dir.mkdir(parents=True, exist_ok=True)
_test_dir= _project_root / "lg_tests" / "lg_test_0"



n_test= 1                                   #es: 3
n_lg_per_test=[1]                         #es: [2,4,3]
n_paz_per_lg=[200]                          #es: [6,1,3]
n_azioni_per_lg=[ [10]  ]         #es: [[4,7], [5,4,7,6],[1,3,1]]

genera_test(n_test=n_test, n_lg_per_test=n_lg_per_test,n_azioni_per_lg=n_azioni_per_lg,n_paz_per_lg=n_paz_per_lg)
# dentro a lg_tests/lg_test_0/'...'.xlsx  ho la MN Template della linea guida

_test_dir= _project_root / "lg_tests/lg_test_0"


elenco_nomi=genera_nome_persona(n_paz_per_lg[0])
elenco_starting_times = [random.randint(0, 100) for _ in range(n_paz_per_lg[0])]
elenco_SCMMN=[] #solo la componente senza RT universale, ogni elemento è una matrice
#elementi per aiutare con RT universale
elenco_RT_riga=[] #lista di vettori. Ogni vettore ha alla i-esima posizione [dist_RT_nodoi ; 1]
elenco_RT_colonna=[] #lista di vettori. Ogni vettore ha alla i-esima posizione [dist_nodoi_RT ; 1]
elenco_labels_tot=[] #è una lista di liste. La sottolista i-esima contiene i labels del paziente i
                    #NB:NESSUN sottoinsieme contiene RT come elemento 0


#----------------------------------
#test SCMMN
#----------------------------------

#k=1: tutti singoli
######################################################################
###############################################################
_tac=  perf_counter()
for i in range(0,n_paz_per_lg[0]):
    dict_lg=leggi_cartella_lg(_test_dir)
    nome_lg = list(dict_lg.keys())[0]
    labels_lg, matrix_template = dict_lg[nome_lg]

    #rinomino i labels
    prefisso = elenco_nomi[i]
    labels_mod = [f"{prefisso}_{lab}" for lab in labels_lg]

    t0 = elenco_starting_times[i]
    n = matrix_template.shape[0]

    #salvo la matrice che deriva dal template
    elenco_SCMMN.append(matrix_template)
    #salvo i collegamenti con RT
    new_row = matrix_template[0, :, :].copy().reshape(1, n, 2)
    new_row[0, :, 0] = new_row[0, :, 0] + t0
    new_row[0, :, 1] = 1
    elenco_RT_riga.append(new_row)
    
    new_col = matrix_template[:, 0, :].copy().reshape(n, 1, 2)
    new_col[:, 0, 0] = new_col[:, 0, 0] - t0
    new_col[:, 0, 1] = 1
    elenco_RT_colonna.append(new_col)

    elenco_labels_tot.append(labels_mod)

time_k1= perf_counter()- _tac


#check coerenza matrice trasformata con matrice template per il paziente 0
salva_matrice_ottima(matrix=elenco_SCMMN[0],labels=elenco_labels_tot[0],cartella="SCMMN_results",i='template_0')
salva_row_example(elenco_RT_riga[0], elenco_labels_tot[0], "new_row_example_0")
salva_col_example(elenco_RT_colonna[0], elenco_labels_tot[0], "new_col_example_0")
print(f'starting time di {elenco_nomi[0]}: {elenco_starting_times[0]}')

salva_matrice_ottima(matrix=elenco_SCMMN[1],labels=elenco_labels_tot[1],cartella="SCMMN_results",i='template_1')
salva_row_example(elenco_RT_riga[1], elenco_labels_tot[1], "new_row_example_1")
salva_col_example(elenco_RT_colonna[1], elenco_labels_tot[1], "new_col_example_1")
print(f'starting time di {elenco_nomi[1]}: {elenco_starting_times[1]}')


#salvo i risultati
json_path = append_tempo_scmmn(n_paz_per_lg[0], time_k1, k=1,base_filename="aggiunta_1_paziente")
print("Salvato su:", json_path)




#altri valori di k (ovvero k pazienti per petalo)
######################################################
######################################################
elenco_k=[2,4,8]
#elenco_k=[2]

risultati = {}  # chiave = k, valore = tutte le strutture per quel k


for k in elenco_k:
    new_elenco_SCMMN=[]
    new_elenco_RT_riga=[]
    new_elenco_RT_colonna=[]
    new_elenco_labels_tot=[]

    if len(elenco_nomi)% k == 0:

        tic=perf_counter()
        
        k_elenco_SCMMN=[elenco_SCMMN[i:i+k] for i in range(0, len(elenco_SCMMN), k)]
        #elementi per aiutare con RT universale
        k_elenco_RT_riga=[elenco_RT_riga[i:i+k] for i in range(0, len(elenco_RT_riga), k)] #lista di vettori. Ogni vettore ha alla i-esima posizione [dist_RT_nodoi ; 1]
        k_elenco_RT_colonna=[elenco_RT_colonna[i:i+k] for i in range(0, len(elenco_RT_colonna), k)] #lista di vettori. Ogni vettore ha alla i-esima posizione [dist_nodoi_RT ; 1]
        k_elenco_labels_tot=[elenco_labels_tot[i:i+k] for i in range(0, len(elenco_labels_tot), k)]

    else:
        raise ValueError(f'Il numero di pazienti {len(elenco_nomi)} non è divisibile per k {k}')
    

    for i in range(0,len(k_elenco_RT_riga)):
        
        adiax_matrix= crea_adiax_matrix_SCMMN(elenco_matrix_template=k_elenco_SCMMN[i],
                                             elenco_labels_pazienti=k_elenco_labels_tot[i],
                                             elenco_RT_colonne=k_elenco_RT_colonna[i],
                                             elenco_RT_righe=k_elenco_RT_riga[i],
                                             print_matrix=0)   
    
        optim_matrix,_= floyd_warshall(adiax_matrix)
        #pretty_print_tensor(optim_matrix)

        new_elenco_SCMMN.append(optim_matrix.copy()[1:,1:,:])
        new_elenco_RT_colonna.append(optim_matrix.copy()[1:,0:1,:])
        new_elenco_RT_riga.append(optim_matrix.copy()[0:1,1:,:])
        new_elenco_labels_tot.append([lab for sub in k_elenco_labels_tot[i] for lab in sub])


    time = perf_counter()-tic + time_k1
    #salvo i risultati nel dizionario
    risultati[k] = {
    "elenco_SCMMN": new_elenco_SCMMN,
    "elenco_RT_riga": new_elenco_RT_riga,
    "elenco_RT_colonna": new_elenco_RT_colonna,
    "elenco_labels_tot": new_elenco_labels_tot,
    "time":time  }

    #salvo i risultati dei tempi nel file json
    json_path = append_tempo_scmmn(n_paz_per_lg[0], risultati[k]["time"], k=k)
    print("Salvato su:", json_path)






#PRINT DEBUG
# print(f'Matrice ottima di petali da 2 persone, i primi due pazienti:')
# pretty_print_tensor(risultati[2]["elenco_SCMMN"][0])
print(f'tempo per k=2 : {risultati[2]["time"]}')
print(f'Numero di petali complessivi per {n_paz_per_lg[0]} pazienti raggruppati per 2: {len(risultati[2]["elenco_SCMMN"])} (CVD)')
print(f'Numero di petali complessivi per {n_paz_per_lg[0]} pazienti raggruppati per 4: {len(risultati[4]["elenco_SCMMN"])} (CVD)')
print(f'Numero di petali complessivi per {n_paz_per_lg[0]} pazienti raggruppati per 8: {len(risultati[8]["elenco_SCMMN"])} (CVD)')

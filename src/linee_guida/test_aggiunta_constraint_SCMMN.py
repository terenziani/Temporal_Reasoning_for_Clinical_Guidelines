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
n_paz_per_lg=[8]                          #es: [6,1,3]
n_azioni_per_lg=[ [10]  ]         #es: [[4,7], [5,4,7,6],[1,3,1]]

genera_test(n_test=n_test, n_lg_per_test=n_lg_per_test,n_azioni_per_lg=n_azioni_per_lg,n_paz_per_lg=n_paz_per_lg)
# dentro a lg_tests/lg_test_0/'...'.xlsx  ho la MN Template della linea guida

_test_dir= _project_root / "lg_tests/lg_test_0"


elenco_nomi=genera_nome_persona(n_paz_per_lg[0])
elenco_starting_times = [random.randint(0, 100) for _ in range(n_paz_per_lg[0])]
elenco_SCMMN=[] #solo la componente senza RT universale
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

      



######################################

elenco_k=[1,2,4,8]

for k in elenco_k:


    unione_elenco_SCMMN=[]
    unione_elenco_RT_riga=[]
    unione_elenco_RT_colonna=[]
    unione_elenco_labels_tot=[]

    tic=perf_counter()
    #unione da passare in input  
    #matrice
    unione_elenco_SCMMN.extend(elenco_SCMMN.copy()[:k])
    unione_elenco_SCMMN.extend(elenco_SCMMN.copy()[:k])
    #riga
    unione_elenco_RT_riga.extend(elenco_RT_riga.copy()[:k])
    unione_elenco_RT_riga.extend(elenco_RT_riga.copy()[:k])
    #colonna
    unione_elenco_RT_colonna.extend(elenco_RT_colonna.copy()[:k])
    unione_elenco_RT_colonna.extend(elenco_RT_colonna.copy()[:k])
    #labels
    unione_elenco_labels_tot.extend(elenco_labels_tot.copy()[:k])
    unione_elenco_labels_tot.extend(elenco_labels_tot.copy()[:k])

    adiax_matrix= crea_adiax_matrix_SCMMN(elenco_matrix_template=unione_elenco_SCMMN,
                                             elenco_RT_righe=unione_elenco_RT_riga,
                                             elenco_RT_colonne=unione_elenco_RT_colonna,
                                             elenco_labels_pazienti=unione_elenco_labels_tot,
                                             print_matrix=0)   
    
    optim_matrix,_= floyd_warshall(adiax_matrix)

    risultato_SCMMN=optim_matrix.copy()[1:,1:,:]
    risultato_riga=optim_matrix.copy()[0:1,1:,:]
    risultato_colonna=optim_matrix.copy()[1:,0:1,:]
    risultato_labels=unione_elenco_labels_tot

    #calcolo e salvo tempo
    time=perf_counter()-tic
    json_path = append_tempo_scmmn(n_paz_per_lg[0], time, k=k,base_filename="aggiunta_1_constraint")
    print("Salvato su:", json_path)
    





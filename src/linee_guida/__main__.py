import pandas as pd
import numpy as np
import threading
from time import perf_counter





from domain.L_G_ import L_G_
from domain.cammino_minimo import cammino_minimo
from adapters.creazione_csv import salva_lg_excel
from services.print_matrice import *
from utils.utils import *






'''
lg_1= L_G_('tumore')
lg_2= L_G_('tosse')

A=[0,0,6,8,6,8]
B=[10,12,11,14,1,2]
C=[4,4,12,16,8,12]

lg_1.add_action('A',A)
lg_1.add_action('B',B)
lg_1.add_action('C',C)

lg_2.add_action('A',A)
lg_2.add_action('B',B)
lg_2.add_action('C',C)
'''




'''
print("Nome linea guida:", lg_1.name_L_G_)

print("Action names (coppie con _S/_E):")
print(lg_1.action_names)

print("List action names (piatta):")
print(lg_1.list_action_names)

print("Start (coppie L,M):")
print(lg_1.start)

print("Duration (coppie L,M):")
print(lg_1.duration)

print("End (coppie L,M):")
print(lg_1.end)
'''



'''
    Each constraint is [azione1_ripetiz_S/E, azione2_ripetiz_S/E, </>/<=/>=/=, int]
    where int is ALWAYS at the right side of the disequality.
    es radio_2_E -  eco_4_S <= 7
'''




'''

constr1= ['B_S', 'A_E', '<=', 10]
constr2=  ['B_S', 'A_E', '>=', 5]
constr3= ['B_E','A_S', '=', 2]
constr4= ['B_E','A_S', '>=', 3]
constr5= [ 'B_E','A_E', '<', 4]
constr6=[ 'B_E','A_E', '>', 3]

lg_1.add_constraints(constr1)
lg_1.add_constraints(constr2)
lg_1.add_constraints(constr3)
lg_1.add_constraints(constr4)
lg_1.add_constraints(constr5)
lg_1.add_constraints(constr6)

'''





'''
print("Vincoli (coppie di azioni):")
print(lg_1.constraint_bw_actions)

print("Tipi di vincolo:")
print(lg_1.constraint_type)

print("Valori interi del vincolo:")
print(lg_1.constraint_int)
'''




'''
lg_1.optimize()
lg_1._repr_self(1)

lg_2.optimize()
'''



'''

test1= cammino_minimo()
istanza1=[lg_1, 'pippo',3]
istanza2=[lg_1, 'marco',30]
istanza3=[lg_1, 'franco',60]
test1.add_istanza(istanza1)
test1.add_istanza(istanza2)
test1.add_istanza(istanza3)
'''






'''
#guardo la linea guida aggiunta
print("Numero di istanze aggiunte:", test1.count_istanze)
print("Dimensioni istanze:", test1.dim_istanze)
print("Elenco actions:", test1.elenco_actions)
print("Elenco linee guida:", test1.elenco_lg)
#test1.stampa_lg(0,1)
print("Tempi iniziali:", test1.elenco_t0)
print("Nomi persone:", test1.elenco_nomi)
#print(f'\nLa linea guida della seconda istanza fornita è:\n')
#test1.stampa_lg(1,1)

'''




'''
v1 = [lg_1, 'pippo', 3,  'A_E', 0,
      lg_1, 'marco', 30, 'B_S', 1,
      '<=', 12530]

v2 = [lg_1, 'marco', 30, 'B_E', 1,
      lg_1, 'franco', 60, 'A_S', 2,
      '>=', 0.35637]

v3 = [lg_1, 'pippo', 3,  'B_E', 0,
      lg_1, 'pippo', 3,  'A_S', 0,
      '=',  0.1415]

test1.add_vincolo(v1)
test1.add_vincolo(v2)
test1.add_vincolo(v3)
'''


'''

print('inizio creazione adiax_matrix')
test1.create_adiax_matrix()
test1._repr_self(1)

'''





'''
salva_lg_excel([lg_1,lg_2],6)



liste = [["Rt","a","b","c","a","b","c"], ["Rt","c","e","r","c","e","r"]]
nomi = ["marco", "pippo"]
elenco_t0=[167,193]
elenco_nomi_lg=['tumore','tosse']
elenco_matrici_lg=[lg_1.optim_matrix,lg_1.optim_matrix]

camm=cammino_minimo()
camm.create_adiax_matrix(elenco_matrici_lg=elenco_matrici_lg, elenco_t0=elenco_t0)
camm.optimize()
camm._repr_self( elenco_nomi_azioni =liste, elenco_persone=nomi, elenco_t0 =elenco_t0, elenco_nomi_lg = elenco_nomi_lg)
'''





# test tempi
###############################################################################################################################################
###############################################################################################################################################
###############################################################################################################################################
'''
USA ctrl + / per selezionare/deselezionare
'''

# from pathlib import Path
# from adapters.lettura_csv import _load_defaultdict_list
# import json


# # Individua la root di progetto (padre di 'src'); fallback alla CWD
# _here = Path(__file__).resolve()
# _project_root = next((p.parent for p in _here.parents if p.name == "src"), Path.cwd())
# _total_times_dir = _project_root / "total_times"
# _total_times_dir.mkdir(parents=True, exist_ok=True)

# DOWNLOAD_PATH = _total_times_dir / "download_times.json"
# OPTIMIZE_PATH = _total_times_dir / "optimize_times.json"
# STORE_PATH = _total_times_dir / "store_times.json"
# '''
# # Debug utile: verifica davvero da dove stai leggendo
# print("Leggo da:", DOWNLOAD_PATH)
# print("Esiste?", DOWNLOAD_PATH.exists(), "   size:", DOWNLOAD_PATH.stat().st_size if DOWNLOAD_PATH.exists() else "—")
# print("PATH:", DOWNLOAD_PATH)
# with open(DOWNLOAD_PATH, "r", encoding="utf-8") as f:
#     print(f.read()) 
# print(dizionario_download_times)
# print(dizionario_optim_times)
# print(dizionario_store_times)
# '''

# # --- Inizio script/run: carico (o inizializzo) i 2 dizionari persistenti ---
# dizionario_download_times = _load_defaultdict_list(DOWNLOAD_PATH)
# dizionario_optim_times    = _load_defaultdict_list(OPTIMIZE_PATH)
# dizionario_store_times    = _load_defaultdict_list(STORE_PATH)

# #plot_times(dizionario_download_times, dizionario_optim_times, dizionario_store_times)
# '''
# cs=plot_times_combined(
#     dizionario_download_times, dizionario_optim_times, dizionario_store_times,
#     line_widths=[1.0, 1.0, 10.0, 1.0, 2.0],
#     colors=["C0", "C1", "C2", "C3", "C4"]
# )
# print(cs(1000**2))
# '''

# ticks=[4,8,12,16,20]
# plot_times_combined(
#     dizionario_download_times, dizionario_optim_times, dizionario_store_times,
#     line_widths=[1.0, 4.0, 1.0, 2.0],
#     colors=["C0", "C1", "C3", "C2"], x_ticks=ticks
# )
# plt.show()


###############################################################################################################################################
###############################################################################################################################################
###############################################################################################################################################



# tempi queries
###############################################################################################################################################
###############################################################################################################################################
###############################################################################################################################################

from pathlib import Path
from adapters.lettura_csv import _load_defaultdict_list,lettura_times_queries
import json

name_nec="times_nec.JSON"
name_pos="times_pos.JSON"

lista_ascisse, elenco_lista_ordinate_nec=lettura_times_queries(filename=name_nec)
lista_ascisse, elenco_lista_ordinate_pos=lettura_times_queries(filename=name_pos)

medie_ord_nec= [sum(col) / len(col) for col in zip(*elenco_lista_ordinate_nec)]
medie_ord_pos= [sum(col) / len(col) for col in zip(*elenco_lista_ordinate_pos)]

x_half = [v/2 for v in lista_ascisse]          # oppure: list(map(lambda v: v/2, x))
plot_times_queries(x_half, medie_ord_nec, medie_ord_pos, x_ticks=x_half)

print(medie_ord_pos)
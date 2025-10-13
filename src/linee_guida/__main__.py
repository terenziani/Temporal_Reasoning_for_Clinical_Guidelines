import pandas as pd
import numpy as np
import threading
from time import perf_counter





from domain.L_G_ import L_G_
from domain.cammino_minimo import cammino_minimo
from adapters.creazione_csv import salva_lg_excel
from services.print_matrice import *
from utils.utils import *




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

print(medie_ord_pos,medie_ord_nec)
from domain.L_G_ import L_G_
from services.generazione_valutazione_query import genera_domande_casuali_query,valuta_possibility_query, valuta_necessary_query
from services.generazione_istanze import genera_action_names

from pathlib import Path
from adapters.lettura_csv import leggi_excel_lg 
from adapters.creazione_csv import append_test_block 
from time import perf_counter





# trova la root del progetto (padre di 'src'); fallback a CWD
here = Path(__file__).resolve()
project_root = next((p.parent for p in here.parents if p.name == "src"), Path.cwd())
# path del file desiderato
path_excel = project_root / "optim_matrix_tests" / "optim_matrix_test_0.xlsx"
# chiamata 

print('start')
_tic= perf_counter()
labels, matrix = leggi_excel_lg(path_excel) #abbiamo ora la matrice ottima a cui fare le domande
tempo_download= perf_counter()-_tic

#se voglio scorporare il tempo di I/O e analizzare solo il tempo di query answering
tempo_download=0

#generiamo le domande casuali
elenco_numero_domande=[10,20,30,40,50,60,70,80,90,100]
time_tot_nec=[tempo_download]*len(elenco_numero_domande)
time_tot_pos= [tempo_download]*len(elenco_numero_domande)
print(time_tot_nec)
i=0
for n_domande in elenco_numero_domande:
    print(i)
    
    elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range,stringa_query_completa=genera_domande_casuali_query(labels,n_domande=n_domande)
    #print(stringa_query_completa)
    
    _tac=perf_counter()
    feasibility_nec, string_infeasibility_nec=valuta_necessary_query(matrix.copy() , elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range, comando='necessary' )
    time_nec=perf_counter()-_tac
    time_tot_nec[i]=time_tot_nec[i]+time_nec
    print(string_infeasibility_nec)

    _tic=perf_counter()
    feasibility_pos, string_infeasibility_pos=valuta_possibility_query(matrix.copy() , elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range, comando='possibility' )
    time_pos=perf_counter()-_tic
    time_tot_pos[i]=time_tot_pos[i]+time_pos
    print(string_infeasibility_pos)

    i=i+1

# cartella sorella di 'src'
out_dir = project_root / "total_times_queries"
NEC_PATH = out_dir / "times_nec.JSON"   
POS_PATH = out_dir / "times_pos.JSON"

append_test_block(NEC_PATH, elenco_numero_domande, time_tot_nec)
append_test_block(POS_PATH, elenco_numero_domande, time_tot_pos)
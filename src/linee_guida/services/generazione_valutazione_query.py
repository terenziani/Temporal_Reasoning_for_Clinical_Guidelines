import random
import numpy as np
from utils.utils import intersection,inclusione, check_admissibility_range
from services.floyd_warshall import floyd_warshall
from utils.check import format_infeasibility_report

def genera_domande_casuali_query(labels: list,n_domande:float, max_val_inf=-1000, min_val_sup=1000, max_val_assoluto=1300):
    stringa_output = ""

    #liste di liste (ogni sottolista è una coppia)
    elenco_coppie_range=[] 
    elenco_coppie_azioni=[]
    elenco_coppie_index=[]
    
    n_matrix=len(labels)
    
    for i in range(0,n_domande):
        coppia_az=[]
        coppia_range=[]
        coppia_index=[]
        
        #range
        lim_range_inf=random.randint(-max_val_assoluto,max_val_inf)
        max_range_sup= random.randint(max(lim_range_inf+1,min_val_sup),max_val_assoluto)
        coppia_range.append(lim_range_inf)
        coppia_range.append(max_range_sup)

        #index
        lim_az_index_1,lim_az_index_2= random.sample(range(n_matrix), 2)
        
        coppia_index.append(lim_az_index_1)
        coppia_index.append(lim_az_index_2)
        
        #nome azione       
        azione1= labels[lim_az_index_1]
        azione2= labels[lim_az_index_2]
        
        coppia_az.append(azione1)
        coppia_az.append(azione2)

        #aggiungo le coppie trovate all'elenco totale
        elenco_coppie_range.append(coppia_range)
        elenco_coppie_azioni.append(coppia_az)
        elenco_coppie_index.append(coppia_index)

        #aggiorno stringa output
        stringa_output += f"Domanda {i+1}: azioni {azione1} vs {azione2}, range = [{lim_range_inf}, {max_range_sup}] (indici({lim_az_index_1},{lim_az_index_2}))\n"
    
    return elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range,stringa_output
    


def valuta_necessary_query(matrix , elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range, comando='necessary' ):
    '''
    Per ogni domanda, si valuta in modo isolato se l'intervallo della domanda include l'intervallo della matrice.
    Se include per ogni domanda singolarmente, la query è positiva
    Se anche solo una è violata, la query è negativa
    '''

    if comando!= 'necessary':
        if comando== 'possibility':
            raise ValueError("Stai valutando una query POSSIBILE con il programma delle query NECESSARIE")
        else:
            raise ValueError("Comando NON rientra tra 'possibility' e 'necessary'")

    
    n_domande=len(elenco_coppie_range)
    feasibility=True
    string_infeasibility=''

    for i in range(0,n_domande):
        #ordiniamo i due indici, cosi che matrix[k,j] punti sempre all'estremo inf e matrix[j,k] all'estremo sup 
        index_ordinati= sorted(elenco_coppie_index[i])
        k= index_ordinati[0]
        j= index_ordinati[1]

        lower_domanda= [elenco_coppie_range[i][0],1]
        upper_domanda= [elenco_coppie_range[i][1],1]
        lower_matrix= matrix[k,j]
        upper_matrix= [- matrix[j,k][0], matrix[j,k][1]]

        incl= inclusione(a_low=lower_domanda, b_incluso_low=lower_matrix, a_sup=upper_domanda, b_incluso_sup=upper_matrix)
        
        if incl=='Not included':
            feasibility=False
            string_infeasibility += ( f"La query di necessità è negativa. Prima interrogazione NON rispettata:\n"
                f"Domanda {i+1}: azioni {elenco_coppie_azioni[i][0]} vs {elenco_coppie_azioni[i][1]}, "
                f"range = [{lower_domanda[0]}, {upper_domanda[0]}], (indici({elenco_coppie_index[i][0]},{elenco_coppie_index[i][1]})) "
                f"NON è ammissibile,\n il range reale infatti è [{lower_matrix[0]}, {upper_matrix[0]}]: "
                )
            
            return feasibility, string_infeasibility
    
    string_infeasibility += f'La query di necessità è positiva, ogni domanda di necessità è rispettata'
    return feasibility, string_infeasibility

        










def valuta_possibility_query(matrix , elenco_coppie_azioni,elenco_coppie_index,elenco_coppie_range, comando='possibility'):
    
    if comando!= 'possibility':
        if comando== 'necessary':
            raise ValueError("Stai valutando una query NECESSARIA con il programma delle query POSSIBILI")
        else:
            raise ValueError("Comando NON rientra tra 'possibility' e 'necessary'")
    
    #inizializzazione
    n_domande=len(elenco_coppie_range)
    feasibility=True
    string_infeasibility=''



    for i in range(0,n_domande):
        #ordiniamo i due indici, cosi che matrix[k,j] punti sempre all'estremo inf e matrix[j,k] all'estremo sup 
        index_ordinati= sorted(elenco_coppie_index[i])
        k= index_ordinati[0]
        j= index_ordinati[1]

        lower_domanda= [elenco_coppie_range[i][0],1]
        upper_domanda= [elenco_coppie_range[i][1],1]
        lower_matrix= matrix[k,j]
        upper_matrix= [- matrix[j,k][0], matrix[j,k][1]]

        #calcolo l'intersezione
        inter= intersection(low1=lower_matrix, low2=lower_domanda, up1=upper_domanda, up2=upper_matrix)
        
        #check incompatibilità preliminare
        if inter=='Not Ammissible':
            feasibility=False
            string_infeasibility += ( f"La query di possibilità è negativa.\n"
                f"La richiesta non è stata rispettata negli indici ({k},{j}) alla domanda D{i+1} "
                )  
            return feasibility, string_infeasibility      
        else:
            #aggiornamento matrice
            matrix[k,j]= inter[0]
            matrix[j,k]= [- inter[1][0], inter[1][1]]
               

    #check complessivo con floyd warshall
    
    #creo la sottomatrice che andrò a valutare
    indici_tot= np.array(sorted({x for sub in elenco_coppie_index for x in sub}), dtype=int)
    sub_matrix= matrix[np.ix_(indici_tot, indici_tot)]   # -> shape (k, k, 2), con k=len(indici)
    if floyd_warshall(sub_matrix)=='No acceptable solutions for Floyd Warshall':
        feasibility=False
        string_infeasibility += (f'Query NEGATIVA. \nLe singole domande sono ammissibili, ma non esiste una soluzione complessiva accettabile (Floyd Warshall non ha soluzione)')

        return feasibility, string_infeasibility

    else:

        string_infeasibility += f'La query di possibilità è positiva, tutte le domande sono contemporaneamente rispettate'
        return feasibility, string_infeasibility
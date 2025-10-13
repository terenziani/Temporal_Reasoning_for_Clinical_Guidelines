#FLOYD WARSHALL ALGORITHM

from utils.utils import *
from time import perf_counter

import numpy as np



def floyd_warshall(matrix, check_admissibility_original_adiax=0):
    
    
    """
    graph: matrice delle adiacenze (lista di liste)
           se non c'è arco -> float('inf')
    """


    if len(np.shape(matrix))!=3 or np.shape(matrix)[2]!=2:
        print('La lineaa guida deve essere fornita come tabella di adiacenza di tensori bidimensionali')

    else:
        n = np.shape(matrix)[0]

        if check_admissibility_original_adiax==1:
            #check che la matrice di adiacenza iniziale sia ammissibile
            for i in range(0,n):
                for j in range(i+1,n):
                    check=check_admissibility_range(matrix[i,j],matrix[j,i])
                    if check != None:
                        return f'range {i,j} of adiax matrix is not ammissibile. Floyd Warshall not applicabile'
        
        
        _tic=perf_counter()
        #Floyd Warshall vero e proprio
        for i in range(0,n):
            for j in range(i+1,n):      
                for k in range(0,n):    
                
                    
                    if k!=i and k!=j:

                        old_range=[matrix[i,j], [-matrix[j,i,0],matrix[j,i,1]]]
                        
                        #comp tra i e k, tra k e j
                        comp=composition(matrix[i,k], matrix[k,j], [-matrix[k,i,0],matrix[k,i,1]] , [-matrix[j,k,0],matrix[j,k,1]])

                        new_range= intersection(old_range[0], comp[0], old_range[1], comp[1] )


                        if new_range=='Not Ammissible':
                            return 'No acceptable solutions for Floyd Warshall'
                            
                        else:
                            val_min  = float(new_range[0][0])
                            flag_min = int(new_range[0][1])
                            val_max = float(new_range[1][0])
                            flag_max = int(new_range[1][1])

                            # i -> j
                            matrix[i, j, 0] = val_min
                            matrix[i, j, 1] = flag_min

                            # j -> i 
                            matrix[j, i, 0] = -val_max
                            matrix[j, i, 1] =  flag_max

                            
                    else:
                        # Do nothing, continue to next iteration
                        continue
        
        elapsed= perf_counter()-_tic

                
    return matrix, elapsed


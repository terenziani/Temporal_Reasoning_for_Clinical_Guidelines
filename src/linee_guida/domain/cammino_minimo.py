from services.floyd_warshall import floyd_warshall
from services.print_matrice import *
import numpy as np
import pandas as pd

class cammino_minimo:
    def __init__(self):
        
        #qua creo la symble table
        self.adiax_matrix= np.empty((0, 0, 2))
        self.optim_matrix= None
        self.time_to_optimize=None
        self.count_istanze=0 #count del numero di istanze fornite
        self.dim_istanze=[] #numero di azioni della linea guida per ogni istanza (compresa Rt iniziale)
                            # es lg ha solo azione A --> dim= 3 (Rt, A_S, A_E)
        self.elenco_actions= [] #salva [[Rt, A_S, A_E, D_S, D_E, ...], [...], ...] #ovvero la lista i contiene le azioni della linea guida dell'istanza i
                                #NB!! first action is always Rt
        
        self.elenco_lg=[] #ogni elemento è una classe linea_guida
        self.elenco_t0=[] #tempi in cui iniziano le istanze
        self.elenco_nomi=[] #elenco delle persone delle istanze
        #self.elenco_istanze=[] #ogni elemento è un'istanza, ovvero una lista di 3: [[lg,pers,t0], [lg,pers,t0],...]
        
        
        #istanza a cui appartiene la prima azione di ciascun vincolo
        self.vincolo_istanza1=[]
        #istanza a cui appartiene la seconda azione di ciascun vincolo
        self.vincolo_istanza2=[]
        self.vincolo_type=[]
        #prima azione a cui si riferisce il vincolo
        self.vincolo_azione1=[]
        #seconda azione a cui si riferisce il vincolo
        self.vincolo_azione2=[]
        #valore del vincolo
        self.vincolo_int=[]
        #numero totale dei vincoli
        self.vincolo_tot=0

    
    def add_istanza(self, istanza:list):

        """
        Adds a new instance to the problem.
        istanza: [linea_guida, nome_persona, t0]
            - linea_guida: oggetto L_G_ (contiene la matrice e le azioni)
            - nome_persona: stringa identificativa
            - t0: tempo iniziale
        action_names_lg: lista dei nomi delle azioni della linea guida
        """
        
        #aggiungo il tempo in cui inizia l'istanza
        self.elenco_t0.append(istanza[2])
        
        #aggiungo il nome della persona a cui è riferita l'istanza
        self.elenco_nomi.append(istanza[1])

        #aggiungo la linea guida dell'istanza
        self.elenco_lg.append(istanza[0])




        # Ricavo i nomi delle azioni dalla classe L_G_
        # #NB!!! first action of each guideline is 'Rt'        
        action_names_lg = istanza[0].list_action_names.copy()
        action_names_lg.insert(0, "Rt")
        # Salvo i nomi delle azioni associati a questa istanza
        self.elenco_actions.append(action_names_lg)


        # Ottengo il numero di azioni della linea guida (es Rt, A_s, A_E conta 3 )
        n_add = len(action_names_lg)
        # Salvo il numero di azioni da eseguire per la suddetta istanza
        self.dim_istanze.append(n_add)

        # Incremento il contatore delle istanze
        self.count_istanze += 1

        #Aggiungo l'intera istanza
        #self.elenco_istanze.append(istanza)


        
    def add_vincolo(self, vincolo:list):
        #vincolo:
        #[lg1, persona1, t01, nome_azione1_S/E ,istanza1, lg2, persona2, t02, nome_azione2_S/E, istanza_2, </<=/>/>=/=, int]
        
        
        ###########################################################################################################àà
        ##########################################################################################################àà
        #dovrei prima fare tutto il controllo che i vincoli siano stati forniti giusti come in L_G_

        #istanza a cui appartiene la prima azione di ciascun vincolo
        self.vincolo_istanza1.append(vincolo[4])
        #istanza a cui appartiene la seconda azione di ciascun vincolo
        self.vincolo_istanza2.append(vincolo[9])
        self.vincolo_type.append(vincolo[10])
        #prima azione a cui si riferisce il vincolo
        self.vincolo_azione1.append(vincolo[3])
        #seconda azione a cui si riferisce il vincolo
        self.vincolo_azione2.append(vincolo[8])
        #valore del vincolo
        self.vincolo_int.append(vincolo[11])
        #numero totale dei vincoli
        self.vincolo_tot+=1




        
                

    def create_adiax_matrix(self, elenco_matrici_lg:list =None, elenco_t0: list =None):   

        #########################################################################################################################
        if elenco_matrici_lg is None:
            #definizione della matrice di adiacenza senza vincoli
            tot_actions= sum(self.dim_istanze)
            #cumulativa ha come primo elemento 0, che rende piu facile i cicli for per definire adiax_matrix
            cumulativa = [0] + list(np.cumsum(self.dim_istanze))
        else:
            dim_istanze=[]
            for elem in elenco_matrici_lg:
                dim_istanze.append(np.shape(elem)[0])
            tot_actions= sum(dim_istanze)
            cumulativa = [0] + list(np.cumsum(dim_istanze))
            

        matrix = np.empty((tot_actions+1, tot_actions+1, 2), dtype=float)
        matrix[..., 0] = -np.inf   # primo valore del tensore
        matrix[..., 1] = 0         # secondo valore del tensore
        matrix[0,0] = [0,1] 


        if elenco_matrici_lg is None:
            for i in range (0,self.count_istanze):

                matrix[cumulativa[i]+1:cumulativa[i+1]+1, cumulativa[i]+1:cumulativa[i+1]+1, :] = self.elenco_lg[i].optim_matrix
                matrix[0,cumulativa[i]+1] = [self.elenco_t0[i],1]
                matrix[cumulativa[i]+1,0] = [- self.elenco_t0[i],1]
    
        else:
            for i in range(0, len(elenco_matrici_lg)):
                matrix[cumulativa[i]+1:cumulativa[i+1]+1, cumulativa[i]+1:cumulativa[i+1]+1, :] = elenco_matrici_lg[i]
                matrix[0,cumulativa[i]+1] = [elenco_t0[i],1]
                matrix[cumulativa[i]+1,0] = [- elenco_t0[i],1]

            
        ########################################################################################################################
        #aggiunta dei vincoli alla matrice di adiacenza

        #per ogni vincolo fornito
        if self.vincolo_tot !=0:
            for j in range(0,self.vincolo_tot):

                idx_ist_1= self.vincolo_istanza1[j]
                idx_ist_2=self.vincolo_istanza2[j]

                k1= self.elenco_actions[idx_ist_1].index(self.vincolo_azione1[j])
                k2= self.elenco_actions[idx_ist_2].index(self.vincolo_azione2[j])

                idx_1= cumulativa[idx_ist_1]+k1+1
                idx_2= cumulativa[idx_ist_2]+k2+1
            
                #sostituiamo i valori:
                #NB!!!!! devo tenere il massimo
                if self.vincolo_type[j]== '=':
                    matrix[idx_2,idx_1]= [self.vincolo_int[j],1]
                    matrix[idx_1,idx_2]= [-self.vincolo_int[j],1]

                
                if self.vincolo_type[j] == '>':
                    
                    matrix[idx_2,idx_1]= [max(matrix[idx_2,idx_1,0], self.vincolo_int[j]),0]
                
                if self.vincolo_type[j] == '<':
                    matrix[idx_1,idx_2]= [max(matrix[idx_1,idx_2,0], -self.vincolo_int[j]),0]
                
                if self.vincolo_type[j] == '>=':
                    if max(matrix[idx_1,idx_2,0], self.vincolo_int[j]) == self.vincolo_int[j]: #sto aggiornando, metto intervallo chiuso
                        matrix[idx_2,idx_1]= [self.vincolo_int[j],1]
                
                if self.vincolo_type[j] == '<=':
                    if max(matrix[idx_2,idx_1,0], -self.vincolo_int[j]) == -self.vincolo_int[j]: #sto aggiornando, metto intervallo chiuso
                        matrix[idx_1,idx_2]= [-self.vincolo_int[j],1]

                
    
                 
        self.adiax_matrix=matrix.copy()
    
    
    def optimize(self,stampa_adiax_matrix=0)  :          
        
        #Ottimizzo con Floyd Warshall
        matrice=self.adiax_matrix.copy()
        if stampa_adiax_matrix==1:
            print("=== ADIAX MATRIX (INPUT A FLOYD-WARSHALL) ===")
            pretty_print_tensor(
                self.adiax_matrix,
                labels=None,
                titolo="Adiax matrix (prima di Floyd-Warshall)"
            )
        self.optim_matrix, self.time_to_optimize = floyd_warshall(matrice)
       
        





    def stampa_lg(self, n_lg:int, stampa:int):
        '''
        stampa = 0 --> stampa solo la matrice
        '''
        #stampa della singola linea guida (la n_lg-esima) del test complessivo
        self.elenco_lg[n_lg]._repr_self(stampa)
        
    


        

    def _repr_self(self, stampa: int = 0, elenco_nomi_azioni:list =None, elenco_persone:list=None, elenco_t0:list =None, elenco_nomi_lg:list = None):

        # NB!! elenco_nomi_azioni è una lista di liste. 
        # Ogni sottolista contiene le azioni di una linea guida

        """
        stampa=0 -> niente stampa, solo return
        stampa=1 ->stampa solo la matrice ottima
        stampa=2 -> stampa anche riepilogo istanze e info varie.
        Stampa la matrice globale (tutte le istanze insieme), separando
        i due canali (valori / stati) tramite pretty_print_tensor.
        - Se ho la matrice ottimizzata, mostro quella.
        - Se FW ha dato infeasibile ('No acceptable solutions'), mostro l'adiax e lo dico.
        - Se optimize() non è ancora stato chiamato, mostro l'adiax.
        """
        if elenco_nomi_azioni is None:
            if stampa == 2:
                print("Numero di istanze aggiunte:", self.count_istanze)
                print("Dimensioni istanze:", self.dim_istanze)
                print("Elenco actions:", self.elenco_actions)
                print("Elenco linee guida:", self.elenco_lg)
                print("Tempi iniziali:", self.elenco_t0)
                print("Nomi persone:", self.elenco_nomi)


                # --- Vincoli ---
                print("\n--- VINCOLI AGGIUNTI ---")
                print("Totale vincoli:", self.vincolo_tot)
                print("Istanze (prima azione):",   self.vincolo_istanza1)
                print("Istanze (seconda azione):", self.vincolo_istanza2)
                print("Tipi:",                      self.vincolo_type)
                print("Azione1:",                   self.vincolo_azione1)
                print("Azione2:",                   self.vincolo_azione2)
                print("Valori interi:",             self.vincolo_int)

                # Dettaglio leggibile riga per riga
                print("\nDettaglio vincoli:")
                for j in range(self.vincolo_tot):
                    print(f"[inst{self.vincolo_istanza1[j]}] {self.vincolo_azione1[j]} "
                        f"{self.vincolo_type[j]} "
                        f"[inst{self.vincolo_istanza2[j]}] {self.vincolo_azione2[j]} "
                        f"+ ({self.vincolo_int[j]})")



        if elenco_nomi_azioni is None:
            # Labels globali: x0 + tutte le azioni delle istanze in sequenza
            flat_actions = flatten_actions(self.elenco_actions) 
            labels = ['x0'] + flat_actions
        else:
            flat_actions=combina(liste_azioni=elenco_nomi_azioni,nomi=elenco_persone,t0s=elenco_t0, lg_names =elenco_nomi_lg)
            labels = ['x0'] + flat_actions

        
        if stampa!=0:            
        # 1) ho una ottimizzata valida: stampo quella
            if isinstance(self.optim_matrix, np.ndarray) and self.optim_matrix.ndim == 3 and self.optim_matrix.shape[2] == 2:
                pretty_print_tensor(self.optim_matrix, labels=labels, titolo="Matrice OTTIMIZZATA (dopo Floyd_Warshall)")

            # 2) ho stringa di infeasibilità ma adiacenza disponibile: stampo adiacenza
            elif isinstance(self.optim_matrix, str) and self.optim_matrix == 'No acceptable solutions' \
                and isinstance(self.adiax_matrix, np.ndarray) and self.adiax_matrix.ndim == 3:
                pretty_print_tensor(self.adiax_matrix, labels=labels, titolo="Adiax matrix (prima di Floyd_Warshall)")
                print("\nGuide Line after Floyd Warshall: No acceptable solutions")

            # 2) ho stringa di infeasibilità perche adiacenza ha vincoli incompatibili: stampo adiacenza e dico quale range non è ammissibile
            elif isinstance(self.optim_matrix, str) and self.optim_matrix != 'No acceptable solutions' \
                and isinstance(self.adiax_matrix, np.ndarray) and self.adiax_matrix.ndim == 3:
                pretty_print_tensor(self.adiax_matrix, labels=labels, titolo="Adiax matrix NOT AMMISSIBILE (prima di Floyd_Warshall)")
                print(f"\nFloyd Warshall NON E' APPLICABILE in quanto {self.optim_matrix}")


            # 3) optimize non l’hai ancora lanciato: stampo adiacenza se c’è
            elif isinstance(self.adiax_matrix, np.ndarray) and self.adiax_matrix.size > 0:
                pretty_print_tensor(self.adiax_matrix, labels=labels, titolo="Adiax matrix (prima di Floyd Warshall) — optimize() non ancora eseguita")

            else:
                print("Matrix not available. Esegui create_adiax_matrix() e/o optimize().")
            
            
        return self.optim_matrix,labels
        

    
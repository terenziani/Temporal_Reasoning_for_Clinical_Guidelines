
import pandas as pd
import numpy as np


class L_G_:

  '''Each class represents a different guideline.
  Each action of L_G_ will be characterized by <L_start, M_start, L_end, M_end, L_duration, M_duration>.
  We obtain a table.
  '''
  #NB!! Si suppone che nella linea guida, i valori della linea di asbru siano inclusi 
  #NB!! I nomi delle azioni devono essere univoci. Sarà dunque necessario, se la linea guida contiene piu volte la stessa azione,
  #     fornire azione_j dove j è la volta attuale

  def __init__(self, name_L_G_: str):
    self.name_L_G_ = name_L_G_
    self.time_to_optimize=None
    self.action_names = [] #coppia(stesso nome con aggiunta _S/_E)
    self.list_action_names = [] #same as above, but as a list (helpful for constraints)
    self.start = [] #coppia (L,M)
    self.duration = [] #coppia (L,M)
    self.end = [] #coppia (L,M)

    self.constraint_bw_actions = [] #coppia(azione1,azione2)
    self.constraint_type = [] #singola
    self.constraint_int = [] #singola

    self.adiax_matrix = np.empty((0,0,2))
    self.optim_matrix = np.empty((0,0,2))

  def add_action(self, action_name: str, times: list):
    '''
    Aggiungi il nome dell'azione e la sua rappresentazione ASBRU spezzettata.
    '''
    if len(times) != 6:
      print('Action is not following the ASBRU notation')
    elif times[2] != times[0] + times[4] or times[3] != times[1] + times[5]:
      print('Start, End and Duration of the action are not compatible')
    else:
      self.action_names.append([action_name + '_S',action_name + '_E'])
      self.list_action_names.append(action_name + '_S')
      self.list_action_names.append(action_name + '_E')
      
      for i in range(len(times)):
        if i == 0:
          self.start.append([times[i],times[i+1]])
        elif i == 2:
          self.end.append([times[i],times[i+1]])
        elif i== 4:
          self.duration.append([times[i],times[i+1]])
  

  def add_constraints(self, vincolo: list):
    '''
    Each constraint is [azione1_ripetiz_S/E, azione2_ripetiz_S/E, </>/<=/>=/=, int]
    where int is ALWAYS at the right side of the disequality.
    es radio_2_E -  eco_4_S <= 7
    '''
    #NB!! int sempre dalla parte destra dell'uguale
    # Check length
    if len(vincolo) != 4:
        print('Constraint is not following the standard notation: must have 4 elements')
        return

    azione1 = vincolo[0]
    azione2 = vincolo[1]
    constraint_type = vincolo[2]
    valore_int = vincolo[3]

    # Check constraint type
    if constraint_type not in ['<', '>', '<=', '>=', '=']:
        print('Constraint type must be one of: <, >, <=, >=, =')
        return


    # Check if action names are in the guideline
    if azione1 not in self.list_action_names:
        print(f'Action "{azione1}" of the constraint not in the guideline')
        return
    if azione2 not in self.list_action_names:
        print(f'Action "{azione2}" of the constraint not in the guideline')
        return
    
    # Check S/E suffix
    if not (azione1.endswith('_S') or azione1.endswith('_E')):
        print('First action name must end with _S or _E')
        return
    if not (azione2.endswith('_S') or azione2.endswith('_E')):
        print('Second action name must end with _S or _E')
        return

    # If all checks pass, save constraint
    self.constraint_bw_actions.append([azione1,azione2])
    self.constraint_type.append(constraint_type)
    self.constraint_int.append(valore_int)



  def optimize(self):
    '''This function creates the table with the actions and optimizes it using Floyd Warshall.
    Output:
    - Optimized table if feasible solution
    - "No feasible solution" otherwise
    '''
    from services.floyd_warshall import floyd_warshall

    #creazione matrice di partenza
    n=2*len(self.action_names)
    matrix= np.zeros((n+1,n+1,2), dtype=float)
    for i in range(0,np.shape(matrix)[0]):
      for j in range(0,np.shape(matrix)[1]):

          if j!=i:
              matrix[i,j]= [float('-inf'), 0]
          else:
             matrix[i,j]= [0,1] #diagonale

    
    #aggiunta dati delle azioni
    for i in range(0,len(self.action_names)): #per ogni coppia


      # Least start  
      matrix[0,2*i+1]=[self.start[i][0],1]
      # Max start
      matrix[2*i+1,0]=[-self.start[i][1],1]
      # Least end
      matrix[0,2*i+2]=[self.end[i][0],1]
      # Max end
      matrix[2*i+2,0]=[-self.end[i][1],1]
      # Least duration
      matrix[2*i+1,2*i+2]=[self.duration[i][0],1]
      # Max duration 
      matrix[2*i+2,2*i+1]=[-self.duration[i][1],1]
    
      
      

    #aggiunta constraints
    
    #step1: searching the indexes of the actions
    if len(self.constraint_bw_actions) != 0:
      for j in range(0,len(self.constraint_bw_actions)):
        
        idx_1 = self.list_action_names.index(self.constraint_bw_actions[j][0])
        idx_2 = self.list_action_names.index(self.constraint_bw_actions[j][1])

        

        #sostituiamo i valori:
        #NB!!!!! devo tenere il massimo       
        if self.constraint_type[j] == '>':
          
          matrix[idx_2+1,idx_1+1]= [max(matrix[idx_2+1,idx_1+1,0], self.constraint_int[j]),0]
        
        if self.constraint_type[j] == '<':
          matrix[idx_1+1,idx_2+1]= [max(matrix[idx_1+1,idx_2+1,0], -self.constraint_int[j]),0]
        
        if self.constraint_type[j] == '>=':
          if max(matrix[idx_1+1,idx_2+1,0], self.constraint_int[j]) == self.constraint_int[j]: #sto aggiornando, metto intervallo chiuso
            matrix[idx_2+1,idx_1+1]= [self.constraint_int[j],1]
        
        if self.constraint_type[j] == '<=':
          if max(matrix[idx_2+1,idx_1+1,0], -self.constraint_int[j]) == -self.constraint_int[j]: #sto aggiornando, metto intervallo chiuso
            matrix[idx_1+1,idx_2+1]= [-self.constraint_int[j],1]

        
        if self.constraint_type[j]== '=':                           
          matrix[idx_2+1,idx_1+1]= [self.constraint_int[j],1]
          matrix[idx_1+1,idx_2+1]= [-self.constraint_int[j],1]
          
      
    
    self.adiax_matrix=matrix.copy()

    #ottimizzo con floyd warshall
    self.optim_matrix,self.time_to_optimize = floyd_warshall(self.adiax_matrix.copy())
    
          
           



  def _repr_self(self, stampa:int =0):

    from services.print_matrice import flatten_actions,pretty_print_tensor
    '''
    stampa = 0 --> stampa solo la matrice
    Displays:
    - Guideline name
    - Actions in the guideline
    - Pandas table of the matrix, with rows and columns as ['Rt'] + self.list_action_names
    '''
    
    if stampa== 1:
    
      print(f"Guideline name: {self.name_L_G_}")
      print("Actions in guideline:")
      for pair in self.action_names:
          print(f"  {pair[0]}, {pair[1]}")
      
      if len(self.constraint_bw_actions)!=0:
        print(f'Constraints:')
        j=0
        for elem in self.constraint_bw_actions:
          print(f'{elem[0]} {self.constraint_type[j]} {elem[1]} + ({self.constraint_int[j]})')
          j+=1





    # Labels globali: Rt + tutte le azioni
    flat_actions = flatten_actions(self.action_names)
    labels = ['Rt'] + flat_actions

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










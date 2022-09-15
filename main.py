# Vivante = 1/noir 
# Morte = 0/blanc

MaxLig=10
MaxCol=10

Matrice=[[0]*MaxLig for loup in range(MaxCol)]

def afficherMatrice(M):
    for i in range(MaxCol):
        print(Matrice[i])
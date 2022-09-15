# Vivante = 1/noir 
# Morte = 0/blanc

MaxLig=10
MaxCol=10

Matrice=[[0]*MaxLig for loup in range(MaxCol)]

def afficherMatrice(M):
    for i in Matrice:
        print(i)

Matrice[3][4]=1
Matrice[3][5]=1
Matrice[3][6]=1

for i in range(MaxLig):
    for j in range(MaxCol):
        if 
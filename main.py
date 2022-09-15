# Vivante = 1/noir 
# Morte = 0/blanc

MaxLig=10
MaxCol=10

Matrice=[[0]*MaxLig for loup in range(MaxCol)]

def afficherMatrice(M):
    for col in Matrice:
        print(col)

Matrice[3][4]=1
Matrice[3][5]=1
Matrice[3][6]=1

dico_voisines={}

def nombreVoisinsVivants(x,y):
    col=y
    lig=x
    voisin=0

    # Coin haut gauche
    if col==0 and lig==0:
        if Matrice[col][lig+1]==1:
            voisin+=1
        if Matrice[col+1][lig]==1:
            voisin+=1
        if Matrice[col+1][lig+1]==1:
            voisin+=1
    
    # Coin haut droite
    elif col==0 and lig==MaxLig-1:
        if Matrice[col][lig-1]==1:
            voisin+=1
        if Matrice[col+1][lig-1]==1:
            voisin+=1
        if Matrice[col+1][lig]==1:
            voisin+=1
    
    # Coin bas gauche
    elif col==MaxCol-1 and lig==0:
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col-1][lig+1]==1:
            voisin+=1
        if Matrice[col][lig]==1:
            voisin+=1

    # Coin bas droite
    elif col==MaxCol-1 and lig==MaxLig-1:
        if Matrice[col-col][lig-1]==1:
            voisin+=1
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col][lig-1]==1:
            voisin+=1

    # Bord haut
    elif lig==0:
        if Matrice[col][lig-1]==1:
            voisin+=1
        if Matrice[col][lig+1]==1:
            voisin+=1
        if Matrice[col-1][lig-1]==1:
            voisin+=1
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col-1][lig+1]==1:
            voisin+=1

    # Bord bas
    elif col==MaxCol-1:
        if Matrice[col+1][lig-1]:
            voisin+=1
        if Matrice[col+1][lig]:
            voisin+=1
        if Matrice[col+1][lig-1]:
            voisin+=1
        if Matrice[col][lig-1]:
            voisin+=1
        if Matrice[col][lig+1]:
            voisin+=1
    
    # Bord gauche
    elif lig==0:
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col-1][lig+1]==1:
            voisin+=1
        if Matrice[col][lig+1]==1:
            voisin+=1
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col-1][lig+1]==1:
            voisin+=1
    
    # Bord droite
    elif lig==MaxLig-1:
        if Matrice[col-1][lig-1]==1:
            voisin+=1
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col][lig-1]==1:
            voisin+=1
        if Matrice[col+1][lig-1]==1:
            voisin+=1
        if Matrice[col+1][lig]==1:
            voisin+=1

    # Autre
    else:
        if Matrice[col-1][lig-1]==1:
            voisin+=1
        if Matrice[col-1][lig]==1:
            voisin+=1
        if Matrice[col-1][lig+1]==1:
            voisin+=1
        if Matrice[col][lig-1]==1:
            voisin+=1
        if Matrice[col][lig]==1:
            voisin+=1
        if Matrice[col][lig+1]==1:
            voisin+=1
        if Matrice[col+1][lig-1]==1:
            voisin+=1
        if Matrice[col+1][lig]==1:
            voisin+=1
        if Matrice[col+1][lig+1]==1:
            voisin+=1
            
    return voisin

def redessinerGrille():
    for col in range(MaxCol):
        for lig in range(MaxLig):
            if Matrice[col][lig]==0 and nombreVoisinsVivants(col,lig)==3:
                Matrice[col][lig]=1
                    
            elif nombreVoisinsVivants(col,lig)>3:
                Matrice[col][col]=0
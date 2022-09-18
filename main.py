# Vivante = 1/noir 
# Morte = 0/blanc

MaxLig=10
MaxCol=10

Grille=[[0]*MaxLig for loup in range(MaxCol)]

Grille[3][4]=1
Grille[3][5]=1
Grille[3][6]=1

dico_voisines={}

def afficherGrille(M):
    for col in Grille:
        print(col)

def nombreVoisinsVivants(x,y):
    col=y
    lig=x
    voisin=0

    # Coin haut gauche
    if col==0 and lig==0:
        if Grille[col][lig+1]==1:
            voisin+=1
        if Grille[col+1][lig]==1:
            voisin+=1
        if Grille[col+1][lig+1]==1:
            voisin+=1
    
    # Coin haut droite
    elif col==0 and lig==MaxLig-1:
        if Grille[col][lig-1]==1:
            voisin+=1
        if Grille[col+1][lig-1]==1:
            voisin+=1
        if Grille[col+1][lig]==1:
            voisin+=1
    
    # Coin bas gauche
    elif col==MaxCol-1 and lig==0:
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col-1][lig+1]==1:
            voisin+=1
        if Grille[col][lig]==1:
            voisin+=1

    # Coin bas droite
    elif col==MaxCol-1 and lig==MaxLig-1:
        if Grille[col-col][lig-1]==1:
            voisin+=1
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col][lig-1]==1:
            voisin+=1

    # Bord haut
    elif lig==0:
        if Grille[col][lig-1]==1:
            voisin+=1
        if Grille[col][lig+1]==1:
            voisin+=1
        if Grille[col-1][lig-1]==1:
            voisin+=1
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col-1][lig+1]==1:
            voisin+=1

    # Bord bas
    elif col==MaxCol-1:
        if Grille[col+1][lig-1]:
            voisin+=1
        if Grille[col+1][lig]:
            voisin+=1
        if Grille[col+1][lig-1]:
            voisin+=1
        if Grille[col][lig-1]:
            voisin+=1
        if Grille[col][lig+1]:
            voisin+=1
    
    # Bord gauche
    elif lig==0:
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col-1][lig+1]==1:
            voisin+=1
        if Grille[col][lig+1]==1:
            voisin+=1
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col-1][lig+1]==1:
            voisin+=1
    
    # Bord droite
    elif lig==MaxLig-1:
        if Grille[col-1][lig-1]==1:
            voisin+=1
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col][lig-1]==1:
            voisin+=1
        if Grille[col+1][lig-1]==1:
            voisin+=1
        if Grille[col+1][lig]==1:
            voisin+=1

    # Autre
    else:
        if Grille[col-1][lig-1]==1:
            voisin+=1
        if Grille[col-1][lig]==1:
            voisin+=1
        if Grille[col-1][lig+1]==1:
            voisin+=1
        if Grille[col][lig-1]==1:
            voisin+=1
        if Grille[col][lig]==1:
            voisin+=1
        if Grille[col][lig+1]==1:
            voisin+=1
        if Grille[col+1][lig-1]==1:
            voisin+=1
        if Grille[col+1][lig]==1:
            voisin+=1
        if Grille[col+1][lig+1]==1:
            voisin+=1
            
    return voisin

def redessinerGrille(Grille):
    for col in range(MaxCol):
        for lig in range(MaxLig):
            if Grille[col][lig]==0 and nombreVoisinsVivants(col,lig)==3:
                Grille[col][lig]=1
                    
            elif nombreVoisinsVivants(col,lig)>3:
                Grille[col][col]=0
    
def evolution(Grille):
    for col in range(MaxCol):
        for lig in range(MaxLig):
            dico_voisines[(lig,col)]=nombreVoisinsVivants(lig,col)
    
    redessinerGrille(Grille)

afficherGrille(Grille)
Grille2=evolution(Grille)

while Grille!=Grille2:
    evolution(Grille)
    afficherGrille(Grille)
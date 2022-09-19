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
    voisin=0

    # Coin haut gauche
    if y==0 and x==0:
        for i in range(x,x+2):
            for j in range(y,y+2):
                if Grille[j][i]==1:
                    voisin+=1
    
    # Coin haut droite
    elif y==0 and x==MaxLig-1:
        for i in range(x-1,x+1):
            for j in range(y,y+2):
                if Grille[j][i]==1:
                    voisin+=1
    
    # Coin bas gauche
    elif y==MaxCol-1 and x==0:
        for i in range(x,x+2):
            for j in range(y-1,y+1):
                if Grille[j][i]==1:
                    voisin+=1

    # Coin bas droite
    elif y==MaxCol-1 and x==MaxLig-1:
        for i in range(x-1,x+1):
            for j in range(y-1,y+1):
                if Grille[j][i]==1:
                    voisin+=1

    # Bord haut
    elif x==0:
        for i in range(x-1,x+2):
            for j in range(y,y+2):
                if Grille[j][i]==1:
                    voisin+=1

    # Bord bas
    elif y==MaxCol-1:
        for i in range(x-1,x+2):
            for j in range(y-1,y+1):
                if Grille[j][i]==1:
                    voisin+=1
    
    # Bord gauche
    elif x==0:
        for i in range(x,x+2):
            for j in range(y-1,y+2):
                if Grille[j][i]==1:
                    voisin+=1
    
    # Bord droite
    elif x==MaxLig-1:
        for i in range(x-1,x+1):
            for j in range(y-1,y+2):
                if Grille[j][i]==1:
                    voisin+=1

    # Autre
    else:
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                if Grille[j][i]==1:
                    voisin+=1
    
    if Grille[y][x]==1:
        voisin-=1
        
    return voisin

def redessinerGrille(Grille):
    for x in range(MaxLig):
        for y in range(MaxCol):
            if Grille[y][x]==0 and nombreVoisinsVivants(x,y)==3:
                Grille[y][x]=1
             
            elif Grille[y][x]==1 and (nombreVoisinsVivants(x,y)>3 or nombreVoisinsVivants(x,y)<1):
                Grille[y][x]=0
            
    
    afficherGrille(Grille)
    
def evolution(Grille):
    for y in range(MaxCol):
        for x in range(MaxLig):
            dico_voisines[(x,y)]=nombreVoisinsVivants(x,y)
    
    redessinerGrille(Grille)
    

afficherGrille(Grille)
evolution(Grille)
print(nombreVoisinsVivants(6,3))

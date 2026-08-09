import tkinter as tk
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
    nb=0
    for col in range(x-1,x+2):
        for lig in range(y-1,y+2):
            if col>=0 and col<MaxCol and lig>=0 and lig<MaxLig and Grille[col][lig]==1:
                nb+=1
    if Grille[x][y]==1:
        nb-=1
    return nb

def redessinerGrille(Grille):
    for col in range(MaxCol):
        for lig in range(MaxLig):
            if dico_voisines[(lig,col)]==3:
                Grille[col][lig]=1
            elif dico_voisines[(lig,col)]<2 or dico_voisines[(lig,col)]>3:
                Grille[col][lig]=0

def evolution(Grille):
    for col in range(MaxCol):
        for lig in range(MaxLig):
            dico_voisines[(lig,col)]=nombreVoisinsVivants(col,lig)
    redessinerGrille(Grille)

def main():
    boucle()


def boucle():
    evolution(Grille)
    afficherGrille(Grille)
    fenetre.after(1000,boucle)

fenetre = tk.Tk()
fenetre.title("Jeu de la vie")
fenetre.geometry("500x500")
fenetre.after(1000,boucle)
fenetre.mainloop()

if __name__ == "__main__":
    fenetre = tk.Tk()
    fenetre.title("Jeu de la vie")
    fenetre.geometry("500x500")
    fenetre.after(1000,boucle)
    fenetre.mainloop()

    main()
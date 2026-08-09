import random
import tkinter as tk

# Vivante = 1 / noire
# Morte = 0 / blanche

MaxLig = 10
MaxCol = 10
TAILLE_CELLULE = 40
DELAI_MS = 500


def initialiserGrille():
    return [[0 for _ in range(MaxCol)] for _ in range(MaxLig)]


def grilleInitiale():
    grille = initialiserGrille()
    grille[3][4] = 1
    grille[3][5] = 1
    grille[3][6] = 1
    return grille


def afficherGrille(grille):
    for ligne in grille:
        print(ligne)


def nombreVoisinsVivants(grille, x, y):
    nb = 0
    for ligne in range(x - 1, x + 2):
        for col in range(y - 1, y + 2):
            if (
                0 <= ligne < MaxLig
                and 0 <= col < MaxCol
                and (ligne, col) != (x, y)
                and grille[ligne][col] == 1
            ):
                nb += 1
    return nb


def evolution(grille):
    nouvelle_grille = initialiserGrille()
    for ligne in range(MaxLig):
        for col in range(MaxCol):
            voisins = nombreVoisinsVivants(grille, ligne, col)
            if grille[ligne][col] == 1:
                nouvelle_grille[ligne][col] = 1 if voisins in (2, 3) else 0
            else:
                nouvelle_grille[ligne][col] = 1 if voisins == 3 else 0
    return nouvelle_grille


def dessinerGrille(canvas, grille):
    canvas.delete("all")
    for ligne in range(MaxLig):
        for col in range(MaxCol):
            x0 = col * TAILLE_CELLULE
            y0 = ligne * TAILLE_CELLULE
            x1 = x0 + TAILLE_CELLULE
            y1 = y0 + TAILLE_CELLULE
            couleur = "black" if grille[ligne][col] == 1 else "white"
            canvas.create_rectangle(x0, y0, x1, y1, fill=couleur, outline="gray")


def main():
    fenetre = tk.Tk()
    fenetre.title("Jeu de la vie")
    fenetre.geometry(f"{MaxCol * TAILLE_CELLULE + 120}x{MaxLig * TAILLE_CELLULE + 70}")

    controles = tk.Frame(fenetre)
    controles.pack(side=tk.TOP, pady=8)

    btn_start = tk.Button(controles, text="Pause", width=10)
    btn_start.pack(side=tk.LEFT, padx=4)

    btn_reset = tk.Button(controles, text="Réinitialiser", width=12)
    btn_reset.pack(side=tk.LEFT, padx=4)

    btn_random = tk.Button(controles, text="Aléatoire", width=10)
    btn_random.pack(side=tk.LEFT, padx=4)

    canvas = tk.Canvas(fenetre, width=MaxCol * TAILLE_CELLULE, height=MaxLig * TAILLE_CELLULE)
    canvas.pack()

    grille = grilleInitiale()
    animation_en_cours = True

    def toggle_animation():
        nonlocal animation_en_cours
        animation_en_cours = not animation_en_cours
        btn_start.config(text="Pause" if animation_en_cours else "Démarrer")
        if animation_en_cours:
            boucle()

    def reset_grille():
        nonlocal grille, animation_en_cours
        grille = grilleInitiale()
        animation_en_cours = False
        btn_start.config(text="Démarrer")
        dessinerGrille(canvas, grille)

    def grille_aleatoire():
        nonlocal grille, animation_en_cours
        grille = [
            [1 if random.random() < 0.5 else 0 for _ in range(MaxCol)]
            for _ in range(MaxLig)
        ]
        animation_en_cours = False
        btn_start.config(text="Démarrer")
        dessinerGrille(canvas, grille)

    def toggle_cell(event):
        nonlocal grille
        ligne = event.y // TAILLE_CELLULE
        col = event.x // TAILLE_CELLULE
        if 0 <= ligne < MaxLig and 0 <= col < MaxCol:
            grille[ligne][col] = 1 - grille[ligne][col]
            dessinerGrille(canvas, grille)

    canvas.bind("<Button-1>", toggle_cell)
    btn_start.config(command=toggle_animation)
    btn_reset.config(command=reset_grille)
    btn_random.config(command=grille_aleatoire)

    def boucle():
        nonlocal grille, animation_en_cours
        if animation_en_cours:
            grille = evolution(grille)
            dessinerGrille(canvas, grille)
            fenetre.after(DELAI_MS, boucle)

    dessinerGrille(canvas, grille)
    boucle()
    fenetre.mainloop()


if __name__ == "__main__":
    main()
import random
import tkinter as tk

# Vivante = 1 / noire
# Morte = 0 / blanche

MaxLig = 10
MaxCol = 10
TAILLE_CELLULE = 40
DELAI_MS = 500
VITESSE_MIN_MS = 100
VITESSE_MAX_MS = 2000


class Cellule:
    def __init__(self, vivante=False):
        self.vivante = vivante


class Grille:
    def __init__(self, lignes, colonnes):
        self.lignes = lignes
        self.colonnes = colonnes
        self.cellules = [
            [Cellule() for _ in range(colonnes)] for _ in range(lignes)
        ]

    def initialiser(self):
        self.cellules = [
            [Cellule() for _ in range(self.colonnes)] for _ in range(self.lignes)
        ]

    def grilleInitiale(self):
        self.initialiser()
        self.cellules[3][4].vivante = True
        self.cellules[3][5].vivante = True
        self.cellules[3][6].vivante = True
        return self

    def afficher(self):
        for ligne in self.cellules:
            print([1 if cellule.vivante else 0 for cellule in ligne])

    def placer_pattern(self, positions):
        self.initialiser()
        for ligne, col in positions:
            if 0 <= ligne < self.lignes and 0 <= col < self.colonnes:
                self.cellules[ligne][col].vivante = True

    def nombreVoisinsVivants(self, x, y):
        nb = 0
        for ligne in range(x - 1, x + 2):
            for col in range(y - 1, y + 2):
                if (
                    0 <= ligne < self.lignes
                    and 0 <= col < self.colonnes
                    and (ligne, col) != (x, y)
                    and self.cellules[ligne][col].vivante
                ):
                    nb += 1
        return nb

    def evolution(self):
        nouvelle_grille = Grille(self.lignes, self.colonnes)
        for ligne in range(self.lignes):
            for col in range(self.colonnes):
                voisins = self.nombreVoisinsVivants(ligne, col)
                cellule_actuelle = self.cellules[ligne][col]
                if cellule_actuelle.vivante:
                    nouvelle_grille.cellules[ligne][col].vivante = voisins in (2, 3)
                else:
                    nouvelle_grille.cellules[ligne][col].vivante = voisins == 3
        return nouvelle_grille


def dessinerGrille(canvas, grille):
    canvas.delete("all")
    for ligne in range(MaxLig):
        for col in range(MaxCol):
            x0 = col * TAILLE_CELLULE
            y0 = ligne * TAILLE_CELLULE
            x1 = x0 + TAILLE_CELLULE
            y1 = y0 + TAILLE_CELLULE
            couleur = "black" if grille.cellules[ligne][col].vivante else "white"
            canvas.create_rectangle(x0, y0, x1, y1, fill=couleur, outline="gray")


def main():
    fenetre = tk.Tk()
    fenetre.title("Jeu de la vie")
    fenetre.geometry(f"{MaxCol * TAILLE_CELLULE + 220}x{MaxLig * TAILLE_CELLULE + 100}")

    controles = tk.Frame(fenetre)
    controles.pack(side=tk.TOP, pady=8)

    btn_start = tk.Button(controles, text="Pause", width=10)
    btn_start.pack(side=tk.LEFT, padx=4)

    btn_reset = tk.Button(controles, text="Réinitialiser", width=12)
    btn_reset.pack(side=tk.LEFT, padx=4)

    btn_random = tk.Button(controles, text="Aléatoire", width=10)
    btn_random.pack(side=tk.LEFT, padx=4)

    btn_clear = tk.Button(controles, text="Vider", width=8)
    btn_clear.pack(side=tk.LEFT, padx=4)

    btn_step = tk.Button(controles, text="Étape", width=8)
    btn_step.pack(side=tk.LEFT, padx=4)

    label_generation = tk.Label(controles, text="Génération : 0")
    label_generation.pack(side=tk.LEFT, padx=8)

    vitesse = tk.Scale(
        controles,
        from_=VITESSE_MIN_MS,
        to=VITESSE_MAX_MS,
        orient=tk.HORIZONTAL,
        length=140,
        label="Délai",
    )
    vitesse.set(DELAI_MS)
    vitesse.pack(side=tk.LEFT, padx=6)

    canvas = tk.Canvas(fenetre, width=MaxCol * TAILLE_CELLULE, height=MaxLig * TAILLE_CELLULE)
    canvas.pack()

    grille = Grille(MaxLig, MaxCol).grilleInitiale()
    animation_en_cours = True
    generation = 0
    delai_ms = DELAI_MS

    def toggle_animation():
        nonlocal animation_en_cours
        animation_en_cours = not animation_en_cours
        btn_start.config(text="Pause" if animation_en_cours else "Démarrer")
        if animation_en_cours:
            boucle()

    def reset_grille():
        nonlocal grille, animation_en_cours, generation
        grille = Grille(MaxLig, MaxCol).grilleInitiale()
        animation_en_cours = False
        generation = 0
        label_generation.config(text="Génération : 0")
        btn_start.config(text="Démarrer")
        dessinerGrille(canvas, grille)

    def grille_aleatoire():
        nonlocal grille, animation_en_cours, generation
        grille = Grille(MaxLig, MaxCol)
        for ligne in range(MaxLig):
            for col in range(MaxCol):
                grille.cellules[ligne][col].vivante = random.random() < 0.5
        animation_en_cours = False
        generation = 0
        label_generation.config(text="Génération : 0")
        btn_start.config(text="Démarrer")
        dessinerGrille(canvas, grille)

    def vider_grille():
        nonlocal grille, animation_en_cours, generation
        grille = Grille(MaxLig, MaxCol)
        animation_en_cours = False
        generation = 0
        label_generation.config(text="Génération : 0")
        btn_start.config(text="Démarrer")
        dessinerGrille(canvas, grille)

    def avancer_une_etape():
        nonlocal grille, animation_en_cours, generation
        grille = grille.evolution()
        generation += 1
        label_generation.config(text=f"Génération : {generation}")
        dessinerGrille(canvas, grille)
        animation_en_cours = False
        btn_start.config(text="Démarrer")

    def maj_vitesse(_=None):
        nonlocal delai_ms
        delai_ms = vitesse.get()

    def toggle_cell(event):
        nonlocal grille, animation_en_cours
        ligne = event.y // TAILLE_CELLULE
        col = event.x // TAILLE_CELLULE
        if 0 <= ligne < MaxLig and 0 <= col < MaxCol:
            grille.cellules[ligne][col].vivante = not grille.cellules[ligne][col].vivante
            dessinerGrille(canvas, grille)
            animation_en_cours = False
            btn_start.config(text="Démarrer")

    canvas.bind("<Button-1>", toggle_cell)
    btn_start.config(command=toggle_animation)
    btn_reset.config(command=reset_grille)
    btn_random.config(command=grille_aleatoire)
    btn_clear.config(command=vider_grille)
    btn_step.config(command=avancer_une_etape)
    vitesse.config(command=maj_vitesse)
    vitesse.bind("<ButtonRelease-1>", maj_vitesse)

    def boucle():
        nonlocal grille, animation_en_cours, generation
        if animation_en_cours:
            grille = grille.evolution()
            generation += 1
            label_generation.config(text=f"Génération : {generation}")
            dessinerGrille(canvas, grille)
            fenetre.after(delai_ms, boucle)

    dessinerGrille(canvas, grille)
    boucle()
    fenetre.mainloop()


if __name__ == "__main__":
    main()
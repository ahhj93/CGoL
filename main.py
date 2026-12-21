import random
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

# Vivante = 1 / rouge
# Morte = 0 / blanche

MaxLig = 25
MaxCol = 25
TAILLE_CELLULE = 20
LARGEUR_GRILLE = MaxCol * TAILLE_CELLULE
HAUTEUR_GRILLE = MaxLig * TAILLE_CELLULE
LARGEUR_FENETRE = 600
HAUTEUR_FENETRE = 600
COULEUR_VIVANTE = "red"
COULEUR_MORTE = "white"
DELAI_MS = 500
VITESSE_MIN_MS = 100
VITESSE_MAX_MS = 2000

# Motifs de départ : positions (ligne, colonne) des cellules vivantes
MOTIFS = {
    # Structures stables
    "Bloc": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "Ruche": [(0, 1), (0, 2), (1, 0), (1, 3), (2, 1), (2, 2)],
    # Structures périodiques
    "Clignotant": [(0, 0), (0, 1), (0, 2)],
    "Crapaud": [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)],
    "Phare": [(0, 0), (0, 1), (1, 0), (2, 3), (3, 2), (3, 3)],
    "Pulsar": (
        [(l, c) for l in (0, 5, 7, 12) for c in (2, 3, 4, 8, 9, 10)]
        + [(l, c) for l in (2, 3, 4, 8, 9, 10) for c in (0, 5, 7, 12)]
    ),
    "Pentadécathlon": (
        [(0, 2), (0, 7), (2, 2), (2, 7)]
        + [(1, c) for c in (0, 1, 3, 4, 5, 6, 8, 9)]
    ),
    # Vaisseaux
    "Planeur": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Vaisseau léger": [
        (0, 1), (0, 4), (1, 0), (2, 0), (2, 4), (3, 0), (3, 1), (3, 2), (3, 3)
    ],
    # Motif dessiné au début de l'exercice 1
    "Figure de l'énoncé": [(0, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4)],
}


def centrerMotif(positions, lignes, colonnes):
    """Décale les positions d'un motif pour le placer au centre de la grille."""
    hauteur = max(ligne for ligne, _ in positions) + 1
    largeur = max(col for _, col in positions) + 1
    if hauteur > lignes or largeur > colonnes:
        raise ValueError("le motif est trop grand pour cette grille")
    haut = (lignes - hauteur) // 2
    gauche = (colonnes - largeur) // 2
    return [(haut + ligne, gauche + col) for ligne, col in positions]


def etatSuivant(etat, voisins):
    """Applique les règles (R1) et (R2) à une cellule."""
    if etat == 1:
        return 1 if voisins in (2, 3) else 0
    return 1 if voisins == 3 else 0


# ---------------------------------------------------------------------------
# Exercice 1 : version simple, sans interface graphique
# La grille est un tableau à deux dimensions contenant des 0 et des 1.
# ---------------------------------------------------------------------------

# Clé : position (ligne, colonne) ; valeur : nombre de voisines vivantes
dico_voisines = {}


def initialiserGrille():
    return [[0 for _ in range(MaxCol)] for _ in range(MaxLig)]


def nombreVoisinsVivants(grille, x, y):
    """Compte les voisines vivantes de la cellule en ligne x et colonne y."""
    nb = 0
    for ligne in range(x - 1, x + 2):
        for col in range(y - 1, y + 2):
            if (
                0 <= ligne < len(grille)
                and 0 <= col < len(grille[ligne])
                and (ligne, col) != (x, y)
                and grille[ligne][col] == 1
            ):
                nb += 1
    return nb


def redessinerGrille(grille):
    """Modifie la grille avec les règles, d'après dico_voisines (voir evolution)."""
    for ligne in range(len(grille)):
        for col in range(len(grille[ligne])):
            voisins = dico_voisines[(ligne, col)]
            grille[ligne][col] = etatSuivant(grille[ligne][col], voisins)


def evolution(grille):
    """Remplit dico_voisines, fait évoluer la grille et la renvoie."""
    dico_voisines.clear()
    for ligne in range(len(grille)):
        for col in range(len(grille[ligne])):
            dico_voisines[(ligne, col)] = nombreVoisinsVivants(grille, ligne, col)
    redessinerGrille(grille)
    return grille


def afficherGrille(grille):
    for ligne in grille:
        print(ligne)


def main_console(nb_generations=4):
    grille = initialiserGrille()
    for ligne, col in centrerMotif(MOTIFS["Clignotant"], MaxLig, MaxCol):
        grille[ligne][col] = 1
    print("Génération : 0")
    afficherGrille(grille)
    for generation in range(1, nb_generations + 1):
        grille = evolution(grille)
        print(f"Génération : {generation}")
        afficherGrille(grille)


# ---------------------------------------------------------------------------
# Exercice 2 : version graphique et programmation objet
# ---------------------------------------------------------------------------


class Cellule:
    def __init__(self, position, largeur, état=0):
        self.état = état  # 1 : case vivante, 0 : case non vivante
        self.position = position  # coordonnées (x, y) du coin en haut à gauche
        self.largeur = largeur
        self.rectangle = None  # identifiant du carré dessiné sur le canvas

    def couleur(self):
        return COULEUR_VIVANTE if self.état == 1 else COULEUR_MORTE

    def dessiner(self, canvas):
        couleur = self.couleur()
        # Sur de très petites cases, un contour gris cacherait la couleur
        contour = "gray" if self.largeur > 3 else couleur
        if self.rectangle is None:
            x, y = self.position
            self.rectangle = canvas.create_rectangle(
                x,
                y,
                x + self.largeur,
                y + self.largeur,
                fill=couleur,
                outline=contour,
            )
        else:
            canvas.itemconfig(self.rectangle, fill=couleur, outline=contour)

    def nombreVoisinsVivants(self, grille):
        x, y = self.position
        ligne_cellule = y // self.largeur
        col_cellule = x // self.largeur
        nb = 0
        for ligne in range(ligne_cellule - 1, ligne_cellule + 2):
            for col in range(col_cellule - 1, col_cellule + 2):
                if (
                    0 <= ligne < grille.lignes
                    and 0 <= col < grille.colonnes
                    and (ligne, col) != (ligne_cellule, col_cellule)
                    and grille.jeu[ligne][col].état == 1
                ):
                    nb += 1
        return nb


class Grille:
    def __init__(self, largeur, hauteur, dimCase):
        self.largeur = largeur
        self.hauteur = hauteur
        self.dimCase = dimCase
        self.lignes = hauteur // dimCase
        self.colonnes = largeur // dimCase
        self.canvas = None  # renseigné par dessinerGrille
        self.jeu = [
            [
                Cellule((col * dimCase, ligne * dimCase), dimCase)
                for col in range(self.colonnes)
            ]
            for ligne in range(self.lignes)
        ]
        # Clé des deux dictionnaires : position (ligne, colonne) de la case
        self.dico_Voisines = {}
        self.dico_Coul = {}
        for ligne in range(self.lignes):
            for col in range(self.colonnes):
                self.dico_Voisines[(ligne, col)] = 0
                self.dico_Coul[(ligne, col)] = self.jeu[ligne][col].couleur()

    def changerEtat(self, ligne, col, état):
        """Change l'état d'une case, met à jour sa couleur et la redessine."""
        cellule = self.jeu[ligne][col]
        if cellule.état != état:
            cellule.état = état
            self.dico_Coul[(ligne, col)] = cellule.couleur()
            if self.canvas is not None:
                cellule.dessiner(self.canvas)

    def initialiser(self):
        for ligne in range(self.lignes):
            for col in range(self.colonnes):
                self.changerEtat(ligne, col, 0)

    def grilleInitiale(self, motif="Clignotant"):
        self.placer_pattern(centrerMotif(MOTIFS[motif], self.lignes, self.colonnes))
        return self

    def afficher(self):
        afficherGrille([[cellule.état for cellule in ligne] for ligne in self.jeu])

    def placer_pattern(self, positions):
        self.initialiser()
        for ligne, col in positions:
            if 0 <= ligne < self.lignes and 0 <= col < self.colonnes:
                self.changerEtat(ligne, col, 1)

    def positionsVivantes(self):
        return [
            (ligne, col)
            for ligne in range(self.lignes)
            for col in range(self.colonnes)
            if self.jeu[ligne][col].état == 1
        ]

    def redessinerGrille(self):
        """Applique les règles d'après dico_Voisines et redessine les cases."""
        for ligne in range(self.lignes):
            for col in range(self.colonnes):
                voisins = self.dico_Voisines[(ligne, col)]
                self.changerEtat(
                    ligne, col, etatSuivant(self.jeu[ligne][col].état, voisins)
                )

    def evolution(self):
        for ligne in range(self.lignes):
            for col in range(self.colonnes):
                cellule = self.jeu[ligne][col]
                self.dico_Voisines[(ligne, col)] = cellule.nombreVoisinsVivants(self)
        self.redessinerGrille()
        return self

    def clicSouris(self, event):
        """Inverse l'état de la case cliquée."""
        ligne = event.y // self.dimCase
        col = event.x // self.dimCase
        if 0 <= ligne < self.lignes and 0 <= col < self.colonnes:
            self.changerEtat(ligne, col, 1 - self.jeu[ligne][col].état)


def dessinerGrille(canvas, grille):
    """Trace toute la grille sur le canvas et l'y rattache."""
    canvas.delete("all")
    # + 1 pixel pour voir les traits du bord droit et du bas
    canvas.config(width=grille.largeur + 1, height=grille.hauteur + 1)
    grille.canvas = canvas
    for ligne in grille.jeu:
        for cellule in ligne:
            cellule.rectangle = None
            cellule.dessiner(canvas)


# ---------------------------------------------------------------------------
# Exercice 3 : chargement et sauvegarde dans un fichier texte
# Première ligne : dimension N ; puis "ligne colonne" pour chaque cellule vivante
# ---------------------------------------------------------------------------


def chargerGrille(nom_fichier):
    """Renvoie la grille carrée décrite dans le fichier."""
    try:
        with open(nom_fichier, encoding="utf-8-sig") as fichier:
            nombres = [
                [int(mot) for mot in ligne.split()] for ligne in fichier if ligne.strip()
            ]
    except ValueError:
        raise ValueError("le fichier ne doit contenir que des nombres entiers")
    if not nombres or len(nombres[0]) != 1:
        raise ValueError("la première ligne doit contenir la dimension de la grille")
    dimension = nombres[0][0]
    if not 1 <= dimension <= LARGEUR_GRILLE:
        raise ValueError(f"la dimension doit être comprise entre 1 et {LARGEUR_GRILLE}")
    positions = nombres[1:]
    for position in positions:
        if len(position) != 2 or not all(0 <= n < dimension for n in position):
            raise ValueError(
                f"position incorrecte : {' '.join(map(str, position))} "
                f"(attendu : ligne et colonne entre 0 et {dimension - 1})"
            )

    # Cases de 20 sur 20, réduites si la grille ne tient pas dans la fenêtre
    dimCase = min(TAILLE_CELLULE, LARGEUR_GRILLE // dimension)
    grille = Grille(dimension * dimCase, dimension * dimCase, dimCase)
    grille.placer_pattern(positions)
    return grille


def sauvegarderGrille(grille, nom_fichier):
    if grille.lignes != grille.colonnes:
        raise ValueError("seule une grille carrée peut être sauvegardée")
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        fichier.write(f"{grille.lignes}\n")
        for ligne, col in grille.positionsVivantes():
            fichier.write(f"{ligne} {col}\n")


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------


def main():
    fenetre = tk.Tk()
    fenetre.title("Jeu de la vie")
    fenetre.geometry(f"{LARGEUR_FENETRE}x{HAUTEUR_FENETRE}")

    controles = tk.Frame(fenetre)
    controles.pack(side=tk.TOP, pady=6)

    btn_evoluer = tk.Button(controles, text="Evoluer", width=8)
    btn_evoluer.pack(side=tk.LEFT, padx=4)

    btn_stop = tk.Button(controles, text="Stop", width=8)
    btn_stop.pack(side=tk.LEFT, padx=4)

    btn_step = tk.Button(controles, text="Étape", width=8)
    btn_step.pack(side=tk.LEFT, padx=4)

    btn_reset = tk.Button(controles, text="Réinitialiser", width=10)
    btn_reset.pack(side=tk.LEFT, padx=4)

    btn_random = tk.Button(controles, text="Aléatoire", width=8)
    btn_random.pack(side=tk.LEFT, padx=4)

    btn_clear = tk.Button(controles, text="Vider", width=8)
    btn_clear.pack(side=tk.LEFT, padx=4)

    btn_quitter = tk.Button(controles, text="Quitter", width=8, command=fenetre.destroy)
    btn_quitter.pack(side=tk.LEFT, padx=4)

    infos = tk.Frame(fenetre)
    infos.pack(side=tk.TOP)

    label_generation = tk.Label(infos, text="Génération : 0", width=18)
    label_generation.pack(side=tk.LEFT, padx=8)

    tk.Label(infos, text="Délai (ms)").pack(side=tk.LEFT)
    vitesse = tk.Scale(
        infos,
        from_=VITESSE_MIN_MS,
        to=VITESSE_MAX_MS,
        orient=tk.HORIZONTAL,
        length=140,
    )
    vitesse.set(DELAI_MS)
    vitesse.pack(side=tk.LEFT, padx=6)

    canvas = tk.Canvas(fenetre, highlightthickness=0)
    canvas.pack(pady=4)

    grille = Grille(LARGEUR_GRILLE, HAUTEUR_GRILLE, TAILLE_CELLULE)
    depart = []  # cellules vivantes à la génération 0, pour "Réinitialiser"
    generation = 0
    delai_ms = DELAI_MS
    boucle_prevue = None  # identifiant du prochain appel à boucle, None à l'arrêt

    def maj_generation(nombre):
        nonlocal generation
        generation = nombre
        label_generation.config(text=f"Génération : {generation}")

    def avancer():
        nonlocal depart
        if generation == 0:
            depart = grille.positionsVivantes()
        grille.evolution()
        maj_generation(generation + 1)

    def boucle():
        nonlocal boucle_prevue
        avancer()
        boucle_prevue = fenetre.after(delai_ms, boucle)

    def evoluer():
        if boucle_prevue is None:
            boucle()

    def stop():
        nonlocal boucle_prevue
        if boucle_prevue is not None:
            fenetre.after_cancel(boucle_prevue)
            boucle_prevue = None

    def avancer_une_etape():
        stop()
        avancer()

    def reset_grille():
        stop()
        if generation > 0:
            grille.placer_pattern(depart)
            maj_generation(0)

    def grille_aleatoire():
        stop()
        for ligne in range(grille.lignes):
            for col in range(grille.colonnes):
                grille.changerEtat(ligne, col, random.randint(0, 1))
        maj_generation(0)

    def vider_grille():
        stop()
        grille.initialiser()
        maj_generation(0)

    def choisir_motif(motif):
        stop()
        try:
            grille.grilleInitiale(motif)
        except ValueError as erreur:
            messagebox.showerror("Motif impossible", f"{motif} : {erreur}.")
            return
        maj_generation(0)

    def charger():
        nonlocal grille
        stop()
        nom_fichier = filedialog.askopenfilename(
            title="Charger une grille", filetypes=[("Fichier texte", "*.txt")]
        )
        if not nom_fichier:
            return
        try:
            grille = chargerGrille(nom_fichier)
        except (OSError, ValueError) as erreur:
            messagebox.showerror("Chargement impossible", str(erreur))
            return
        dessinerGrille(canvas, grille)
        maj_generation(0)

    def sauvegarder():
        stop()
        nom_fichier = filedialog.asksaveasfilename(
            title="Sauvegarder la grille",
            initialfile="grille_finale.txt",
            defaultextension=".txt",
            filetypes=[("Fichier texte", "*.txt")],
        )
        if not nom_fichier:
            return
        try:
            sauvegarderGrille(grille, nom_fichier)
        except (OSError, ValueError) as erreur:
            messagebox.showerror("Sauvegarde impossible", str(erreur))

    def maj_vitesse(_=None):
        nonlocal delai_ms
        delai_ms = vitesse.get()

    def clic(event):
        stop()
        grille.clicSouris(event)

    barre_menus = tk.Menu(fenetre)
    menu_fichier = tk.Menu(barre_menus, tearoff=False)
    menu_fichier.add_command(label="Charger...", command=charger)
    menu_fichier.add_command(label="Sauvegarder...", command=sauvegarder)
    barre_menus.add_cascade(label="Fichier", menu=menu_fichier)
    menu_motifs = tk.Menu(barre_menus, tearoff=False)
    for nom in MOTIFS:
        menu_motifs.add_command(label=nom, command=lambda motif=nom: choisir_motif(motif))
    barre_menus.add_cascade(label="Motifs", menu=menu_motifs)
    fenetre.config(menu=barre_menus)

    canvas.bind("<Button-1>", clic)
    btn_evoluer.config(command=evoluer)
    btn_stop.config(command=stop)
    btn_step.config(command=avancer_une_etape)
    btn_reset.config(command=reset_grille)
    btn_random.config(command=grille_aleatoire)
    btn_clear.config(command=vider_grille)
    vitesse.config(command=maj_vitesse)

    dessinerGrille(canvas, grille)
    fenetre.mainloop()


if __name__ == "__main__":
    # "python main.py console" lance la version simple de l'exercice 1
    if "console" in sys.argv[1:]:
        main_console()
    else:
        main()

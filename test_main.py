import importlib

module = importlib.import_module("main")


def make_grid():
    return [[0 for _ in range(module.MaxCol)] for _ in range(module.MaxLig)]


def test_nombre_voisins_vivants_compte_bien_les_voisins():
    grille = make_grid()
    grille[4][4] = 1
    grille[3][4] = 1
    grille[5][4] = 1
    grille[4][3] = 1

    assert module.nombreVoisinsVivants(grille, 4, 4) == 3


def test_evolution_conserve_un_bloc_stable():
    grille = make_grid()
    grille[4][4] = 1
    grille[4][5] = 1
    grille[5][4] = 1
    grille[5][5] = 1

    nouvelle = module.evolution(grille)

    assert nouvelle[4][4] == 1
    assert nouvelle[4][5] == 1
    assert nouvelle[5][4] == 1
    assert nouvelle[5][5] == 1

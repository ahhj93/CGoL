# Contributing to the Game of Life

Thank you for your interest in the project! This document describes the rules to follow when contributing.

## Commit messages: Conventional Commits

All commits must follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification and be written in English.

### Format

```
<type>(<optional scope>): <description>

[optional body]

[optional footer]
```

- **type**: the nature of the change (see the list below).
- **scope** (optional): the part of the code affected, for example `grille`, `cellule` or `gui`.
- **description**: a short summary in the imperative mood, with no leading capital and no trailing period.
- **body** (optional): the reason for the change, separated from the description by a blank line.
- **footer** (optional): issue references, or a `BREAKING CHANGE:` note.

### Allowed types

| Type       | Usage                                                          |
|------------|----------------------------------------------------------------|
| `feat`     | A new feature                                                  |
| `fix`      | A bug fix                                                      |
| `docs`     | Documentation only                                             |
| `style`    | Formatting with no effect on behavior (whitespace, layout)     |
| `refactor` | Code restructuring that does not change behavior               |
| `perf`     | A performance improvement                                      |
| `test`     | Adding or updating tests                                       |
| `build`    | Build system or dependencies                                   |
| `ci`       | Continuous integration configuration                           |
| `chore`    | Other tasks that touch neither the source code nor the tests   |
| `revert`   | Reverting a previous commit                                    |

### Breaking changes

Mark a change that breaks compatibility with a `!` after the type (or scope), and/or with a `BREAKING CHANGE:` footer explaining what breaks:

```
refactor(grille)!: rename nombreVoisinsVivants to nombre_voisins_vivants

BREAKING CHANGE: callers of Grille.nombreVoisinsVivants must use the new name.
```

### Examples

```
feat(grille): add method to place patterns after initialization
fix(cellule): count neighbours correctly on grid edges
refactor: split main.py into Grille and Cellule classes
docs: add contributing guidelines
test(grille): cover evolution of the glider pattern
```

Avoid:

```
Update
Update copy2
fixed stuff
```

## Good practices

- One commit = one coherent change. Avoid mixing a fix and a refactor in the same commit.
- Keep the description under about 72 characters.
- Check that the program still starts (`python main.py`) before pushing.

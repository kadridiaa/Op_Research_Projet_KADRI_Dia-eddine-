# Rapport — Projet Operations Research

---

## 1. Introduction

Ce projet implémente trois familles d'algorithmes de flots sur graphe orienté, sans recours à aucune bibliothèque de flots externe :

- Ford-Fulkerson (variante Edmonds-Karp) pour le flot maximum et la coupe minimum
- Min Cost Flow par augmentation successive de plus courts chemins, en deux variantes : Bellman-Ford et Dijkstra avec renormalisation des coûts
- Détection de cycles négatifs par Bellman-Ford modifié, utilisée comme garde-fou d'optimalité

---

## 2. Structure de données : le graphe résiduel

C'est le cœur du projet. Toutes les propriétés des algorithmes de flots reposent sur la structure du graphe résiduel, il était donc essentiel de la concevoir avec soin.

### 2.1 Représentation choisie : liste d'adjacence avec arcs appariés

Chaque arc original `(u → v, cap, cost)` génère deux objets `Arc` stockés dans la liste d'adjacence :

```
adj[u][k]              arc forward  : cap = upper - lower,  cost = +c
adj[v][rev_index]      arc backward : cap = lower,          cost = -c
```

Les deux arcs se référencent mutuellement via le champ `rev_index`. Lors d'une augmentation de delta unités le long d'un chemin, la mise à jour est en O(1) :

```python
arc.cap     -= delta      # forward : capacité résiduelle diminue
reverse.cap += delta      # backward: capacité résiduelle augmente
```

### 2.2 Classe Arc

```python
class Arc:
    to        : int    # nœud destination
    cap       : int    # capacité résiduelle courante
    cost      : int    # coût résiduel (+c forward, -c backward)
    rev_index : int    # position de l'arc inverse dans adj[to]
    is_real   : bool   # True si arc original, False si arc résiduel
```

L'utilisation de `__slots__` réduit l'empreinte mémoire par objet.

### 2.3 Gestion des bornes inférieures

Un arc `(u, v, lower, upper, cost)` est transformé à la création :

```
forward.cap  = upper - lower
backward.cap = lower
```

Le flot implicitement forcé (`lower`) est ainsi représenté dès le départ sans nécessiter de transformation de graphe supplémentaire.

### 2.4 Extraction du flot sur un arc

Le flot courant sur un arc original est lu directement depuis l'arc backward :

```
flow(u → v) = adj[v][rev_index].cap
```

Car l'arc backward accumule, au fil des augmentations, exactement le flot poussé dans la direction originale.

### 2.5 Complexité spatiale

| Composant          | Complexité |
|--------------------|------------|
| Nœuds              | O(n)       |
| Arcs (avec reverse)| O(m)       |
| Total              | O(n + m)   |

---

## 3. Ford-Fulkerson — variante Edmonds-Karp

### 3.1 Principe

L'algorithme augmente successivement le flot le long de chemins augmentants dans le graphe résiduel, jusqu'à ce qu'il n'en existe plus.

La variante Edmonds-Karp utilise un BFS pour trouver le chemin augmentant, ce qui garantit une complexité polynomiale et évite les cas pathologiques du DFS (convergence lente sur des graphes avec capacités irrationnelles).

### 3.2 Extraction de la coupe minimum

Après convergence, un BFS final depuis la source sur le graphe résiduel détermine l'ensemble S des nœuds atteignables. Les arcs saturés allant de S vers son complémentaire T forment la coupe minimum. Par le théorème Max-Flow Min-Cut, la capacité de cette coupe est égale à la valeur du flot maximum.

### 3.3 Complexité

O(V · E²)

---

## 4. Min Cost Flow — augmentation successive de plus courts chemins

### 4.1 Principe commun

À chaque itération, on cherche le chemin de coût minimum de s à t dans le graphe résiduel, puis on augmente le flot le long de ce chemin à hauteur de la capacité résiduelle minimale (goulot d'étranglement). On répète jusqu'à ce qu'aucun chemin n'existe ou que le flot cible soit atteint.

L'optimalité de cette approche repose sur le théorème : une solution est un flot de coût minimum si et seulement si le graphe résiduel ne contient pas de cycle de coût négatif.

### 4.2 Variante 2.1 — Bellman-Ford

Bellman-Ford calcule les plus courts chemins depuis la source en effectuant n−1 passes de relaxation sur tous les arcs résiduels (cap > 0). Il gère nativement les coûts négatifs, qui apparaissent systématiquement dans le graphe résiduel (arcs backward de coût −c).

Complexité par itération : O(n · m)

### 4.3 Variante 2.2 — Dijkstra avec renormalisation des coûts (Johnson)

Dijkstra est plus rapide que Bellman-Ford mais ne supporte pas les coûts négatifs. La technique de Johnson résout ce problème en maintenant un vecteur de potentiels `h[]`.

**Coût réduit** d'un arc (u, v) :

```
c_r(u, v) = cost(u, v) + h[u] - h[v]
```

**Initialisation** : h[] est calculé par Bellman-Ford une seule fois sur le graphe initial.

**Mise à jour après chaque augmentation** :

```
h[v] += dist_reduced[v]    pour tout v atteignable
```

Cette mise à jour garantit que tous les coûts réduits restent ≥ 0 à l'itération suivante, ce qui permet d'utiliser Dijkstra tout au long de l'algorithme.

**Récupération du vrai coût d'un chemin** :

```
true_cost = dist_reduced[t] + h[t] - h[s]
```

Complexité par itération : O((n + m) log n) avec un tas binaire (O(n²) ici avec Dijkstra simple)

### 4.4 Garde-fou : détection de cycles négatifs

Après chaque augmentation, `assert_no_negative_cycle()` vérifie qu'aucun cycle négatif n'a été introduit dans le graphe résiduel. Cela garantit l'optimalité de la solution courante et détecte toute erreur d'implémentation immédiatement.

---

## 5. Détection de cycles négatifs

### 5.1 Algorithme

Bellman-Ford modifié : on initialise toutes les distances à 0 (et non +∞) pour détecter les cycles négatifs atteignables depuis n'importe quel nœud. Si une relaxation est encore possible à la n-ième passe, un cycle négatif existe.

### 5.2 Extraction du cycle

Après détection, on remonte n fois dans le tableau des prédécesseurs depuis le dernier nœud relaxé, ce qui garantit d'être à l'intérieur du cycle. On extrait ensuite le cycle en suivant les prédécesseurs jusqu'au retour au nœud de départ.

---

## 6. Résultats et tests

Chaque module contient ses propres tests unitaires exécutables directement (`python src/module.py`). Le point d'entrée `main.py` permet de tester tous les algorithmes sur les graphes du cours via `python main.py --demo`.

Les deux variantes de min cost flow (Bellman-Ford et Dijkstra) produisent systématiquement le même coût total et le même flot sur tous les graphes testés, y compris les graphes avec coûts négatifs initiaux.

---

## 7. Conclusion

La structure de graphe résiduel par liste d'adjacence avec arcs appariés s'est révélée particulièrement adaptée : mise à jour O(1) lors des augmentations, lecture directe du flot via l'arc backward, et support naturel des coûts résiduels négatifs. La séparation claire entre la structure de données (`graph.py`) et les algorithmes (`ford_fulkerson.py`, `min_cost_flow.py`, `negative_cycle.py`) facilite la maintenance et les tests indépendants de chaque composant.
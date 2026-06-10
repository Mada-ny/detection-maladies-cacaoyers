# Principes Théoriques du Traitement d'Images (UE TMM 2413)

Ce document détaille les concepts mathématiques et techniques issus des chapitres 5 et 11 du cours, appliqués à la détection de pathologies végétales.

## 1. Transformations Locales et Filtrage Spatial (Ch. 5)

### 1.1 Filtrage Linéaire (Filtre Moyenneur)
Le lissage spatial réduit le bruit impulsionnel en remplaçant chaque pixel par la moyenne de son voisinage.
- **Formule :** $R(m,n) = \frac{1}{M \times N} \sum_{i=1}^{M} \sum_{j=1}^{N} I(i,j)$
- **Effet :** Élimination du bruit au prix d'un effet de flou sur les transitions fortes (lissage des contours).

### 1.2 Détection de Contours (Gradient)
Le gradient permet d'étudier les variations brusques d'intensité (discontinuités).
- **Opérateurs classiques :** Sobel et Prewitt. Ils combinent un lissage (Gaussien ou Moyenneur) avec une dérivation pour être moins sensibles au bruit.
- **Propriété :** La somme des coefficients de ces filtres est toujours nulle.

## 2. Segmentation d'Images (Ch. 11)

La segmentation vise à partitionner l'image en régions homogènes $R_i$ partageant une même propriété (couleur, texture).

### 2.1 Approche par Régions (Similitudes)
C'est l'approche utilisée dans ce projet. On regroupe les pixels ayant des propriétés chromatiques proches dans l'espace HSV.
- **Partition de l'image :** $I = \bigcup R_i$ avec $R_i \cap R_j = \emptyset$.

### 2.2 Seuillage (Thresholding)
- **Seuillage Simple :** $g(x,y) = 1$ si $f(x,y) > T$, sinon $0$.
- **Seuillage Automatique (Méthode d'Otsu) :** Recherche du seuil $T$ optimal en maximisant la variance inter-classe pour séparer l'histogramme de manière dynamique.

## 3. Filtrages Morphologiques (Ch. 5)

La morphologie mathématique traite les formes via un élément structurant $S$.

### 3.1 Opérations de base
- **Érosion :** Fait disparaître les petits objets et affine les structures. Utile pour éliminer les faux positifs (bruit résiduel).
- **Dilatation :** Fait grossir les objets et comble les petits trous ou détroits.

### 3.2 Opérations combinées
- **Ouverture :** Érosion suivie d'une dilatation. Élimine les petites composantes sans modifier la taille globale des objets.
- **Fermeture :** Dilatation suivie d'une érosion. Bouche les trous internes et fusionne les structures proches.

## 4. Espace de Couleur HSV vs BGR

Le passage de BGR vers HSV est crucial pour la segmentation :
- **Teinte (Hue) :** Isole la "couleur pure", rendant la détection robuste aux variations d'éclairage.
- **Saturation (S) et Valeur (V) :** Permettent de filtrer les zones trop sombres ou délavées qui pourraient fausser le diagnostic.

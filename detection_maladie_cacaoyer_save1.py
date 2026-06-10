import cv2
import numpy as np
import argparse
import sys
import os

def main():
    # Configuration des arguments de la ligne de commande
    parser = argparse.ArgumentParser(description="Analyseur de santé des feuilles de cacaoyer.")
    parser.add_argument("image", type=str, nargs='?', help="Chemin vers le fichier image (ex: feuille.jpg)")
    args = parser.parse_args()

    if not args.image:
        print("Il manque le fichier image à analyser.")
        print("Usage : python detection_maladie_cacaoyer.py <nom_du_fichier>")
        sys.exit(1)

    if not os.path.exists(args.image):
        print(f"Désolé, je ne trouve pas le fichier '{args.image}'.")
        sys.exit(1)

    # Chargement de l'image
    try:
        image_data = np.fromfile(args.image, np.uint8)
        image_originale = cv2.imdecode(image_data, cv2.IMREAD_COLOR)
    except Exception as e:
        print(f"Erreur technique lors de la lecture : {e}")
        sys.exit(1)

    if image_originale is None:
        print(f"Impossible de lire l'image '{args.image}'.")
        print("Vérifiez qu'il s'agit bien d'une image valide (format .jpg, .png, .webp, etc.).")
        sys.exit(1)

    print(f"Analyse en cours... Chargement de : {args.image}")

    # --- PRÉTRAITEMENT (Lissage spatial) ---
    image_smoothed = cv2.blur(image_originale, (5, 5))
    image_hsv = cv2.cvtColor(image_smoothed, cv2.COLOR_BGR2HSV)

    # --- SEGMENTATION PAR COULEURS ---
    # Seuillage - Bronze / Rouge (Très jeunes pousses)
    lower_red1 = np.array([0, 50, 40]);  upper_red1 = np.array([8, 255, 255])
    lower_red2 = np.array([170, 50, 40]); upper_red2 = np.array([180, 255, 255])
    mask_bronze = cv2.bitwise_or(cv2.inRange(image_hsv, lower_red1, upper_red1),
                                 cv2.inRange(image_hsv, lower_red2, upper_red2))

    # Seuillage - Brun (Nécroses / Pourriture brune)
    mask_brown = cv2.inRange(image_hsv, np.array([8, 50, 20]), np.array([22, 255, 200]))
    
    # Seuillage - Jaune (Croissance ou Chlorose)
    mask_yellow = cv2.inRange(image_hsv, np.array([22, 50, 80]), np.array([38, 255, 255]))
    
    # Seuillage - Vert (Sain mature)
    mask_green = cv2.inRange(image_hsv, np.array([38, 40, 30]), np.array([95, 255, 255]))

    # Nettoyage morphologique — ouverture (érosion → dilatation)
    kernel = np.ones((3, 3), np.uint8)
    def clean_mask(mask):
        return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    m_bronze = clean_mask(mask_bronze)
    m_brown  = clean_mask(mask_brown)
    m_yellow = clean_mask(mask_yellow)
    m_green  = clean_mask(mask_green)

    # --- SÉCURITÉ : ISOLATION PAR RÉGIONS CONNEXES (Concept Ch.11 p.2) ---
    # Pour éviter de confondre le brun de la maladie avec le brun du sol,
    # on identifie la feuille comme la plus grande masse connexe de l'image.
    
    # 1. Créer un masque global de tout ce qui ressemble à du végétal
    mask_global = cv2.bitwise_or(cv2.bitwise_or(m_bronze, m_brown), cv2.bitwise_or(m_yellow, m_green))
    
    # 2. Trouver les composantes connexes (blobs de pixels qui se touchent)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask_global, connectivity=8)
    
    if num_labels <= 1:
        print("\nErreur : Aucune forme distincte détectée sur l'image.")
        sys.exit(1)

    # 3. On ignore l'index 0 (fond noir) et on cherche l'index de la plus grande zone (la feuille)
    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    
    # 4. On crée un masque final "Feuille uniquement" qui exclut le sol et les parasites distants
    mask_leaf_roi = np.zeros_like(mask_global)
    mask_leaf_roi[labels == largest_label] = 255

    # --- ÉTAPE 4 : CALCUL DES STATISTIQUES RELATIVES À LA ROI ---
    # On applique la ROI sur chaque masque pour ne garder que ce qui est SUR la feuille
    m_bronze = cv2.bitwise_and(m_bronze, mask_leaf_roi)
    m_brown  = cv2.bitwise_and(m_brown,  mask_leaf_roi)
    m_yellow = cv2.bitwise_and(m_yellow, mask_leaf_roi)
    m_green  = cv2.bitwise_and(m_green,  mask_leaf_roi)

    total_leaf_pixels = cv2.countNonZero(mask_leaf_roi)

    pct_bronze = (cv2.countNonZero(m_bronze) / total_leaf_pixels) * 100
    pct_brown  = (cv2.countNonZero(m_brown)  / total_leaf_pixels) * 100
    pct_yellow = (cv2.countNonZero(m_yellow) / total_leaf_pixels) * 100
    pct_green  = (cv2.countNonZero(m_green)  / total_leaf_pixels) * 100

    print("\n--- Résultats de l'analyse (ROI : Feuille isolée) ---")
    print(f"Surface mature (verte)     : {pct_green:.1f}%")
    print(f"Surface bronze (jeune)     : {pct_bronze:.1f}%")
    print(f"Surface jaune (croissance) : {pct_yellow:.1f}%")
    print(f"Surface brune (pathologie) : {pct_brown:.1f}%")

    # --- ÉTAPE 5 : DIAGNOSTIC NUANCÉ ---
    print("\n--- Diagnostic ---")
    besoin_inspection = False
    
    if pct_brown > 5:
        print(f"Attention : Suspicion de nécrose ou pourriture brune ({pct_brown:.1f}%).")
        besoin_inspection = True
    
    if pct_yellow > 15:
        print(f"Observation : Zone jaune/pâle importante ({pct_yellow:.1f}%).")
        print(" -> Si la feuille est mature : possible carence nutritionnelle (chlorose).")
        print(" -> S'il s'agit d'une nouvelle pousse : coloration normale de transition.")
        if pct_yellow > 45: besoin_inspection = True

    if pct_bronze > 8:
        print(f"Note : Forte présence de teintes bronze ({pct_bronze:.1f}%).")
        print(" -> Indice fort d'une très jeune feuille en excellente santé.")

    print("\nConclusion :")
    if besoin_inspection:
        print("L'état de la feuille nécessite une confirmation visuelle du stade de croissance.")
    else:
        print("La feuille semble saine et suit un développement normal.")

    # --- ÉTAPE 6 : VISUALISATION ---
    result = image_originale.copy()
    result[mask_leaf_roi == 0] = result[mask_leaf_roi == 0] // 4 # Assombrir le fond hors ROI
    result[m_bronze > 0] = (200, 0, 200) # Magenta
    result[m_brown  > 0] = (0, 0, 200)   # Rouge
    result[m_yellow > 0] = (0, 200, 200) # Jaune
    result[m_green  > 0] = (0, 200, 50)  # Vert

    cv2.imshow("1. Image Originale", image_originale)
    cv2.imshow("2. ROI : Feuille Isolee (Connexite)", mask_leaf_roi)
    cv2.imshow("3. Diagnostic Final (Segmentation ROI)", result)

    print("\nAppuyez sur une touche pour quitter...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

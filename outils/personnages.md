# Personnages Jadenov (images de référence dans ce dossier)

Style commun validé le 05/12/2026 : rendu semi-réaliste cinématographique (texture de peau naturelle, proportions réelles, yeux de taille normale), lumière chaude dorée, faible profondeur de champ, étalonnage chaud. Pas de rendu « dessin animé 3D » ni photo brute. JD et Nina doivent sembler photographiés dans la même séance.

- **Jean-David (avatar officiel, narrateur)** : jd-reference.jpg (v2 validée le 05/12/2026). Homme d'environ 35 ans, coupe courte dégradée brun foncé, barbe brune fournie et soignée, grand sourire, col roulé bleu marine. Bureau à domicile, mur bleu marine, cadre abstrait bleu, bureau en bois chaud, plantes, lampe, mug marine. Utilisable dans toutes les vidéos et visuels, y compris la série du vendredi (sans nom ni métier affichés dans cette série).
- **Nina (assistante maternelle fictive)** : nina-reference.jpg. Femme d'une trentaine d'années, cheveux châtains en chignon lâche avec quelques mèches, pull en maille moutarde, petites boucles d'oreilles, grand sourire. Salon adapté aux tout-petits, jouets en bois, planning papier. Enfants uniquement de dos et flous. À utiliser pour toute communication assistantes maternelles.
- **Hélène (particulier employeur CESU fictive)** : helene-reference.jpg (créée le 16/12/2026, à valider). Femme d'environ 52 ans, cheveux blond cendré ondulés mi-longs avec quelques mèches grises, fines lunettes rondes écaille, cardigan en maille bordeaux sur blouse crème. Entrée ou salon chaleureux, murs bleu marine, bois chaud. À utiliser pour les sujets CESU / particulier employeur (côté employeur).

Règles de génération :
1. Toujours partir de l'image de référence du personnage (OPENAI_CREATE_IMAGE_EDIT, gpt-image-2, quality medium). Pour une scène à deux, passer les deux références.
2. Reprendre la description ci-dessus mot pour mot et ajouter « same rendering style as the reference image ».
3. Aucun texte, lettre ni logo dans l'image (les textes sont ajoutés ensuite avec Pillow).
4. Vérifier visuellement l'image avant publication : si le visage dérive (barbe, coupe, pull), régénérer une fois, sinon utiliser l'image de référence seule.

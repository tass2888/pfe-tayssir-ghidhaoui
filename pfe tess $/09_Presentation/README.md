# Présentation de soutenance — dossier `pfe tess $`

Ce dossier contient la présentation retenue pour le PFE sur la **névralgie cervico-brachiale (NCB)**. Les livrables du premier sujet « cervicalgie / neurodynamique Butler–Shacklock » ont été retirés.

## Fichier PPTX

| Fichier | Thème | Diapositives | Images |
|---|---|---:|---:|
| `Presentation_PFE_Nevralgie_Cervico_Brachiale.pptx` | Névralgie cervico-brachiale — diagnostic et prise en charge | 17 | 22 |

## Script reproductible

- `_build_presentation_ncb.py` — génère la présentation « Névralgie cervico-brachiale ».

Le script lit les images dans `../08_Figures_Tables/` et écrit sa sortie dans ce dossier. Il fonctionne depuis `pfe tess $`, sans dépendance vers l'ancien projet.

## Structure (17 diapositives)

| # | Diapo | Images |
|---|---|---|
| 1 | Couverture | 1.1 |
| 2 | Contexte | 1.3, 1.4 |
| 3 | Problématique | — |
| 4 | Hypothèses | — |
| 5 | Objectifs | — |
| 6 | Cadre anatomique | 1.2 |
| 7 | Neurophysiologie | 2.1, 2.2 |
| 8 | Butler / Shacklock et NCB | 3.5 |
| 9 | Examen clinique | 3.3, 3.4, 4.1 |
| 10 | Matériel et méthodes | 5.1, 5.2, 5.3 |
| 11 | Protocole — progression | 4.2 |
| 12 | Protocole — repères anatomiques | 6.1, 6.2, 6.3, 6.4 |
| 13 | Résultats | 7.1 |
| 14 | Discussion | 8.1, 8.2 |
| 15 | Conclusion | — |
| 16 | Remerciements | — |
| 17 | Annexe CONSORT | A.3 |

## Règles d'utilisation

- Les crédits complets (titre, auteur, licence, URL) sont dans `08_Figures_Tables/00_INDEX/Images_open_access_attributions.csv` et dans les **notes orateur**.
- Aucune image de la démo Stitch n'a été réutilisée.
- Les résultats restent des modèles à compléter avec des données réelles anonymisées.
- Les champs `[Nom et prénom]`, `[Directeur de mémoire]`, `[à saisir]` et `[Δ / p]` sont à renseigner avant soutenance.

## Régénération

```powershell
$py = 'C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe'
$dir = 'C:\Users\LENOVO\Documents\PFE\pfe tess $\09_Presentation'

& $py (Join-Path $dir '_build_presentation_ncb.py')
```

## Vérification

- 1 PPTX principal généré sans erreur.
- 17 diapositives.
- 22 / 22 images intégrées.
- Notes orateur présentes sur toutes les diapositives illustrées.

## GitHub

Aucun dépôt Git n'a été initialisé dans `pfe tess $`. Le dépôt existant `https://github.com/tass2888/pfe` contient l'ancien projet `PFE_Neurodynamique`, conservé à part.

# -*- coding: utf-8 -*-
"""Build the NCB PFE presentation PPTX, inspired by the Stitch demo."""
import csv
import os
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(r"C:\Users\LENOVO\Documents\PFE\pfe tess $")
FIG = ROOT / "08_Figures_Tables"
OUT_DIR = ROOT / "09_Presentation"
OUT = OUT_DIR / "Presentation_PFE_Nevralgie_Cervico_Brachiale.pptx"

NAVY = RGBColor(11, 31, 51)
TEAL = RGBColor(14, 124, 134)
AMBER = RGBColor(232, 163, 61)
LIGHT = RGBColor(242, 245, 247)
GREY = RGBColor(92, 106, 118)
DARK = RGBColor(27, 42, 58)
WHITE = RGBColor(255, 255, 255)
MIDS = RGBColor(207, 218, 225)

W, H = 13.333, 7.5
N_SLIDES = 17

# ---- credits from the repo attribution CSV ---------------------------------
CREDITS = {}
csv_path = FIG / "00_INDEX" / "Images_open_access_attributions.csv"
if csv_path.exists():
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            CREDITS[row["Fichier"]] = (
                f"{row['Titre_Commons']} — {row['Auteur'] or 'auteur non renseigne'} "
                f"— {row['Licence']} — {row['URL_source']}"
            )

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ---- helpers ---------------------------------------------------------------
def new_slide():
    return prs.slides.add_slide(BLANK)


def rect(slide, x, y, w, h, fill, line=None, rounded=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.8)
    return shp


def textbox(slide, x, y, w, h, text, size=13, color=DARK, bold=False,
            align=PP_ALIGN.LEFT, font="Calibri", space=4, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(space)
        for r in p.runs:
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color
    return tb


def base(slide, num, title, subtitle=""):
    rect(slide, 0, 0, W, 0.11, TEAL)
    textbox(slide, 0.55, 0.25, 8.5, 0.28,
            "PFE · KINÉSITHÉRAPIE & NEURORÉÉDUCATION · UPSAT TUNISIE",
            size=9, color=GREY, bold=True)
    textbox(slide, 10.7, 0.25, 2.05, 0.28, f"SLIDE {num:02d} / {N_SLIDES}",
            size=9, color=GREY, bold=True, align=PP_ALIGN.RIGHT)
    textbox(slide, 0.55, 0.62, 12.2, 0.58, title, size=27, color=NAVY, bold=True)
    if subtitle:
        textbox(slide, 0.57, 1.22, 12.0, 0.42, subtitle, size=13, color=GREY)
    rect(slide, 0.55, 7.03, 12.23, 0.012, MIDS)
    textbox(slide, 0.55, 7.09, 10.5, 0.24,
            "Névralgie cervico-brachiale · Mémoire PFE 2025–2026",
            size=8, color=GREY)
    textbox(slide, 11.9, 7.09, 0.9, 0.24, f"{num:02d}", size=8, color=GREY,
            align=PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, title, body, accent=TEAL, title_size=12.5, body_size=10.5):
    rect(slide, x, y, w, h, LIGHT, rounded=True)
    rect(slide, x, y, 0.07, h, accent)
    textbox(slide, x + 0.20, y + 0.14, w - 0.35, 0.32, title,
            size=title_size, color=NAVY, bold=True)
    textbox(slide, x + 0.20, y + 0.52, w - 0.38, h - 0.62, body,
            size=body_size, color=DARK, space=3)


def image_contain(slide, rel, x, y, w, h, caption=None, credit_key=None):
    p = FIG / rel
    if not p.exists():
        return
    iw, ih = Image.open(p).size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    px, py = x + (w - nw) / 2, y + (h - nh) / 2
    slide.shapes.add_picture(str(p), Inches(px), Inches(py),
                             width=Inches(nw), height=Inches(nh))
    if caption:
        textbox(slide, x, y + h + 0.03, w, 0.24, caption,
                size=8.5, color=GREY, italic=True)
    if credit_key and credit_key in CREDITS:
        add_notes(slide, "Image : " + CREDITS[credit_key])


def add_notes(slide, text):
    try:
        tf = slide.notes_slide.notes_text_frame
        if tf.text.strip():
            tf.text = tf.text.rstrip() + "\n" + text
        else:
            tf.text = text
    except Exception:
        pass


def bullet_list(slide, x, y, w, items, size=12, color=DARK, gap=0.44):
    for i, item in enumerate(items):
        rect(slide, x, y + i * gap + 0.10, 0.09, 0.09, TEAL, rounded=True)
        textbox(slide, x + 0.22, y + i * gap, w - 0.22, gap, item,
                size=size, color=color)


# ============================================================================
# 01 — Couverture
# ============================================================================
s = new_slide()
rect(s, 0, 0, W, H, NAVY)
rect(s, 0, 0, 0.16, H, TEAL)
rect(s, 0.55, 0.55, 2.9, 0.06, AMBER)
textbox(s, 0.55, 0.78, 7.4, 0.35, "SOUTENANCE · PROJET DE FIN D'ÉTUDES",
        size=12, color=AMBER, bold=True)
textbox(s, 0.55, 1.35, 7.3, 1.5, "Névralgie\ncervico-brachiale",
        size=42, color=WHITE, bold=True, space=2)
textbox(s, 0.57, 3.05, 7.0, 1.35,
        "Prise en charge kinésithérapique de la névralgie cervico-brachiale : "
        "diagnostic, raisonnement clinique et rééducation — "
        "à adapter au titre exact du mémoire",
        size=15, color=MIDS, space=4)
rect(s, 0.55, 4.65, 6.7, 0.02, TEAL)
textbox(s, 0.55, 4.85, 7.0, 0.9,
        "Revue clinique · raisonnement diagnostique · rééducation\n"
        "Présenté par [Nom et prénom] · sous la direction de [Directeur de mémoire]",
        size=12, color=WHITE, space=6)
textbox(s, 0.55, 6.35, 7.0, 0.5, "UPSAT — Tunisie · Année universitaire 2025–2026",
        size=10.5, color=MIDS)
image_contain(s, "Ch1_Cervicalgie/Fig_1.1_Anatomie_rachis_cervical.png",
              8.35, 1.25, 4.35, 4.9,
              "Fig. 01 — Rachis cervical (C1–C7)", "Fig_1.1_Anatomie_rachis_cervical.png")
textbox(s, 8.35, 6.45, 4.35, 0.3, "01 / 17", size=10, color=MIDS, align=PP_ALIGN.RIGHT)
add_notes(s, "Diaporama de soutenance — 17 diapositives, structure inspiree du demo Stitch. "
             "Theme : neutralgie cervico-brachiale. Les 22 images open access sont integrees. "
             "Aucune donnee clinique n'est inventee.")

# ============================================================================
# 02 — Contexte scientifique
# ============================================================================
s = new_slide()
base(s, 2, "Contexte clinique", "La névralgie cervico-brachiale : douleur radiculaire et retentissement fonctionnel")
card(s, 0.55, 1.85, 3.85, 1.55, "01 · Douleur radiculaire",
     "Douleur cervicale irradiant vers le membre supérieur, souvent unilatérale et de distribution radiculaire.")
card(s, 4.62, 1.85, 3.85, 1.55, "02 · Origine foraminale",
     "Hernie discale, sténose foraminale ou spondylose compriment la racine et le plexus brachial.", AMBER)
card(s, 8.69, 1.85, 4.05, 1.55, "03 · Retentissement",
     "Limitations des activités, troubles du sommeil et répercussions professionnelles.")
textbox(s, 0.55, 3.72, 5.6, 0.35, "Ce que le raisonnement clinique doit intégrer",
        size=13, color=NAVY, bold=True)
bullet_list(s, 0.55, 4.15, 5.4, [
    "Une NCB peut provenir d'une compression foraminale, d'une hernie discale ou d'une irritation méningée.",
    "Le territoire douloureux suit souvent un dermatome C5–T1 : l'examen neurologique guide le niveau.",
    "Éliminer les drapeaux rouges et distinguer NCB, radiculopathie et piège périphérique (canal carpien, coude).",
], size=11.5, gap=0.55)
image_contain(s, "Ch1_Cervicalgie/Fig_1.3_Radiculopathie_cervicale.png",
              6.45, 3.72, 3.0, 1.55, "Fig. 02a — Radiculopathie cervicale",
              "Fig_1.3_Radiculopathie_cervicale.png")
image_contain(s, "Ch1_Cervicalgie/Fig_1.4_Dermatomes_C5_T1.png",
              9.65, 3.72, 3.0, 1.55, "Fig. 02b — Dermatomes C5–T1",
              "Fig_1.4_Dermatomes_C5_T1.png")
textbox(s, 0.55, 6.15, 12.1, 0.35,
        "Prévalence et étiologies : valeurs à renseigner selon les références retenues.",
        size=10, color=GREY, italic=True)

# ============================================================================
# 03 — Problématique
# ============================================================================
s = new_slide()
base(s, 3, "Problématique", "Diagnostic différentiel et prise en charge de la NCB")
rect(s, 0.55, 1.85, 12.2, 1.45, NAVY, rounded=True)
rect(s, 0.55, 1.85, 0.08, 1.45, AMBER)
textbox(s, 0.85, 2.02, 11.5, 0.3, "QUESTION DE RECHERCHE", size=10, color=AMBER, bold=True)
textbox(s, 0.85, 2.38, 11.5, 0.85,
        "Comment identifier et prendre en charge une névralgie cervico-brachiale en kinésithérapie, "
        "en distinguant une atteinte radiculaire cervicale d'une compression nerveuse périphérique, "
        "et en articulant examen clinique, imagerie et rééducation adaptée au stade irritable ?",
        size=13.5, color=WHITE)
card(s, 0.55, 3.62, 3.85, 2.35, "CONSTAT 01 · Topographie",
     "La douleur suit un trajet radiculaire : le niveau C5–T1 est inféré du dermatome, du réflexe et du testing musculaire.")
card(s, 4.62, 3.62, 3.85, 2.35, "CONSTAT 02 · Hétérogénéité",
     "Entre approche musculo-articulaire cervicale, mobilisation neurale et éducation, les pratiques restent variables.", AMBER)
card(s, 8.69, 3.62, 4.05, 2.35, "CONSTAT 03 · Sécurité",
     "Drapeaux rouges, déficit moteur progressif et signes médullaires imposent une orientation médicale avant rééducation.")
textbox(s, 0.55, 6.25, 12.1, 0.45,
        "Population cible : adulte avec NCB confirmée ou fortement suspectée — "
        "exclure radiculopathie sévère et pathologie médullaire.",
        size=11, color=TEAL, bold=True)

# ============================================================================
# 04 — Hypothèses
# ============================================================================
s = new_slide()
base(s, 4, "Hypothèses de recherche", "Formulation diagnostique et thérapeutique")
card(s, 0.55, 1.85, 5.95, 3.35, "H0 · Hypothèse nulle",
     "Une prise en charge structurée associant éducation, thérapie manuelle cervicale et "
     "mobilisation nerveuse n'apporte pas d'amélioration supérieure à une prise en charge "
     "conventionnelle.\n\n"
     "• Douleur radiculaire (EVA) : évolution comparable.\n"
     "• NDI et force musculaire : gain supérieur non démontré.\n\n"
     "Seuil : α = 0,05", accent=GREY, body_size=11.5)
card(s, 6.78, 1.85, 5.95, 3.35, "H1 · Hypothèse alternative",
     "Une prise en charge ciblée réduit la douleur radiculaire, améliore le NDI et l'excursion "
     "nerveuse.\n\n"
     "• Effet antalgique : baisse de l'EVA et de la mécanosensibilité.\n"
     "• Effet fonctionnel : meilleure cinématique cervicale et retour aux activités.\n\n"
     "Critère principal : EVA (douleur)", accent=TEAL, body_size=11.5)
rect(s, 0.55, 5.55, 12.18, 0.95, LIGHT, rounded=True)
textbox(s, 0.8, 5.72, 11.7, 0.6,
        "Critères secondaires : NDI, inclinométrie cervicale, testing musculaire, "
        "réflexes et ULNT · GPE / PSFS optionnels.",
        size=12, color=DARK)

# ============================================================================
# 05 — Objectifs
# ============================================================================
s = new_slide()
base(s, 5, "Objectifs de l'étude", "Évaluer, identifier et traiter la NCB")
rect(s, 0.55, 1.85, 12.2, 1.0, NAVY, rounded=True)
textbox(s, 0.85, 2.0, 11.6, 0.3, "OBJECTIF PRINCIPAL", size=10, color=AMBER, bold=True)
textbox(s, 0.85, 2.33, 11.6, 0.45,
        "Évaluer l'efficacité d'une prise en charge kinésithérapique structurée dans la NCB "
        "(10 séances, T0 → T1 → T2).", size=13, color=WHITE)
card(s, 0.55, 3.18, 5.95, 1.42, "01 · Douleur radiculaire",
     "Quantifier l'évolution de la douleur cervicale et du membre supérieur par EVA / EN.")
card(s, 6.78, 3.18, 5.95, 1.42, "02 · Mobilité et excursion",
     "Mesurer les amplitudes cervicales et la réponse des tests neurodynamiques (ULNT).", AMBER)
card(s, 0.55, 4.88, 5.95, 1.42, "03 · Fonction et incapacité",
     "Évaluer l'incapacité perçue avec l'Indice de Dysfonctionnement Cervical (NDI).")
card(s, 6.78, 4.88, 5.95, 1.42, "04 · Sécurité et standardisation",
     "Proposer une progression glisseur → tenseur adaptée à l'irritabilité et au stade de la NCB.", AMBER)
textbox(s, 0.55, 6.55, 12.1, 0.3,
        "Le NDI doit être utilisé dans sa version française validée (aucune traduction artisanale).",
        size=10, color=GREY, italic=True)

# ============================================================================
# 06 — Cadre théorique
# ============================================================================
s = new_slide()
base(s, 6, "Cadre anatomique", "Partie I · Rachis cervical, racines et plexus brachial")
image_contain(s, "Ch1_Cervicalgie/Fig_1.2_Racines_plexus_brachial.png",
              8.35, 1.85, 4.35, 3.5, "Fig. 03 — Racines et plexus brachial",
              "Fig_1.2_Racines_plexus_brachial.png")
card(s, 0.55, 1.85, 7.5, 1.25, "Ch1 · Anatomie cervicale",
     "Vertèbres C1–C7, disques, facettes, foramens et rapports avec les racines C5–T1.")
card(s, 0.55, 3.28, 7.5, 1.25, "Ch2 · Mécanismes radiculaires",
     "Compression, inflammation, œdème intraneural et ischémie : origine de la douleur neurogène.", AMBER)
card(s, 0.55, 4.71, 7.5, 1.25, "Ch3 · Neurodynamique appliquée",
     "Glissement, excursion et interface mécanique : principes utiles à la NCB irritable.")
textbox(s, 0.55, 6.25, 7.6, 0.5,
        "Ch4 · Application clinique : examen neurologique, différenciation radiculaire / périphérique et décision thérapeutique.",
        size=11.5, color=TEAL, bold=True)

# ============================================================================
# 07 — Neurophysiologie
# ============================================================================
s = new_slide()
base(s, 7, "Neurophysiologie de la douleur radiculaire", "Compression, inflammation et sensibilisation neuronale")
image_contain(s, "Ch2_Neurophysiologie/Fig_2.1_Structure_nerf_peripherique.jpg",
              0.55, 3.55, 3.7, 2.55, "Fig. 04a — Coupe d'un nerf périphérique",
              "Fig_2.1_Structure_nerf_peripherique.jpg")
image_contain(s, "Ch2_Neurophysiologie/Fig_2.2_Physiologie_nerveuse.png",
              4.45, 3.55, 3.7, 2.55, "Fig. 04b — Conduction et myéline",
              "Fig_2.2_Physiologie_nerveuse.png")
card(s, 8.35, 1.85, 4.35, 1.35, "Excursion radiculaire",
     "La racine doit glisser dans le foramen ; une inflammation réduit cette excursion et augmente la sensibilité mécanique.")
card(s, 8.35, 3.35, 4.35, 1.35, "Inflammation & sensibilisation",
     "Cytokines, œdème et démyélinisation augmentent la réponse nociceptive à la compression et à l'étirement.", AMBER)
card(s, 8.35, 4.85, 4.35, 1.35, "Microcirculation & transsudation",
     "L'ischémie et l'œdème intraneural entretiennent la douleur ; les mobilisations douces visent à restaurer le drainage.")
textbox(s, 0.55, 1.95, 7.4, 1.2,
        "La NCB résulte d'une agression de la racine nerveuse : contrainte mécanique, "
        "inflammation locale et altération du flux axoplasmique expliquent la douleur et les signes neurologiques.",
        size=13, color=DARK)

# ============================================================================
# 08 — Butler vs Shacklock
# ============================================================================
s = new_slide()
base(s, 8, "Butler, Shacklock et NCB", "Ce que les modèles neurodynamiques apportent à la NCB")
card(s, 0.55, 1.85, 5.95, 3.05, "David S. Butler · Tension neurale",
     "• La mise en tension séquentielle explore la mobilité du nerf et la douleur radiculaire.\n"
     "• Logique biomécanique : mise en tension séquentielle pour tester et traiter la mobilité du nerf.\n"
     "• Intégration neurobiologique : douleur neurogène, sensibilisation centrale et perception.",
     accent=NAVY, body_size=11.5)
card(s, 6.78, 1.85, 5.95, 3.05, "Michael Shacklock · Neurodynamique clinique",
     "• L'interface foraminale et le dosage slider / tensioneur sont utiles dans la NCB.\n"
     "• Distinction technique systématique : sliders (glissement) / tensioners (mise en tension).\n"
     "• Dosage clinique adapté à l'irritabilité et au mécanisme pathomécanique.",
     accent=TEAL, body_size=11.5)
rect(s, 0.55, 5.22, 12.18, 1.35, LIGHT, rounded=True)
image_contain(s, "Ch3_Butler_Shacklock/Fig_3.5_Interface_mecanique_Shacklock.jpg",
              0.68, 5.30, 2.5, 1.12, "Fig. 05 — Interface foraminale",
              "Fig_3.5_Interface_mecanique_Shacklock.jpg")
textbox(s, 3.4, 5.36, 4.25, 0.3, "SLIDER · GLISSEUR", size=11, color=TEAL, bold=True)
textbox(s, 3.4, 5.72, 4.25, 0.7,
        "En NCB irritable : glissement doux pour restaurer l'excursion sans augmenter la compression radiculaire.",
        size=10.5, color=DARK)
textbox(s, 7.85, 5.36, 4.55, 0.3, "TENSIONER · TENSEUR", size=11, color=AMBER, bold=True)
textbox(s, 7.85, 5.72, 4.55, 0.7,
        "À introduire tardivement uniquement si la radiculopathie est stable et la réponse symptomatique favorable.",
        size=10.5, color=DARK)

# ============================================================================
# 09 — Application clinique
# ============================================================================
s = new_slide()
base(s, 9, "Examen clinique", "Repérer le niveau radiculaire et éliminer les drapeaux rouges")
card(s, 0.55, 1.85, 6.35, 1.45, "01 · Tests radiculaires et ULNT",
     "Spurling, distraction, inclinaison cervicale et ULNT1/2/3 : reproduction de la douleur et du territoire.")
card(s, 0.55, 3.48, 6.35, 1.45, "02 · Différenciation radiculaire / périphérique",
     "Comparer la réponse aux mouvements cervicaux et à distance pour distinguer NCB, canal carpien et névralgie ulnaire.", AMBER)
card(s, 0.55, 5.11, 6.35, 1.45, "03 · Décision selon irritabilité",
     "Phase irritable : éducation, antalgie et glissements doux ; phase stable : renforcement et contrôle moteur.")
image_contain(s, "Ch3_Butler_Shacklock/Fig_3.3_ULNT1_median.jpg",
              7.25, 1.85, 1.7, 1.7, "Fig. 06a — Médian",
              "Fig_3.3_ULNT1_median.jpg")
image_contain(s, "Ch3_Butler_Shacklock/Fig_3.4_Tests_median_radial_ulnaire.gif",
              9.13, 1.85, 1.7, 1.7, "Fig. 06b — 3 nerfs",
              "Fig_3.4_Tests_median_radial_ulnaire.gif")
image_contain(s, "Ch4_Application_clinique/Fig_4.1_Examen_clinique.jpg",
              11.0, 1.85, 1.7, 1.7, "Fig. 06c — Examen",
              "Fig_4.1_Examen_clinique.jpg")
rect(s, 7.25, 4.35, 5.45, 2.15, NAVY, rounded=True)
textbox(s, 7.5, 4.52, 4.95, 0.3, "RÈGLE D'INTERPRÉTATION", size=10, color=AMBER, bold=True)
textbox(s, 7.5, 4.88, 4.95, 1.4,
        "Un ULNT positif n'est pas un diagnostic : l'associer au dermatome, aux réflexes, "
        "au testing musculaire et à l'imagerie.",
        size=11.5, color=WHITE)

# ============================================================================
# 10 — Matériel et méthodes
# ============================================================================
s = new_slide()
base(s, 10, "Matériel et méthodes", "Schéma clinique, population, critères et déroulement")
card(s, 0.55, 1.82, 5.9, 1.15, "Design",
     "Étude clinique prospective · évaluation T0 / T1 / T2 · analyse descriptive et comparative.")
card(s, 6.7, 1.82, 6.03, 1.15, "Population",
     "NCB avec douleur radiculaire · adulte · n = 40 (pragmatique) à 50 (idéal).", AMBER)
textbox(s, 0.55, 3.18, 6.2, 0.3, "DEUX GROUPES PARALLÈLES", size=12, color=NAVY, bold=True)
rect(s, 0.55, 3.55, 3.0, 0.95, LIGHT, rounded=True)
textbox(s, 0.72, 3.68, 2.7, 0.7, "Groupe contrôle\nThérapie manuelle + éducation", size=11, color=DARK)
rect(s, 3.72, 3.55, 3.0, 0.95, LIGHT, rounded=True)
rect(s, 3.72, 3.55, 0.07, 0.95, TEAL)
textbox(s, 3.9, 3.68, 2.7, 0.7, "Groupe expérimental\n+ mobilisation nerveuse ciblée", size=11, color=DARK)
textbox(s, 0.55, 4.72, 6.2, 0.3, "CRITÈRES DE JUGEMENT", size=12, color=NAVY, bold=True)
bullet_list(s, 0.55, 5.08, 6.2, [
    "Principal : douleur radiculaire (EVA).",
    "Secondaires : NDI, amplitudes, force musculaire, réflexes, ULNT.",
    "Optionnels : GPE, PSFS.",
], size=11, gap=0.42)
image_contain(s, "Ch5_Materiel_methodes/Fig_5.2_Mesure_AMC_cervicale.png",
              7.1, 2.95, 2.6, 1.25, "Fig. 07a — Goniométrie",
              "Fig_5.2_Mesure_AMC_cervicale.png")
image_contain(s, "Ch5_Materiel_methodes/Fig_5.1_Design_etude.png",
              9.9, 2.95, 2.8, 1.25, "Fig. 07b — Flux CONSORT",
              "Fig_5.1_Design_etude.png")
image_contain(s, "Ch5_Materiel_methodes/Fig_5.3_Evaluation_douleur_EVA.png",
              7.1, 4.4, 5.6, 0.95, "Fig. 07c — Échelle visuelle analogique",
              "Fig_5.3_Evaluation_douleur_EVA.png")

# ============================================================================
# 11 — Protocole de rééducation
# ============================================================================
s = new_slide()
base(s, 11, "Protocole de rééducation", "10 séances · 2 par semaine · 45 min · sur 5 semaines")
# timeline
for i in range(10):
    x = 0.62 + i * 1.23
    fill = TEAL if i < 3 else (AMBER if i < 7 else NAVY)
    rect(s, x, 1.92, 1.05, 0.55, fill, rounded=True)
    textbox(s, x, 2.02, 1.05, 0.3, f"S{i+1}", size=12, color=WHITE,
            bold=True, align=PP_ALIGN.CENTER)
textbox(s, 0.62, 2.58, 3.6, 0.3, "Phase 1 · S1–S3 · Antalgie & protection",
        size=10.5, color=TEAL, bold=True)
textbox(s, 4.31, 2.58, 4.9, 0.3, "Phase 2 · S4–S7 · Glissements nerveux",
        size=10.5, color=AMBER, bold=True)
textbox(s, 9.26, 2.58, 3.4, 0.3, "Phase 3 · S8–S10 · Charge & autonomie",
        size=10.5, color=NAVY, bold=True)
card(s, 0.55, 3.15, 3.85, 2.1, "S1–S3 · Calmer la racine",
     "Éducation, repos relatif, mobilisations cervicales douces, traction légère et ouverture foraminale indolore.")
card(s, 4.62, 3.15, 3.85, 2.1, "S4–S7 · Récupérer l'excursion",
     "Glissements médian / ulnaire / radial sans aggravation, contrôle postural et activation musculaire légère.", AMBER)
card(s, 8.69, 3.15, 4.05, 2.1, "S8–S10 · Renforcer et réintégrer",
     "Tenseurs progressifs si tolérance, renforcement cervico-scapulaire et programme d'auto-exercices.")
image_contain(s, "Ch4_Application_clinique/Fig_4.2_Glissement_lateral_cervical.jpg",
              0.55, 5.5, 3.6, 1.15, "Fig. 07 — Mouvements cervicaux (soutien)",
              "Fig_4.2_Glissement_lateral_cervical.jpg")
rect(s, 4.4, 5.5, 8.33, 1.15, NAVY, rounded=True)
textbox(s, 4.65, 5.65, 7.85, 0.85,
        "La progression dépend de l'irritabilité radiculaire et de la réponse symptomatique, "
        "pas du seul numéro de séance.",
        size=12, color=WHITE)

# ============================================================================
# 12 — Protocole : repères anatomiques des techniques
# ============================================================================
s = new_slide()
base(s, 12, "Protocole — repères anatomiques", "Nerfs ciblés et scène clinique pour la NCB")
image_contain(s, "Ch6_Protocole_reeducation/Fig_6.1_Glisseur_median.jpg",
              0.55, 1.85, 5.9, 2.0, "Fig. 08a — Médian : repère de glissement",
              "Fig_6.1_Glisseur_median.jpg")
image_contain(s, "Ch6_Protocole_reeducation/Fig_6.2_Mobilisation_radial.jpg",
              6.78, 1.85, 5.95, 2.0, "Fig. 08b — Radial : repère de mobilisation",
              "Fig_6.2_Mobilisation_radial.jpg")
image_contain(s, "Ch6_Protocole_reeducation/Fig_6.3_Mobilisation_ulnaire.jpg",
              0.55, 4.05, 5.9, 2.0, "Fig. 08c — Ulnaire : repère de mobilisation",
              "Fig_6.3_Mobilisation_ulnaire.jpg")
image_contain(s, "Ch6_Protocole_reeducation/Fig_6.4_Glissement_lateral_technique.jpg",
              6.78, 4.05, 5.95, 2.0, "Fig. 08d — Scène clinique (illustration générique)",
              "Fig_6.4_Glissement_lateral_technique.jpg")
textbox(s, 0.55, 6.3, 12.1, 0.45,
        "Ces images montrent des repères anatomiques ou des scènes génériques : elles ne démontrent pas le geste thérapeutique.",
        size=10.5, color=GREY, italic=True)

# ============================================================================
# 13 — Résultats (sans données inventées)
# ============================================================================
s = new_slide()
base(s, 13, "Résultats", "Évolution clinique — à renseigner après l'étude")
textbox(s, 0.55, 1.82, 7.4, 0.3, "Tableau 01 · Comparaison T0 / T1 / T2",
        size=13, color=NAVY, bold=True)
rows, cols = 5, 4
tbl_shape = s.shapes.add_table(rows, cols, Inches(0.55), Inches(2.22), Inches(7.5), Inches(3.0))
tbl = tbl_shape.table
headers = ["Paramètre", "T0", "T1", "T2 / p"]
data = [
    ["Douleur radiculaire (EVA)", "[à saisir]", "[à saisir]", "[Δ / p]"],
    ["Incapacité (NDI)", "[à saisir]", "[à saisir]", "[Δ / p]"],
    ["Mobilité cervicale (°)", "[à saisir]", "[à saisir]", "[Δ / p]"],
    ["Force / réflexes / ULNT", "[à saisir]", "[à saisir]", "[Δ / p]"],
]
for c, h in enumerate(headers):
    cell = tbl.cell(0, c)
    cell.text = h
    cell.fill.solid()
    cell.fill.fore_color.rgb = NAVY
    for p in cell.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(10.5); r.font.bold = True; r.font.color.rgb = WHITE
for r_i, row in enumerate(data, start=1):
    for c_i, val in enumerate(row):
        cell = tbl.cell(r_i, c_i)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = LIGHT if r_i % 2 else WHITE
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(10); r.font.color.rgb = DARK
rect(s, 8.35, 2.22, 4.35, 3.0, LIGHT, rounded=True)
rect(s, 8.35, 2.22, 4.35, 0.06, AMBER)
textbox(s, 8.62, 2.38, 3.8, 0.3, "FIGURE 09 · MODÈLE CONSORT",
        size=11, color=NAVY, bold=True)
image_contain(s, "Ch7_Resultats/Fig_7.1_CONSORT_flow.png",
              8.55, 2.72, 3.95, 1.85, "Fig. 09 — Flux de participants",
              "Fig_7.1_CONSORT_flow.png")
textbox(s, 8.62, 4.7, 3.8, 0.45,
        "Modèle à remplir avec les effectifs réels de l'étude.",
        size=10.5, color=GREY, italic=True)
textbox(s, 0.55, 5.55, 12.1, 0.75,
        "Moyennes ± écarts-types (ou médianes [IQR]) selon la normalité des distributions. "
        "Aucune valeur n'est présentée tant que les données cliniques anonymisées ne sont pas disponibles.",
        size=11, color=GREY, italic=True)

# ============================================================================
# 14 — Discussion
# ============================================================================
s = new_slide()
base(s, 14, "Discussion", "Interprétation, littérature et limites dans la NCB")
card(s, 0.55, 1.85, 7.6, 1.1, "01 · Principaux enseignements",
     "Interprétation de l'évolution de la douleur radiculaire, du NDI et des signes neurologiques.")
card(s, 0.55, 3.1, 7.6, 1.1, "02 · Littérature scientifique",
     "Comparaison avec les études sur radiculopathie cervicale, thérapie manuelle et mobilisation nerveuse.", AMBER)
card(s, 0.55, 4.35, 7.6, 1.1, "03 · Biais & contraintes",
     "Effectif, hétérogénéité des étiologies et suivi court imposent une interprétation prudente.")
card(s, 0.55, 5.6, 7.6, 1.1, "04 · Perspectives",
     "ECR multicentrique, suivi à moyen terme et stratification selon le niveau radiculaire et l'irritabilité.", AMBER)
image_contain(s, "Ch8_Discussion/Fig_8.1_Comparaison_preuves.png",
              8.45, 1.85, 4.25, 2.15, "Fig. 10a — Hiérarchie des preuves",
              "Fig_8.1_Comparaison_preuves.png")
image_contain(s, "Ch8_Discussion/Fig_8.2_Synthese_certitude_GRADE.png",
              8.45, 4.1, 4.25, 1.25, "Fig. 10b — Niveaux de preuve",
              "Fig_8.2_Synthese_certitude_GRADE.png")
rect(s, 8.45, 5.5, 4.25, 1.2, NAVY, rounded=True)
textbox(s, 8.7, 5.65, 3.75, 0.85,
        "La NCB est un syndrome clinique : ne pas généraliser les résultats d'une radiculopathie modérée à tous les tableaux cervicaux.",
        size=11, color=WHITE)

# ============================================================================
# 15 — Conclusion
# ============================================================================
s = new_slide()
base(s, 15, "Conclusion", "Messages clés pour la pratique clinique dans la NCB")
card(s, 0.55, 1.9, 3.85, 3.3, "01 · Identifier le niveau",
     "Dermatome, réflexes, testing musculaire et tests cervicaux orientent le diagnostic "
     "de NCB.\n\nRaisonnement clinique")
card(s, 4.62, 1.9, 3.85, 3.3, "02 · Respecter l'irritabilité",
     "Calmer la racine d'abord, restaurer l'excursion nerveuse ensuite, renforcer "
     "enfin.\n\nDosage thérapeutique", AMBER)
card(s, 8.69, 1.9, 4.05, 3.3, "03 · Prise en charge globale",
     "Éducation, thérapie manuelle, contrôle moteur et mobilisation nerveuse composent "
     "une prise en charge cohérente.\n\nPratique fondée sur les preuves")
rect(s, 0.55, 5.55, 12.18, 0.95, NAVY, rounded=True)
textbox(s, 0.85, 5.75, 11.5, 0.55,
        "Synthèse du travail de fin d'études — conclusion définitive à valider selon les résultats obtenus.",
        size=12.5, color=WHITE)

# ============================================================================
# 16 — Remerciements
# ============================================================================
s = new_slide()
rect(s, 0, 0, W, H, NAVY)
rect(s, 0, 0, 0.16, H, TEAL)
rect(s, 0.55, 0.75, 2.9, 0.06, AMBER)
textbox(s, 0.55, 1.2, 11.5, 0.35, "CLÔTURE DE SOUTENANCE", size=12, color=AMBER, bold=True)
textbox(s, 0.55, 1.85, 11.8, 1.0, "Merci pour votre attention", size=40, color=WHITE, bold=True)
textbox(s, 0.57, 3.15, 10.9, 1.2,
        "Je reste à la disposition des membres du jury pour répondre à vos questions "
        "et approfondir les aspects cliniques ou méthodologiques de la névralgie cervico-brachiale.",
        size=15, color=MIDS)
rect(s, 0.55, 4.75, 5.6, 0.02, TEAL)
textbox(s, 0.55, 5.0, 5.9, 1.0,
        "Candidat(e) : [Nom et prénom · contact]\nEncadrement : [Nom du directeur de mémoire]",
        size=12, color=WHITE, space=8)
textbox(s, 0.55, 6.45, 11.8, 0.35,
        "UPSAT — Tunisie · PFE Kinésithérapie & Neurorééducation · 2025–2026",
        size=10.5, color=MIDS)
textbox(s, 0.55, 6.85, 11.8, 0.25,
        "Illustrations : Wikimedia Commons (licences CC BY / CC BY-SA / CC0 / domaine public) — crédits détaillés dans les notes des diapositives.",
        size=8.5, color=MIDS, italic=True)
textbox(s, 12.0, 6.45, 0.75, 0.3, "16 / 17", size=10, color=MIDS, align=PP_ALIGN.RIGHT)

# ============================================================================
# 17 — Annexe : modèle CONSORT
# ============================================================================
s = new_slide()
base(s, 17, "Annexe — modèle CONSORT", "Check-list / diagramme pour la rédaction des résultats")
rect(s, 0.55, 1.85, 12.18, 4.85, LIGHT, rounded=True)
image_contain(s, "Annexes/Fig_A.3_CONSORT_checklist.png",
              1.65, 2.0, 10.0, 4.3, "Fig. 11 — Diagramme CONSORT à deux groupes",
              "Fig_A.3_CONSORT_checklist.png")
textbox(s, 0.8, 6.42, 11.7, 0.3,
        "Image open access — à adapter aux effectifs réels de l'étude. Crédit complet dans les notes orateur.",
        size=9.5, color=GREY, italic=True)

# ---- save ------------------------------------------------------------------
OUT_DIR.mkdir(parents=True, exist_ok=True)
prs.save(str(OUT))
print(f"Saved: {OUT}")
print(f"Slides: {len(prs.slides._sldIdLst)}")
print(f"Size: {OUT.stat().st_size} bytes")

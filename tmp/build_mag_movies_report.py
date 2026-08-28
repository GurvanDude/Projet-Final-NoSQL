from pathlib import Path
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.utils import ImageReader


ROOT = Path(r"D:\ipssi\nosql\TP de groupe")
OUT = ROOT / "output" / "pdf" / "Rapport_MAG_Movies.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

W, H = A4
NAVY = colors.HexColor("#071526")
NAVY_2 = colors.HexColor("#0E2137")
RED = colors.HexColor("#E31B2B")
CYAN = colors.HexColor("#00A6D2")
CREAM = colors.HexColor("#F5EEDB")
CREAM_2 = colors.HexColor("#E9DFC4")
INK = colors.HexColor("#102033")
MUTED = colors.HexColor("#657080")
GOLD = colors.HexColor("#B99B63")
WHITE = colors.white
GREEN = colors.HexColor("#2A8B73")


def register_fonts():
    fonts = {
        "Arial": r"C:\Windows\Fonts\arial.ttf",
        "Arial-Bold": r"C:\Windows\Fonts\arialbd.ttf",
        "Arial-Italic": r"C:\Windows\Fonts\ariali.ttf",
        "Georgia": r"C:\Windows\Fonts\georgia.ttf",
        "Georgia-Bold": r"C:\Windows\Fonts\georgiab.ttf",
        "Georgia-Italic": r"C:\Windows\Fonts\georgiai.ttf",
    }
    for name, path in fonts.items():
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont(name, path))


register_fonts()

BODY = ParagraphStyle("Body", fontName="Arial", fontSize=8.7, leading=12.2, textColor=INK, spaceAfter=4)
BODY_SMALL = ParagraphStyle("BodySmall", fontName="Arial", fontSize=7.5, leading=10.2, textColor=INK)
BODY_WHITE = ParagraphStyle("BodyWhite", parent=BODY, textColor=CREAM)
CAPTION = ParagraphStyle("Caption", fontName="Arial-Italic", fontSize=6.7, leading=8.6, textColor=MUTED)
H1 = ParagraphStyle("H1", fontName="Georgia-Bold", fontSize=25, leading=27, textColor=INK)
H2 = ParagraphStyle("H2", fontName="Georgia-Bold", fontSize=14.5, leading=17, textColor=RED, spaceAfter=4)
H3 = ParagraphStyle("H3", fontName="Arial-Bold", fontSize=9.5, leading=12, textColor=CYAN)
QUOTE = ParagraphStyle("Quote", fontName="Georgia-Italic", fontSize=11, leading=15, textColor=INK)
CODE = ParagraphStyle("Code", fontName="Courier", fontSize=6.8, leading=9.2, textColor=CREAM)
TABLE_HEAD = ParagraphStyle("TableHead", fontName="Arial-Bold", fontSize=6.6, leading=8, textColor=WHITE)
TABLE_BODY = ParagraphStyle("TableBody", fontName="Arial", fontSize=6.5, leading=8.3, textColor=INK)


def p(c, x, y_top, width, text, style=BODY, max_h=200*mm):
    obj = Paragraph(text, style)
    _, h = obj.wrap(width, max_h)
    obj.drawOn(c, x, y_top - h)
    return y_top - h


def rule(c, x, y, width, color=RED, thickness=1):
    c.setStrokeColor(color)
    c.setLineWidth(thickness)
    c.line(x, y, x + width, y)


def page_bg(c, n, title, chapter):
    c.setFillColor(CREAM)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.rect(0, H-15*mm, W, 15*mm, fill=1, stroke=0)
    c.setFillColor(CYAN)
    c.rect(0, H-15*mm, 34*mm, 1.3*mm, fill=1, stroke=0)
    c.setFillColor(RED)
    c.rect(34*mm, H-15*mm, 28*mm, 1.3*mm, fill=1, stroke=0)
    c.setFont("Arial-Bold", 7)
    c.setFillColor(CREAM)
    c.drawString(15*mm, H-9.3*mm, "MAG MOVIES")
    c.setFont("Arial", 6.2)
    c.setFillColor(colors.HexColor("#A9B1BB"))
    c.drawRightString(W-15*mm, H-9.3*mm, chapter.upper())
    c.setFillColor(NAVY)
    c.rect(0, 0, W, 12*mm, fill=1, stroke=0)
    c.setFont("Arial", 6.2)
    c.setFillColor(colors.HexColor("#A9B1BB"))
    c.drawString(15*mm, 5*mm, "MAG Movies, rapport technique - MIA4")
    c.setFillColor(RED)
    c.drawRightString(W-15*mm, 5*mm, f"PAGE {n:02d}")
    c.setFillColor(INK)
    c.setFont("Arial-Bold", 6.6)
    c.drawString(15*mm, H-22*mm, chapter.upper())
    title_bottom = p(c, 15*mm, H-27*mm, W-30*mm, title, H1)
    rule_y = title_bottom - 3*mm
    rule(c, 15*mm, rule_y, W-30*mm, RED, 1.1)
    return rule_y - 6*mm


def label(c, x, y, text, color=RED):
    c.setFillColor(color)
    c.setFont("Arial-Bold", 6.6)
    c.drawString(x, y, text.upper())


def metric(c, x, y, w, value, caption, accent=RED):
    c.setFillColor(colors.Color(1, 1, 1, alpha=.42))
    c.roundRect(x, y, w, 23*mm, 2*mm, fill=1, stroke=0)
    c.setFillColor(accent)
    c.rect(x, y, 1.5*mm, 23*mm, fill=1, stroke=0)
    c.setFont("Georgia-Bold", 18)
    c.setFillColor(INK)
    c.drawString(x+6*mm, y+11*mm, value)
    c.setFont("Arial-Bold", 6.2)
    c.setFillColor(MUTED)
    c.drawString(x+6*mm, y+5.5*mm, caption.upper())


def table(c, x, y_top, widths, rows, row_heights=None, font_size=6.5):
    data = []
    for ri, row in enumerate(rows):
        style = TABLE_HEAD if ri == 0 else TABLE_BODY
        data.append([Paragraph(str(cell), style) for cell in row])
    t = Table(data, colWidths=widths, rowHeights=row_heights, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("BACKGROUND", (0,1), (-1,-1), colors.Color(1,1,1,alpha=.46)),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.Color(1,1,1,alpha=.52), colors.Color(.92,.88,.79,alpha=.52)]),
        ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#B8AD92")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    _, h = t.wrap(sum(widths), 200*mm)
    t.drawOn(c, x, y_top-h)
    return y_top-h


def draw_bar(c, x, y, w, label_text, value, max_value, value_text, color=RED):
    c.setFont("Arial", 6.8)
    c.setFillColor(INK)
    c.drawString(x, y+3.3*mm, label_text)
    c.setFillColor(CREAM_2)
    c.roundRect(x, y, w, 2.6*mm, 1.3*mm, fill=1, stroke=0)
    c.setFillColor(color)
    c.roundRect(x, y, max(1, w*value/max_value), 2.6*mm, 1.3*mm, fill=1, stroke=0)
    c.setFont("Arial-Bold", 6.8)
    c.drawRightString(x+w, y+3.3*mm, value_text)


def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(NAVY_2)
    c.circle(W+18*mm, H-15*mm, 95*mm, fill=1, stroke=0)
    reel = ROOT / "web" / "assets" / "vintage-film-reel.png"
    logo = ROOT / "web" / "assets" / "mag-movies-logo.png"
    if reel.exists():
        c.saveState()
        c.setFillAlpha(.32)
        c.drawImage(ImageReader(str(reel)), W-108*mm, H-107*mm, 100*mm, 100*mm, preserveAspectRatio=True, mask="auto")
        c.restoreState()
    c.setStrokeColor(CYAN)
    c.setLineWidth(3)
    c.arc(-55*mm, -28*mm, 132*mm, 83*mm, 8, 165)
    c.setStrokeColor(RED)
    c.arc(-45*mm, -37*mm, 148*mm, 91*mm, 10, 160)
    if logo.exists():
        c.drawImage(ImageReader(str(logo)), 18*mm, H-55*mm, 70*mm, 38*mm, preserveAspectRatio=True, mask="auto")
    c.setFillColor(CYAN)
    c.rect(18*mm, H-76*mm, 14*mm, 1.5*mm, fill=1, stroke=0)
    c.setFillColor(RED)
    c.rect(33*mm, H-76*mm, 14*mm, 1.5*mm, fill=1, stroke=0)
    c.setFillColor(CREAM)
    c.setFont("Georgia-Bold", 34)
    c.drawString(18*mm, H-104*mm, "MAG MOVIES")
    c.setFillColor(RED)
    c.setFont("Arial-Bold", 13)
    c.drawString(19*mm, H-116*mm, "RAPPORT TECHNIQUE")
    c.setFillColor(colors.HexColor("#AAB2BD"))
    c.setFont("Arial", 9.2)
    c.drawString(19*mm, H-135*mm, "Projet final NoSQL - MovieLens")
    c.setFillColor(CREAM)
    c.setFont("Arial-Bold", 9)
    c.drawString(19*mm, H-167*mm, "Gurvan Godin, Maxime Danino")
    c.setFont("Arial", 8.2)
    c.setFillColor(colors.HexColor("#B8C0C9"))
    c.drawString(19*mm, H-178*mm, "IPSSI Montpellier - Mastère Dev, Data & IA, 4e année")
    c.drawString(19*mm, H-187*mm, "Module MIA4 - 28 août 2026")
    c.setFont("Arial", 7)
    c.setFillColor(CYAN)
    c.drawString(19*mm, 25*mm, "github.com/GurvanDude/Projet-Final-NoSQL")
    c.setFillColor(colors.HexColor("#748092"))
    c.setFont("Georgia-Italic", 7.5)
    c.drawRightString(W-18*mm, 16*mm, "Les films passent. Les données racontent ce qui reste.")
    c.showPage()


def page_problem(c):
    y = page_bg(c, 2, "Comprendre les goûts derrière les notes", "i) Problématique")
    y = p(c, 15*mm, y, 112*mm,
          "MAG Movies est une petite cinémathèque analytique destinée à un responsable éditorial, un programmateur ou simplement un cinéphile. L'application ne cherche pas à recommander automatiquement le prochain film. Elle rend lisible un catalogue dense en répondant à trois questions simples, formulées avant l'écriture des pipelines.", BODY)
    bx = 134*mm
    c.setFillColor(NAVY)
    c.roundRect(bx, H-112*mm, 61*mm, 58*mm, 3*mm, fill=1, stroke=0)
    label(c, bx+7*mm, H-66*mm, "Le jeu en une image", CYAN)
    c.setFont("Georgia-Bold", 20); c.setFillColor(CREAM); c.drawString(bx+7*mm, H-81*mm, "100 836")
    c.setFont("Arial", 7); c.setFillColor(colors.HexColor("#AAB2BD")); c.drawString(bx+7*mm, H-88*mm, "notes observées")
    c.setFont("Georgia-Bold", 15); c.setFillColor(RED); c.drawString(bx+7*mm, H-101*mm, "610 spectateurs")
    y -= 5*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Les trois questions métier</b>", H2)
    qs = [
        ("01", "Quels films ont suscité le plus de participation ?", "Le nombre de notes sert ici de signal d'attention, pas de qualité."),
        ("02", "Quels genres un utilisateur apprécie-t-il vraiment ?", "On observe la moyenne de ses notes, en gardant le volume en regard."),
        ("03", "Quels films dominent un genre sans reposer sur quelques avis ?", "Un seuil de vingt notes réduit les classements trop fragiles."),
    ]
    qy = y-3*mm
    for num, q, note in qs:
        c.setFillColor(NAVY); c.circle(23*mm, qy-7*mm, 7*mm, fill=1, stroke=0)
        c.setFillColor(CYAN); c.setFont("Arial-Bold", 7.5); c.drawCentredString(23*mm, qy-9.4*mm, num)
        p(c, 34*mm, qy, 150*mm, f"<b>{q}</b><br/><font color='#657080'>{note}</font>", BODY)
        qy -= 23*mm
    y = qy+3*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Pourquoi MovieLens Latest Small convient</b>", H2)
    y = p(c, 15*mm, y, 180*mm,
          "Le jeu GroupLens contient 9 742 films et 100 836 évaluations produites par 610 utilisateurs. Les notes vont de 0,5 à 5 et couvrent une activité enregistrée du 29 mars 1996 au 24 septembre 2018. La source exacte est <font color='#008DB5'>files.grouplens.org/datasets/movielens/ml-latest-small.zip</font>. Les conditions MovieLens autorisent l'usage pédagogique et de recherche avec attribution; la redistribution et l'usage commercial restent soumis aux conditions de GroupLens.", BODY)
    y -= 3*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Pourquoi MongoDB, au-delà du cadre du module</b>", H2)
    p(c, 15*mm, y, 180*mm,
      "Un film possède un petit tableau de genres, naturellement imbriqué et toujours lu avec son titre. Les notes, elles, forment une série non bornée qui vit séparément. Le modèle document permet donc d'imbriquer ce qui est stable, de référencer ce qui grandit, puis de réunir les deux avec <font name='Courier'>$lookup</font>. Cette séparation reste honnête: pour des transactions complexes ou beaucoup de relations supplémentaires, un modèle relationnel redeviendrait crédible.", BODY)
    c.showPage()


def page_quality(c):
    y = page_bg(c, 3, "Un jeu propre, avec une vraie zone grise", "ii) Problèmes de données")
    y = p(c, 15*mm, y, 180*mm,
          "Le contrôle a été exécuté directement sur les collections importées. Il ne révèle ni champ obligatoire absent, ni type texte à la place d'un nombre, ni doublon sur les clés métier testées. Ce résultat est utile, mais il ne signifie pas que toute valeur soit également exploitable.", BODY)
    y -= 4*mm
    rows = [
        ["Contrôle", "Détection", "Ampleur", "Traitement", "Pourquoi"],
        ["Champs manquants", "$exists, null, chaîne vide", "0", "Aucun correctif", "Les deux CSV sont complets sur les champs utilisés."],
        ["Types mixtes", "$type sur les identifiants, notes et dates", "0", "Conserver les types importés", "Évite les tris lexicographiques et les jointures incohérentes."],
        ["Doublons", "$group sur movieId et sur userId/movieId/timestamp", "0 groupe", "Index unique sur movies.movieId", "La contrainte protège aussi les futurs ajouts par l'API."],
        ["Notes orphelines", "$lookup puis tableau vide", "0", "Référence conservée", "Chaque note retrouve bien un film."],
        ["Genre non renseigné", "$match sur '(no genres listed)'", "34 films", "Valeur conservée et isolée", "Inventer un genre fausserait les résultats."],
        ["Année dans le titre", "Inspection du format 'Titre (année)'", "Format fréquent", "Extraction seulement côté interface", "La valeur source reste intacte; l'affichage peut séparer l'année."],
    ]
    y = table(c, 15*mm, y, [29*mm, 38*mm, 19*mm, 42*mm, 52*mm], rows)
    y -= 7*mm
    metric(c, 15*mm, y-23*mm, 53*mm, "0", "valeur obligatoire absente", GREEN)
    metric(c, 72*mm, y-23*mm, 53*mm, "34", "films sans genre déclaré", RED)
    metric(c, 129*mm, y-23*mm, 53*mm, "0", "note sans film associé", CYAN)
    y -= 31*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Ce que cela change dans la lecture</b>", H2)
    y = p(c, 15*mm, y, 180*mm,
          "Les classements par genre excluent de fait les 34 films sans genre déclaré. Ce n'est pas une erreur de calcul, mais une limite du catalogue. De même, une moyenne élevée avec une seule note ne vaut pas un consensus. C'est visible pour l'utilisateur 1: Film-Noir atteint 5,00, mais sur une seule note, alors qu'Animation atteint 4,69 sur 29 notes. Le rapport garde donc toujours moyenne et volume ensemble.", BODY)
    y -= 3*mm
    c.setFillColor(NAVY)
    c.roundRect(15*mm, y-31*mm, 180*mm, 29*mm, 2.5*mm, fill=1, stroke=0)
    label(c, 21*mm, y-9*mm, "Décision assumée", RED)
    p(c, 21*mm, y-13*mm, 168*mm,
      "<font color='#F5EEDB'>Nous n'avons pas remplacé les valeurs inconnues et nous n'avons pas supprimé les films concernés. Leur absence d'étiquette est une information sur la qualité du jeu, pas une invitation à fabriquer une catégorie.</font>", BODY_WHITE)
    c.showPage()


def page_model(c):
    y = page_bg(c, 4, "Deux collections, une relation maîtrisée", "iii) Démarche - modélisation")
    y = p(c, 15*mm, y, 180*mm,
          "Le modèle suit la façon dont les données grandissent. Les genres restent dans le film; les évaluations restent dans une collection autonome. Ce choix évite qu'un document film grossisse sans limite et permet de filtrer rapidement toutes les notes d'un utilisateur.", BODY)
    # Collection diagram
    top = y-8*mm
    c.setFillColor(NAVY); c.roundRect(17*mm, top-56*mm, 67*mm, 56*mm, 3*mm, fill=1, stroke=0)
    c.setFillColor(RED); c.rect(17*mm, top-9*mm, 67*mm, 9*mm, fill=1, stroke=0)
    c.setFont("Georgia-Bold", 12); c.setFillColor(WHITE); c.drawString(23*mm, top-6.5*mm, "movies")
    p(c, 23*mm, top-14*mm, 55*mm,
      "<font color='#00A6D2'><b>movieId</b></font> : entier<br/>title : texte<br/>genres : tableau de textes<br/><br/><font color='#AAB2BD'>9 742 documents</font>", BODY_WHITE)
    c.setFillColor(NAVY); c.roundRect(127*mm, top-56*mm, 67*mm, 56*mm, 3*mm, fill=1, stroke=0)
    c.setFillColor(CYAN); c.rect(127*mm, top-9*mm, 67*mm, 9*mm, fill=1, stroke=0)
    c.setFont("Georgia-Bold", 12); c.setFillColor(WHITE); c.drawString(133*mm, top-6.5*mm, "ratings")
    p(c, 133*mm, top-14*mm, 55*mm,
      "userId : entier<br/><font color='#E31B2B'><b>movieId</b></font> : entier<br/>rating : décimal<br/>timestamp : entier Unix<br/><br/><font color='#AAB2BD'>100 836 documents</font>", BODY_WHITE)
    c.setStrokeColor(GOLD); c.setLineWidth(1.5); c.line(86*mm, top-27*mm, 125*mm, top-27*mm)
    c.line(120*mm, top-24*mm, 125*mm, top-27*mm); c.line(120*mm, top-30*mm, 125*mm, top-27*mm)
    c.setFont("Arial-Bold", 6.2); c.setFillColor(GOLD); c.drawCentredString(105.5*mm, top-22*mm, "RÉFÉRENCE movieId")
    y = top-65*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Embed ou référence: les trois critères</b>", H2)
    rows = [
        ["Élément", "Cardinalité", "Taille", "Cycle de vie", "Décision"],
        ["Genres d'un film", "Quelques valeurs", "Bornée", "Dépend du film", "Imbriqué dans movies"],
        ["Notes d'un film", "Potentiellement très élevée", "Non bornée", "Créées indépendamment", "Référence vers movieId"],
    ]
    y = table(c, 15*mm, y, [35*mm, 36*mm, 28*mm, 42*mm, 39*mm], rows)
    y -= 7*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Ce qui nous ferait changer d'avis</b>", H2)
    p(c, 15*mm, y, 180*mm,
      "Si l'application devait afficher en permanence une fiche film avec un petit résumé agrégé des notes, nous pourrions dénormaliser <i>ratingCount</i> et <i>averageRating</i> dans <i>movies</i>, puis les maintenir lors de chaque écriture. Nous n'imbriquerions toujours pas toutes les notes: leur nombre n'est pas borné et leur cycle de vie reste indépendant.", BODY)
    c.showPage()


def page_import_index(c):
    y = page_bg(c, 5, "Importer, transformer, puis mesurer", "iii) Démarche - données et index")
    y = p(c, 15*mm, y, 180*mm,
          "Les fichiers <i>movies.csv</i> et <i>ratings.csv</i> sont copiés dans le conteneur MongoDB, puis importés avec <font name='Courier'>mongoimport</font>. Une mise à jour transforme ensuite la chaîne de genres en tableau. Le temps d'import n'a pas été instrumenté lors de l'exécution initiale; nous le signalons plutôt que d'inventer une mesure.", BODY)
    c.setFillColor(NAVY)
    c.roundRect(15*mm, y-37*mm, 180*mm, 33*mm, 2.5*mm, fill=1, stroke=0)
    code = "mongoimport ... --collection movies --drop --type csv --headerline --file /tmp/movies.csv<br/>mongoimport ... --collection ratings --drop --type csv --headerline --file /tmp/ratings.csv<br/>db.movies.updateMany({genres: {$type: 'string'}}, [{$set: {genres: {$split: ['$genres', '|']}}}])"
    p(c, 21*mm, y-9*mm, 168*mm, code, CODE)
    y -= 45*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Les index ont été choisis après explain('executionStats')</b>", H2)
    rows = [
        ["Requête", "Index utile", "Stage avant / après", "Documents avant / après", "Temps avant / après"],
        ["Genres de l'utilisateur 1", "ratings {userId: 1}", "COLLSCAN / IXSCAN", "100 836 / 232", "422 ms / 4 ms"],
        ["Films les plus notés", "movies {movieId: 1} unique", "COLLSCAN / COLLSCAN", "100 836 / 100 836", "159 ms / 74 ms"],
        ["Top Comedy", "movies {movieId: 1} unique", "COLLSCAN / COLLSCAN", "100 836 / 100 836", "3 404 ms / 91 ms"],
    ]
    y = table(c, 15*mm, y, [42*mm, 39*mm, 35*mm, 37*mm, 27*mm], rows)
    y -= 8*mm
    label(c, 15*mm, y, "Lecture de l'explain", RED)
    y -= 7*mm
    # Before/after graphic
    c.setFillColor(colors.Color(1,1,1,alpha=.45)); c.roundRect(15*mm, y-49*mm, 180*mm, 49*mm, 2.5*mm, fill=1, stroke=0)
    p(c, 21*mm, y-6*mm, 75*mm, "<b>Avant</b><br/><font name='Courier'>stage: COLLSCAN<br/>docsExamined: 100836<br/>keysExamined: 0<br/>executionTime: 422 ms</font>", BODY)
    p(c, 112*mm, y-6*mm, 75*mm, "<b>Après</b><br/><font name='Courier'>stage: IXSCAN<br/>docsExamined: 232<br/>keysExamined: 232<br/>executionTime: 4 ms</font>", BODY)
    c.setStrokeColor(RED); c.setLineWidth(2); c.line(98*mm, y-25*mm, 108*mm, y-25*mm)
    c.line(104*mm, y-21*mm, 108*mm, y-25*mm); c.line(104*mm, y-29*mm, 108*mm, y-25*mm)
    y -= 57*mm
    p(c, 15*mm, y, 180*mm,
      "L'index <font name='Courier'>userId_1</font> produit le gain le plus net: la base ne lit plus que les 232 évaluations utiles. Les deux autres pipelines doivent toujours grouper toutes les notes. Leur amélioration de temps vient surtout de la jointure sur <font name='Courier'>movies.movieId</font> et du cache; le COLLSCAN restant empêche de présenter ce gain comme une réduction du volume lu.", BODY)
    c.showPage()


def page_arch(c):
    y = page_bg(c, 6, "Une application en quatre niveaux", "iii) Démarche - architecture et sécurité")
    y = p(c, 15*mm, y, 180*mm,
          "L'application reste volontairement courte à comprendre. Nginx sert l'interface et relaie les appels <font name='Courier'>/api</font> vers FastAPI. PyMongo traduit les routes en opérations MongoDB. Docker Compose relie les services et rend l'installation reproductible.", BODY)
    # Four tier architecture
    x0, boxw, gap = 15*mm, 39*mm, 7*mm
    titles = [("INTERFACE", "HTML, CSS, JS", RED), ("PASSERELLE", "Nginx", GOLD), ("API", "FastAPI + PyMongo", CYAN), ("DONNÉES", "MongoDB 7", GREEN)]
    yy = y-47*mm
    for i, (title, sub, col) in enumerate(titles):
        x = x0+i*(boxw+gap)
        c.setFillColor(NAVY); c.roundRect(x, yy, boxw, 33*mm, 2.5*mm, fill=1, stroke=0)
        c.setFillColor(col); c.rect(x, yy+30*mm, boxw, 3*mm, fill=1, stroke=0)
        c.setFillColor(CREAM); c.setFont("Arial-Bold", 7); c.drawCentredString(x+boxw/2, yy+19*mm, title)
        c.setFillColor(colors.HexColor("#AAB2BD")); c.setFont("Arial", 6.5); c.drawCentredString(x+boxw/2, yy+11*mm, sub)
        if i < 3:
            c.setStrokeColor(GOLD); c.setLineWidth(1); c.line(x+boxw+1*mm, yy+16.5*mm, x+boxw+gap-1*mm, yy+16.5*mm)
    y = yy-10*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Routes exposées</b>", H2)
    rows = [
        ["Famille", "Routes", "Rôle"],
        ["Santé", "GET /health", "Vérifier que l'API atteint MongoDB."],
        ["Films", "GET, POST /movies; GET, PUT, DELETE /movies/{movieId}", "Lire et administrer le catalogue."],
        ["Analyses", "GET /agg/most-rated; /agg/users/{id}/favorite-genres; /agg/top-by-genre/{genre}", "Répondre aux trois questions métier."],
    ]
    y = table(c, 15*mm, y, [28*mm, 85*mm, 67*mm], rows)
    y -= 8*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Sécurité réellement présente</b>", H2)
    p(c, 15*mm, y, 85*mm,
      "MongoDB démarre avec un compte administrateur, mais l'API se connecte avec un utilisateur limité à la base <i>movielens</i> et au rôle <i>readWrite</i>. Les secrets viennent du fichier <i>.env</i>, ignoré par Git. Pydantic impose les types des films créés ou modifiés, et les identifiants de routes sont typés en entiers.", BODY)
    p(c, 110*mm, y, 85*mm,
      "La marge de progrès est claire: le CORS n'est pas configuré explicitement, l'API ne possède pas d'authentification utilisateur et le rôle <i>readWrite</i> permet plus que les seuls agrégats publics. En production, les routes d'écriture seraient protégées, les origines autorisées limitées et le compte public réduit à la lecture.", BODY)
    c.showPage()


def page_results(c):
    y = page_bg(c, 7, "Trois réponses, trois précautions", "iv) Résultats")
    y = p(c, 15*mm, y, 180*mm,
          "Les résultats ci-dessous proviennent de l'API en fonctionnement le 28 août 2026. Chaque pipeline est résumé par ses étapes, puis lu avec sa réserve principale.", BODY)
    # Three panels
    panels = [
        ("01", "Participation", "$group movieId -> $sort du volume -> $limit 10 -> $lookup movies", "Forrest Gump", "329 notes", "Le film arrive devant The Shawshank Redemption (317) et Pulp Fiction (307). C'est un indicateur de visibilité dans cet échantillon, pas un palmarès qualitatif."),
        ("02", "Profil utilisateur 1", "$match userId -> $lookup movies -> $unwind genres -> $group moyenne", "Animation", "4,69 / 5 sur 29 notes", "Film-Noir affiche 5,00 mais sur une seule note. Animation offre un signal plus robuste; Drama suit avec 4,53 sur 68 notes."),
        ("03", "Top Comedy", "$group par film -> seuil 20 notes -> $lookup -> $match genre -> $sort", "The Philadelphia Story", "4,31 / 5 sur 29 notes", "Le seuil limite les coups de chance. Il ne corrige toutefois ni l'ancienneté du catalogue ni la composition des 610 utilisateurs."),
    ]
    py = y-4*mm
    for num, title, pipe, winner, score, reading in panels:
        c.setFillColor(colors.Color(1,1,1,alpha=.5)); c.roundRect(15*mm, py-48*mm, 180*mm, 44*mm, 2.8*mm, fill=1, stroke=0)
        c.setFillColor(NAVY); c.circle(25*mm, py-14*mm, 6.5*mm, fill=1, stroke=0)
        c.setFillColor(CYAN); c.setFont("Arial-Bold", 7); c.drawCentredString(25*mm, py-16.2*mm, num)
        c.setFillColor(RED); c.setFont("Georgia-Bold", 12); c.drawString(36*mm, py-11*mm, title)
        p(c, 36*mm, py-16*mm, 151*mm, f"<font name='Courier' color='#657080'>{pipe}</font>", BODY_SMALL)
        c.setFillColor(INK); c.setFont("Georgia-Bold", 13); c.drawString(23*mm, py-31*mm, winner)
        c.setFillColor(RED); c.setFont("Arial-Bold", 7); c.drawString(23*mm, py-38*mm, score.upper())
        p(c, 91*mm, py-28*mm, 94*mm, reading, BODY_SMALL)
        py -= 51*mm
    y = py-2*mm
    label(c, 15*mm, y, "Repères du Top 5 le plus évalué", RED)
    vals = [("Forrest Gump",329),("Shawshank",317),("Pulp Fiction",307),("Silence of the Lambs",279),("The Matrix",278)]
    by = y-9*mm
    for name, val in vals:
        draw_bar(c, 15*mm, by, 180*mm, name, val, 329, f"{val} notes", CYAN if val < 329 else RED)
        by -= 9*mm
    c.showPage()


def page_front(c):
    y = page_bg(c, 8, "Les données prennent une forme éditoriale", "iv) Résultats - interface")
    y = p(c, 15*mm, y, 180*mm,
          "L'interface reprend les codes d'une cinémathèque: papier crème, bleu nuit, rouge d'affiche et détails cyan. La page d'accueil donne immédiatement les volumes du jeu, puis conduit vers les trois analyses sans exposer la complexité des pipelines.", BODY)
    img = ROOT / "tmp" / "front-mag-movies.png"
    if img.exists():
        c.setFillColor(NAVY); c.roundRect(15*mm, y-105*mm, 180*mm, 101*mm, 2.5*mm, fill=1, stroke=0)
        c.drawImage(ImageReader(str(img)), 18*mm, y-102*mm, 174*mm, 96*mm, preserveAspectRatio=True, anchor='c', mask="auto")
    y -= 113*mm
    p(c, 15*mm, y, 180*mm, "<font color='#657080'>Capture du front en fonctionnement, page d'accueil MAG Movies. Les chiffres 9 742 films, 100 836 notes et 610 cinéphiles y sont visibles avant toute exploration.</font>", CAPTION)
    y -= 13*mm
    # feature cards
    cards = [
        ("PALMARÈS", "Un classement lisible des films les plus évalués."),
        ("MES GENRES", "Un identifiant de 1 à 610 révèle un profil de goûts."),
        ("PAR GENRE", "Une sélection filtrée avec vingt avis minimum."),
    ]
    for i, (t, tx) in enumerate(cards):
        x = 15*mm+i*61*mm
        c.setFillColor(NAVY); c.roundRect(x, y-31*mm, 57*mm, 30*mm, 2*mm, fill=1, stroke=0)
        c.setFillColor([RED,CYAN,GOLD][i]); c.rect(x, y-3*mm, 57*mm, 2*mm, fill=1, stroke=0)
        c.setFillColor(CREAM); c.setFont("Arial-Bold", 7); c.drawString(x+5*mm, y-11*mm, t)
        p(c, x+5*mm, y-15*mm, 47*mm, f"<font color='#AAB2BD'>{tx}</font>", BODY_SMALL)
    y -= 39*mm
    p(c, 15*mm, y, 180*mm,
      "Le front gère aussi les états de chargement, les erreurs de serveur, un menu responsive et une préférence de mouvement réduit. Sa limite actuelle est fonctionnelle: les routes d'écriture existent dans l'API, mais l'interface est centrée sur la consultation analytique.", BODY)
    c.showPage()


def page_conclusion(c):
    y = page_bg(c, 9, "Ce que MAG Movies livre, et ce qui reste ouvert", "v) Conclusion")
    y = p(c, 15*mm, y, 180*mm,
          "MAG Movies livre une chaîne complète et reproductible: import de deux CSV, modélisation documentaire, contrôles de qualité, index mesurés, API FastAPI, base MongoDB authentifiée et interface éditoriale. Les trois questions métier sont visibles dans le produit et reliées à des résultats vérifiables.", BODY)
    y -= 4*mm
    c.setFillColor(NAVY); c.roundRect(15*mm, y-51*mm, 86*mm, 47*mm, 2.5*mm, fill=1, stroke=0)
    label(c, 21*mm, y-12*mm, "Ce qui manque encore", RED)
    p(c, 21*mm, y-17*mm, 74*mm,
      "<font color='#F5EEDB'>Le temps d'import n'a pas été capturé. Les écritures ne sont pas protégées par un compte utilisateur. Aucun test automatisé ni cache applicatif n'apparaît dans le dépôt. Les tags MovieLens ne sont pas exploités, et le projet ne prétend pas mesurer les goûts du public général.</font>", BODY_WHITE)
    c.setFillColor(colors.Color(1,1,1,alpha=.48)); c.roundRect(109*mm, y-51*mm, 86*mm, 47*mm, 2.5*mm, fill=1, stroke=0)
    label(c, 115*mm, y-12*mm, "Si nous repartions de zéro", CYAN)
    p(c, 115*mm, y-17*mm, 74*mm,
      "Nous instrumenterions l'import dès la première exécution, versionnerions les scripts de qualité avec leurs sorties, ajouterions des tests d'API, puis séparerions clairement les permissions de lecture publique et d'administration.", BODY)
    y -= 61*mm
    y = p(c, 15*mm, y, 180*mm, "<b>À 10 millions de documents</b>", H2)
    y = p(c, 15*mm, y, 180*mm,
          "La première étape ne serait pas forcément le sharding: 10 millions de petites notes restent gérables sur un replica set bien dimensionné avec index et mémoire adaptés. Si la charge d'écriture et la distribution l'imposaient, une clé shardée hachée sur <font name='Courier'>userId</font> répartirait les utilisateurs et garderait la requête de profil ciblée lorsqu'un userId précis est fourni. Les agrégations globales des films les plus notés resteraient, elles, des opérations diffusées sur plusieurs shards avant fusion.", BODY)
    y -= 4*mm
    rows = [
        ["Requête", "Avec shard key hashed userId", "Conséquence"],
        ["Profil d'un utilisateur", "Targeted", "Un seul shard si userId est présent."],
        ["Films les plus évalués", "Broadcast", "Agrégation locale puis fusion globale."],
        ["Top par genre", "Broadcast", "Le regroupement par movieId traverse les shards."],
    ]
    y = table(c, 15*mm, y, [54*mm, 57*mm, 69*mm], rows)
    y -= 8*mm
    y = p(c, 15*mm, y, 180*mm, "<b>La limite la plus importante</b>", H2)
    p(c, 15*mm, y, 180*mm,
      "MovieLens est un échantillon volontaire de 610 utilisateurs, pas un sondage représentatif de la population. Il permet de décrire ce qui se passe dans ce jeu, pas de conclure que Forrest Gump est universellement le film le plus populaire ni que les préférences observées se généralisent à tous les cinéphiles.", BODY)
    c.showPage()


def page_appendix(c):
    y = page_bg(c, 10, "Repères techniques et sources", "Annexes")
    y = p(c, 15*mm, y, 87*mm, "<b>Commandes d'import</b>", H2)
    y1 = p(c, 15*mm, y, 87*mm,
           "1. Copier <i>movies.csv</i> et <i>ratings.csv</i> dans le conteneur.<br/>2. Exécuter <font name='Courier'>mongoimport</font> avec <i>--type csv --headerline --drop</i>.<br/>3. Transformer <i>genres</i> avec <font name='Courier'>$split</font>.<br/>4. Vérifier 9 742 films, 100 836 notes et 610 utilisateurs.<br/>5. Créer les index <font name='Courier'>movies.movieId</font> unique et <font name='Courier'>ratings.userId</font>.", BODY)
    y2 = p(c, 108*mm, H-45*mm, 87*mm, "<b>Répartition du binôme</b>", H2)
    y2 = p(c, 108*mm, y2, 87*mm,
           "Maxime Danino a posé le socle Docker, MongoDB et FastAPI, documenté le modèle et l'import, puis développé les routes REST et les agrégations.<br/><br/>Gurvan Godin a construit la structure et l'identité de l'interface MAG Movies. La répartition est confirmée par l'historique Git du 28 août 2026.", BODY)
    y = min(y1, y2)-9*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Liste complète des routes</b>", H2)
    rows = [
        ["Méthode", "Route", "Résultat"],
        ["GET", "/health", "État de la connexion MongoDB"],
        ["GET / POST", "/movies", "Lister ou créer un film"],
        ["GET / PUT / DELETE", "/movies/{movieId}", "Lire, modifier ou supprimer un film"],
        ["GET", "/agg/most-rated", "Dix films ayant reçu le plus de notes"],
        ["GET", "/agg/users/{userId}/favorite-genres", "Moyenne et volume par genre pour un utilisateur"],
        ["GET", "/agg/top-by-genre/{genre}", "Dix films d'un genre, avec vingt notes minimum"],
    ]
    y = table(c, 15*mm, y, [33*mm, 76*mm, 71*mm], rows)
    y -= 8*mm
    y = p(c, 15*mm, y, 180*mm, "<b>Sources et traçabilité</b>", H2)
    sources = [
        "GroupLens, MovieLens Latest Small: https://files.grouplens.org/datasets/movielens/ml-latest-small.zip",
        "Documentation MongoDB: https://www.mongodb.com/docs/",
        "Documentation FastAPI: https://fastapi.tiangolo.com/",
        "Dépôt du projet: https://github.com/GurvanDude/Projet-Final-NoSQL",
    ]
    for s in sources:
        y = p(c, 20*mm, y, 172*mm, "<font color='#008DB5'>"+s+"</font>", BODY_SMALL)-1.5*mm
    y -= 4*mm
    c.setFillColor(NAVY); c.roundRect(15*mm, y-26*mm, 180*mm, 23*mm, 2.5*mm, fill=1, stroke=0)
    p(c, 21*mm, y-9*mm, 168*mm,
      "<font color='#F5EEDB'><b>En bref.</b> Un modèle simple, des contrôles explicites, un index qui fait passer 100 836 documents examinés à 232, et une interface qui transforme ces choix techniques en trois lectures accessibles.</font>", BODY_WHITE)
    c.showPage()


def build():
    c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
    c.setTitle("MAG Movies - Rapport technique NoSQL")
    c.setAuthor("Gurvan Godin, Maxime Danino")
    c.setSubject("Projet final NoSQL MovieLens, IPSSI MIA4")
    cover(c)
    page_problem(c)
    page_quality(c)
    page_model(c)
    page_import_index(c)
    page_arch(c)
    page_results(c)
    page_front(c)
    page_conclusion(c)
    page_appendix(c)
    c.save()
    print(OUT)


if __name__ == "__main__":
    build()

import json, csv, html, os
BASE = "https://frscrape.github.io"
OUT = "out"
os.makedirs(OUT + "/echantillons", exist_ok=True)
E = html.escape
LICENCE = "https://www.etalab.gouv.fr/licence-ouverte-open-licence/"

def eur(n):
    return "—" if n in (None, "") else f"{n:,}".replace(",", " ") + " €"

def dfr(d):
    y, m, j = d.split("-"); return f"{j}/{m}/{y}"

# (fichier, titre court, description courte, groupe)
PAGES = [
    ("liste-ehpad-paris.html", "Liste des EHPAD à Paris", "Adresse, téléphone, SIRET, gestionnaire et secteur.", "Santé"),
    ("liste-pharmacies-rhone.html", "Pharmacies du Rhône", "Adresse, téléphone, SIRET et coordonnées GPS.", "Santé"),
    ("cliniques-bouches-du-rhone.html", "Cliniques des Bouches-du-Rhône", "Spécialité, téléphone, gestionnaire et secteur.", "Santé"),
    ("prix-controle-technique-paris.html", "Contrôle technique pas cher à Paris", "Les prix centre par centre en petite couronne.", "Automobile et transport"),
    ("prix-controle-technique-lyon.html", "Prix du contrôle technique à Lyon", "Essence, diesel, électrique et contre-visite.", "Automobile et transport"),
    ("transporteurs-routiers-nord.html", "Transporteurs routiers du Nord", "Licences, effectif et chiffre d'affaires.", "Automobile et transport"),
    ("restaurants-paris-hygiene.html", "Restaurants de Paris et hygiène", "Note Alim'confiance, SIRET et chiffre d'affaires.", "Restauration et tourisme"),
    ("boulangeries-lyon-hygiene.html", "Boulangeries de Lyon et hygiène", "Note Alim'confiance, date du contrôle et SIRET.", "Restauration et tourisme"),
    ("hotels-5-etoiles-paris.html", "Hôtels 5 étoiles à Paris", "Chambres, site web, SIRET et chiffre d'affaires.", "Restauration et tourisme"),
]

def layout(path, title, desc, body, jsonld=None):
    nav = '<a href="./#listes">Toutes les listes</a>'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    canon = BASE + "/" + ("" if path == "index.html" else path)
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="JQf61wqbmLIE8-93AenebYtv_8hljEU1DEepBqoC81g" />
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="fr_FR">
<link rel="stylesheet" href="style.css">
{ld}
</head>
<body>
<header><div class="wrap"><a class="brand" href="./">frscrape · listes d'établissements</a><nav>{nav}</nav></div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p>Listes construites uniquement à partir de données publiques ouvertes, publiées sous <a href="{LICENCE}">Licence Ouverte 2.0</a>. Aucune donnée personnelle : les entrepreneurs individuels et les entreprises qui ont refusé la réutilisation commerciale de leurs données Sirene sont exclus.</p>
<p>Les outils sont hébergés sur Apify, une plateforme d'automatisation : <a href="https://apify.com/frscrape">voir tous les outils frscrape</a>.</p>
</div></footer>
</body>
</html>
"""

def table(headers, rows, numcols=()):
    th = "".join(f'<th{" class=num" if i in numcols else ""}>{E(h)}</th>' for i, h in enumerate(headers))
    trs = ""
    for r in rows:
        trs += "<tr>" + "".join(f'<td{" class=num" if i in numcols else ""}>{E(str(c))}</td>' for i, c in enumerate(r)) + "</tr>\n"
    return f'<div class="table-box"><table><thead><tr>{th}</tr></thead><tbody>\n{trs}</tbody></table></div>'

def write_csv(name, headers, rows):
    with open(f"{OUT}/echantillons/{name}", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(headers); w.writerows(rows)

def dataset_ld(name, desc, csvname, place, source):
    return {"@context": "https://schema.org", "@type": "Dataset", "name": name, "description": desc,
            "license": LICENCE, "isAccessibleForFree": True, "inLanguage": "fr",
            "spatialCoverage": {"@type": "Place", "name": place},
            "creator": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
            "isBasedOn": source,
            "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv",
                              "contentUrl": f"{BASE}/echantillons/{csvname}"}]}

# (fichier, titre) des guides et articles
GUIDES = [
    ("compteur-entreprises-secteur-departement.html", "Outil gratuit : combien d'entreprises dans mon secteur et mon département ?"),
    ("alternative-pappers-gratuite.html", "Alternative gratuite à Pappers : les sources officielles des données d'entreprises"),
    ("liste-entreprises-secteur-chiffre-affaires.html", "Liste d'entreprises par secteur et département, filtrée par chiffre d'affaires"),
    ("trouver-siren-liste-entreprises-excel.html", "Trouver le SIREN d'une liste d'entreprises à partir de leur nom (Excel)"),
    ("alim-confiance-liste-restaurants-hygiene.html", "Alim'confiance : obtenir la liste des restaurants contrôlés et leur note d'hygiène"),
    ("chiffre-affaires-entreprise-gratuit.html", "Connaître le chiffre d'affaires d'une entreprise gratuitement (et de toute une liste)"),
    ("prix-controle-technique-par-departement.html", "Prix du contrôle technique en 2026, département par département"),
    ("guide-liste-ehpad-departement.html", "Comment obtenir la liste des EHPAD d'un département (gratuit et légal)"),
]

def related(path):
    return "".join(f'<li><a href="{p}">{E(t)}</a> : {E(d)}</li>' for p, t, d, g in PAGES if p != path) + "".join(f'<li><a href="{p}">Guide : {E(t)}</a></li>' for p, t in GUIDES if p != path)

# Liens vers les annonces « liste sur mesure » (ComeUp, Fiverr).
# Laisser vide tant que les annonces ne sont pas publiées : le bloc n'apparaît pas.
OFFRES_SUR_MESURE = [
    ("Demander un devis sur Malt", "https://www.malt.fr/profile/thomasfages"),
    # ("Commander sur ComeUp", "https://comeup.com/fr/service/..."),
    # ("Order on Fiverr", "https://www.fiverr.com/frscrape/..."),
]

def commander_html():
    if not OFFRES_SUR_MESURE:
        return ""
    btns = "".join(f'<a class="btn ghost" href="{E(u)}" rel="nofollow">{E(l)}</a>' for l, u in OFFRES_SUR_MESURE)
    return f"""<div class="cta">
<h2>Pas le temps ? Commandez la liste toute faite</h2>
<p>Dites-nous ce que vous cherchez (secteur, zone, taille d'entreprise) et nous vous livrons le fichier Excel prêt à l'emploi, à partir de 15 € pour 250 lignes, en 48 h. Même règles que ci-dessus : sources officielles, aucune donnée personnelle, entreprises opposées à la prospection exclues.</p>
{btns}
</div>
"""

def page(path, title, desc, h1, lead, facts, tbl_html, csvname, sample_note, actor_url, task_url, task_label,
         price_line, full_fields, faq, sources_html, jsonld):
    facts_html = "".join(f'<div class="fact"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in facts)
    faq_html = "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in faq)
    fields_html = "".join(f"<li>{E(x)}</li>" for x in full_fields)
    body = f"""
<h1>{E(h1)}</h1>
<p class="lead">{lead}</p>
<div class="facts">{facts_html}</div>
<h2>Échantillon gratuit : 20 lignes</h2>
<p class="note">{sample_note}</p>
{tbl_html}
<p><a class="btn ghost" href="echantillons/{csvname}" download>Télécharger ces 20 lignes (CSV, Excel)</a></p>
<div class="cta">
<h2>Obtenir la liste complète</h2>
<p>La liste complète se génère en quelques minutes avec l'outil en ligne frscrape, pour la zone de votre choix. {price_line}</p>
<a class="btn" href="{task_url}">{E(task_label)}</a>
<a class="btn ghost" href="{actor_url}">Choisir une autre zone</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français. Un compte gratuit suffit pour essayer.</p>
</div>
{commander_html()}<h2>Ce que contient la liste complète</h2>
<ul>{fields_html}</ul>
<h2>Comment ça marche</h2>
<ol>
<li>Ouvrez l'outil et cliquez sur <b>Try for free</b> (création d'un compte Apify gratuit).</li>
<li>Choisissez les départements et les options, ou gardez le réglage proposé.</li>
<li>Cliquez sur <b>Start</b>, puis téléchargez le résultat en Excel, CSV ou JSON.</li>
</ol>
<h2>Questions fréquentes</h2>
{faq_html}
<h2>Sources</h2>
<p>{sources_html}</p>
<h2>Autres listes avec échantillon gratuit</h2>
<ul>{related(path)}</ul>
"""
    open(f"{OUT}/{path}", "w", encoding="utf-8").write(layout(path, title, desc, body, jsonld))

# ---------- EHPAD ----------
eh = json.load(open("data/ehpad.json"))
h = ["Établissement", "Adresse", "Code postal", "Arrondissement", "Téléphone", "SIRET", "Gestionnaire", "Secteur", "Effectif du gestionnaire"]
rows = [[c if c != "" else "—" for c in r] for r in eh]
write_csv("ehpad-paris-20-lignes.csv", h, eh)
d = "Liste des EHPAD de Paris avec adresse, téléphone, SIRET, gestionnaire, secteur (public, privé commercial ou associatif) et effectif. Échantillon gratuit de 20 lignes, données officielles FINESS et Sirene."
page("liste-ehpad-paris.html",
     "Liste des EHPAD à Paris : adresse, téléphone, SIRET et gestionnaire",
     d, "Liste des EHPAD à Paris, avec téléphone, SIRET et gestionnaire",
     "Les EHPAD (maisons de retraite médicalisées) de Paris, avec leur adresse, leur téléphone, le groupe ou l'association qui les gère, le secteur et la taille du gestionnaire. Utile pour prospecter les établissements, préparer une tournée commerciale ou une étude de marché.",
     [("59 EHPAD", "à Paris dans l'extrait complet (novembre 2026)"), ("Toute la France", "même liste pour n'importe quel département"), ("2 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows), "ehpad-paris-20-lignes.csv",
     "Extrait du 28 novembre 2026. Un tiret signifie que la donnée n'est pas publique pour cet établissement.",
     "https://apify.com/frscrape/french-healthcare-establishments",
     "https://apify.com/frscrape/french-healthcare-establishments/examples/ehpad-nursing-homes-paris",
     "Générer la liste des EHPAD de Paris",
     "Le prix est de 2 $ pour 1 000 établissements (0,2 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois, soit environ 2 500 établissements.",
     ["Nom, adresse, code postal, commune et département", "Téléphone de l'établissement", "Coordonnées GPS (latitude, longitude)", "Numéro FINESS de l'établissement et de l'entité juridique", "SIREN et SIRET", "Gestionnaire, secteur (public, privé commercial, privé non lucratif), forme juridique", "Code NAF et tranche d'effectif", "Aussi : pharmacies, cliniques, laboratoires, centres de santé"],
     [("Les données sont-elles fiables ?", "Elles viennent du répertoire officiel FINESS, mis à jour chaque jour par l'Agence du numérique en santé, et de la base Sirene de l'Insee."),
      ("Est-ce légal de les utiliser pour prospecter ?", "Oui : ces données sont publiées sous Licence Ouverte 2.0, qui autorise la réutilisation, y compris commerciale, en citant la source. L'outil exclut les personnes physiques et les entreprises qui ont refusé la prospection."),
      ("Y a-t-il des e-mails ou des noms de directeurs ?", "Non. La liste ne contient aucune donnée personnelle : seulement les coordonnées des établissements."),
      ("Puis-je avoir un autre département ?", "Oui, choisissez un ou plusieurs départements dans l'outil. Le réglage « EHPAD de Paris » est un simple exemple.")],
     'Fichier FINESS (Agence du numérique en santé, ministère de la Santé) et base Sirene de l\'Insee, via l\'API Recherche d\'entreprises. Licence Ouverte 2.0.',
     dataset_ld("EHPAD à Paris (échantillon)", d, "ehpad-paris-20-lignes.csv", "Paris", "https://www.data.gouv.fr/datasets/finess-structures-1"))

# ---------- Contrôle technique ----------
ct = json.load(open("data/ct.json"))
h = ["Centre", "Code postal", "Commune", "Essence", "Diesel", "Électrique", "Contre-visite (max)", "SIRET"]
rows = [[r[0], r[1], r[2], eur(r[3]), eur(r[4]), eur(r[5]), eur(r[6]), r[7]] for r in ct]
write_csv("controle-technique-paris-20-lignes.csv", ["Centre", "Code postal", "Commune", "Prix essence (€)", "Prix diesel (€)", "Prix électrique (€)", "Contre-visite max (€)", "SIRET"], ct)
d = "Les 20 contrôles techniques les moins chers de Paris et de la petite couronne (92, 93, 94), avec le prix essence, diesel, électrique et contre-visite. Données officielles DGCCRF, échantillon gratuit."
page("prix-controle-technique-paris.html",
     "Contrôle technique pas cher à Paris et en petite couronne : prix des centres",
     d, "Contrôle technique pas cher à Paris et en petite couronne : les prix centre par centre",
     "Les centres de contrôle technique de Paris, des Hauts-de-Seine, de la Seine-Saint-Denis et du Val-de-Marne, classés du moins cher au plus cher, avec le prix pour une voiture essence, diesel ou électrique et le prix de la contre-visite. Utile pour comparer les prix, suivre la concurrence ou constituer un fichier de centres.",
     [("Dès 65 €", "le contrôle essence le moins cher de l'extrait"), ("Toute la France", "plus de 6 000 centres, dans tous les départements"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(3, 4, 5, 6)), "controle-technique-paris-20-lignes.csv",
     "Extrait du 3 décembre 2026, voitures particulières, tri par prix essence croissant. Les prix sont ceux déclarés par les centres.",
     "https://apify.com/frscrape/french-vehicle-inspection-centres",
     "https://apify.com/frscrape/french-vehicle-inspection-centres/examples/cheapest-controle-technique-centres-in-paris",
     "Générer la liste de Paris et de la petite couronne",
     "Le prix est de 3 $ pour 1 000 centres (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois.",
     ["Nom, adresse, code postal, commune et département", "Prix du contrôle : essence, diesel, électrique, hybride, gaz, et moto quand le centre le propose", "Prix minimum et maximum de la contre-visite", "Réseau (Autosur, Dekra, Sécuritest…) quand il est reconnu", "Téléphone, site web et coordonnées GPS", "SIREN, SIRET, effectif, chiffre d'affaires et résultat net de l'entreprise"],
     [("D'où viennent les prix ?", "De la base publique « Prix des contrôles techniques » de la DGCCRF, où chaque centre doit déclarer ses tarifs. Elle est mise à jour chaque jour."),
      ("Les prix sont-ils garantis ?", "Ce sont les prix déclarés par les centres à la date de l'extrait. Vérifiez auprès du centre avant de prendre rendez-vous."),
      ("Puis-je avoir une autre ville ?", "Oui, choisissez un ou plusieurs départements dans l'outil. Il existe aussi des réglages prêts pour Lyon, Marseille et les centres moto d'Île-de-France."),
      ("Y a-t-il des données personnelles ?", "Non. Les entrepreneurs individuels sont exclus, ainsi que les entreprises qui ont refusé la réutilisation de leurs données.")],
     'Base « Prix des contrôles techniques » (DGCCRF, ministère de l\'Économie), via data.economie.gouv.fr, et base Sirene de l\'Insee, via l\'API Recherche d\'entreprises. Licence Ouverte 2.0.',
     dataset_ld("Prix des contrôles techniques à Paris et en petite couronne (échantillon)", d, "controle-technique-paris-20-lignes.csv", "Paris et petite couronne", "https://www.data.gouv.fr/datasets/prix-des-controles-techniques"))

# ---------- Restaurants ----------
rs = json.load(open("data/resto.json"))
h = ["Établissement", "Adresse", "Code postal", "Niveau d'hygiène", "Date du contrôle", "SIRET", "Effectif", "Chiffre d'affaires"]
rows = [[r[0], r[1], r[2], "Très satisfaisant", dfr(r[3]), r[4], r[5], eur(r[6])] for r in rs]
write_csv("restaurants-paris-hygiene-20-lignes.csv", ["Établissement", "Adresse", "Code postal", "Niveau d'hygiène", "Date du contrôle", "SIRET", "Effectif", "Chiffre d'affaires (€)"], [[r[0], r[1], r[2], "Très satisfaisant", r[3], r[4], r[5], r[6] if r[6] is not None else ""] for r in rs])
d = "Restaurants de Paris notés « Très satisfaisant » au contrôle d'hygiène Alim'confiance, avec adresse, date du contrôle, SIRET, effectif et chiffre d'affaires. Échantillon gratuit de 20 lignes."
page("restaurants-paris-hygiene.html",
     "Restaurants à Paris et note d'hygiène Alim'confiance : liste avec SIRET",
     d, "Restaurants de Paris et leur note d'hygiène Alim'confiance",
     "Les restaurants de Paris contrôlés par les services de l'État, avec leur niveau d'hygiène (de « Très satisfaisant » à « À corriger de manière urgente »), la date du dernier contrôle, le SIRET, l'effectif et le chiffre d'affaires. Utile pour les fournisseurs de la restauration, les agences et les études de marché.",
     [("4 niveaux d'hygiène", "filtrez par note pour cibler vos prospects"), ("Toute la France", "restaurants, boulangeries, boucheries, traiteurs…"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(7,)), "restaurants-paris-hygiene-20-lignes.csv",
     "Extrait du 2 décembre 2026, restaurants de Paris notés « Très satisfaisant ». Un tiret signifie que le chiffre d'affaires n'est pas publié.",
     "https://apify.com/frscrape/french-restaurants",
     "https://apify.com/frscrape/french-restaurants/examples/restaurants-in-paris-with-a-very-good-hygiene-rating",
     "Générer la liste des restaurants de Paris",
     "Le prix est de 3 $ pour 1 000 établissements (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois, soit environ 1 600 établissements.",
     ["Nom, adresse, code postal, commune et département", "Niveau d'hygiène et date du dernier contrôle", "Type d'activité (restaurant, boulangerie, boucherie, traiteur…)", "Coordonnées GPS", "Raison sociale, SIREN, SIRET, forme juridique et code NAF", "Effectif, chiffre d'affaires et résultat net quand ils sont publiés"],
     [("Qu'est-ce qu'Alim'confiance ?", "C'est la publication officielle des résultats des contrôles d'hygiène dans les restaurants et commerces alimentaires, par le ministère de l'Agriculture."),
      ("Puis-je cibler les restaurants mal notés ?", "Oui, l'outil filtre par niveau d'hygiène. C'est utile par exemple pour un prestataire de nettoyage ou de formation à l'hygiène."),
      ("Y a-t-il des données personnelles ?", "Non. Les entrepreneurs individuels sont exclus, ainsi que les entreprises qui ont refusé la réutilisation de leurs données."),
      ("Puis-je avoir une autre ville ?", "Oui, choisissez un ou plusieurs départements dans l'outil. Il existe aussi des réglages prêts pour Lyon, les Bouches-du-Rhône et la Gironde.")],
     'Résultats des contrôles sanitaires Alim\'confiance (ministère de l\'Agriculture) et base Sirene de l\'Insee, via l\'API Recherche d\'entreprises. Licence Ouverte 2.0.',
     dataset_ld("Restaurants de Paris et note d'hygiène (échantillon)", d, "restaurants-paris-hygiene-20-lignes.csv", "Paris", "https://dgal.opendatasoft.com/explore/dataset/export_alimconfiance/"))

def tel(t):
    return " ".join(t[i:i+2] for i in range(0, len(t), 2)) if t else "—"

NOPERSO = ("Y a-t-il des données personnelles ?", "Non. Les entrepreneurs individuels sont exclus, ainsi que les entreprises qui ont refusé la réutilisation commerciale de leurs données Sirene.")
LEGAL = ("Est-ce légal de les utiliser pour prospecter ?", "Oui : ces données sont publiées sous Licence Ouverte 2.0, qui autorise la réutilisation, y compris commerciale, en citant la source.")
SIRENE = "base Sirene de l'Insee, via l'API Recherche d'entreprises"

# ---------- Pharmacies Rhône ----------
ph = json.load(open("data/pharmacies.json"))
h = ["Pharmacie", "Adresse", "Code postal", "Commune", "Téléphone", "SIRET", "Latitude", "Longitude", "Effectif"]
rows = [[r[0], r[1], r[2], r[3], tel(r[4]), r[5], r[6], r[7], r[8]] for r in ph]
write_csv("pharmacies-rhone-20-lignes.csv", h, ph)
d = "Liste des pharmacies du Rhône (69) avec adresse, téléphone, SIRET, coordonnées GPS et effectif. Échantillon gratuit de 20 lignes, données officielles FINESS et Sirene."
page("liste-pharmacies-rhone.html",
     "Liste des pharmacies du Rhône (69) : adresse, téléphone, SIRET et GPS",
     d, "Liste des pharmacies du Rhône, avec téléphone, SIRET et coordonnées GPS",
     "Les pharmacies d'officine du Rhône, avec leur adresse, leur téléphone, leur SIRET, leur position GPS et la taille de l'entreprise. Utile pour les laboratoires, grossistes et prestataires qui démarchent les officines, ou pour placer les pharmacies sur une carte.",
     [("Coordonnées GPS", "pour chaque pharmacie, prêtes pour une carte"), ("Toute la France", "même liste pour n'importe quel département"), ("2 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(6, 7)), "pharmacies-rhone-20-lignes.csv",
     "Extrait du 28 novembre 2026, par ordre alphabétique de commune.",
     "https://apify.com/frscrape/french-healthcare-establishments",
     "https://apify.com/frscrape/french-healthcare-establishments/examples/pharmacies-rhone-siret-gps",
     "Générer la liste des pharmacies du Rhône",
     "Le prix est de 2 $ pour 1 000 établissements (0,2 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois, soit environ 2 500 établissements.",
     ["Nom, adresse, code postal, commune et département", "Téléphone de la pharmacie", "Coordonnées GPS (latitude, longitude)", "Numéro FINESS", "SIREN, SIRET, forme juridique, code NAF et tranche d'effectif", "Aussi : EHPAD, cliniques, laboratoires, centres de santé"],
     [("Pourquoi certaines pharmacies manquent ?", "Les pharmacies tenues par un pharmacien en nom propre (entreprise individuelle) sont exclues, car ce sont des données personnelles. Les pharmacies en société (SELARL, SELAS…) sont incluses."),
      LEGAL, NOPERSO,
      ("Puis-je avoir un autre département ?", "Oui, choisissez un ou plusieurs départements dans l'outil.")],
     f"Fichier FINESS (Agence du numérique en santé, ministère de la Santé) et {SIRENE}. Licence Ouverte 2.0.",
     dataset_ld("Pharmacies du Rhône (échantillon)", d, "pharmacies-rhone-20-lignes.csv", "Rhône", "https://www.data.gouv.fr/datasets/finess-structures-1"))

# ---------- Cliniques 13 ----------
cl = json.load(open("data/cliniques.json"))
h = ["Établissement", "Spécialité", "Code postal", "Commune", "Téléphone", "SIRET", "Gestionnaire", "Secteur"]
rows = [[r[0], r[1], r[2], r[3], tel(r[4]), r[5], r[6], r[7]] for r in cl]
write_csv("cliniques-bouches-du-rhone-20-lignes.csv", h, cl)
d = "Liste des cliniques et hôpitaux des Bouches-du-Rhône (13) avec spécialité, téléphone, SIRET, gestionnaire et secteur. Échantillon gratuit de 20 lignes, données officielles FINESS."
page("cliniques-bouches-du-rhone.html",
     "Cliniques et hôpitaux des Bouches-du-Rhône (13) : liste avec téléphone et SIRET",
     d, "Cliniques et hôpitaux des Bouches-du-Rhône, avec téléphone et gestionnaire",
     "Les cliniques et hôpitaux de Marseille, Aix-en-Provence et de tout le département, avec leur spécialité, leur téléphone, leur SIRET, la société ou l'association qui les gère et le secteur (public, privé commercial ou non lucratif). Utile pour les fournisseurs médicaux, les recruteurs et les études de marché.",
     [("Public et privé", "hôpitaux, cliniques, soins de suite, psychiatrie"), ("Toute la France", "même liste pour n'importe quel département"), ("2 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows), "cliniques-bouches-du-rhone-20-lignes.csv",
     "Extrait du 28 novembre 2026.",
     "https://apify.com/frscrape/french-healthcare-establishments",
     "https://apify.com/frscrape/french-healthcare-establishments/examples/clinics-hospitals-bouches-du-rhone",
     "Générer la liste des Bouches-du-Rhône",
     "Le prix est de 2 $ pour 1 000 établissements (0,2 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois.",
     ["Nom, adresse, code postal, commune et département", "Catégorie FINESS (spécialité de l'établissement)", "Téléphone et coordonnées GPS", "Numéro FINESS de l'établissement et de l'entité juridique", "Gestionnaire, secteur, forme juridique", "SIREN, SIRET, code NAF et tranche d'effectif"],
     [("D'où viennent les données ?", "Du répertoire officiel FINESS, mis à jour chaque jour par l'Agence du numérique en santé, complété par la base Sirene de l'Insee."),
      LEGAL, NOPERSO,
      ("Puis-je avoir un autre département ?", "Oui, choisissez un ou plusieurs départements dans l'outil.")],
     f"Fichier FINESS (Agence du numérique en santé, ministère de la Santé) et {SIRENE}. Licence Ouverte 2.0.",
     dataset_ld("Cliniques et hôpitaux des Bouches-du-Rhône (échantillon)", d, "cliniques-bouches-du-rhone-20-lignes.csv", "Bouches-du-Rhône", "https://www.data.gouv.fr/datasets/finess-structures-1"))

# ---------- Contrôle technique Lyon ----------
ctl = json.load(open("data/ct-lyon.json"))
h = ["Centre", "Code postal", "Commune", "Essence", "Diesel", "Électrique", "Contre-visite (max)", "SIRET"]
rows = [[r[0], r[1], r[2], eur(r[3]), eur(r[4]), eur(r[5]), eur(r[6]), r[7]] for r in ctl]
write_csv("controle-technique-lyon-20-lignes.csv", ["Centre", "Code postal", "Commune", "Prix essence (€)", "Prix diesel (€)", "Prix électrique (€)", "Contre-visite max (€)", "SIRET"], ctl)
d = "Prix du contrôle technique à Lyon et dans le Rhône, centre par centre : essence, diesel, électrique et contre-visite. Données officielles DGCCRF, échantillon gratuit de 20 centres."
page("prix-controle-technique-lyon.html",
     "Prix du contrôle technique à Lyon et dans le Rhône : tous les centres",
     d, "Prix du contrôle technique à Lyon et dans le Rhône, centre par centre",
     "Les centres de contrôle technique de Lyon, Villeurbanne et du Rhône, avec le prix pour une voiture essence, diesel ou électrique et le prix de la contre-visite. Dans cet extrait, le contrôle essence va de 69 € à 95 € selon le centre.",
     [("De 69 € à 95 €", "écart de prix dans l'extrait"), ("Toute la France", "plus de 6 000 centres, dans tous les départements"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(3, 4, 5, 6)), "controle-technique-lyon-20-lignes.csv",
     "Extrait du 3 décembre 2026, voitures particulières. Les prix sont ceux déclarés par les centres.",
     "https://apify.com/frscrape/french-vehicle-inspection-centres",
     "https://apify.com/frscrape/french-vehicle-inspection-centres/examples/controle-technique-centres-in-lyon-and-the-rhone-with-prices",
     "Générer la liste de Lyon et du Rhône",
     "Le prix est de 3 $ pour 1 000 centres (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois.",
     ["Nom, adresse, code postal, commune et département", "Prix du contrôle : essence, diesel, électrique, hybride, gaz, et moto quand le centre le propose", "Prix minimum et maximum de la contre-visite", "Réseau (Autosur, Dekra, Sécuritest…) quand il est reconnu", "Téléphone, site web et coordonnées GPS", "SIREN, SIRET, effectif, chiffre d'affaires et résultat net de l'entreprise"],
     [("D'où viennent les prix ?", "De la base publique « Prix des contrôles techniques » de la DGCCRF, où chaque centre doit déclarer ses tarifs. Elle est mise à jour chaque jour."),
      ("Puis-je trier par prix ?", "Oui, l'outil peut trier les centres du moins cher au plus cher et filtrer sous un prix maximum."),
      NOPERSO],
     "Base « Prix des contrôles techniques » (DGCCRF, ministère de l'Économie), via data.economie.gouv.fr, et " + SIRENE + ". Licence Ouverte 2.0.",
     dataset_ld("Prix des contrôles techniques à Lyon et dans le Rhône (échantillon)", d, "controle-technique-lyon-20-lignes.csv", "Rhône", "https://www.data.gouv.fr/datasets/prix-des-controles-techniques"))

# ---------- Transporteurs Nord ----------
tr = json.load(open("data/transport.json"))
h = ["Entreprise", "Commune", "Code postal", "SIRET du siège", "Licences intérieures", "Licences communautaires", "Effectif", "Chiffre d'affaires", "Année des comptes"]
rows = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], eur(r[7]), r[8] or "—"] for r in tr]
write_csv("transporteurs-nord-20-lignes.csv", ["Entreprise", "Commune", "Code postal", "SIRET du siège", "Licences intérieures", "Licences communautaires", "Effectif", "Chiffre d'affaires (€)", "Année des comptes"], [[c if c is not None else "" for c in r] for r in tr])
d = "Liste des transporteurs routiers de marchandises du Nord (59), classés par nombre de licences, avec SIRET, effectif et chiffre d'affaires. Échantillon gratuit de 20 lignes, registre officiel des transporteurs."
page("transporteurs-routiers-nord.html",
     "Transporteurs routiers du Nord (59) : liste avec licences, SIRET et chiffre d'affaires",
     d, "Transporteurs routiers du Nord, classés par taille de flotte",
     "Les entreprises de transport routier de marchandises du Nord, classées par nombre de licences (une licence correspond à un véhicule), avec leur SIRET, leur effectif et leur chiffre d'affaires. Utile pour les vendeurs de camions, de pneus, de carburant, d'assurance ou de logiciels de transport.",
     [("Taille de flotte", "nombre de licences par entreprise"), ("Toute la France", "marchandises, voyageurs et commissionnaires"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(4, 5, 7)), "transporteurs-nord-20-lignes.csv",
     "Extrait du 30 novembre 2026, transport de marchandises, tri par nombre total de licences. Un tiret signifie que les comptes ne sont pas publiés.",
     "https://apify.com/frscrape/french-road-transport-companies",
     "https://apify.com/frscrape/french-road-transport-companies/examples/trucking-companies-nord-59-fleet-size",
     "Générer la liste du Nord",
     "Le prix est de 3 $ pour 1 000 entreprises (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois.",
     ["Raison sociale, SIREN, SIRET du siège, commune et département", "Registre : marchandises, voyageurs (autocars) ou commissionnaires de transport", "Licences intérieures et communautaires, date de fin de validité", "Nombre d'établissements, forme juridique, code NAF", "Effectif, chiffre d'affaires et résultat net quand ils sont publiés"],
     [("Que veut dire « licence » ?", "Chaque véhicule d'un transporteur doit avoir une copie de licence. Le nombre de licences donne donc une bonne idée de la taille de la flotte. Les licences communautaires permettent de rouler dans toute l'Union européenne."),
      ("D'où viennent les données ?", "Du registre électronique national des entreprises de transport par route, publié par le ministère de la Transition écologique, complété par la base Sirene de l'Insee."),
      NOPERSO],
     'Registre des entreprises de transport par route (ministère de la Transition écologique) et ' + SIRENE + '. Licence Ouverte 2.0.',
     dataset_ld("Transporteurs routiers du Nord (échantillon)", d, "transporteurs-nord-20-lignes.csv", "Nord", "https://www.ecologie.gouv.fr/politiques-publiques/liste-entreprises-inscrites-registre-electronique-national-entreprises"))

# ---------- Boulangeries Lyon ----------
bo = json.load(open("data/boulangeries-lyon.json"))
h = ["Établissement", "Adresse", "Code postal", "Niveau d'hygiène", "Date du contrôle", "SIRET", "Effectif"]
rows = [[r[0], r[1], r[2], r[3].replace("A améliorer", "À améliorer"), dfr(r[4]), r[5], r[6]] for r in bo]
write_csv("boulangeries-lyon-20-lignes.csv", h, bo)
d = "Boulangeries et pâtisseries de Lyon avec leur niveau d'hygiène Alim'confiance, la date du contrôle, le SIRET et l'effectif. Échantillon gratuit de 20 lignes."
page("boulangeries-lyon-hygiene.html",
     "Boulangeries de Lyon et contrôle d'hygiène Alim'confiance : liste avec SIRET",
     d, "Boulangeries de Lyon et leur note d'hygiène Alim'confiance",
     "Les boulangeries et pâtisseries de Lyon et du Rhône contrôlées par les services de l'État, avec leur niveau d'hygiène, la date du dernier contrôle, le SIRET et la taille de l'entreprise. Utile pour les meuniers, fournisseurs de matériel et d'emballages, ou les formations à l'hygiène.",
     [("4 niveaux d'hygiène", "de « Très satisfaisant » à « À corriger de manière urgente »"), ("Toute la France", "boulangeries, restaurants, boucheries, traiteurs…"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows), "boulangeries-lyon-20-lignes.csv",
     "Extrait du 2 décembre 2026, Lyon 1er, 2e et 3e arrondissements.",
     "https://apify.com/frscrape/french-restaurants",
     "https://apify.com/frscrape/french-restaurants/examples/bakeries-in-lyon-and-the-rhone-with-their-hygiene-rating",
     "Générer la liste des boulangeries du Rhône",
     "Le prix est de 3 $ pour 1 000 établissements (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois, soit environ 1 600 établissements.",
     ["Nom, adresse, code postal, commune et département", "Niveau d'hygiène et date du dernier contrôle", "Type d'activité (boulangerie-pâtisserie, restaurant, boucherie, traiteur…)", "Coordonnées GPS", "Raison sociale, SIREN, SIRET, forme juridique et code NAF", "Effectif, chiffre d'affaires et résultat net quand ils sont publiés"],
     [("Qu'est-ce qu'Alim'confiance ?", "C'est la publication officielle des résultats des contrôles d'hygiène dans les restaurants et commerces alimentaires, par le ministère de l'Agriculture."),
      ("Le résultat est-il définitif ?", "Non, c'est le résultat du dernier contrôle à la date indiquée. Il reste affiché un an sur Alim'confiance."),
      NOPERSO],
     "Résultats des contrôles sanitaires Alim'confiance (ministère de l'Agriculture) et " + SIRENE + ". Licence Ouverte 2.0.",
     dataset_ld("Boulangeries de Lyon et note d'hygiène (échantillon)", d, "boulangeries-lyon-20-lignes.csv", "Lyon", "https://dgal.opendatasoft.com/explore/dataset/export_alimconfiance/"))

# ---------- Hôtels 5 étoiles Paris ----------
ho = json.load(open("data/hotels.json"))
h = ["Hôtel", "Chambres", "Adresse", "Code postal", "Classé le", "Site web", "SIRET", "Chiffre d'affaires"]
rows = [[r[0], r[1], r[2], r[3], dfr(r[4]), r[5], r[6], eur(r[7])] for r in ho]
write_csv("hotels-5-etoiles-paris-20-lignes.csv", ["Hôtel", "Chambres", "Adresse", "Code postal", "Date de classement", "Site web", "SIRET", "Chiffre d'affaires (€)"], [[c if c is not None else "" for c in r] for r in ho])
d = "Liste des hôtels 5 étoiles de Paris avec nombre de chambres, adresse, date de classement, site web, SIRET et chiffre d'affaires. Échantillon gratuit de 20 lignes, données officielles Atout France."
page("hotels-5-etoiles-paris.html",
     "Hôtels 5 étoiles à Paris : liste avec chambres, SIRET et chiffre d'affaires",
     d, "Hôtels 5 étoiles à Paris, avec nombre de chambres et chiffre d'affaires",
     "Les hôtels classés 5 étoiles à Paris, avec leur nombre de chambres, leur adresse, la date de leur classement, leur site web, leur SIRET et le chiffre d'affaires de la société qui les exploite. Utile pour les fournisseurs de l'hôtellerie de luxe, les agences événementielles et les études de marché.",
     [("Chambres et capacité", "pour chaque établissement classé"), ("Toute la France", "hôtels, campings, résidences de tourisme…"), ("3 $ / 1 000 lignes", "paiement à l'usage, sans abonnement")],
     table(h, rows, numcols=(1, 7)), "hotels-5-etoiles-paris-20-lignes.csv",
     "Extrait du 1er décembre 2026. Le chiffre d'affaires est celui de la société exploitante.",
     "https://apify.com/frscrape/french-classified-accommodations",
     "https://apify.com/frscrape/french-classified-accommodations/examples/5-star-hotels-paris",
     "Générer la liste des 5 étoiles de Paris",
     "Le prix est de 3 $ pour 1 000 établissements (0,3 centime par ligne). Le plan gratuit d'Apify inclut 5 $ d'utilisation par mois.",
     ["Nom, type (hôtel, camping, résidence de tourisme…), nombre d'étoiles et date de classement", "Chambres, emplacements ou logements, et capacité en personnes", "Adresse, code postal, commune, département et site web", "SIREN, SIRET, forme juridique, code NAF et indice de fiabilité du rapprochement", "Effectif, chiffre d'affaires et résultat net de la société exploitante"],
     [("D'où viennent les données ?", "De la liste officielle des hébergements touristiques classés publiée par Atout France sur data.gouv.fr, complétée par la base Sirene de l'Insee."),
      ("Pourquoi le SIRET est-il « rapproché » ?", "La liste d'Atout France ne donne pas toujours le SIRET. L'outil le retrouve à partir du nom et de l'adresse, et indique pour chaque ligne si le rapprochement est sûr."),
      NOPERSO],
     "Hébergements touristiques classés (Atout France), via data.gouv.fr, et " + SIRENE + ". Licence Ouverte 2.0.",
     dataset_ld("Hôtels 5 étoiles à Paris (échantillon)", d, "hotels-5-etoiles-paris-20-lignes.csv", "Paris", "https://www.data.gouv.fr/fr/datasets/hebergements-touristiques-classes-en-france/"))

# ---------- Article : guide EHPAD ----------
ART = "guide-liste-ehpad-departement.html"
art_title = "Comment obtenir la liste des EHPAD d'un département (gratuit et légal)"
art_desc = "Trois façons d'obtenir la liste des EHPAD d'un département avec adresse, téléphone et gestionnaire : l'annuaire officiel, le fichier FINESS sur data.gouv.fr, ou un outil prêt à l'emploi. Ce qui est légal pour prospecter."
cmp_rows = [
    ["Annuaire officiel pour-les-personnes-agees.gouv.fr", "Gratuit", "Fiche par fiche, sans export prévu", "Chercher quelques EHPAD près de chez soi"],
    ["Fichier FINESS sur data.gouv.fr", "Gratuit", "Fichier national à filtrer soi-même, codes à décoder", "Analyse avec un tableur ou du code"],
    ["Outil frscrape (Apify)", "2 $ pour 1 000 lignes", "Prêt en quelques minutes, déjà filtré et complété", "Prospection, fichier commercial, carte"],
]
body = f"""
<article>
<h1>{E(art_title)}</h1>
<p class="note">Guide publié le 3 décembre 2026 · frscrape</p>
<p class="lead">Vous vendez du matériel médical, des repas, des formations ou un logiciel aux maisons de retraite ? Vous préparez une étude de marché sur le grand âge ? Il vous faut d'abord une liste fiable des EHPAD de votre zone. Bonne nouvelle : ces données sont publiques. Voici trois façons de les obtenir, de la plus simple à la plus complète.</p>

<h2>Ce qu'il faut savoir avant de commencer</h2>
<p>Un EHPAD (établissement d'hébergement pour personnes âgées dépendantes) est un établissement médico-social. À ce titre, il est enregistré dans <b>FINESS</b>, le Fichier national des établissements sanitaires et sociaux, tenu par le ministère de la Santé. Chaque établissement y a un numéro, une adresse, un téléphone, une catégorie (la catégorie 500 correspond aux EHPAD) et une entité juridique, c'est-à-dire la société, l'association ou l'organisme public qui le gère.</p>
<p>FINESS est publié en open data sous Licence Ouverte 2.0 : vous pouvez le réutiliser, y compris pour un usage commercial, à condition de citer la source.</p>

<h2>Méthode 1 : l'annuaire officiel, pour quelques établissements</h2>
<p>Le portail public <a href="https://www.pour-les-personnes-agees.gouv.fr/">pour-les-personnes-agees.gouv.fr</a> permet de chercher les EHPAD autour d'une adresse, avec leurs tarifs. C'est l'outil idéal pour une famille qui cherche une place.</p>
<p>Pour un usage professionnel, il montre vite ses limites : il faut ouvrir les fiches une par une, et il n'est pas conçu pour exporter une liste vers Excel. Pour 10 établissements, ça va. Pour 300, c'est une journée de copier-coller.</p>

<h2>Méthode 2 : télécharger le fichier FINESS sur data.gouv.fr</h2>
<p>L'Agence du numérique en santé publie chaque jour le jeu de données <a href="https://www.data.gouv.fr/datasets/finess-structures-1">FINESS Structures</a> sur data.gouv.fr. Il contient tous les établissements sanitaires et sociaux de France.</p>
<ol>
<li>Téléchargez le fichier des établissements.</li>
<li>Gardez les lignes dont la catégorie vaut 500 (EHPAD).</li>
<li>Filtrez sur votre département.</li>
<li>Gardez seulement les établissements ouverts.</li>
</ol>
<p>C'est gratuit et complet, mais le fichier est volumineux, les colonnes sont codées, et il ne dit rien de l'entreprise qui gère l'EHPAD : ni son effectif, ni son activité dans la base Sirene. Pour cela, il faut croiser avec la base Sirene de l'Insee, par exemple avec l'<a href="https://recherche-entreprises.api.gouv.fr">API Recherche d'entreprises</a>.</p>

<h2>Méthode 3 : un outil qui fait tout en quelques minutes</h2>
<p>L'outil <a href="https://apify.com/frscrape/french-healthcare-establishments">French Healthcare Directory</a> de frscrape fait les étapes de la méthode 2 à votre place. Vous cochez « EHPAD », vous choisissez un ou plusieurs départements, et vous obtenez un fichier Excel ou CSV avec, pour chaque établissement :</p>
<ul>
<li>le nom, l'adresse, le téléphone et les coordonnées GPS ;</li>
<li>le numéro FINESS ;</li>
<li>le gestionnaire, le secteur (public, privé commercial ou privé non lucratif) et la forme juridique ;</li>
<li>le SIREN, le SIRET, le code NAF et la tranche d'effectif de l'entreprise, tirés de Sirene.</li>
</ul>
<p>Le prix est de 2 $ pour 1 000 établissements, sans abonnement, et le plan gratuit d'Apify suffit pour essayer. Vous pouvez voir <a href="liste-ehpad-paris.html">un échantillon gratuit de 20 EHPAD parisiens</a> avant de vous lancer.</p>

<h2>Comparatif</h2>
{table(["Méthode", "Prix", "Effort", "Idéal pour"], cmp_rows)}

<h2>Est-ce légal de prospecter avec cette liste ?</h2>
<p>Les données FINESS et Sirene sont publiques et réutilisables sous Licence Ouverte 2.0. Quelques règles de bon sens s'appliquent tout de même :</p>
<ul>
<li><b>Établissements, pas personnes.</b> Une liste d'établissements n'est pas un fichier de personnes. Évitez d'y ajouter des noms de directeurs ou des adresses e-mail nominatives trouvées ailleurs : ce sont des données personnelles, soumises au RGPD.</li>
<li><b>Respectez les refus.</b> Une entreprise peut demander dans Sirene que ses données ne servent pas à la prospection commerciale. L'outil frscrape exclut ces entreprises, ce qui retire d'ailleurs une partie des EHPAD de certains grands groupes.</li>
<li><b>Citez la source</b> si vous republiez les données, par exemple « Source : FINESS, Agence du numérique en santé ; Insee, base Sirene ».</li>
</ul>
<p class="note">Ce guide donne des repères généraux, ce n'est pas un conseil juridique.</p>

<div class="cta">
<h2>Essayer avec votre département</h2>
<p>Commencez par l'exemple déjà réglé sur Paris, puis changez le département.</p>
<a class="btn" href="https://apify.com/frscrape/french-healthcare-establishments/examples/ehpad-nursing-homes-paris">Ouvrir l'outil (EHPAD de Paris)</a>
<a class="btn ghost" href="liste-ehpad-paris.html">Voir l'échantillon gratuit</a>
</div>

<h2>Et les autres établissements de santé ?</h2>
<p>La même méthode marche pour les <a href="liste-pharmacies-rhone.html">pharmacies</a>, les <a href="cliniques-bouches-du-rhone.html">cliniques et hôpitaux</a>, les laboratoires d'analyses et les centres de santé : ils sont tous dans FINESS, et l'outil les propose en cases à cocher.</p>
</article>
"""
art_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art_title, "description": art_desc,
          "datePublished": "2026-12-03", "inLanguage": "fr",
          "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
          "mainEntityOfPage": f"{BASE}/{ART}"}
open(f"{OUT}/{ART}", "w", encoding="utf-8").write(layout(ART, art_title, art_desc, body, art_ld))


# ---------- Article : prix du contrôle technique par département ----------
ART2 = "prix-controle-technique-par-departement.html"
ct = json.load(open("data/ct-departements.json"))
ACC = {"Ardeche": "Ardèche", "Ariege": "Ariège", "Rhone": "Rhône", "Cote": "Côte", "Cotes": "Côtes", "Correze": "Corrèze",
       "Drome": "Drôme", "Finistere": "Finistère", "Herault": "Hérault", "Isere": "Isère", "Lozere": "Lozère",
       "Nievre": "Nièvre", "Dome": "Dôme", "Pyrenees": "Pyrénées", "Saone": "Saône", "Sevres": "Sèvres",
       "Vendee": "Vendée", "Reunion": "La Réunion"}
def nom_dep(n):
    out, mot = "", ""
    for ch in n + "\0":
        if ch in "- '\0":
            if mot:
                w = mot.lower() if mot.lower() in ("et", "de", "du", "d", "sur") and out else mot.capitalize()
                out += ACC.get(w, w)
            mot = ""
            if ch != "\0": out += ch
        else:
            mot += ch
    return out.replace("D'", "d'") if not out.startswith("D'") else out
deps = ct["rows"]
for r in deps: r["nomfr"] = nom_dep(r["nom"])
def p(x):
    x = float(x); return (f"{x:.0f}" if x == int(x) else f"{x:.1f}".replace(".", ",")) + " €"
pas_chers = sorted([r for r in deps if r["centres"] >= 15], key=lambda r: (r["mediane"], r["moyenne"]))
top_bas, top_haut = pas_chers[:5], pas_chers[-5:][::-1]
villes = [("Paris", "75"), ("Hauts-de-Seine (Nanterre, Boulogne)", "92"), ("Seine-Saint-Denis (Saint-Denis, Montreuil)", "93"), ("Val-de-Marne (Créteil, Vitry)", "94"),
          ("Lyon (Rhône)", "69"), ("Marseille (Bouches-du-Rhône)", "13"), ("Toulouse (Haute-Garonne)", "31"), ("Nice (Alpes-Maritimes)", "06"),
          ("Nantes (Loire-Atlantique)", "44"), ("Montpellier (Hérault)", "34"), ("Strasbourg (Bas-Rhin)", "67"), ("Bordeaux (Gironde)", "33"), ("Lille (Nord)", "59")]
by = {r["code"]: r for r in deps}
v_rows = [[v, by[c]["centres"], p(by[c]["min"]), p(by[c]["mediane"]), p(by[c]["max"])] for v, c in villes]
all_rows = [[r["code"], r["nomfr"], r["centres"], p(r["min"]), p(r["mediane"]), p(r["max"]), p(r["moyenne"])] for r in deps]
hdr = ["Code", "Département", "Centres", "Prix le plus bas", "Prix médian", "Prix le plus haut", "Moyenne"]
write_csv("prix-controle-technique-par-departement.csv", hdr, [[r["code"], r["nomfr"], r["centres"]] + [p(r[k])[:-2] for k in ("min", "mediane", "max", "moyenne")] for r in deps])
def liste(rs): return "".join(f"<li><b>{E(r['nomfr'])}</b> : {p(r['mediane'])} (prix médian, {r['centres']} centres)</li>" for r in rs)
art2_title = "Prix du contrôle technique en 2026 : le tarif département par département"
art2_desc = "Combien coûte un contrôle technique en 2026 ? 80 € en prix médian pour une voiture essence, de 70 € dans le Loiret à 100 € en Haute-Savoie. Les prix de 6 137 centres, département par département, d'après les données officielles."
body = f"""
<article>
<h1>Prix du contrôle technique en 2026 : le tarif département par département</h1>
<p class="note">Article publié le 6 décembre 2026 · frscrape · données extraites le 6 décembre 2026</p>
<p class="lead">Un contrôle technique de voiture essence coûte <b>80 €</b> en prix médian en France. Mais selon l'endroit où vous habitez, la facture va de 45 € à 125 €. Nous avons calculé les prix de <b>6 137 centres</b> à partir du fichier officiel des prix publié par le ministère de l'Économie. Voici ce qu'il faut retenir.</p>

<div class="facts">
<div class="fact"><b>80 €</b><span>prix médian en France (voiture essence)</span></div>
<div class="fact"><b>70 € à 89 €</b><span>8 centres sur 10 sont dans cette fourchette</span></div>
<div class="fact"><b>15 € à 30 €</b><span>contre-visite, prix médians mini et maxi</span></div>
<div class="fact"><b>6 137</b><span>centres pris en compte</span></div>
</div>

<h2>D'où viennent ces prix ?</h2>
<p>Les centres de contrôle technique agréés déclarent leurs prix à l'administration. Ces prix sont publiés en open data par le ministère de l'Économie (DGCCRF) dans le jeu de données <a href="https://data.economie.gouv.fr/explore/dataset/prix-controle-technique/">Prix des contrôles techniques</a>, sous Licence Ouverte. Nous avons gardé le prix de la visite pour une voiture particulière essence, centre par centre, puis calculé pour chaque département le prix le plus bas, le prix médian, le prix le plus haut et la moyenne.</p>
<p>Le <b>prix médian</b> est le prix du milieu : la moitié des centres sont moins chers, l'autre moitié plus chers. Il est plus parlant que la moyenne, car un seul centre très cher ne le fait pas bouger.</p>

<p><b>Vous cherchez juste un centre pas cher près de chez vous ?</b> Le service public gratuit <a href="https://prix.conso.gouv.fr/controle-technique">prix.conso.gouv.fr/controle-technique</a> affiche les centres et leurs tarifs sur une carte. C'est l'outil le plus simple pour un particulier.</p>

<h2>Les départements où le contrôle technique est le moins cher</h2>
<ul>{liste(top_bas)}</ul>
<h2>Les départements où il est le plus cher</h2>
<ul>{liste(top_haut)}</ul>
<p>Paris est aussi parmi les plus chers ({p(by["75"]["mediane"])} en prix médian), mais compte seulement {by["75"]["centres"]} centres. Beaucoup de Parisiens passent en petite couronne : le prix médian est de {p(by["93"]["mediane"])} en Seine-Saint-Denis et de {p(by["94"]["mediane"])} dans le Val-de-Marne.</p>
<p class="note">Classement limité aux départements d'au moins 15 centres, pour éviter qu'un ou deux centres ne faussent le résultat.</p>

<h2>Dans les grandes villes</h2>
{table(["Ville ou département", "Centres", "Le moins cher", "Prix médian", "Le plus cher"], v_rows, numcols=(1, 2, 3, 4))}
<p>Dans un même département, l'écart entre le centre le moins cher et le plus cher est d'environ 30 € (valeur médiane). En Moselle, les prix vont de {p(by["57"]["min"])} à {p(by["57"]["max"])}. Comparer quelques centres autour de chez soi rapporte donc plus que de changer de département.</p>

<h2>Diesel, hybride, électrique, GPL, moto : les écarts</h2>
<ul>
<li><b>Essence et diesel</b> : même prix médian, 80 €.</li>
<li><b>Hybride et électrique</b> : environ 85 € en prix médian.</li>
<li><b>Gaz (GPL ou GNV)</b> : 95 € en prix médian, dans les 4 409 centres qui le proposent.</li>
<li><b>Moto</b> : 70 € en prix médian, dans les 1 122 centres qui contrôlent les deux-roues.</li>
</ul>

<h2>Et la contre-visite ?</h2>
<p>Si votre voiture a une défaillance majeure, vous devez repasser une contre-visite. Les centres déclarent un prix minimum et un prix maximum, car le prix dépend des points à revérifier. En prix médian, la contre-visite coûte entre 15 € et 30 €. Environ 7 % des centres annoncent un prix minimum de 0 € : la contre-visite est alors gratuite dans le cas le plus simple.</p>

<h2>Tous les départements</h2>
<p>Voiture particulière essence, prix de la visite en euros TTC.</p>
{table(hdr, all_rows, numcols=(2, 3, 4, 5, 6))}
<p><a class="btn ghost" href="echantillons/prix-controle-technique-par-departement.csv" download>Télécharger ce tableau (CSV, Excel)</a></p>

<h2>Les limites de ces chiffres</h2>
<ul>
<li>Ce sont les prix <b>déclarés</b> par les centres. Pour environ deux prix sur trois, la date d'application déclarée est antérieure à 2025 : le prix affiché sur place a pu changer. Appelez le centre avant de prendre rendez-vous.</li>
<li>Les promotions en ligne ne sont pas comprises.</li>
<li>Les départements avec très peu de centres (Corse-du-Sud, Guyane, Mayotte) sont à lire avec prudence.</li>
</ul>

<div class="cta">
<h2>Besoin du fichier de tous les centres ?</h2>
<p>Pour les professionnels (gestionnaires de flottes, garages, comparateurs, études de marché) qui ont besoin d'un fichier complet plutôt que d'une carte : l'outil <a href="https://apify.com/frscrape/french-vehicle-inspection-centres">French Vehicle Inspection Centres</a> de frscrape génère la liste des centres d'un ou plusieurs départements, avec leur adresse, leur téléphone, leur SIRET et leurs prix pour chaque énergie, triée du moins cher au plus cher. Le prix est de 3 $ pour 1 000 centres, et le plan gratuit d'Apify suffit pour essayer.</p>
<a class="btn" href="https://apify.com/frscrape/french-vehicle-inspection-centres/examples/cheapest-controle-technique-centres-in-paris">Les moins chers à Paris et en petite couronne</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-vehicle-inspection-centres/examples/controle-technique-centres-in-lyon-and-the-rhone-with-prices">Lyon et le Rhône</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-vehicle-inspection-centres/examples/cheapest-controle-technique-centres-in-marseille">Marseille</a>
<p class="note">Échantillons gratuits : <a href="prix-controle-technique-paris.html">contrôle technique pas cher à Paris</a> et <a href="prix-controle-technique-lyon.html">prix du contrôle technique à Lyon</a>.</p>
</div>

<h2>Sources</h2>
<p>Prix des contrôles techniques, ministère de l'Économie (DGCCRF), <a href="https://data.economie.gouv.fr/explore/dataset/prix-controle-technique/">data.economie.gouv.fr</a>, Licence Ouverte. Données extraites le 6 décembre 2026, calculs frscrape.</p>
</article>
"""
art2_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art2_title, "description": art2_desc,
           "datePublished": "2026-12-06", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART2}"}
ds2 = dataset_ld("Prix du contrôle technique par département (voiture essence, décembre 2026)", art2_desc,
                 "prix-controle-technique-par-departement.csv", "France", "https://data.economie.gouv.fr/explore/dataset/prix-controle-technique/")
open(f"{OUT}/{ART2}", "w", encoding="utf-8").write(layout(ART2, art2_title, art2_desc, body, [art2_ld, ds2]))


# ---------- Article : chiffre d'affaires d'une entreprise ----------
ART3 = "chiffre-affaires-entreprise-gratuit.html"
art3_title = "Connaître le chiffre d'affaires d'une entreprise gratuitement (et de toute une liste)"
art3_desc = "Comment trouver le chiffre d'affaires et le résultat net d'une entreprise française gratuitement, avec les sources officielles. Pourquoi il manque parfois, et comment l'obtenir pour une liste de centaines d'entreprises."
cmp3 = [
    ["Annuaire des Entreprises (data.gouv.fr)", "Gratuit", "Une entreprise à la fois", "Vérifier un client ou un fournisseur"],
    ["Jeu de données « Ratios financiers BCE/INPI »", "Gratuit", "Fichier national à filtrer soi-même", "Analyse avec du code ou un gros tableur"],
    ["Outil frscrape (Apify)", "5 $ pour 1 000 entreprises", "Une liste collée, résultat en quelques minutes", "Qualifier un fichier de prospects, étude de marché"],
]
body = f"""
<article>
<h1>{E(art3_title)}</h1>
<p class="note">Guide publié le 10 décembre 2026 · frscrape</p>
<p class="lead">Avant de signer avec un fournisseur, d'accorder un délai de paiement ou de prospecter, on veut souvent savoir combien une entreprise réalise de chiffre d'affaires et si elle gagne de l'argent. En France, ces chiffres viennent des comptes que les sociétés déposent chaque année. Beaucoup sont publics et gratuits : voici où les trouver, pourquoi ils manquent parfois, et comment les obtenir pour toute une liste.</p>

<h2>D'où viennent les chiffres</h2>
<p>Les sociétés commerciales (SARL, SAS, SA…) déposent leurs comptes annuels au greffe. L'INPI les centralise, et le ministère de l'Économie en tire un jeu de données ouvert, <a href="https://data.economie.gouv.fr/explore/dataset/ratios_inpi_bce/information/">Ratios financiers BCE/INPI</a>, sous Licence Ouverte 2.0. On y trouve, année par année, le chiffre d'affaires, la marge, l'excédent brut d'exploitation (EBE), le résultat net et des ratios comme le taux d'endettement.</p>

<h2>Méthode 1 : une entreprise à la fois, sur l'Annuaire des Entreprises</h2>
<p>Le site public <a href="https://annuaire-entreprises.data.gouv.fr">annuaire-entreprises.data.gouv.fr</a> permet de chercher une entreprise par son nom ou son SIREN. Sa fiche affiche les données financières quand les comptes sont publiés. C'est gratuit et suffisant pour vérifier un client ou un fournisseur.</p>
<p>La limite : il faut refaire la recherche pour chaque entreprise. Pour 300 prospects, c'est une après-midi de copier-coller.</p>

<h2>Pourquoi le chiffre d'affaires manque parfois</h2>
<ul>
<li><b>Comptes confidentiels.</b> Les petites et moyennes sociétés peuvent demander que leur compte de résultat reste confidentiel. Le chiffre d'affaires et le résultat net ne sont alors pas publiés, même si le bilan l'est.</li>
<li><b>Pas de comptes déposés.</b> Les entrepreneurs individuels, les micro-entrepreneurs et la plupart des associations ne déposent pas de comptes au greffe.</li>
<li><b>Retard de dépôt.</b> Les comptes d'une année arrivent en général l'année suivante, parfois plus tard.</li>
</ul>
<p>Attention à un piège : dans le fichier brut, un compte confidentiel peut afficher <b>0</b> comme chiffre d'affaires. Ce 0 veut dire « caché », pas « aucune vente ».</p>

<h2>Méthode 2 : télécharger le jeu de données complet</h2>
<p>Le jeu Ratios financiers BCE/INPI couvre toutes les sociétés qui publient leurs comptes. Vous pouvez le télécharger et le filtrer sur vos numéros SIREN. C'est complet et gratuit, mais le fichier est lourd, il faut connaître les SIREN, et il faut traiter soi-même les comptes confidentiels et les comptes consolidés des groupes.</p>

<h2>Méthode 3 : coller une liste et récupérer tout l'historique</h2>
<p>L'outil <a href="https://apify.com/frscrape/french-company-financials">French Company Financials</a> de frscrape fait la méthode 2 à votre place. Vous collez une colonne Excel de SIREN, de SIRET ou de noms d'entreprises (avec le code postal si vous voulez), et vous obtenez pour chacune :</p>
<ul>
<li>une ligne par année, sur une dizaine d'années quand elles existent ;</li>
<li>le chiffre d'affaires, la marge, l'EBE, le résultat d'exploitation et le résultat net ;</li>
<li>14 ratios (marge d'EBE, endettement, délais de paiement…) ;</li>
<li>une mention claire « non publié » pour les comptes confidentiels, au lieu d'un faux 0.</li>
</ul>
<p>Le prix est de 5 $ pour 1 000 entreprises trouvées, quel que soit le nombre d'années. Les entreprises sans comptes publiés ne sont pas facturées, et le plan gratuit d'Apify suffit pour essayer.</p>

<h2>Comparatif</h2>
{table(["Méthode", "Prix", "Effort", "Idéal pour"], cmp3)}

<h2>Et la vie privée ?</h2>
<p>Les comptes des sociétés ne sont pas des données personnelles. L'outil frscrape exclut tout de même les entrepreneurs individuels, et les entreprises qui ont refusé que leurs données Sirene servent à la prospection commerciale.</p>

<div class="cta">
<h2>Essayer avec vos entreprises</h2>
<p>Ouvrez un exemple déjà réglé, puis remplacez la liste par la vôtre.</p>
<a class="btn" href="https://apify.com/frscrape/french-company-financials/examples/supplier-revenue-net-income-history">Vérifier l'historique d'un fournisseur</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-company-financials/examples/sme-revenue-net-income-10-years">10 ans de chiffres pour une liste de PME</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français.</p>
</div>

<h2>Sources</h2>
<p>Ratios financiers BCE/INPI, ministère de l'Économie (DGE), <a href="https://data.economie.gouv.fr/explore/dataset/ratios_inpi_bce/information/">data.economie.gouv.fr</a>, Licence Ouverte 2.0 ; Insee, base Sirene, via l'API Recherche d'entreprises.</p>
<p class="note">Ce guide donne des repères généraux, ce n'est pas un conseil juridique ou financier.</p>
</article>
"""
art3_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art3_title, "description": art3_desc,
           "datePublished": "2026-12-10", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART3}"}
open(f"{OUT}/{ART3}", "w", encoding="utf-8").write(layout(ART3, art3_title, art3_desc, body, art3_ld))


# ---------- Article : Alim'confiance ----------
ART4 = "alim-confiance-liste-restaurants-hygiene.html"
art4_title = "Alim'confiance : obtenir la liste des restaurants contrôlés et leur note d'hygiène"
art4_desc = "Ce que veulent dire les 4 niveaux d'hygiène Alim'confiance, où consulter les résultats gratuitement, et comment obtenir la liste des restaurants, boulangeries ou traiteurs d'un département avec leur note, leur SIRET et leur chiffre d'affaires."
niv = [
    ["Très satisfaisant", "Aucune non-conformité, ou seulement des points mineurs"],
    ["Satisfaisant", "Des non-conformités qui ne justifient pas de mesure de l'administration"],
    ["À améliorer", "L'exploitant doit corriger, et l'administration peut le mettre en demeure"],
    ["À corriger de manière urgente", "Non-conformités graves, qui peuvent mener à une fermeture"],
]
cmp4 = [
    ["Site ou appli Alim'confiance", "Gratuit", "Un établissement à la fois, sur une carte", "Choisir où manger"],
    ["Fichier Alim'confiance sur data.gouv.fr", "Gratuit", "Fichier national à filtrer, sans SIRET fiable ni données d'entreprise", "Analyse avec un tableur ou du code"],
    ["Outil frscrape (Apify)", "3 $ pour 1 000 établissements", "Filtré par département, activité et note, avec l'entreprise", "Prospection, étude de marché, carte"],
]
body = f"""
<article>
<h1>{E(art4_title)}</h1>
<p class="note">Guide publié le 10 décembre 2026 · frscrape</p>
<p class="lead">Depuis 2017, les résultats des contrôles d'hygiène des restaurants, boulangeries, boucheries, cantines et traiteurs sont publics : c'est le dispositif <b>Alim'confiance</b> du ministère de l'Agriculture. Fournisseurs, sociétés de nettoyage, formateurs en hygiène ou bureaux d'études s'en servent pour cibler les établissements. Voici comment lire ces notes et comment obtenir la liste d'une zone.</p>

<h2>Les 4 niveaux d'hygiène</h2>
<p>Après chaque inspection, l'établissement reçoit l'un de ces quatre niveaux, affiché pendant un an :</p>
{table(["Niveau", "Ce que ça veut dire"], niv)}
<p class="note">Résumé simplifié. Les définitions officielles sont sur le site Alim'confiance.</p>

<h2>Ce que contient la liste</h2>
<p>La liste officielle regroupe les établissements contrôlés au cours des <b>12 derniers mois</b>, soit environ 69 000 établissements, dont environ 33 000 restaurants. Elle est mise à jour chaque jour. Pour chacun : le nom, l'adresse, l'activité, la date du contrôle et le niveau d'hygiène. Un établissement qui n'a pas été contrôlé depuis un an n'y figure pas : son absence ne veut rien dire sur son hygiène.</p>

<h2>Méthode 1 : consulter un établissement</h2>
<p>Le site <a href="https://alim-confiance.gouv.fr">alim-confiance.gouv.fr</a> affiche les résultats sur une carte. C'est parfait pour vérifier un restaurant avant d'y aller, mais il n'est pas fait pour sortir une liste de 500 établissements.</p>

<h2>Méthode 2 : télécharger le fichier ouvert</h2>
<p>Le ministère publie le fichier complet sur data.gouv.fr sous Licence Ouverte. Il suffit de le filtrer sur votre département et votre activité. Ce fichier ne dit en revanche rien de l'entreprise qui exploite l'établissement : ni son effectif, ni son chiffre d'affaires.</p>

<h2>Méthode 3 : une liste prête, avec l'entreprise derrière chaque établissement</h2>
<p>L'outil <a href="https://apify.com/frscrape/french-restaurants">French Restaurants List</a> de frscrape télécharge la liste du jour, garde les départements, les activités et les niveaux d'hygiène que vous choisissez, puis retrouve l'entreprise de chaque établissement dans la base Sirene. Pour chaque ligne :</p>
<ul>
<li>le nom, l'adresse, les coordonnées GPS, la date du contrôle et le niveau d'hygiène ;</li>
<li>le SIREN, le SIRET, la forme juridique, le code NAF et l'effectif ;</li>
<li>le chiffre d'affaires et le résultat net de l'entreprise, quand ses comptes sont publiés.</li>
</ul>
<p>Le prix est de 3 $ pour 1 000 établissements, et le plan gratuit d'Apify suffit pour essayer. Échantillons gratuits : <a href="restaurants-paris-hygiene.html">20 restaurants de Paris</a> et <a href="boulangeries-lyon-hygiene.html">20 boulangeries de Lyon</a>.</p>

<h2>Comparatif</h2>
{table(["Méthode", "Prix", "Effort", "Idéal pour"], cmp4)}

<h2>Prospecter avec ces données : les règles</h2>
<ul>
<li><b>Établissements, pas personnes.</b> L'outil exclut les entrepreneurs individuels, dont les données sont personnelles, et les entreprises qui ont refusé la prospection commerciale dans Sirene.</li>
<li><b>Restez juste.</b> Une note « à améliorer » date d'un contrôle passé : l'établissement a pu corriger depuis. Ne vous en servez pas pour dénigrer qui que ce soit.</li>
<li><b>Citez la source</b> si vous republiez : « Source : Alim'confiance, ministère de l'Agriculture ; Insee, base Sirene ».</li>
</ul>
<p class="note">Ce guide donne des repères généraux, ce n'est pas un conseil juridique.</p>

<div class="cta">
<h2>Essayer avec votre zone</h2>
<a class="btn" href="https://apify.com/frscrape/french-restaurants/examples/restaurants-in-paris-with-a-very-good-hygiene-rating">Restaurants de Paris très bien notés</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-restaurants/examples/bakeries-in-lyon-and-the-rhone-with-their-hygiene-rating">Boulangeries de Lyon</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-restaurants/examples/butchers-and-caterers-in-gironde-with-their-hygiene-rating">Boucheries et traiteurs de Gironde</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français.</p>
</div>

<h2>Sources</h2>
<p>Alim'confiance, ministère de l'Agriculture (DGAL), via data.gouv.fr, Licence Ouverte ; Insee, base Sirene ; Ratios financiers BCE/INPI.</p>
</article>
"""
art4_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art4_title, "description": art4_desc,
           "datePublished": "2026-12-10", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART4}"}
open(f"{OUT}/{ART4}", "w", encoding="utf-8").write(layout(ART4, art4_title, art4_desc, body, art4_ld))


# ---------- Article : SIREN d'une liste ----------
ART5 = "trouver-siren-liste-entreprises-excel.html"
art5_title = "Trouver le SIREN d'une liste d'entreprises à partir de leur nom (Excel)"
art5_desc = "Vous avez une colonne de noms d'entreprises et il vous faut leur SIREN, SIRET et adresse officielle ? Les méthodes gratuites, leurs limites, et comment compléter des centaines de lignes en quelques minutes."
cmp5 = [
    ["Annuaire des Entreprises (recherche)", "Gratuit", "Une entreprise à la fois", "Quelques noms à vérifier"],
    ["Export Sirene de l'Annuaire des Entreprises", "Gratuit", "Il faut déjà avoir les SIREN ou SIRET", "Mettre à jour une liste déjà numérotée"],
    ["API Recherche d'entreprises", "Gratuit", "Il faut savoir programmer", "Développeurs"],
    ["Outil frscrape (Apify)", "3 $ pour 1 000 entreprises trouvées", "Coller la colonne, cliquer sur Start", "Nettoyer un CRM, un fichier de salon, une liste de fournisseurs"],
]
ex5 = [
    ["La Poste ; 75015", "LA POSTE", "sûre"],
    ["Caisse des dépôts et consignation", "CAISSE DES DEPOTS ET CONSIGNATIONS", "probable"],
    ["Boulangerie ; 33170", "(une boulangerie du code postal)", "à vérifier"],
]
body = f"""
<article>
<h1>{E(art5_title)}</h1>
<p class="note">Guide publié le 10 décembre 2026 · frscrape</p>
<p class="lead">Un export de CRM, une liste de visiteurs d'un salon, un fichier de fournisseurs : on a souvent une colonne de noms d'entreprises, mais pas leur numéro SIREN. Or c'est ce numéro qui permet de dédoublonner, de vérifier qu'une entreprise existe encore, ou d'ajouter son chiffre d'affaires. Voici comment le retrouver gratuitement, et comment le faire pour des centaines de lignes d'un coup.</p>

<h2>SIREN, SIRET : la différence en une phrase</h2>
<p>Le <b>SIREN</b> (9 chiffres) identifie l'entreprise. Le <b>SIRET</b> (14 chiffres) identifie un de ses établissements : c'est le SIREN suivi de 5 chiffres. Une entreprise a un seul SIREN, mais autant de SIRET que d'adresses (siège, magasins, agences).</p>

<h2>Méthode 1 : chercher les noms un par un</h2>
<p>Le site public <a href="https://annuaire-entreprises.data.gouv.fr">annuaire-entreprises.data.gouv.fr</a> trouve une entreprise à partir de son nom, et affiche son SIREN, son siège et ses établissements. C'est gratuit et fiable. Pour 10 noms, c'est la bonne méthode. Pour 500 noms, c'est une journée de copier-coller.</p>

<h2>Méthode 2 : l'export Sirene gratuit, si vous avez déjà les numéros</h2>
<p>L'Annuaire des Entreprises propose un <a href="https://annuaire-entreprises.data.gouv.fr/export-sirene">export Sirene</a> gratuit en CSV, par activité, par zone ou à partir d'une liste de SIREN ou de SIRET. C'est très pratique pour mettre à jour un fichier déjà numéroté. Mais si votre fichier ne contient que des noms, il faut d'abord trouver les numéros : c'est justement le problème de départ.</p>

<h2>Méthode 3 : l'API, pour ceux qui codent</h2>
<p>L'État publie l'<a href="https://recherche-entreprises.api.gouv.fr">API Recherche d'entreprises</a>, gratuite et sans clé. Un script peut envoyer chaque nom et récupérer le meilleur résultat. Il faut gérer soi-même la limite d'appels, les noms ambigus (« Boulangerie », « Garage du centre »), les entreprises fermées et les erreurs d'Excel.</p>

<h2>Méthode 4 : coller la colonne, récupérer le fichier complété</h2>
<p>L'outil <a href="https://apify.com/frscrape/french-companies-enrich">French Companies Enrichment</a> de frscrape fait la méthode 3 à votre place, sans code. Vous collez votre colonne, une entreprise par ligne : un nom (avec le code postal si vous l'avez, après un point-virgule), un SIREN ou un SIRET. Chaque ligne revient, dans le même ordre, avec :</p>
<ul>
<li>le nom officiel, le SIREN, le SIRET et l'adresse du siège ;</li>
<li>le code NAF, la tranche d'effectif, la date de création et l'état (active ou fermée) ;</li>
<li>le dernier chiffre d'affaires et résultat net publiés, sans supplément ;</li>
<li>un <b>niveau de fiabilité</b> pour les noms : <i>sûre</i>, <i>probable</i> ou <i>à vérifier</i>, pour savoir quelles lignes relire.</li>
</ul>
<p>Exemples de correspondances (indicatifs) :</p>
{table(["Votre ligne", "Entreprise trouvée", "Fiabilité"], ex5)}
<p>Le code postal aide beaucoup : l'entreprise retenue doit avoir au moins un établissement à ce code postal. Les erreurs courantes d'Excel (SIRET affiché en « 5,52E+13 », zéro perdu devant un code postal) sont signalées ou corrigées au lieu d'être devinées.</p>
<p>Le prix est de 3 $ pour 1 000 entreprises trouvées. Les lignes non trouvées ne sont pas facturées, et une entreprise en double n'est facturée qu'une fois. Le plan gratuit d'Apify suffit pour essayer.</p>

<h2>Comparatif</h2>
{table(["Méthode", "Prix", "Ce qu'il faut", "Idéal pour"], cmp5)}

<h2>Et le RGPD ?</h2>
<p>L'outil ne renvoie aucun nom de personne (ni gérant ni dirigeant) et exclut les entrepreneurs individuels. Les entreprises qui ont refusé que leurs données Sirene servent à la prospection commerciale sortent en « non trouvée », sans données et sans être facturées.</p>

<div class="cta">
<h2>Essayer avec votre liste</h2>
<p>Ouvrez un exemple déjà réglé, puis remplacez la liste par la vôtre.</p>
<a class="btn" href="https://apify.com/frscrape/french-companies-enrich/examples/find-siren-from-company-name-postal-code">Trouver le SIREN à partir du nom</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-companies-enrich/examples/clean-crm-export-french-company-names">Nettoyer un export de CRM</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français.</p>
</div>

<h2>Sources</h2>
<p>Insee, base Sirene, via l'API Recherche d'entreprises (DINUM) ; comptes annuels via les Ratios financiers BCE/INPI.</p>
</article>
"""
art5_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art5_title, "description": art5_desc,
           "datePublished": "2026-12-10", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART5}"}
open(f"{OUT}/{ART5}", "w", encoding="utf-8").write(layout(ART5, art5_title, art5_desc, body, art5_ld))


# ---------- Article : liste par secteur + CA ----------
ART6 = "liste-entreprises-secteur-chiffre-affaires.html"
art6_title = "Liste d'entreprises par secteur et département, filtrée par chiffre d'affaires"
art6_desc = "Comment obtenir la liste des entreprises d'un secteur (code NAF) dans un département ou une ville, avec leur chiffre d'affaires, et ne garder que celles au-dessus d'un seuil. Méthodes gratuites et méthode rapide."
cmp6 = [
    ["Export Sirene de l'Annuaire des Entreprises", "Gratuit", "Liste par NAF et zone, sans filtre sur le chiffre d'affaires", "Compter les entreprises d'un secteur"],
    ["Export + Ratios financiers BCE/INPI", "Gratuit", "Croiser deux fichiers soi-même", "Analystes à l'aise avec un tableur ou du code"],
    ["Outil frscrape (Apify)", "3 $ pour 1 000 entreprises", "Choisir NAF, zone et seuil de CA, cliquer sur Start", "Fichier de prospects qualifié, étude de marché"],
]
ex6 = [
    ["SAS LAND", "815195466", "LYON", "20 à 49", "2 726 796 (2024)", "41 087"],
    ["BDM SCY-CHAZELLES", "952208296", "CHAPONNAY", "10 à 19", "923 018 (2025)", "-128 914"],
    ["L'EPI D'OR DE GAMBETTA", "813225547", "LYON", "3 à 5", "306 618 (2022)", "2 402"],
]
body = f"""
<article>
<h1>{E(art6_title)}</h1>
<p class="note">Guide publié le 10 décembre 2026 · frscrape</p>
<p class="lead">« Toutes les entreprises du bâtiment en Gironde qui font plus d'un million d'euros de chiffre d'affaires » : c'est la liste que cherchent beaucoup de commerciaux, d'agences et de franchiseurs. Les données existent et sont publiques, mais dans deux fichiers différents. Voici comment les obtenir, gratuitement ou en quelques minutes.</p>

<h2>Étape 1 : trouver le code NAF de votre secteur</h2>
<p>Chaque entreprise a un code d'activité, le <b>code NAF</b> (ou APE), par exemple <code>10.71C</code> pour la boulangerie-pâtisserie ou <code>62.01Z</code> pour la programmation informatique. La liste complète est sur le site de l'Insee : <a href="https://www.insee.fr/fr/information/2406147">nomenclature NAF rév. 2</a>. Une nouvelle nomenclature, <a href="https://www.insee.fr/fr/information/8617910">NAF 2025</a>, arrive progressivement.</p>

<h2>Méthode 1 : l'export Sirene gratuit</h2>
<p>L'Annuaire des Entreprises propose un <a href="https://annuaire-entreprises.data.gouv.fr/export-sirene">export Sirene</a> gratuit en CSV, par code NAF, commune ou département, tranche d'effectif et date de création. C'est la meilleure solution pour compter les entreprises d'un secteur ou obtenir leurs adresses.</p>
<p>À notre connaissance, il ne permet pas de filtrer sur le <b>chiffre d'affaires</b> ou le <b>résultat net</b> : impossible donc de ne garder que les entreprises au-dessus d'un seuil.</p>

<h2>Méthode 2 : croiser avec les comptes publiés</h2>
<p>Les chiffres financiers sont dans un autre jeu de données ouvert, les <a href="https://data.economie.gouv.fr/explore/dataset/ratios_inpi_bce/information/">Ratios financiers BCE/INPI</a>. On peut le télécharger et le croiser avec l'export par numéro SIREN. C'est gratuit, mais il faut un bon tableur (ou du code), et il faut gérer les comptes confidentiels, qui apparaissent avec un chiffre d'affaires à 0. Notre <a href="chiffre-affaires-entreprise-gratuit.html">guide sur le chiffre d'affaires</a> explique ce piège.</p>

<h2>Méthode 3 : tout en une seule recherche</h2>
<p>L'outil <a href="https://apify.com/frscrape/french-companies-search">French Companies Search</a> de frscrape fait les deux à la fois. Vous choisissez :</p>
<ul>
<li>un ou plusieurs codes NAF (rév. 2 ou NAF 2025) ;</li>
<li>une zone : des codes postaux ou un département ;</li>
<li>si vous voulez, des tranches d'effectif et un <b>chiffre d'affaires ou résultat net minimum ou maximum</b>.</li>
</ul>
<p>Vous obtenez une ligne par entreprise, avec SIREN, SIRET et adresse du siège, code NAF, effectif, date de création, et le dernier chiffre d'affaires et résultat net publiés, avec l'année. Exemple réel, boulangeries du Rhône (novembre 2026) :</p>
{table(["Entreprise", "SIREN", "Ville", "Effectif", "CA (€)", "Résultat net (€)"], ex6)}
<p>Avec un filtre financier, les entreprises dont les comptes sont confidentiels sont écartées, pour que vous ne receviez que des chiffres réels. Par défaut, seules les entreprises actives dont le siège est dans la zone sont gardées.</p>
<p>Le prix est de 3 $ pour 1 000 entreprises. Le plan gratuit d'Apify (5 $ d'usage par mois) suffit pour environ 1 600 entreprises.</p>

<h2>Comparatif</h2>
{table(["Méthode", "Prix", "Ce que vous obtenez", "Idéal pour"], cmp6)}

<h2>Et le RGPD ?</h2>
<p>L'outil ne renvoie aucun nom de personne et exclut les entrepreneurs individuels. Les entreprises qui ont refusé que leurs données Sirene servent à la prospection commerciale sont retirées des résultats et jamais facturées. Cela concerne souvent un tiers des entreprises d'une recherche, dont la plupart des grands groupes.</p>

<div class="cta">
<h2>Essayer avec votre secteur</h2>
<p>Ouvrez un exemple déjà réglé, puis changez le code NAF, la zone ou le seuil.</p>
<a class="btn" href="https://apify.com/frscrape/french-companies-search/examples/software-companies-paris-revenue-2m">Éditeurs de logiciels à Paris, plus de 2 M€</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-companies-search/examples/construction-companies-gironde-10-49-staff">Bâtiment en Gironde, 10 à 49 salariés</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français.</p>
</div>

<h2>Sources</h2>
<p>Insee, base Sirene, via l'API Recherche d'entreprises (DINUM) ; comptes annuels via les Ratios financiers BCE/INPI, Licence Ouverte 2.0.</p>
</article>
"""
art6_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art6_title, "description": art6_desc,
           "datePublished": "2026-12-10", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART6}"}
open(f"{OUT}/{ART6}", "w", encoding="utf-8").write(layout(ART6, art6_title, art6_desc, body, art6_ld))

ART7 = "alternative-pappers-gratuite.html"
art7_title = "Alternative gratuite à Pappers : les sources officielles des données d'entreprises"
art7_desc = "SIREN, adresse, dirigeants, chiffre d'affaires, annonces légales : où trouver gratuitement les données publiques des entreprises françaises, une par une ou pour toute une liste."
src7 = [
    ["Annuaire des Entreprises (data.gouv.fr)", "Fiche d'une entreprise : SIREN, SIRET, adresse, activité, effectif, dirigeants, chiffres clés", "Gratuit", "Chercher une entreprise"],
    ["Export Sirene de l'Annuaire", "Liste CSV par code NAF, commune ou département, effectif, date de création", "Gratuit", "Compter ou lister un secteur"],
    ["data.inpi.fr", "Registre national des entreprises, actes et comptes annuels déposés", "Gratuit", "Lire les statuts ou un bilan"],
    ["BODACC", "Annonces légales : créations, ventes, procédures collectives, radiations", "Gratuit", "Surveiller une entreprise"],
    ["Ratios financiers BCE/INPI", "Chiffre d'affaires, résultat, ratios, sur plusieurs années (fichier ouvert)", "Gratuit", "Analyse financière en masse"],
]
cmp7 = [
    ["Lister les entreprises d'un secteur et d'une zone, avec un seuil de chiffre d'affaires", "French Companies Search", "https://apify.com/frscrape/french-companies-search", "3 $ / 1 000"],
    ["Compléter une liste de noms ou de SIREN (Excel, CRM)", "French Companies Enrichment", "https://apify.com/frscrape/french-companies-enrich", "3 $ / 1 000"],
    ["Récupérer 10 ans de chiffre d'affaires, résultat et ratios", "French Company Financials", "https://apify.com/frscrape/french-company-financials", "5 $ / 1 000"],
]
rows7 = "".join(f'<tr><td>{E(a)}</td><td><a href="{u}">{E(b)}</a></td><td>{E(c)}</td></tr>' for a, b, u, c in cmp7)
body = f"""
<article>
<h1>{E(art7_title)}</h1>
<p class="note">Guide publié le 11 décembre 2026 · frscrape</p>
<p class="lead">Pappers est un site très utilisé pour consulter les informations sur les entreprises françaises. Ces informations viennent de registres publics, et la plupart sont accessibles gratuitement à la source. Voici où les trouver, et comment les obtenir pour toute une liste d'entreprises d'un coup.</p>

<h2>Les sources officielles gratuites</h2>
<p>Pour consulter une entreprise à la fois, les sites de l'État suffisent souvent :</p>
{table(["Source", "Ce que vous y trouvez", "Prix", "Idéal pour"], src7)}
<p>Liens : <a href="https://annuaire-entreprises.data.gouv.fr">Annuaire des Entreprises</a>, <a href="https://annuaire-entreprises.data.gouv.fr/export-sirene">export Sirene</a>, <a href="https://data.inpi.fr">data.inpi.fr</a>, <a href="https://www.bodacc.fr">BODACC</a>, <a href="https://data.economie.gouv.fr/explore/dataset/ratios_inpi_bce/information/">Ratios financiers BCE/INPI</a>.</p>

<h2>Le vrai problème : les listes</h2>
<p>Ces sites sont faits pour regarder une entreprise à la fois. Dès qu'il faut traiter <b>des centaines d'entreprises</b> (un fichier de prospects, un export de CRM, une étude de marché), il faut soit copier-coller fiche par fiche, soit télécharger de gros fichiers et les croiser soi-même dans un tableur.</p>

<h2>Notre alternative pour les listes</h2>
<p>frscrape propose trois outils en ligne, sans abonnement, qui interrogent ces sources officielles pour vous et rendent un fichier Excel, CSV ou JSON :</p>
<table><thead><tr><th>Besoin</th><th>Outil</th><th>Prix</th></tr></thead><tbody>{rows7}</tbody></table>
<p>Vous payez seulement les entreprises renvoyées. Le plan gratuit d'Apify (5 $ d'usage par mois) suffit pour environ 1 600 entreprises. L'outil de recherche a aussi un <b>mode comptage gratuit</b> : il vous dit combien d'entreprises correspondent avant de lancer la vraie recherche. Les trois outils peuvent être appelés par API, depuis Make, Zapier ou n8n, ou par un agent IA.</p>

<h2>Ce que nos outils ne font pas</h2>
<p>Pour respecter le RGPD, ils ne renvoient <b>aucun nom de dirigeant</b> et excluent les entrepreneurs individuels. Les entreprises qui ont refusé la prospection commerciale sont retirées et jamais facturées. Si vous avez besoin des dirigeants d'une entreprise précise, consultez sa fiche sur l'Annuaire des Entreprises ou sur data.inpi.fr.</p>

<div class="cta">
<h2>Essayer avec un exemple</h2>
<p>Ouvrez un exemple déjà réglé, puis changez les critères.</p>
<a class="btn" href="https://apify.com/frscrape/french-companies-search/examples/software-companies-paris-revenue-2m">Éditeurs de logiciels à Paris, plus de 2 M€</a>
<a class="btn ghost" href="https://apify.com/frscrape/french-companies-enrich/examples/find-siren-from-company-name-postal-code">Trouver le SIREN à partir d'un nom</a>
<p class="note">L'interface d'Apify est en anglais, les données restent en français.</p>
</div>

<p class="note">Pappers est une marque de son propriétaire. frscrape est indépendant et n'est pas lié à Pappers.</p>

<h2>Sources</h2>
<p>Insee, base Sirene, via l'API Recherche d'entreprises (DINUM) ; Ratios financiers BCE/INPI ; Licence Ouverte 2.0.</p>
</article>
"""
art7_ld = {"@context": "https://schema.org", "@type": "Article", "headline": art7_title, "description": art7_desc,
           "datePublished": "2026-12-11", "inLanguage": "fr",
           "author": {"@type": "Organization", "name": "frscrape", "url": "https://apify.com/frscrape"},
           "mainEntityOfPage": f"{BASE}/{ART7}"}
open(f"{OUT}/{ART7}", "w", encoding="utf-8").write(layout(ART7, art7_title, art7_desc, body, art7_ld))

# ---------- Index ----------
# ---------- Outil : compteur gratuit d'entreprises ----------
ART8 = "compteur-entreprises-secteur-departement.html"
NAF_POP = [
    ("10.71C", "Boulangerie et boulangerie-pâtisserie"), ("56.10A", "Restauration traditionnelle"),
    ("56.10C", "Restauration rapide"), ("55.10Z", "Hôtels"), ("47.73Z", "Pharmacies"),
    ("86.23Z", "Cabinets dentaires (sociétés)"), ("87.10A", "EHPAD et hébergement médicalisé pour personnes âgées"),
    ("49.41A", "Transports routiers de fret interurbains"), ("49.41B", "Transports routiers de fret de proximité"),
    ("52.29A", "Messagerie, fret express"), ("45.20A", "Garages : entretien et réparation automobile"),
    ("71.20A", "Contrôle technique automobile"), ("41.20A", "Construction de maisons individuelles"),
    ("43.21A", "Électricité (travaux d'installation)"), ("43.22A", "Plomberie, eau, gaz"),
    ("43.32A", "Menuiserie bois et PVC"), ("68.31Z", "Agences immobilières"),
    ("69.20Z", "Experts-comptables"), ("69.10Z", "Activités juridiques (avocats, notaires…)"),
    ("62.01Z", "Programmation informatique"), ("62.02A", "Conseil en systèmes et logiciels informatiques"),
    ("70.22Z", "Conseil pour les affaires et la gestion"), ("73.11Z", "Agences de publicité"),
    ("47.11B", "Commerce d'alimentation générale"), ("96.02A", "Coiffure"),
    ("93.13Z", "Salles de sport"), ("85.59A", "Formation continue d'adultes"),
    ("25.62B", "Mécanique industrielle"), ("46.90Z", "Commerce de gros non spécialisé"),
]
DEPTS = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B", "971", "972", "973", "974", "976"]
opt_naf = "".join(f'<option value="{c}">{E(l)} ({c})</option>' for c, l in NAF_POP)
opt_dep = '<option value="">Toute la France</option>' + "".join(
    f'<option value="{d}"{" selected" if d == "69" else ""}>{d}</option>' for d in DEPTS)
art8_title = "Combien d'entreprises dans mon secteur ? Compteur gratuit par activité et département"
art8_desc = "Comptez gratuitement les entreprises actives d'une activité (code NAF) dans un département, par tranche d'effectif, à partir de la base officielle Sirene."
body = f"""
<h1>Combien d'entreprises dans mon secteur ?</h1>
<p class="lead">Choisissez une activité et un département : ce compteur gratuit interroge en direct la base officielle Sirene (via l'API Recherche d'entreprises de l'État) et vous donne le nombre d'entreprises actives. Pratique pour dimensionner une campagne de prospection, une étude de marché ou un fichier avant de le commander.</p>
<form id="cpt" class="cta" onsubmit="return false">
<p><label>Activité<br><select id="naf">{opt_naf}<option value="autre">Autre code NAF…</option></select></label></p>
<p id="autre-box" hidden><label>Code NAF (ex. 43.99C)<br><input id="naf-libre" placeholder="43.99C" maxlength="6"></label></p>
<p><label>Département<br><select id="dep">{opt_dep}</select></label></p>
<p><label>Taille<br><select id="eff">
<option value="">Toutes tailles</option>
<option value="01,02,03">1 à 9 salariés</option>
<option value="11,12">10 à 49 salariés</option>
<option value="21,22,31">50 à 249 salariés</option>
<option value="32,41,42,51,52,53">250 salariés et plus</option>
</select></label></p>
<button class="btn" id="go" type="button">Compter</button>
<p id="res" aria-live="polite"></p>
</form>
{commander_html()}
<h2>Ce que compte l'outil</h2>
<ul>
<li>Les <b>entreprises actives</b> (unités légales) dont l'activité principale correspond au code NAF choisi.</li>
<li>Avec un département : les entreprises qui ont <b>au moins un établissement</b> dans ce département.</li>
<li>La taille correspond à la <b>tranche d'effectif salarié</b> déclarée dans Sirene. Beaucoup de petites entreprises n'ont pas de tranche renseignée : elles disparaissent dès que vous filtrez par taille.</li>
<li>Le chiffre comprend les <b>entrepreneurs individuels</b> et les entreprises opposées à la prospection. Dans nos listes, ils sont retirés : comptez souvent 20 à 50 % de lignes en moins selon le secteur.</li>
</ul>
<h2>Et ensuite ?</h2>
<p>Pour obtenir la liste elle-même (nom, SIRET, adresse, effectif, chiffre d'affaires quand il est publié), deux possibilités :</p>
<ul>
<li>la générer vous-même avec <a href="https://apify.com/frscrape/french-companies-search">French Companies Search</a> (le mode « Count only » est gratuit, la liste coûte 3 $ pour 1 000 entreprises) ;</li>
<li>ou nous la commander toute faite avec les boutons ci-dessus.</li>
</ul>
<p>Voir aussi le guide <a href="liste-entreprises-secteur-chiffre-affaires.html">Liste d'entreprises par secteur et département, filtrée par chiffre d'affaires</a>.</p>
<p class="small">Source : Insee, base Sirene, via l'API Recherche d'entreprises (DINUM), Licence Ouverte 2.0. Le comptage se fait dans votre navigateur ; aucune donnée n'est enregistrée par ce site.</p>
<script>
(function(){{
  var naf=document.getElementById('naf'), box=document.getElementById('autre-box'), res=document.getElementById('res');
  naf.addEventListener('change',function(){{box.hidden=naf.value!=='autre';}});
  document.getElementById('go').addEventListener('click',function(){{
    var code=naf.value==='autre'?document.getElementById('naf-libre').value.trim().toUpperCase():naf.value;
    if(!/^\\d{{2}}\\.\\d{{2}}[A-Z]$/.test(code)){{res.textContent='Code NAF invalide : il doit ressembler à 43.99C.';return;}}
    var dep=document.getElementById('dep').value, eff=document.getElementById('eff').value;
    var q='activite_principale='+encodeURIComponent(code)+'&etat_administratif=A&per_page=1&page=1';
    if(dep) q+='&departement='+encodeURIComponent(dep);
    if(eff) q+='&tranche_effectif_salarie='+encodeURIComponent(eff);
    res.textContent='Comptage en cours…';
    fetch('https://recherche-entreprises.api.gouv.fr/search?'+q).then(function(r){{
      if(r.status===429) throw new Error('trop de requêtes, réessayez dans quelques secondes');
      if(!r.ok) throw new Error('erreur '+r.status);
      return r.json();
    }}).then(function(d){{
      var n=(d.total_results||0).toLocaleString('fr-FR');
      var lieu=dep?'dans le département '+dep:'en France';
      res.innerHTML='<b>'+n+'</b> entreprises actives '+lieu+' pour le code '+code+'.';
    }}).catch(function(e){{res.textContent='Le comptage n\\'a pas abouti ('+e.message+').';}});
  }});
}})();
</script>
"""
art8_ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Compteur d'entreprises par secteur et département",
           "applicationCategory": "BusinessApplication", "operatingSystem": "Web", "inLanguage": "fr",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "url": f"{BASE}/{ART8}"}
open(f"{OUT}/{ART8}", "w", encoding="utf-8").write(layout(ART8, art8_title, art8_desc, body, art8_ld))

others = [
    ("french-companies-search", "Entreprises par activité (code NAF), département et effectif"),
    ("french-companies-enrich", "Compléter une liste d'entreprises (nom, SIREN ou SIRET)"),
    ("french-company-financials", "Chiffre d'affaires et résultat net des entreprises"),
    ("french-website-to-siren", "Retrouver le SIREN à partir d'un site web"),
]
c_html = ""
for grp in ["Santé", "Automobile et transport", "Restauration et tourisme"]:
    c_html += f"<h3>{E(grp)}</h3>" + '<div class="cards">' + "".join(f'<a class="card" href="{p}"><h3>{E(t)}</h3><p>{E(d)}</p></a>' for p, t, d, g in PAGES if g == grp) + "</div>"
o_html = "".join(f'<li><a href="https://apify.com/frscrape/{s}">{E(t)}</a></li>' for s, t in others)
body = f"""
<h1>Listes d'établissements français, à partir des données publiques officielles</h1>
<p class="lead">Des listes prêtes à l'emploi d'EHPAD, de pharmacies, de cliniques, de centres de contrôle technique, de transporteurs, de restaurants, de boulangeries et d'hôtels, construites à partir des bases ouvertes de l'État (FINESS, Sirene, DGCCRF, Alim'confiance, Atout France, registre des transporteurs). Chaque page montre un échantillon gratuit de 20 lignes, et vous générez la liste complète pour votre zone en quelques minutes.</p>
<h2 id="listes">Listes avec échantillon gratuit</h2>
{c_html}
<h2>Guides</h2>
<ul>{"".join(f'<li><a href="{p}">{E(t)}</a></li>' for p, t in GUIDES)}</ul>
<h2>Autres outils sur les entreprises</h2>
<ul>{o_html}</ul>
<h2>Pourquoi ces listes</h2>
<ul>
<li><b>Officielles</b> : uniquement des données publiques de l'État, sous Licence Ouverte 2.0.</li>
<li><b>Sans données personnelles</b> : ni entrepreneurs individuels, ni noms de dirigeants.</li>
<li><b>À jour</b> : chaque liste est générée au moment où vous la demandez.</li>
<li><b>Paiement à l'usage</b> : de 2 à 5 $ pour 1 000 lignes, sans abonnement.</li>
</ul>
"""
open(f"{OUT}/index.html", "w", encoding="utf-8").write(layout("index.html",
    "Listes d'établissements français : EHPAD, pharmacies, contrôle technique, restaurants, hôtels",
    "Listes d'EHPAD, de pharmacies, de cliniques, de centres de contrôle technique, de transporteurs, de restaurants et d'hôtels en France, à partir des données publiques officielles. Échantillons gratuits de 20 lignes.", body))

open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
urls = [BASE + "/"] + [BASE + "/" + p[0] for p in PAGES] + [BASE + "/" + p for p, t in GUIDES]
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc><lastmod>2026-12-10</lastmod></url>\n" for u in urls) + "</urlset>\n")
import shutil; shutil.copy("style.css", f"{OUT}/style.css")
open(f"{OUT}/.nojekyll", "w").write("")
print(os.listdir(OUT), os.listdir(OUT + "/echantillons"))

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

PAGES = [
    ("liste-ehpad-paris.html", "EHPAD à Paris"),
    ("prix-controle-technique-paris.html", "Contrôle technique pas cher"),
    ("restaurants-paris-hygiene.html", "Restaurants et hygiène"),
]

def layout(path, title, desc, body, jsonld=None):
    nav = "".join(f'<a href="{p}">{E(n)}</a>' for p, n in PAGES)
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
<h2>Ce que contient la liste complète</h2>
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

# ---------- Index ----------
cards = [
    ("liste-ehpad-paris.html", "Liste des EHPAD à Paris", "Adresse, téléphone, SIRET, gestionnaire et secteur. Aussi pharmacies, cliniques et laboratoires."),
    ("prix-controle-technique-paris.html", "Contrôle technique pas cher", "Les prix centre par centre à Paris et en petite couronne, essence, diesel, électrique."),
    ("restaurants-paris-hygiene.html", "Restaurants et note d'hygiène", "Les restaurants de Paris avec leur note Alim'confiance, leur SIRET et leur chiffre d'affaires."),
]
others = [
    ("french-companies-search", "Entreprises par activité (code NAF), département et effectif"),
    ("french-companies-enrich", "Compléter une liste d'entreprises (nom, SIREN ou SIRET)"),
    ("french-company-financials", "Chiffre d'affaires et résultat net des entreprises"),
    ("french-website-to-siren", "Retrouver le SIREN à partir d'un site web"),
    ("french-road-transport-companies", "Entreprises de transport routier (registre des transporteurs)"),
    ("french-classified-accommodations", "Hôtels et campings classés (étoiles)"),
]
c_html = "".join(f'<a class="card" href="{p}"><h3>{E(t)}</h3><p>{E(s)}</p></a>' for p, t, s in cards)
o_html = "".join(f'<li><a href="https://apify.com/frscrape/{s}">{E(t)}</a></li>' for s, t in others)
body = f"""
<h1>Listes d'établissements français, à partir des données publiques officielles</h1>
<p class="lead">Des listes prêtes à l'emploi d'EHPAD, de centres de contrôle technique, de restaurants et d'entreprises, construites à partir des bases ouvertes de l'État (FINESS, Sirene, DGCCRF, Alim'confiance). Chaque page montre un échantillon gratuit de 20 lignes, et vous générez la liste complète pour votre zone en quelques minutes.</p>
<h2>Listes avec échantillon gratuit</h2>
<div class="cards">{c_html}</div>
<h2>Autres outils</h2>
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
    "Listes d'établissements français : EHPAD, contrôle technique, restaurants",
    "Listes d'EHPAD, de centres de contrôle technique, de restaurants et d'entreprises en France, à partir des données publiques officielles. Échantillons gratuits de 20 lignes.", body))

open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
urls = [BASE + "/"] + [BASE + "/" + p for p, _ in PAGES]
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc><lastmod>2026-12-03</lastmod></url>\n" for u in urls) + "</urlset>\n")
import shutil; shutil.copy("style.css", f"{OUT}/style.css")
open(f"{OUT}/.nojekyll", "w").write("")
print(os.listdir(OUT), os.listdir(OUT + "/echantillons"))

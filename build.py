"""Génère index.html (accueil : carrousel + projets à la une, 6 max) et projets.html (tous les projets, groupés).
Ajouter un projet = ajouter une entrée dans PROJECTS puis lancer : python build.py"""

import re
from pathlib import Path

DISCORD = "https://discord.gg/yqKUMMkWhr"
GITHUB = "https://github.com/Snokay"
MAX_FEATURED = 6

# kind : ap (monde Archipelago) ou mod ; status : alpha, beta, stable, standby (en pause, note_fr/note_en), dev (pas encore publié)
PROJECTS = [
    dict(id="re8", kind="ap", status="beta", featured=True, color="#c8a86a",
         title="Resident Evil Village", platform="PC · Steam",
         banner="banner_re8.jpg", hero="hero_re8.jpg", logo="re8.png", wide=True,
         fr="Objets, trésors et armes du village mélangés dans le multiworld. Objectif au choix : Mère Miranda ou les quatre Seigneurs.",
         en="Items, treasures and weapons of the village shuffled into the multiworld. Goal of your choice: Mother Miranda or the four Lords.",
         tools="REFramework · lua-apclientpp · PopTracker",
         download="https://github.com/Snokay/Archipelago-RE-Village/releases/latest",
         guide="https://github.com/Snokay/Archipelago-RE-Village/blob/main/SETUP_GUIDE.md"),
    dict(id="sb", kind="ap", status="beta", featured=True, color="#ff3fa4",
         title="Five Nights at Freddy's: Security Breach", platform="PC · Steam",
         banner="banner_sb.jpg", hero="hero_sb.jpg", logo="sb.png",
         fr="Le Pizzaplex en randomizer : cartes de sécurité, améliorations de Freddy et cadeaux deviennent des objets Archipelago.",
         en="The Pizzaplex as a randomizer: security badges, Freddy upgrades and gifts become Archipelago items.",
         tools="UE4SS · PopTracker",
         download="https://github.com/Snokay/Archipelago-FNAF-SB/releases/latest",
         guide="https://github.com/Snokay/Archipelago-FNAF-SB/blob/main/SETUP_GUIDE.md"),
    dict(id="tod", kind="ap", status="standby", featured=True, color="#ff8a2a",
         title="Ratchet & Clank: Tools of Destruction", platform="PS3 · RPCS3",
         banner="banner_tod.jpg", hero="hero_tod.jpg", logo="tod_logo.png", wide=True,
         fr="Armes progressives, gadgets et planètes en multiworld, jusqu'au Tachyon.",
         en="Progressive weapons, gadgets and planets in the multiworld, all the way to Tachyon.",
         tools="RPCS3 · PopTracker",
         note_fr="En pause : l'émulateur est trop instable pour le moment.",
         note_en="On hold: the emulator is too unstable for now.",
         download="https://github.com/Snokay/Archipelago-Ratchet-Clank-TOD/releases"),
    dict(id="sotm", kind="mod", status="stable", featured=True, color="#f5a623",
         title="SuperStar Mod · Secret of the Mimic", platform="PC · Steam",
         banner="banner_sotm.jpg", hero="hero_sotm.jpg", logo="sotm.png", wide=True,
         fr="Une difficulté extrême pour FNaF: Secret of the Mimic, inspirée du Superstar Mode de blanana pour Security Breach.",
         en="An extreme difficulty for FNaF: Secret of the Mimic, inspired by blanana's Superstar Mode for Security Breach.",
         tools="UE4SS",
         download="https://github.com/Snokay/SuperStar-Mod-FNAFSOTM/releases/latest",
         nexus="https://www.nexusmods.com/fivenightsatfreddyssecretofthemimic/mods/12"),
    dict(id="naruto", kind="ap", status="dev", featured=True, color="#ff7a1a",
         title="Naruto Shippuden: Ultimate Ninja Storm 3 Full Burst", platform="PC · Steam",
         banner="banner_naruto.jpg", hero="hero_naruto.jpg",
         fr="Personnages, coupes et boutique dans le multiworld. Pas encore de version publique : suis l'avancement sur le Discord.",
         en="Characters, cups and shop in the multiworld. No public release yet: follow the progress on the Discord."),
]
EXTRA_HERO = ["hero_re8_hall.jpg"]  # images en plus pour le carrousel

STATUS = {"alpha": ("Alpha", "Alpha"), "beta": ("Bêta", "Beta"), "stable": ("Disponible", "Available"),
          "dev": ("En développement", "In development"), "standby": ("En pause", "On hold")}
KIND = {"ap": "Archipelago", "mod": "Mod"}


def t(fr, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-fr="{fr}" data-en="{en}">{fr}</{tag}>'


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;")


def card(p, big=False, rev=False):
    fr_status, en_status = STATUS[p["status"]]
    logo = f'<img class="logo{" wide" if p.get("wide") else ""}" src="assets/{p["logo"]}" alt="">' if p.get("logo") else ""
    badge = t("Bientôt", "Coming soon", cls="badge") if p["status"] == "dev" else ""
    buttons = ""
    if p.get("download") and p.get("nexus"):
        buttons += (f'<details class="dl"><summary class="btn sm" data-fr="Télécharger ▾" data-en="Download ▾">Télécharger ▾</summary>'
                    f'<div class="menu"><a href="{p["download"]}" target="_blank" rel="noopener">GitHub</a>'
                    f'<a href="{p["nexus"]}" target="_blank" rel="noopener">Nexus Mods</a></div></details>')
    elif p.get("download"):
        buttons += f'<a class="btn sm" href="{p["download"]}" target="_blank" rel="noopener" data-fr="Télécharger" data-en="Download">Télécharger</a>'
    if p.get("guide"):
        buttons += f'<a class="btn sm ghost" href="{p["guide"]}" target="_blank" rel="noopener" data-fr="Guide d\'installation" data-en="Setup guide">Guide d\'installation</a>'
    if p["status"] == "dev":
        buttons += f'<a class="btn sm ghost" href="{DISCORD}" target="_blank" rel="noopener" data-fr="Suivre sur Discord" data-en="Follow on Discord">Suivre sur Discord</a>'
    tools = f'<p class="tools">{esc(p["tools"])}</p>' if p.get("tools") else ""
    if p.get("note_fr"):
        tools += f'\n        <p class="note" data-fr="{esc(p["note_fr"])}" data-en="{esc(p["note_en"])}">{esc(p["note_fr"])}</p>'
    return f'''
    <article class="card{" big" if big else ""}{" rev" if rev else ""}{" soon" if p["status"] == "dev" else ""}" data-kind="{p["kind"]}" style="--c:{p["color"]}">
      <div class="banner"><img src="assets/{p["banner"]}" alt="{esc(p["title"])}" loading="lazy">{logo}{badge}</div>
      <div class="body">
        <div class="tags"><span class="tag">{KIND[p["kind"]]}</span><span class="tag hl" data-fr="{fr_status}" data-en="{en_status}">{fr_status}</span><span class="tag">{p["platform"]}</span></div>
        <h3>{esc(p["title"])}</h3>
        <p data-fr="{esc(p["fr"])}" data-en="{esc(p["en"])}">{esc(p["fr"])}</p>
        {tools}
        <div class="row">{buttons}</div>
      </div>
    </article>'''


def page(title, active, body, extra_js=""):
    nav = [("index.html#projets", "Projets", "Projects", "home"), ("projets.html", "Tous les projets", "All projects", "all"),
           ("index.html#comment", "Comment jouer", "How to play", ""), ("index.html#aide", "Aide", "Help", ""),
           ("index.html#credits", "Crédits", "Credits", "")]
    links = "".join(f'<a href="{h}"{" class=\"on\"" if a and a == active else ""} data-fr="{fr}" data-en="{en}">{fr}</a>'
                    for h, fr, en, a in nav)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="Archipelago worlds and mods by Snokayy: Resident Evil Village, FNaF Security Breach, Ratchet &amp; Clank, Secret of the Mimic.">
<meta property="og:title" content="Snokayy · Archipelago &amp; mods">
<meta property="og:image" content="assets/logo.png">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="assets/logo.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="stylesheet" href="style.css">
</head>
<body class="{active}">
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="index.html"><img class="mark" src="assets/logo_sm.png" alt=""><span>Snokayy<small>Archipelago &amp; mods</small></span></a>
    <nav>{links}
      <button id="lang" class="lang" aria-label="Language">EN</button>
      <a class="btn sm" href="{DISCORD}" target="_blank" rel="noopener">Discord</a>
    </nav>
  </div>
</header>
{body}
<footer>
  <div class="wrap foot">
    <a class="brand" href="index.html"><img class="mark" src="assets/logo_sm.png" alt=""><span>Snokayy</span></a>
    {t("Projets de fan indépendants, non affiliés à Archipelago.", "Independent fan projects, not affiliated with Archipelago.", cls="muted")}
    <span><a href="{DISCORD}" target="_blank" rel="noopener">Discord</a> · <a href="{GITHUB}" target="_blank" rel="noopener">GitHub</a></span>
  </div>
</footer>
<script src="site.js"></script>
</body>
</html>
'''


def index():
    featured = [p for p in PROJECTS if p.get("featured")][:MAX_FEATURED]
    slides = [(p["hero"], p["title"], p["color"]) for p in PROJECTS if p.get("hero")] + \
             [(h, "Resident Evil Village", "#c8a86a") for h in EXTRA_HERO]
    imgs = "".join(f'<img src="assets/{h}" alt=""{" class=\"on\"" if i == 0 else ""} data-title="{esc(n)}" data-c="{c}">'
                   for i, (h, n, c) in enumerate(slides))
    dots = "".join(f'<button aria-label="{esc(n)}"{" class=\"on\"" if i == 0 else ""}></button>' for i, (_h, n, _c) in enumerate(slides))
    n_ap = sum(p["kind"] == "ap" for p in PROJECTS)
    first, rest = featured[0], featured[1:]
    # une carte seule sur la dernière ligne de la grille (3 colonnes) passe en grand, image à droite
    grid, last = (rest[:-1], rest[-1:]) if len(rest) % 3 == 1 else (rest, [])
    body = f'''
<section class="hero">
  <div class="slides" aria-hidden="true">{imgs}</div>
  <div class="wrap hero-in">
    {t("Mondes Archipelago · Mods", "Archipelago worlds · Mods", "p", "eyebrow")}
    <h1 data-fr="Tes jeux préférés,<br><span>en multiworld.</span>" data-en="Your favorite games,<br><span>in a multiworld.</span>">Tes jeux préférés,<br><span>en multiworld.</span></h1>
    {t("Des mondes Archipelago et des mods faits avec soin. Chaque projet a son launcher : il installe tout, se met à jour tout seul et lance le jeu.", "Archipelago worlds and mods made with care. Every project has its own launcher: it installs everything, updates itself and starts the game.", "p", "lead")}
    <div class="row">
      <a class="btn" href="#projets" data-fr="Voir les projets" data-en="Browse projects">Voir les projets</a>
      <a class="btn ghost" href="{DISCORD}" target="_blank" rel="noopener" data-fr="Rejoindre le Discord" data-en="Join the Discord">Rejoindre le Discord</a>
    </div>
    <dl class="stats">
      <div><dt>{len(PROJECTS)}</dt><dd data-fr="projets" data-en="projects">projets</dd></div>
      <div><dt>{n_ap}</dt><dd data-fr="mondes Archipelago" data-en="Archipelago worlds">mondes Archipelago</dd></div>
      <div><dt data-fr="1&nbsp;clic" data-en="1&nbsp;click">1&nbsp;clic</dt><dd data-fr="installation et mises à jour" data-en="setup and updates">installation et mises à jour</dd></div>
      <div><dt>FR · EN</dt><dd data-fr="launchers et guides" data-en="launchers and guides">launchers et guides</dd></div>
    </dl>
  </div>
  <div class="wrap slide-ui"><span class="now"></span><div class="dots">{dots}</div></div>
</section>

<main class="wrap">
<section id="projets">
  <div class="head">
    <div>{t("À la une", "Featured", "p", "kicker")}<h2 data-fr="Projets" data-en="Projects">Projets</h2></div>
    <a class="btn ghost" href="projets.html" data-fr="Tous les projets →" data-en="All projects →">Tous les projets →</a>
  </div>
  <div class="featured">{card(first, big=True)}</div>
  <div class="grid">{"".join(card(p) for p in grid)}</div>
  {"".join(f'<div class="featured">{card(p, big=True, rev=True)}</div>' for p in last)}
</section>

<section id="comment">
  <h2 data-fr="Comment jouer" data-en="How to play">Comment jouer</h2>
  <ol class="steps">
    <li><b>1</b>{t("Télécharge le launcher", "Download the launcher", "h4")}
      {t("Sur la page de téléchargement du projet, prends le zip « launcher » et décompresse-le où tu veux.", "On the project's download page, grab the “launcher” zip and unzip it anywhere.", "p")}</li>
    <li><b>2</b>{t("Installe en un clic", "Install in one click", "h4")}
      {t("Le launcher trouve le jeu, installe le mod et l'apworld, et se met à jour tout seul ensuite.", "The launcher finds the game, installs the mod and the apworld, then keeps itself up to date.", "p")}</li>
    <li><b>3</b>{t("Rejoins la room", "Join the room", "h4")}
      {t("Prépare ton YAML dans le launcher, puis entre l'adresse de la room et ton nom de slot : le jeu se lance et se connecte.", "Make your YAML in the launcher, then enter the room address and your slot name: the game starts and connects.", "p")}</li>
  </ol>
</section>

<section id="aide" class="cta">
  <div>
    <h2 data-fr="Un problème ?" data-en="Having a problem?">Un problème ?</h2>
    {t("Ces projets ne sont pas affiliés à Archipelago : ne demande pas d'aide sur le Discord officiel d'Archipelago. Rejoins notre Discord ou ouvre un rapport (issue) sur la page GitHub du projet. Le bouton « Rapport de bug » des launchers prépare les journaux à joindre.", "These projects are not affiliated with Archipelago: please don't ask for help on the official Archipelago Discord. Join our Discord or open an issue on the project's GitHub page. The launchers' “Bug report” button gathers the logs to attach.", "p")}
  </div>
  <div class="row">
    <a class="btn" href="{DISCORD}" target="_blank" rel="noopener">Discord</a>
    <a class="btn ghost" href="{GITHUB}" target="_blank" rel="noopener">GitHub</a>
  </div>
</section>

<section id="credits">
  <h2 data-fr="Crédits" data-en="Credits">Crédits</h2>
  <div class="cols">
    <div class="box">{t("Projets", "Projects", "h4")}
      <p data-fr="Par <b>Snokayy</b>. Outils utilisés : {TOOLS}." data-en="By <b>Snokayy</b>. Tools used: {TOOLS}.">Par <b>Snokayy</b>.</p></div>
    <div class="box">{t("IA", "AI", "h4")}
      {t("Ces projets sont développés avec l'aide d'une IA (Claude). Ce n'est pas du vibe coding : je relis et vérifie le code, et les versions sont testées en jeu, par moi ou par les joueurs testeurs.", "These projects are developed with AI assistance (Claude). This is not vibe coding: I review and verify the code, and releases are tested in-game, by me or by player testers.", "p")}</div>
    <div class="box">{t("Mentions", "Notice", "h4")}
      {t("Projets de fan indépendants, non affiliés à Archipelago, Capcom, Scott Cawthon, Steel Wool Studios, Insomniac Games, Sony, CyberConnect2 ou Bandai Namco. Aucun fichier des jeux n'est distribué : il faut posséder le jeu. Les images des jeux appartiennent à leurs ayants droit.", "Independent fan projects, not affiliated with Archipelago, Capcom, Scott Cawthon, Steel Wool Studios, Insomniac Games, Sony, CyberConnect2 or Bandai Namco. No game files are distributed: you need to own the game. Game images belong to their respective owners.", "p")}</div>
  </div>
</section>
</main>'''
    return page("Snokayy · Archipelago & mods", "home", body)


TOOLS = ", ".join(f"<a href='{u}' target='_blank' rel='noopener'>{n}</a>" for n, u in (
    ("Archipelago", "https://archipelago.gg"), ("UE4SS", "https://github.com/UE4SS-RE/RE-UE4SS"),
    ("REFramework", "https://github.com/praydog/REFramework"),
    ("lua-apclientpp", "https://github.com/black-sliver/lua-apclientpp"),
    ("PopTracker", "https://github.com/black-sliver/PopTracker")))


def all_projects():
    groups = [("Mondes Archipelago", "Archipelago worlds", [p for p in PROJECTS if p["kind"] == "ap" and p["status"] != "dev"]),
              ("Mods", "Mods", [p for p in PROJECTS if p["kind"] == "mod" and p["status"] != "dev"]),
              ("En développement", "In development", [p for p in PROJECTS if p["status"] == "dev"])]
    sections = "".join(f'''
<section class="group">
  <div class="group-head"><h2 data-fr="{fr}" data-en="{en}">{fr}</h2><span class="count">{len(ps)}</span></div>
  <div class="grid">{"".join(card(p) for p in ps)}</div>
</section>''' for fr, en, ps in groups if ps)
    body = f'''
<section class="page-head">
  <div class="wrap">
    <a class="back" href="index.html" data-fr="← Accueil" data-en="← Home">← Accueil</a>
    <h1 data-fr="Tous les projets" data-en="All projects">Tous les projets</h1>
    {t("Mondes Archipelago, mods et projets en cours, au même endroit.", "Archipelago worlds, mods and work in progress, all in one place.", "p", "lead")}
    <div class="filters">
      <button class="on" data-filter="all" data-fr="Tous" data-en="All">Tous</button>
      <button data-filter="ap">Archipelago</button>
      <button data-filter="mod" data-fr="Mods" data-en="Mods">Mods</button>
    </div>
  </div>
</section>
<main class="wrap">{sections}
</main>'''
    return page("Tous les projets · Snokayy", "all", body)


def english(html):
    """Texte anglais par défaut dans le HTML (le script passe en français si le navigateur est en français)."""
    pat = re.compile(r'(<(\w+)\b[^>]*?\bdata-en="([^"]*)"[^>]*>)(.*?)(</\2>)', re.S)
    return pat.sub(lambda m: m.group(1) + m.group(3) + m.group(5), html)


if __name__ == "__main__":
    here = Path(__file__).parent
    (here / "index.html").write_text(english(index()), encoding="utf-8")
    (here / "projets.html").write_text(english(all_projects()), encoding="utf-8")
    print("index.html + projets.html générés")

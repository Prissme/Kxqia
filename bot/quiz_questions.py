"""Banque de questions du quiz : (question, réponse affichée, autres réponses acceptées).

Pour ajouter une question, ajoute simplement une ligne.
"""

QUESTIONS: list[tuple[str, str, tuple[str, ...]]] = [
    # Géographie
    ("Quelle est la capitale de l'Australie ?", "Canberra", ()),
    ("Quelle est la capitale du Canada ?", "Ottawa", ()),
    ("Quelle est la capitale du Japon ?", "Tokyo", ()),
    ("Quelle est la capitale de l'Espagne ?", "Madrid", ()),
    ("Quelle est la capitale de l'Italie ?", "Rome", ()),
    ("Quelle est la capitale du Portugal ?", "Lisbonne", ("lisboa",)),
    ("Quelle est la capitale de l'Égypte ?", "Le Caire", ()),
    ("Quelle est la capitale du Maroc ?", "Rabat", ()),
    ("Quelle est la capitale de la Norvège ?", "Oslo", ()),
    ("Quelle est la capitale de la Grèce ?", "Athènes", ()),
    ("Quel est le plus grand océan du monde ?", "Pacifique", ("océan pacifique",)),
    ("Quel est le plus petit pays du monde ?", "Vatican", ("cité du vatican",)),
    ("Quel est le plus grand pays du monde par sa superficie ?", "Russie", ()),
    ("Dans quel pays se trouve le Machu Picchu ?", "Pérou", ()),
    ("Quel fleuve traverse Paris ?", "La Seine", ()),
    ("Quel fleuve traverse Liège ?", "La Meuse", ()),
    ("Quel est le plus haut sommet du monde ?", "Everest", ("mont everest",)),
    ("Sur quel continent se trouve le désert du Sahara ?", "Afrique", ()),
    ("Quel pays a la forme d'une botte ?", "Italie", ()),
    ("De quel pays la ville de Marrakech fait-elle partie ?", "Maroc", ()),
    # Histoire
    ("En quelle année l'homme a-t-il marché sur la Lune pour la première fois ?", "1969", ()),
    ("En quelle année le mur de Berlin est-il tombé ?", "1989", ()),
    ("En quelle année a commencé la Révolution française ?", "1789", ()),
    ("En quelle année la Première Guerre mondiale a-t-elle commencé ?", "1914", ()),
    ("En quelle année la Seconde Guerre mondiale s'est-elle terminée ?", "1945", ()),
    ("En quelle année la Belgique est-elle devenue indépendante ?", "1830", ()),
    ("En quelle année Christophe Colomb a-t-il atteint l'Amérique ?", "1492", ()),
    ("Quel empereur français a été exilé à Sainte-Hélène ?", "Napoléon", ("napoléon bonaparte", "bonaparte", "napoléon 1er")),
    ("Quel peuple de l'Antiquité a construit les pyramides de Gizeh ?", "Les Égyptiens", ("égyptien",)),
    ("Quel roi de France était surnommé le Roi-Soleil ?", "Louis XIV", ("louis 14",)),
    ("Quel paquebot a coulé en 1912 après avoir heurté un iceberg ?", "Titanic", ()),
    # Sciences
    ("Quelle planète est surnommée la planète rouge ?", "Mars", ()),
    ("Quelle est la plus grande planète du système solaire ?", "Jupiter", ()),
    ("Quelle planète est la plus proche du Soleil ?", "Mercure", ()),
    ("Quel est le symbole chimique de l'or ?", "Au", ()),
    ("Quel est le symbole chimique du fer ?", "Fe", ()),
    ("Quelle est la formule chimique de l'eau ?", "H2O", ()),
    ("Quel gaz les plantes absorbent-elles pour la photosynthèse ?", "Dioxyde de carbone", ("co2", "gaz carbonique")),
    ("Combien d'os compte le squelette d'un adulte ?", "206", ()),
    ("Quel est le plus grand organe du corps humain ?", "La peau", ()),
    ("Quel organe pompe le sang dans le corps ?", "Le cœur", ()),
    ("À combien de degrés Celsius l'eau bout-elle au niveau de la mer ?", "100", ("cent",)),
    ("Qui a formulé la théorie de la relativité ?", "Einstein", ("albert einstein",)),
    ("Quel savant a découvert la pénicilline ?", "Fleming", ("alexander fleming",)),
    ("Quel est l'animal terrestre le plus rapide ?", "Le guépard", ()),
    ("Quel est le plus grand animal du monde ?", "La baleine bleue", ("rorqual bleu",)),
    ("Combien de pattes a une araignée ?", "8", ("huit",)),
    ("Quel est le seul mammifère capable de voler ?", "La chauve-souris", ()),
    # Arts et culture
    ("Qui a peint la Joconde ?", "Léonard de Vinci", ("de vinci", "vinci", "leonardo da vinci")),
    ("Qui a écrit « Les Misérables » ?", "Victor Hugo", ("hugo",)),
    ("Qui a écrit « Roméo et Juliette » ?", "Shakespeare", ("william shakespeare",)),
    ("Qui a écrit « Le Petit Prince » ?", "Antoine de Saint-Exupéry", ("saint exupery",)),
    ("Quel peintre néerlandais s'est coupé une partie de l'oreille ?", "Van Gogh", ("vincent van gogh",)),
    ("Quel dessinateur belge a créé Tintin ?", "Hergé", ("georges remi",)),
    ("Quel est le nom du chien de Tintin ?", "Milou", ()),
    ("Quel compositeur sourd a écrit la 9e symphonie avec l'Ode à la joie ?", "Beethoven", ("ludwig van beethoven",)),
    ("Combien de cordes a une guitare classique ?", "6", ("six",)),
    ("Dans quel musée parisien est exposée la Joconde ?", "Le Louvre", ("musée du louvre",)),
    ("Dans la mythologie grecque, qui est le roi des dieux ?", "Zeus", ()),
    ("Dans la mythologie romaine, qui est le dieu de la guerre ?", "Mars", ()),
    # Sport, jeux et divers
    ("Combien de joueurs une équipe de football a-t-elle sur le terrain ?", "11", ("onze",)),
    ("Quel pays a remporté la Coupe du monde de football 2018 ?", "France", ()),
    ("Tous les combien d'années les Jeux olympiques d'été ont-ils lieu ?", "4", ("quatre", "4 ans", "quatre ans")),
    ("Dans quel sport utilise-t-on un volant ?", "Badminton", ()),
    ("Combien de cases compte un échiquier ?", "64", ()),
    ("Quelle pièce d'échecs se déplace en forme de L ?", "Le cavalier", ()),
    ("Combien de cartes contient un jeu classique sans jokers ?", "52", ()),
    ("Quelle couleur obtient-on en mélangeant du bleu et du jaune ?", "Vert", ()),
    ("Combien de côtés a un hexagone ?", "6", ("six",)),
    ("Combien font 12 × 12 ?", "144", ()),
    ("Quelle est la monnaie du Japon ?", "Le yen", ()),
    ("Quelle est la monnaie du Royaume-Uni ?", "La livre sterling", ("livre", "pound")),
]


# Questions très difficiles : plus rares, 30 points
HARD_QUESTIONS: list[tuple[str, str, tuple[str, ...]]] = [
    ("Quelle est la capitale du Kazakhstan ?", "Astana", ("nur sultan", "noursoultan")),
    ("Quelle est la capitale de la Birmanie (Myanmar) ?", "Naypyidaw", ("nay pyi taw", "naypyitaw")),
    ("Quelle est la capitale de la Mongolie ?", "Oulan-Bator", ("ulaanbaatar", "ulan bator")),
    ("Quelle est la capitale du Burkina Faso ?", "Ouagadougou", ()),
    ("Quelle est la capitale de la Nouvelle-Zélande ?", "Wellington", ()),
    ("Quelle est la capitale du Nigeria ?", "Abuja", ()),
    ("Quelle est la capitale de la Suisse ?", "Berne", ("bern",)),
    ("Quelle est la capitale de la Turquie ?", "Ankara", ()),
    ("Quel est le plus long fleuve d'Europe ?", "La Volga", ()),
    ("Quel est le lac le plus profond du monde ?", "Le Baïkal", ()),
    ("Quel désert s'étend sur la Mongolie et le nord de la Chine ?", "Gobi", ("désert de gobi",)),
    ("Quel détroit sépare l'Espagne du Maroc ?", "Gibraltar", ("détroit de gibraltar",)),
    ("Quel pays compte le plus d'îles au monde ?", "Suède", ("la suède",)),
    ("Quel pays compte le plus de fuseaux horaires, territoires d'outre-mer inclus ?", "France", ()),
    ("Quel est le pays le plus peuplé d'Afrique ?", "Nigeria", ("le nigeria",)),
    ("Quel est le plus long fleuve de France ?", "La Loire", ()),
    ("En quelle année a eu lieu la bataille de Waterloo ?", "1815", ()),
    ("En quelle année les Ottomans ont-ils pris Constantinople ?", "1453", ()),
    ("En quelle année a eu lieu la bataille de Marignan ?", "1515", ()),
    ("En quelle année Charlemagne a-t-il été couronné empereur ?", "800", ()),
    ("En quelle année a été signé le traité de Rome, qui a créé la CEE ?", "1957", ()),
    ("Quels traités ont mis fin à la guerre de Trente Ans en 1648 ?", "Westphalie", ("traités de westphalie", "traité de westphalie", "paix de westphalie")),
    ("Qui fut le premier empereur romain ?", "Auguste", ("octave", "octavien")),
    ("Qui fut le dernier tsar de Russie ?", "Nicolas II", ("nicolas 2",)),
    ("Qui a découvert la radioactivité en 1896 ?", "Becquerel", ("henri becquerel",)),
    ("Qui a découvert l'électron en 1897 ?", "Thomson", ("j j thomson", "joseph john thomson")),
    ("Qui fut la première femme à recevoir un prix Nobel ?", "Marie Curie", ("curie",)),
    ("Quel Belge a inventé le saxophone ?", "Adolphe Sax", ("sax",)),
    ("Quel est le numéro atomique de l'or ?", "79", ()),
    ("Quel est le symbole chimique du tungstène ?", "W", ()),
    ("Quel est le symbole chimique du potassium ?", "K", ()),
    ("En dehors du mercure, quel élément est liquide à 20 °C ?", "Brome", ("le brome",)),
    ("Quelle est la plus grande lune de Saturne ?", "Titan", ()),
    ("Quelle est la lune galiléenne de Jupiter la plus proche de la planète ?", "Io", ()),
    ("Quel est l'os le plus long du corps humain ?", "Le fémur", ()),
    ("Quel est le plus petit os du corps humain ?", "L'étrier", ()),
    ("Le manque de quelle vitamine provoque le scorbut ?", "Vitamine C", ("c",)),
    ("Qui a écrit « Les Fleurs du mal » ?", "Baudelaire", ("charles baudelaire",)),
    ("Qui a écrit « L'Étranger » ?", "Camus", ("albert camus",)),
    ("Qui a écrit « Don Quichotte » ?", "Cervantès", ("miguel de cervantes",)),
    ("Qui a écrit « La Divine Comédie » ?", "Dante", ("dante alighieri",)),
    ("Qui a peint « Guernica » ?", "Picasso", ("pablo picasso",)),
    ("Qui a peint « Les Ménines » ?", "Vélasquez", ("velazquez", "diego velazquez")),
    ("Qui a composé « Les Quatre Saisons » ?", "Vivaldi", ("antonio vivaldi",)),
    ("Quel architecte a conçu la Sagrada Família ?", "Gaudí", ("antoni gaudi",)),
    ("Combien de lettres compte l'alphabet grec ?", "24", ("vingt quatre",)),
    ("Combien font 17 × 23 ?", "391", ()),
    ("Quel est le plus petit nombre premier supérieur à 100 ?", "101", ()),
]


# Questions supplémentaires (fichier séparé, format texte) — sans doublons
from bot.quiz_questions_extra import HARD as _HARD_LINES, NORMAL as _NORMAL_LINES, parse as _parse  # noqa: E402


def _merge(target: list, extra: list) -> None:
    seen = {question for question, _, _ in QUESTIONS + HARD_QUESTIONS}
    for item in extra:
        if item[0] not in seen:
            seen.add(item[0])
            target.append(item)


_merge(QUESTIONS, _parse(_NORMAL_LINES))
_merge(HARD_QUESTIONS, _parse(_HARD_LINES))


# Questions à thèmes : football, animés, Brawl Stars, christianisme, islam
from bot.quiz_questions_themes import THEMES_HARD as _THEMES_HARD, THEMES_NORMAL as _THEMES_NORMAL  # noqa: E402

_merge(QUESTIONS, _THEMES_NORMAL)
_merge(HARD_QUESTIONS, _THEMES_HARD)

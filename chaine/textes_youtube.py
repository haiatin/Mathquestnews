"""Un seul fichier à copier par film : titre, description et commentaire à épingler de chaque vidéo YouTube, dans films/<film>/youtube.txt. Usage : textes_youtube.py"""
import pathlib
F = pathlib.Path(__file__).resolve().parent.parent / "films"
FILMS = {
    "messi-le-doigt-vers-le-ciel": [
        ("FILM COMPLET", "film", "À qui parle Messi quand il montre le ciel ?", "Qui a cru en vous avant tout le monde ? Écrivez son prénom ici 👇"),
        ("SHORT 1", "vertical_1", "À qui parle Messi avant le penalty ?", "« Mamie » : vous l'entendez, vous aussi ? 👀 Toute l'histoire est dans le film complet, sur la chaîne."),
        ("SHORT 2", "vertical_2", "Deux mots de sa grand-mère ont tout changé pour Messi", "Une seule personne a cru en lui : Celia. Et vous, c'était qui ? ❤️"),
        ("SHORT 3", "vertical_3", "Messi : 4 finales perdues. Il a tout arrêté.", "Après 4 finales perdues, vous auriez arrêté ? Oui ou non 👇")],
    "djokovic-le-mur": [
        ("FILM COMPLET", "film", "Il jouait là où les bombes tombaient : l'histoire de Novak Djokovic", "Regardez bien la dernière image. Vous avez vu le mur ? 🧱 Dites-moi quelle scène vous a le plus touché 👇"),
        ("SHORT 1", "vertical_1", "Djokovic jouait là où les bombes tombaient", "Vous auriez joué, vous ? Oui ou non 👇 Toute l'histoire est dans le film complet, sur la chaîne."),
        ("SHORT 2", "vertical_2", "Djokovic : le sac d'un enfant de 6 ans a tout changé", "Qui a cru en vous avant tout le monde ? Écrivez son prénom ici ❤️"),
        ("SHORT 3", "vertical_3", "Quand ils crient « Roger », Djokovic entend « Novak »", "Et vous, vous entendez quoi quand on crie contre vous ? 👇")]}
# YouTube : 500 caractères au plus en tout ; un tag qui contient une espace compte deux caractères de plus (guillemets)
TAGS = {("messi-le-doigt-vers-le-ciel", "film"): "messi, lionel messi, leo messi, histoire de messi, messi grand-mère, messi documentaire, documentaire football, messi doigt vers le ciel, messi enfance, messi rosario, celia messi, messi argentine, messi coupe du monde 2022, messi barcelone, messi psg, messi inter miami, messi 2026, documentaire messi français, biographie messi, histoire vraie football, mesi, avant la gloire",
        ("messi-le-doigt-vers-le-ciel", "vertical_1"): "messi, lionel messi, messi penalty, messi finale 2022, messi regarde le ciel, messi grand-mère, celia messi, ça peut être aujourd'hui mamie, montiel penalty, argentine france 2022, coupe du monde 2022, messi argentine, histoire de messi, mesi, avant la gloire",
        ("messi-le-doigt-vers-le-ciel", "vertical_2"): "messi, lionel messi, messi grand-mère, celia messi, messi enfance, messi enfant, messi rosario, messi grandoli, messi 4 ans, premier match de messi, histoire de messi, histoire vraie football, mesi, avant la gloire",
        ("messi-le-doigt-vers-le-ciel", "vertical_3"): "messi, lionel messi, messi finale perdue, messi 2014, messi copa america 2015, messi copa america 2016, messi retraite argentine, messi pleure, messi copa america 2021, messi coupe du monde, messi argentine, histoire de messi, mesi, avant la gloire"}
for film, videos in FILMS.items():
    o = []
    for nom, fichier, titre, commentaire in videos:
        d = (F / film / "descriptions" / f"{fichier}.txt").read_text().strip(); assert len(titre) <= 100 and len(d) <= 5000 and not set("<>") & set(titre + d), (film, nom)
        tags = TAGS.get((film, fichier), ""); L = [t.strip() for t in tags.split(",") if t.strip()]; n = sum(len(t) + 2 * (" " in t) for t in L) + max(0, len(L) - 1); assert n <= 500 and len(set(L)) == len(L), n
        if L: print(nom, len(L), "tags,", n, "caractères")
        o.append(f"{'=' * 20} {nom} {'=' * 20}\n\n--- TITRE ---\n{titre}\n\n--- DESCRIPTION ---\n{d}\n\n--- COMMENTAIRE À ÉPINGLER ---\n{commentaire}\n" + (f"\n--- TAGS ---\n{tags}\n" if tags else ""))
    (F / film / "youtube.txt").write_text("\n\n".join(o)); print(film, [(v[0], len(v[2])) for v in videos])

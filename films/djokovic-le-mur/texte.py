"""Le texte du film « Le mur » : (chapitre, [(ce qu'on lit, ce que la voix dit si c'est différent, ce qu'on voit), ...]) puis les trois verticales.
`python texte.py` écrit script.md."""
CHAPITRES = [
("La bombe d'hier", [
 ("Une bombe est tombée ici, cette nuit.", None, "maquette : un court de tennis au petit matin, un cratère, la poussière. Texte : BELGRADE, 1999"),
 ("Et ce matin, un garçon de 11 ans vient y jouer au tennis.", "Et ce matin, un garçon de onze ans vient y jouer au tennis.", "le petit joueur entre, sa raquette à la main"),
 ("Ce n'est pas un hasard. C'est le plan de son entraîneuse.", None, "maquette : une femme aux cheveux gris regarde une carte de la ville"),
 ("Si on a bombardé ici hier, se disent-ils, on ne bombardera sans doute pas aujourd'hui.", None, "carte de Belgrade : un point rouge, puis un court dessiné dessus"),
 ("Ce garçon va gagner plus de Grands Chelems qu'aucun autre homme.", None, "vraie photo : Djokovic avec une coupe ; compteur 24"),
 ("Et son meilleur partenaire n'était pas un joueur. C'était un mur.", None, "titre : LE MUR"),
]),
("La montagne", [
 ("Novak Djokovic naît à Belgrade, le 22 mai 1987.", "Novak Djokovitch naît à Belgrade, le vingt-deux mai mille neuf cent quatre-vingt-sept.", "carte : Belgrade"),
 ("Ses parents tiennent une pizzeria à la montagne, à Kopaonik.", None, "carte : Kopaonik ; maquette : le petit restaurant, la fumée du four"),
 ("Juste devant, il y a trois courts de tennis. Et un mur.", None, "maquette : les courts, le mur au fond"),
 ("Été 1993. Une entraîneuse remarque un petit garçon, accroché au grillage.", "Été mille neuf cent quatre-vingt-treize. Une entraîneuse remarque un petit garçon, accroché au grillage.", "maquette : l'enfant de dos, les mains sur le grillage"),
 ("Elle s'appelle Jelena Genčić. Elle a déjà formé Monica Seles.", "Elle s'appelle Yéléna Guèntchitch. Elle a déjà formé Monica Sélèche.", "maquette : l'entraîneuse, cheveux gris, survêtement"),
 ("Elle l'invite. Le lendemain, il arrive avec un sac.", None, "un grand sac, un tout petit garçon"),
 ("Dedans : une raquette, une serviette, de l'eau, une banane, un t-shirt sec, un bandeau et une casquette.", None, "maquette vue du dessus : les objets se posent un par un"),
 ("« Qui a préparé ton sac ? Ta mère ? » « Non. C'est moi qui joue au tennis, pas ma mère. »", None, "la réplique, en grand"),
 ("Il a 6 ans.", "Il a six ans.", "le chiffre 6, seul"),
 ("Elle va voir ses parents. « Vous avez un enfant en or. »", None, "maquette : la table du restaurant, la lampe s'allume sur l'enfant"),
]),
("La coupe", [
 ("Cet été-là, à la télé, un homme gagne Wimbledon. Il s'appelle Pete Sampras.", "Cet été-là, à la télé, un homme gagne Wimbledonne. Il s'appelle Pite Sammprass.", "maquette : un vieux téléviseur, l'enfant assis devant"),
 ("Alors, dans sa chambre, Novak fabrique la coupe. Avec ce qu'il trouve.", None, "maquette : une coupe bricolée"),
 ("Devant le miroir, il la lève : « Je suis Novak Djokovic, champion de Wimbledon. »", "Devant le miroir, il la lève : « Je suis Novak Djokovitch, champion de Wimbledonne. »", "le miroir : l'enfant et sa coupe, de dos"),
 ("Jelena l'entraîne pendant 6 ans. Elle lui apprend les coups. Et elle lui apprend à penser.", "Yéléna l'entraîne pendant six ans. Elle lui apprend les coups. Et elle lui apprend à penser.", "maquette : l'entraîneuse et l'enfant, côte à côte"),
 ("À Belgrade, l'hiver, un club vide sa piscine. Au fond, on déroule un tapis, et on pose un filet.", None, "maquette : la piscine se vide, le tapis vert se déroule"),
 ("Les enfants jouent entre les murs, à 45 centimètres des lignes. Novak est l'un d'eux.", "Les enfants jouent entre les murs, à quarante-cinq centimètres des lignes. Novak est l'un d'eux.", "la caméra descend dans la piscine vide"),
]),
("78 jours", [
 ("24 mars 1999. C'est la guerre du Kosovo. L'OTAN bombarde la Yougoslavie.", "Vingt-quatre mars mille neuf cent quatre-vingt-dix-neuf. C'est la guerre du Kosovo. L'Otan bombarde la Yougoslavie.", "carte ; la lumière s'éteint"),
 ("En pleine nuit, une explosion réveille la famille. Tout le monde court vers un abri.", None, "maquette : l'immeuble, une fenêtre s'éclaire en orange"),
 ("Novak se retrouve seul, dans la rue noire. Au-dessus du toit, un avion passe.", None, "maquette : l'enfant minuscule, l'ombre d'un triangle"),
 ("Le jour, Jelena cherche où les bombes sont tombées. Et c'est là qu'elle choisit le court.", "Le jour, Yéléna cherche où les bombes sont tombées. Et c'est là qu'elle choisit le court.", "retour à la carte du début"),
 ("Sa propre sœur a été tuée. Elle continue quand même.", None, "maquette : une chaise vide, un manteau"),
 ("Ils jouent jusqu'à 5 heures par jour.", "Ils jouent jusqu'à cinq heures par jour.", "le bruit de la balle, seul"),
 ("Le 22 mai, au club, on lui chante « Joyeux anniversaire ». Un raid commence. Il a 12 ans.", "Le vingt-deux mai, au club, on lui chante « Joyeux anniversaire ». Un raid commence. Il a douze ans.", "maquette : le gâteau, les bougies s'éteignent d'un coup"),
 ("Après 78 jours, les bombes s'arrêtent. À la montagne, les trois courts sont détruits.", "Après soixante-dix-huit jours, les bombes s'arrêtent. À la montagne, les trois courts sont détruits.", "compteur 78 ; maquette : les courts en ruine"),
 ("Et le mur ? On y reviendra.", None, "noir ; une balle rebondit"),
]),
("Dix marks", [
 ("Un jour, son père pose un billet sur la table. 10 marks.", "Un jour, son père pose un billet sur la table. Dix marks.", "maquette : la table, un billet, cinq chaises"),
 ("« C'est tout ce qu'on a. »", None, "la phrase, en grand"),
 ("Alors il emprunte, à des taux élevés. Pour que Novak continue.", None, "des feuilles de dettes s'empilent"),
 ("Jelena appelle un ami en Allemagne. Son académie refuse les moins de 14 ans. Pour Novak, il dit oui.", "Yéléna appelle un ami en Allemagne. Son académie refuse les moins de quatorze ans. Pour Novak, il dit oui.", "maquette : un vieux téléphone"),
 ("Septembre 1999. Trois mois après les dernières bombes, Novak quitte la maison. Il a 12 ans.", "Septembre mille neuf cent quatre-vingt-dix-neuf. Trois mois après les dernières bombes, Novak quitte la maison. Il a douze ans.", "carte : la ligne Belgrade → Munich"),
]),
("Le champion qui s'écroule", [
 ("À 20 ans, il gagne l'Open d'Australie. Le monde découvre son nom.", "À vingt ans, il gagne l'Open d'Australie. Le monde découvre son nom.", "vraie photo de l'époque"),
 ("Mais devant lui, il y a Federer et Nadal. Et son propre corps le lâche.", "Mais devant lui, il y a Fédéreur et Nadal. Et son propre corps le lâche.", "vraies photos"),
 ("2010, Melbourne. En plein match, il n'arrive plus à respirer. On parle d'asthme.", "Deux mille dix, Melbourne. En plein match, il n'arrive plus à respirer. On parle d'asthme.", "maquette : la figurine pliée en deux"),
 ("Chez lui, devant sa télé, un médecin serbe n'y croit pas. Pour lui, le problème est dans l'assiette.", None, "maquette : un salon, une télé, une assiette de pain"),
 ("Novak arrête le gluten. Et l'année suivante, tout change.", None, "le pain disparaît"),
 ("2011 : 70 victoires, 6 défaites.", "Deux mille onze : soixante-dix victoires, six défaites.", "compteurs 70 et 6"),
 ("Le 3 juillet, il bat Nadal en finale de Wimbledon. Il s'agenouille, et il mange l'herbe.", "Le trois juillet, il bat Nadal en finale de Wimbledonne. Il s'agenouille, et il mange l'herbe.", "vraie photo Wimbledon 2011 ; maquette : la figurine à genoux dans l'herbe"),
 ("Le lendemain, il est numéro 1 mondial. Et la coupe, cette fois, c'est la vraie.", "Le lendemain, il est numéro un mondial. Et la coupe, cette fois, c'est la vraie.", "la coupe bricolée devient dorée"),
]),
("Le dernier appel", [
 ("Il lui manque un seul grand tournoi. Roland-Garros.", None, "quatre cases, une vide"),
 ("Mai 2013. Au téléphone, Jelena lui dit : « Concentre-toi. Ce tournoi, tu dois le gagner. »", "Mai deux mille treize. Au téléphone, Yéléna lui dit : « Concentre-toi. Ce tournoi, tu dois le gagner. »", "maquette : le téléphone, la même lampe qu'au début"),
 ("Deux semaines plus tard, à Paris, il gagne son troisième tour. Au vestiaire, son équipe l'attend.", None, "maquette : un couloir, une porte"),
 ("Jelena est morte. Ils ont attendu la fin du match pour le lui dire.", "Yéléna est morte. Ils ont attendu la fin du match pour le lui dire.", "silence ; la lampe s'éteint"),
 ("Il s'effondre. « Elle était comme ma deuxième mère. »", None, "maquette : le banc du vestiaire, la figurine de dos"),
 ("Cette année-là, il perd en demi-finale, 9 jeux à 7 au cinquième set.", "Cette année-là, il perd en demi-finale, neuf jeux à sept au cinquième set.", "le tableau de score"),
 ("L'année suivante, il gagne Wimbledon. « Elle nous a quittés. Ce titre est pour elle. »", "L'année suivante, il gagne Wimbledonne. « Elle nous a quittés. Ce titre est pour elle. »", "vraie photo Wimbledon 2014"),
 ("Et le 5 juin 2016, après trois finales perdues, Roland-Garros est enfin à lui.", "Et le cinq juin deux mille seize, après trois finales perdues, Roland-Garros est enfin à lui.", "vraie photo ; la quatrième case se remplit"),
 ("Avec sa raquette, il dessine un cœur dans la terre.", None, "maquette vue du dessus : le cœur se trace"),
]),
("Seul contre le stade", [
 ("Juillet 2019, Wimbledon. En face, Roger Federer. Et presque tout le stade.", "Juillet deux mille dix-neuf, Wimbledonne. En face, Rodgeur Fédéreur. Et presque tout le stade.", "maquette : le court central, une seule figurine d'un côté, la foule de l'autre"),
 ("Cinquième set. Federer a deux balles de match.", "Cinquième set. Fédéreur a deux balles de match.", "tableau : 8-7, 40-15"),
 ("Novak sauve la première. Puis la deuxième.", None, "deux coups, deux lumières s'éteignent"),
 ("Le public crie « Roger ! ». Lui dira : « Quand ils crient Roger, moi, j'entends Novak. »", "Le public crie « Rodgeur ! ». Lui dira : « Quand ils crient Rodgeur, moi, j'entends Novak. »", "les lettres ROGER deviennent NOVAK"),
 ("Après 4 heures et 57 minutes, il gagne. C'est la plus longue finale de l'histoire du tournoi.", "Après quatre heures et cinquante-sept minutes, il gagne. C'est la plus longue finale de l'histoire du tournoi.", "chronomètre 4 h 57 ; vraie photo 2019"),
 ("Janvier 2022. Il n'est pas vacciné contre le Covid. L'Australie annule son visa, et l'expulse.", "Janvier deux mille vingt-deux. Il n'est pas vacciné contre le Covid. L'Australie annule son visa, et l'expulse.", "maquette : un passeport, un tampon"),
 ("Le monde se dispute à son sujet. Un an plus tard, il revient. Et il gagne.", None, "carte : le même trajet, dans l'autre sens"),
 ("Il monte dans les tribunes, prend sa mère dans ses bras, et il craque.", None, "maquette : deux figurines, l'une dans les bras de l'autre"),
 ("Septembre 2023. 24 titres du Grand Chelem. Aucun homme n'a fait mieux.", "Septembre deux mille vingt-trois. Vingt-quatre titres du Grand Chelem. Aucun homme n'a fait mieux.", "vraie photo 2023 ; compteur 24"),
]),
("La terre de Paris", [
 ("Il a tout gagné. Sauf une chose. L'or olympique.", None, "une dernière case, vide"),
 ("Été 2024. Il a 37 ans, et un genou opéré 8 semaines plus tôt.", "Été deux mille vingt-quatre. Il a trente-sept ans, et un genou opéré huit semaines plus tôt.", "maquette : le genou bandé, le calendrier"),
 ("En finale, Carlos Alcaraz. 21 ans.", "En finale, Carlos Alcarasse. Vingt et un ans.", "37 contre 21"),
 ("Et la finale se joue où ? À Roland-Garros.", None, "la terre ocre, le même court"),
 ("7-6, 7-6. Il tombe à genoux. Ses mains tremblent. Il pleure.", "Sept-six, sept-six. Il tombe à genoux. Ses mains tremblent. Il pleure.", "maquette : la figurine à genoux dans la terre, une médaille d'or"),
 ("Onze ans plus tôt, sur ces mêmes courts, il apprenait la mort de Jelena. Cette fois, il pleure de joie.", "Onze ans plus tôt, sur ces mêmes courts, il apprenait la mort de Yéléna. Cette fois, il pleure de joie.", "la petite lampe se rallume"),
]),
("2026", [
 ("Il aurait pu s'arrêter là.", None, "le court vide, le soir"),
 ("Janvier 2026. À 38 ans, il bat Sinner en cinq sets. Il devient le plus vieux finaliste de l'Open d'Australie, dans l'ère moderne.", "Janvier deux mille vingt-six. À trente-huit ans, il bat Sinneur en cinq sets. Il devient le plus vieux finaliste de l'Open d'Australie, dans l'ère moderne.", "vraie photo récente"),
 ("Il perd la finale. À New York, il tombe dès le premier tour. Certains le disent fini.", None, "deux cases s'éteignent"),
 ("Le 6 octobre, à Pékin, il gagne son 102e titre. Il a 39 ans.", "Le six octobre, à Pékin, il gagne son cent deuxième titre. Il a trente-neuf ans.", "compteur 102"),
 ("Le 30 décembre, il joue encore une finale, en match d'exhibition. Près de 3 heures. Perdue au dernier tie-break.", "Le trente décembre, il joue encore une finale, en match d'exhibition. Près de trois heures. Perdue au dernier taï-brèk.", "carte : Riyad ; le score du dernier set"),
 ("Son rêve : finir aux Jeux de 2028, avec le drapeau de son pays sur les épaules.", "Son rêve : finir aux Jeux de deux mille vingt-huit, avec le drapeau de son pays sur les épaules.", "carte : Los Angeles"),
]),
("Le mur", [
 ("Mais revenons à la montagne. Vous vous souvenez du mur ?", None, "la caméra retraverse tout le trajet, en arrière"),
 ("En 2016, Novak y retourne. Les trois courts ont disparu sous les herbes.", "En deux mille seize, Novak y retourne. Les trois courts ont disparu sous les herbes.", "maquette : les herbes, un poteau, un bout de grillage"),
 ("Le mur, lui, est toujours debout. Criblé de trous.", None, "maquette : le mur, la lumière passe par les trous"),
 ("« Il a survécu aux bombes », dit-il. Et un mur, c'est un partenaire qui ne rate jamais.", None, "la phrase, en grand"),
 ("Alors il sort une raquette. Et il tape la balle.", None, "le bruit de la balle"),
 ("Le mur la renvoie. Comme quand il avait 6 ans.", "Le mur la renvoie. Comme quand il avait six ans.", "l'adulte et l'enfant, côte à côte, de dos"),
 ("Les bombes, les dettes, les sifflets. Toute sa vie, il a tout renvoyé.", None, "les scènes du film défilent"),
 ("On croyait qu'il jouait contre un mur. Il apprenait à en devenir un.", None, "dernière balle ; noir"),
]),
("À vous", [
 ("La balle est dans votre camp.", None, "il frappe la balle"),
 ("Quel sportif, ou quelle sportive, voulez-vous voir dans le prochain film ?", None, "la question, écrite sur le mur"),
 ("Écrivez son nom en commentaire. Et abonnez-vous, pour ne pas le manquer.", None, "« Écrivez son nom en commentaire » ; le bouton « Abonnez-vous »"),
]),
]

APPEL = "Abonnez-vous. Et dites-moi en commentaire : quel sportif, ou quelle sportive, pour le prochain film ?"      # la dernière phrase de toutes les verticales de la chaîne (chaine/voix/appel.wav)

COURTS = [
("Il jouait là où les bombes tombaient", [
 "Une bombe est tombée ici, cette nuit. Et ce matin, un garçon de 11 ans vient y jouer au tennis.",
 "Belgrade, printemps 1999. C'est la guerre du Kosovo, et l'OTAN bombarde la ville.",
 "La nuit, il court vers un abri. Le jour, il s'entraîne. Jusqu'à 5 heures.",
 "Son entraîneuse a une idée. Elle regarde où les bombes sont tombées la veille. Et elle choisit ce court-là.",
 "Si on a bombardé ici hier, se disent-ils, on ne bombardera sans doute pas aujourd'hui.",
 "Sa propre sœur a été tuée. Elle continue quand même.",
 "Le 22 mai, au club, on lui chante « Joyeux anniversaire ». Un raid commence. Il a 12 ans.",
 "Trois mois après les dernières bombes, il quitte sa famille, et part seul en Allemagne.",
 "À 20 ans, il gagne l'Open d'Australie.",
 "Aujourd'hui, il a 24 titres du Grand Chelem. Aucun homme n'a fait mieux.",
 "Il s'appelle Novak Djokovic.",
 "Et le mur contre lequel il tapait, enfant ? En 2016, il était toujours debout. Criblé de trous. Son histoire est dans le film complet, sur la chaîne.",
]),
("Le sac d'un enfant de 6 ans a tout changé", [
 "Ce sac appartient à un enfant de 6 ans. Et il va changer l'histoire du tennis.",
 "Été 1993, une montagne, en Serbie. Une entraîneuse remarque un petit garçon, accroché au grillage.",
 "Elle l'invite. Le lendemain, il arrive avec un grand sac.",
 "Dedans : une raquette, une serviette, de l'eau, une banane, un t-shirt sec, un bandeau et une casquette.",
 "« Qui a préparé ton sac ? Ta mère ? » « Non. C'est moi qui joue au tennis, pas ma mère. »",
 "Elle va voir ses parents. « Vous avez un enfant en or. »",
 "Elle s'appelle Jelena Genčić. Elle va l'entraîner pendant 6 ans. Même pendant la guerre.",
 "En 2013, avant Roland-Garros, elle lui dit au téléphone : « Concentre-toi. Ce tournoi, tu dois le gagner. »",
 "Deux semaines plus tard, il gagne son match à Paris. Au vestiaire, son équipe l'attend. Jelena est morte.",
 "Cette année-là, il perd. Mais trois ans après, il gagne Roland-Garros. Et en 2024, sur ces mêmes courts, il gagne l'or olympique. À genoux, dans la terre.",
 "Et vous, qui a cru en vous avant tout le monde ?",
]),
("Quand ils crient « Roger », il entend « Novak »", [
 "Presque tout le stade veut qu'il perde. Et son adversaire a deux balles de match.",
 "Wimbledon, juillet 2019. D'un côté du filet, Roger Federer, le chouchou du public. De l'autre, Novak Djokovic.",
 "Le stade crie « Roger ! Roger ! »",
 "Alors il utilise un truc. « Quand ils crient Roger, moi, j'entends Novak. »",
 "Pour tenir comme ça, il faut avoir connu pire. Lui, à 11 ans, s'entraînait là où les bombes étaient tombées la veille.",
 "Un jour, son père a posé un billet de 10 marks sur la table. « C'est tout ce qu'on a. »",
 "Et enfant, il fabriquait la coupe de Wimbledon, avec ce qu'il trouvait dans sa chambre.",
 "Première balle de match. Sauvée.",
 "Deuxième balle de match. Sauvée.",
 "Après 4 heures et 57 minutes, il gagne. C'est la plus longue finale de l'histoire du tournoi.",
 "Et la coupe, cette fois, c'est la vraie.",
 "Alors, la prochaine fois qu'on crie contre vous, faites comme lui. Entendez votre prénom. Le film complet est sur la chaîne.",
]),
]

DIRE = [("Jelena Genčić", "Yéléna Guèntchitch"), ("Jelena", "Yéléna"), ("Djokovic", "Djokovitch"), ("Wimbledon", "Wimbledonne"), ("Roger", "Rodgeur"), ("Federer", "Fédéreur"), ("OTAN", "Otan"),
        ("1999", "mille neuf cent quatre-vingt-dix-neuf"), ("1993", "mille neuf cent quatre-vingt-treize"), ("2013", "deux mille treize"), ("2016", "deux mille seize"), ("2019", "deux mille dix-neuf"), ("2024", "deux mille vingt-quatre"),
        ("4 heures et 57 minutes", "quatre heures et cinquante-sept minutes"), ("24 titres", "vingt-quatre titres"), ("Le 22 mai", "Le vingt-deux mai"), ("11 ans", "onze ans"), ("12 ans", "douze ans"), ("20 ans", "vingt ans"),
        ("10 marks", "dix marks"), ("5 heures", "cinq heures"), ("6 ans", "six ans")]


def dit(t):
    for a, b in DIRE: t = t.replace(a, b)
    assert not any(c.isdigit() for c in t), t
    return t


if __name__ == "__main__":
    import pathlib
    H = pathlib.Path(__file__).parent; RYTHME = 2.23      # mots par seconde, pauses comprises : mesuré sur le film de Messi
    mots = lambda t: len(t.replace("’", "'").split())
    M = sum(mots(b or a) for _, L in CHAPITRES for a, b, _ in L); s = M / RYTHME
    o = [f"# Le mur\n\nLa vie de Novak Djokovic, du mur de son enfance au 31 décembre 2026. {sum(len(L) for _, L in CHAPITRES)} phrases, environ {int(s // 60)} min {int(s % 60):02d}, format horizontal, plus trois verticales. Sources : `sources.md`.\n"]; n = 0
    for c, L in CHAPITRES:
        o.append(f"## {c}\n")
        for a, _, v in L: n += 1; o.append(f"{n}. {a}  \n   _{v}_")
        o.append("")
    o.append("# Les trois verticales\n")
    for i, (t, L) in enumerate(COURTS, 1):
        L = L + [APPEL]
        d = sum(map(mots, L)) / RYTHME; o += [f"## {i}. {t}\n", f"_environ {d:.0f} secondes_\n"] + [f"- {x}" for x in L] + [""]
        print(i, t, round(d), "s")
    (H / "script.md").write_text("\n".join(o)); print(n, "phrases", M, "mots", round(s), "s")

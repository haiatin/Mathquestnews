"""Le texte du film « La porte de derrière » : (chapitre, [(ce qu'on lit, ce qu'on voit), ...]) puis les trois verticales. La voix dit la même chose, avec DIRE pour les nombres et les noms.
`python texte.py` écrit script.md. FIN = "avant" ou "apres" le 1000e but : une seule phrase change."""
FIN = "avant"
MILLE = {"avant": ("Fin 2026, il en est à 992 buts. Il en veut 1000.", "compteur 992, et la place vide jusqu'à 1000"),
         "apres": ("Et ce {DATE}, il marque son 1000e but.", "compteur 999, puis 1000 ; vraie photo si elle est libre")}
CHAPITRES = [
("La porte", [
 ("Plus de 670 millions de personnes suivent cet homme. Il s'appelle Cristiano Ronaldo.", "vraie photo, gros plan, dès la première image ; compteur 670 000 000"),
 ("Mais à 12 ans, il avait faim. Le soir, il attendait derrière un McDonald's de Lisbonne, devant une porte.", "maquette : la ruelle la nuit, le garçon au maillot vert et blanc, un rai de lumière jaune"),
 ("Des femmes lui ouvraient. Il ne les a jamais oubliées.", "maquette : la porte ouverte, la lumière jaune"),
 ("Un jour, il en retrouve une. Et cette fois, c'est elle qu'on empêche de passer.", "maquette : une femme seule devant une barrière. Titre : LA PORTE DE DERRIÈRE"),
]),
("L'île", [
 ("Cristiano Ronaldo naît le 5 février 1985, à Funchal, sur l'île de Madère.", "carte : Madère, un point perdu dans l'océan"),
 ("Sa mère fait des ménages et de la cuisine. Son père est jardinier pour la commune.", "maquette : un seau et un balai ; une brouette et des fleurs"),
 ("Quatre enfants. Une seule chambre.", "maquette vue du dessus : une petite chambre, quatre lits serrés"),
 ("Son père s'occupe aussi du matériel d'un petit club, Andorinha. C'est là que Cristiano commence.", "maquette : un homme plie des maillots bleus, un enfant le regarde"),
 ("Il a 7 ans, et de vieilles chaussures, données par son frère ou ses cousins.", "gros plan : deux chaussures trop grandes, recousues"),
 ("Avant chaque match, il regarde le bord du terrain. Son père est là. Tout seul.", "maquette : un terrain en pente, une seule silhouette debout"),
 ("Et puis un jour, dans les gradins, il voit sa mère et ses sœurs.", "maquette : trois figurines serrées sur un banc"),
 ("Elles n'applaudissent pas. Elles ne crient pas. Elles lui font juste signe de la main.", "trois petites mains levées"),
]),
("Les lunettes noires", [
 ("À 12 ans, il passe trois jours à l'essai au Sporting, un grand club de Lisbonne. On le garde.", "carte : la ligne Madère → Lisbonne"),
 ("Il doit quitter son île. Seul.", "maquette : une petite valise"),
 ("Le jour du départ, toute sa famille porte des lunettes de soleil.", "maquette : la famille alignée, lunettes noires"),
 ("Mais il voit les larmes couler en dessous. Il emporte cette image dans l'avion.", "une goutte brille sous une paire de lunettes ; le hublot"),
 ("À Lisbonne, on se moque de son accent. Il pleure presque tous les jours.", "maquette : un dortoir, un enfant assis au bord du lit"),
 ("Sa famille n'a les moyens de venir que tous les quatre mois.", "un calendrier : une case cochée sur quatre"),
 ("On le trouve doué. Mais quelqu'un ajoute toujours : « Dommage qu'il soit si petit. »", "la phrase, en grand ; l'ombre d'un adulte"),
 ("Alors, la nuit, il sort du dortoir en cachette. Pour s'entraîner.", "maquette : une porte entrouverte, la figurine et son ballon sous un lampadaire"),
]),
("Ce qui reste", [
 ("Le soir, il a faim. Et il n'a pas d'argent.", "deux poches retournées"),
 ("Juste à côté du stade, il y a un McDonald's. Avec les autres, il va à la porte de derrière.", "maquette : le stade éteint, la ruelle, la porte jaune"),
 ("« Il vous reste des hamburgers ? »", "la question, en grand ; trois coups frappés"),
 ("La porte s'ouvre. Il y a Edna, et deux autres filles. Elles donnent ce qui n'a pas été vendu.", "maquette : la lumière jaune inonde la ruelle, trois silhouettes, des paquets en papier"),
 ("Une ancienne employée racontera : c'était presque tous les soirs. Et lui, c'était le plus timide.", "gros plan : deux mains, un paquet"),
 ("Un jour, le restaurant ferme. Il perd leur trace. Il ne lui reste qu'un prénom : Edna.", "la lumière s'éteint sous la porte ; le mot EDNA"),
]),
("Le cœur", [
 ("À 15 ans, les médecins découvrent que son cœur bat trop vite.", "un tracé de cœur qui s'affole"),
 ("Sa mère a peur. Peut-être qu'il ne jouera plus jamais.", "maquette : un couloir d'hôpital, une femme assise"),
 ("On l'opère un matin, au laser. Il sort le jour même. Quelques jours plus tard, il s'entraîne.", "un point rouge ; puis le tracé redevient calme"),
 ("À 17 ans, il joue avec les pros. Dans les gradins, sa mère est si stressée qu'elle s'évanouit. Plusieurs fois.", "maquette : les tribunes, une place où l'on se penche"),
 ("Août 2003. Manchester United vient jouer à Lisbonne. Et perd 3 à 1.", "tableau de score 3-1"),
 ("Il a 18 ans. Six jours plus tard, Manchester l'achète.", "carte : Lisbonne → Manchester ; vraie photo"),
 ("Il demande le numéro 28. On lui donne le 7.", "28 barré, puis 7"),
]),
("La chaise vide", [
 ("Été 2004. L'Euro se joue au Portugal. Devant sa maison, son père parle à une caméra. Il est fier.", "maquette : un homme devant sa porte, une caméra sur pied"),
 ("En finale, le Portugal perd contre la Grèce. Cristiano a 19 ans. Il pleure devant tout son pays.", "maquette : le stade rouge, une figurine accroupie"),
 ("Un an plus tard, il est à Moscou, avec la sélection. Son entraîneur vient lui parler.", "carte : Moscou ; maquette : deux chaises face à face"),
 ("Son père est mort. Il avait 52 ans. Il avait fait la guerre, en Angola. Il en était revenu brisé. Et il buvait.", "silence ; au bord du petit terrain, la place est vide"),
 ("« Aujourd'hui, je ne peux rien faire pour lui. Demain, je joue. Et après, je pars. »", "la phrase, en grand"),
 ("Il joue tout le match.", "le chronomètre va jusqu'à 90"),
]),
("Tout gagner", [
 ("Ensuite, il gagne presque tout.", "une vitrine vide s'allume"),
 ("2008. La Ligue des champions. Le Ballon d'Or. Il a 23 ans.", "vraie photo, Manchester United"),
 ("2009. Le Real Madrid paie pour lui le prix le plus élevé jamais vu à l'époque. Et 80 000 personnes viennent au stade, juste pour le voir arriver.", "vraie photo, Madrid ; compteur 80 000"),
 ("Cinq Ballons d'Or. Cinq Ligues des champions.", "vraies photos ; dix coupes se posent une à une"),
 ("Mais au bord du terrain, il manque toujours quelqu'un.", "la silhouette du père s'efface"),
]),
("Le papillon", [
 ("10 juillet 2016. La deuxième finale de l'Euro de sa vie. Contre la France, près de Paris.", "carte ; maquette : le grand stade, la nuit"),
 ("Huitième minute. Un choc, au genou. Il essaie de continuer. Il ne peut pas.", "chronomètre 8 ; la figurine tombe"),
 ("La veille, on a laissé les lumières du stade allumées. Il y a des papillons de nuit partout.", "maquette : les projecteurs, des centaines de petites ailes"),
 ("Il s'assoit, et il pleure. Un papillon se pose sur son visage.", "la figurine assise, un seul papillon gris"),
 ("25e minute. Il sort sur une civière.", "chronomètre 25 ; la civière traverse l'image"),
 ("Plus tard, un remplaçant va entrer : Eder. Ronaldo lui dit qu'il va marquer le but de la victoire.", "maquette : deux figurines, une main sur l'épaule"),
 ("En prolongation, Eder marque. Le Portugal gagne le premier grand titre de son histoire.", "vraie photo de l'Euro 2016 ; la foule rouge et verte"),
 ("Et sur son île, l'aéroport porte aujourd'hui son nom. Celui d'où il était parti en pleurant.", "carte : Madère ; vraie photo de l'aéroport"),
]),
("La vidéo", [
 ("2019. À la télévision anglaise, on lui montre une vieille vidéo.", "maquette : un écran allumé dans le noir"),
 ("C'est son père. Devant sa maison, en 2004. Il dit qu'il est fier de son fils.", "sur l'écran : la maquette de l'homme devant sa porte"),
 ("Cristiano ne l'avait jamais vue. Il fond en larmes.", "la figurine devant l'écran, de dos"),
 ("Dans le même entretien, il raconte la porte de derrière. « Je veux les inviter à dîner. »", "une table dressée, trois chaises vides"),
 ("Au Portugal, une ancienne employée raconte l'histoire à la radio. Son propre fils croyait qu'elle mentait.", "maquette : un vieux poste de radio ; un garçon lève la tête"),
]),
("On le dit fini", [
 ("2022. Il perd un fils, à la naissance. Il garde ses cendres chez lui, à côté de celles de son père. « Je leur parle tout le temps. »", "deux petites bougies, l'une à côté de l'autre"),
 ("La même année, il quitte Manchester, où il était revenu. Il part jouer en Arabie saoudite. Beaucoup le disent fini.", "carte : Manchester → Riyad ; vraie photo, Al-Nassr"),
 ("Il a 39 ans quand il annonce son prochain but. « Je veux arriver à 1000. »", "la phrase, en grand ; le compteur démarre à 899"),
 ("Été 2026. À 41 ans, il devient le premier joueur à marquer dans six Coupes du monde.", "vraie photo, Coupe du monde 2026 ; six dates"),
 ("Mais l'Espagne élimine le Portugal, dans le temps additionnel.", "tableau de score 1-0 ; chronomètre 90 + 1"),
 ("En septembre, on le laisse sur le banc. Il claque la porte de la sélection. Puis il s'excuse.", "maquette : un vestiaire, une porte qui claque"),
 ("Le 5 novembre, après 234 matchs et 146 buts, il arrête. « Le jour est venu de rendre le numéro 7. »", "un maillot rouge plié sur un banc ; compteurs 234 et 146"),
]),
("L'aéroport", [
 ("Mais il reste une porte.", "noir ; un rai de lumière jaune"),
 ("Un an plus tôt, il a raconté ce qui lui est arrivé à l'aéroport de Lisbonne.", "carte : Riyad → Lisbonne"),
 ("Il arrive avec ses enfants. Un ami l'appelle : « Cristiano, regarde ! »", "maquette : un hall, une famille, des valises"),
 ("Une femme travaille là, dans les coulisses. C'est l'une des filles du McDonald's.", "maquette : la femme, gilet de travail, derrière une barrière"),
 ("À chaque fois qu'il revient au Portugal, elle essaie de l'approcher. À chaque fois, on l'éloigne.", "la barrière se ferme, une fois, deux fois, trois fois"),
 ("Avant, c'était lui, devant la porte. Maintenant, c'est elle.", "les deux images côte à côte : la ruelle, l'aéroport"),
 ("Elle pense qu'il ne lui parlera même pas.", "gros plan : deux mains serrées"),
 ("Il la reconnaît tout de suite. Et il la prend dans ses bras.", "la barrière s'ouvre ; la lumière jaune du début revient"),
 ("Ses enfants demandent : « Papa, qu'est-ce que tu fais ? »", "maquette : les enfants, tête levée"),
 MILLE[FIN],
 ("Le monde entier connaît celui qui marque.", "la caméra recule : toutes les scènes du film sont derrière des portes"),
 ("Lui n'a pas oublié celles qui ouvrent la porte.", "tout s'éteint, sauf une petite porte jaune, en bas"),
 ("Et vous, qui vous a ouvert la porte ?", "la porte s'ouvre en grand"),
]),
("À vous", [
 ("La prochaine porte, c'est vous qui la choisissez.", "la même porte ; une silhouette dans la lumière, avec un point d'interrogation"),
 ("Quel sportif, ou quelle sportive, voulez-vous voir dans le prochain film ?", "la question, en grand"),
 ("Écrivez son nom en commentaire. Et abonnez-vous, pour ne pas le manquer.", "le bouton jaune ; place libre pour l'écran de fin de YouTube"),
]),
]
APPEL = "Abonnez-vous. Et dites-moi en commentaire : quel sportif, ou quelle sportive, pour le prochain film ?"      # la dernière phrase de toutes les verticales de la chaîne (chaine/voix/appel.wav)

COURTS = [
("Il attendait derrière un McDonald's pour manger", [
 "Il est tard. Derrière un McDonald's de Lisbonne, des enfants frappent à une porte.",
 "Ils ont faim. Ils demandent s'il reste des hamburgers.",
 "Le plus timide reste derrière les autres. Il a 12 ans. Il vient d'une île, sa famille est loin, et il n'a pas d'argent.",
 "La porte s'ouvre. Il y a Edna, et deux autres filles. Elles donnent ce qui n'a pas été vendu. Presque tous les soirs.",
 "Et puis le restaurant ferme. Il perd leur trace.",
 "Cet enfant, c'est Cristiano Ronaldo.",
 "En 2019, à la télévision, il dit : « Je veux les retrouver. Je veux les inviter à dîner. »",
 "Au Portugal, une ancienne employée raconte l'histoire à la radio. Son propre fils croyait qu'elle mentait.",
 "Et en 2025, il raconte qu'il en a retrouvé une. À l'aéroport de Lisbonne. Elle y travaille.",
 "À chaque fois qu'il passait, elle essayait de l'approcher. À chaque fois, on l'éloignait.",
 "Cette fois, il la voit. Il la reconnaît tout de suite. Et il la prend dans ses bras.",
 "Avant, c'était lui, devant la porte. Des années plus tard, c'était elle. Et vous, qui vous a ouvert la porte ? Le film complet est sur la chaîne.",
]),
("Son père n'a jamais vu ce qu'il est devenu", [
 "Cet homme est toujours seul, au bord du terrain. Et son fils va devenir l'un des plus grands joueurs du monde.",
 "Île de Madère, au début des années 90. Cristiano Ronaldo a 7 ans, et de vieilles chaussures, données par son frère ou ses cousins.",
 "Avant chaque match, il cherche son père des yeux. Il est là. À chaque fois.",
 "Son père est jardinier. Il s'occupe aussi du matériel du club. Mais il a fait la guerre, en Angola, et il en est revenu brisé. Alors il boit.",
 "Été 2004. Devant sa maison, il parle à une caméra. Il dit qu'il est fier de son fils.",
 "Un an plus tard, il meurt. Il avait 52 ans.",
 "Cristiano est à Moscou, avec le Portugal. « Aujourd'hui, je ne peux rien faire pour lui. Demain, je joue. » Et il joue tout le match.",
 "Après, il gagne cinq Ballons d'Or. Son père n'en verra aucun.",
 "En 2019, à la télévision, on lui montre la vieille vidéo. Il ne l'avait jamais vue.",
 "Il entend son père dire qu'il est fier. Et il fond en larmes.",
 "Si quelqu'un est fier de vous, demandez-lui de vous le dire aujourd'hui. Le film complet est sur la chaîne.",
]),
("Le papillon qui s'est posé sur ses larmes", [
 "Il pleure, au milieu du stade. Et un papillon de nuit se pose sur son visage.",
 "La veille, on a laissé les lumières allumées. Il y en a partout.",
 "10 juillet 2016. Finale de l'Euro. Le Portugal contre la France. Cristiano Ronaldo attend ce match depuis 12 ans.",
 "Parce qu'en 2004, il a déjà perdu cette finale. Chez lui, au Portugal. Il avait 19 ans, et il avait pleuré devant tout son pays.",
 "Et là, à la huitième minute, un choc. Son genou. Il essaie de continuer. Il ne peut pas.",
 "25e minute. Il sort sur une civière. Pour lui, c'est fini.",
 "Mais il pense encore à gagner. Un remplaçant va entrer. Il s'appelle Eder.",
 "Ronaldo lui dit qu'il va marquer le but de la victoire.",
 "90 minutes. Zéro à zéro. On joue la prolongation.",
 "109e minute. Eder avance. Il tire de loin. But.",
 "Le Portugal gagne le premier grand titre de son histoire. Et Ronaldo pleure encore. Mais pas les mêmes larmes.",
 "Il n'a joué que 25 minutes. Et pourtant, il a aidé à gagner. À qui avez-vous déjà dit : « Tu vas y arriver » ? Le film complet est sur la chaîne.",
]),
]

DIRE = [("McDonald's", "Macdonalde"), ("Manchester United", "Manechesteur Younaïtide"), ("Manchester", "Manechesteur"), ("Funchal", "Founchal"), ("Andorinha", "Andorigna"), ("Eder", "Édère"), ("Instagram", "Instagramme"),
        ("le 5 février 1985", "le cinq février mille neuf cent quatre-vingt-cinq"), ("Le 5 novembre", "Le cinq novembre"), ("10 juillet 2016", "Dix juillet deux mille seize"), ("années 90", "années quatre-vingt-dix"),
        ("670 millions", "six cent soixante-dix millions"), ("80 000", "quatre-vingt mille"), ("234 matchs", "deux cent trente-quatre matchs"), ("146 buts", "cent quarante-six buts"), ("992 buts", "neuf cent quatre-vingt-douze buts"),
        ("1000e", "millième"), ("1000", "mille"), ("3 à 1", "trois à un"), ("109e", "Cent neuvième"), ("25e", "Vingt-cinquième"), ("90 minutes", "Quatre-vingt-dix minutes"), ("25 minutes", "vingt-cinq minutes"), ("numéro 28", "numéro vingt-huit"), ("numéro 7", "numéro sept"), ("le 7.", "le sept."),
        ("2003", "deux mille trois"), ("2004", "deux mille quatre"), ("2008", "deux mille huit"), ("2009", "deux mille neuf"), ("2019", "deux mille dix-neuf"), ("2022", "deux mille vingt-deux"), ("2025", "deux mille vingt-cinq"), ("2026", "deux mille vingt-six"),
        ("7 ans", "sept ans"), ("12 ans", "douze ans"), ("15 ans", "quinze ans"), ("17 ans", "dix-sept ans"), ("18 ans", "dix-huit ans"), ("19 ans", "dix-neuf ans"), ("23 ans", "vingt-trois ans"), ("39 ans", "trente-neuf ans"), ("41 ans", "quarante et un ans"), ("52 ans", "cinquante-deux ans")]


def dit(t):
    for a, b in sorted(DIRE, key=lambda x: -len(x[0])): t = t.replace(a, b)
    assert not any(c.isdigit() for c in t), t
    return t[0].upper() + t[1:]


if __name__ == "__main__":
    import pathlib
    H = pathlib.Path(__file__).parent; RYTHME = 2.23      # mots par seconde, pauses comprises : mesuré sur le film de Messi
    mots = lambda t: len(dit(t).replace("’", "'").split())
    M = sum(mots(a) for _, L in CHAPITRES for a, _ in L); s = M / RYTHME
    o = [f"# La porte de derrière\n\nLa vie de Cristiano Ronaldo, de la porte d'un restaurant de Lisbonne à la veille de son 1000e but. {sum(len(L) for _, L in CHAPITRES)} phrases, environ {int(s // 60)} min {int(s % 60):02d}, format horizontal, plus trois verticales. Sources : `sources.md`.\n"]; n = 0
    for c, L in CHAPITRES:
        o.append(f"## {c}\n")
        for a, v in L:
            n += 1; o.append(f"{n}. {a}  \n   _{v}_")
            if (a, v) == MILLE["avant"]: o.append(f"   **Après le 1000e but, cette phrase devient :** {MILLE['apres'][0].replace('{DATE}', '[date]')}")
        o.append("")
    o.append("# Les trois verticales\n")
    for i, (t, L) in enumerate(COURTS, 1):
        L = L + [APPEL]
        d = sum(map(mots, L)) / RYTHME; o += [f"## {i}. {t}\n", f"_environ {d:.0f} secondes_\n"] + [f"- {x}" for x in L] + [""]
        print(i, t, round(d), "s")
    (H / "script.md").write_text("\n".join(o)); print(n, "phrases", M, "mots", round(s), "s")

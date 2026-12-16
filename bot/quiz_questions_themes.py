"""Questions à thèmes : football, animés, Brawl Stars, christianisme, islam.

Format d'une ligne : question | réponse | alias1 ; alias2
Fusionnées dans QUESTIONS / HARD_QUESTIONS par bot/quiz_questions.py (doublons ignorés).
"""

NORMAL = """
# ── Football ──────────────────────────────────────────────────────────────
Quel pays a remporté la Coupe du monde 2018 ? | France
Quel pays a remporté la Coupe du monde 2022 au Qatar ? | Argentine
Quel pays a remporté la Coupe du monde 2014 ? | Allemagne
Quel pays a remporté la Coupe du monde 2006 ? | Italie
Quel pays a remporté la Coupe du monde 1998 ? | France
Quel pays a remporté la Coupe du monde 1994 ? | Brésil
Quel pays a remporté la Coupe du monde 1966 ? | Angleterre
Quel pays a remporté la première Coupe du monde en 1930 ? | Uruguay
Quel pays a organisé la Coupe du monde 2010 ? | Afrique du Sud
Quel pays a remporté le plus de Coupes du monde ? | Brésil
Quel pays a remporté la Coupe du monde féminine 2023 ? | Espagne
Quel pays a remporté la Coupe du monde féminine 2019 ? | États-Unis | etats unis ; usa
Quel pays a remporté l'Euro 2024 ? | Espagne
Quel pays a remporté l'Euro 2020 disputé en 2021 ? | Italie
Quel pays a remporté l'Euro 2016 ? | Portugal
Quel pays a remporté la Copa America 2024 ? | Argentine
Quel pays a remporté la CAN 2022 ? | Sénégal
Quel pays a remporté la CAN 2024 ? | Côte d'Ivoire | cote d'ivoire ; ivoiriens
Combien de joueurs composent une équipe de football sur le terrain ? | 11 | onze
Combien de minutes dure un match de football sans prolongation ? | 90 | quatre-vingt-dix ; 90 minutes
Combien de minutes dure la mi-temps au football ? | 15 | quinze
Combien de minutes dure une prolongation ? | 30 | trente ; 2 x 15
Combien de tirs au but par équipe avant la mort subite ? | 5 | cinq
À quelle distance du but se tire un penalty ? | 11 mètres | 11 m ; onze mètres
Quelle couleur de carton montre un avertissement ? | Jaune
Quelle couleur de carton expulse un joueur ? | Rouge
Quel est le sigle du système de vidéo-arbitrage ? | VAR | var
Quelle est la fédération internationale de football ? | FIFA
Quelle est la fédération européenne de football ? | UEFA
Quelle est la fédération française de football ? | FFF | fédération française de football
Quelle est la compétition européenne réservée aux champions nationaux ? | Ligue des champions | ligue des champions de l'uefa ; c1
Quel club a remporté la Ligue des champions 2023 ? | Manchester City | man city ; city
Quel club a remporté la Ligue des champions 2024 ? | Real Madrid
Quel club a remporté la Ligue 1 en 2023-2024 ? | PSG | paris saint-germain ; paris sg
Quel est le club le plus titré de la Ligue des champions ? | Real Madrid
Quel est le stade du Real Madrid ? | Santiago Bernabéu | bernabeu ; santiago bernabeu
Quel est le stade du FC Barcelone ? | Camp Nou | spotify camp nou
Quel est le stade de l'Olympique de Marseille ? | Vélodrome | stade vélodrome ; stade velodrome
Quel est le stade du Paris Saint-Germain ? | Parc des Princes | parc des princes
Quel est le stade d'Arsenal ? | Emirates Stadium | emirates
Quel est le stade de Manchester City ? | Etihad Stadium | etihad
Quel est le stade de Liverpool ? | Anfield
Quel est le stade du Bayern Munich ? | Allianz Arena
Quel est le stade du Borussia Dortmund ? | Signal Iduna Park | westfalenstadion
Quel est le stade de l'Inter Milan ? | San Siro | giuseppe meazza ; meazza
Quel club est surnommé « les Blaugrana » ? | FC Barcelone | barça ; barca
Quel club italien est surnommé « la Vieille Dame » ? | Juventus | juve
Quel club anglais a pour surnom « les Diables rouges » ? | Manchester United | man utd ; man united
Quel est le surnom de l'équipe de Saint-Étienne ? | Les Verts | verts
Quel est le surnom de l'équipe de Nantes ? | Canaris | les canaris ; canari
Quel est le nom du derby entre le Real Madrid et le FC Barcelone ? | El Clásico | clasico ; le clasico
Quel club lisboète est le rival du Benfica ? | Sporting | sporting cp ; sporting lisbonne
Dans quel pays évolue le Bayern Munich ? | Allemagne
Dans quel pays évolue le Celtic ? | Écosse | ecosse
Dans quel pays est né Pelé ? | Brésil
Dans quel pays est né Diego Maradona ? | Argentine
Quel attaquant portugais est surnommé CR7 ? | Cristiano Ronaldo | ronaldo
Quel surnom est donné à Lionel Messi, qui signifie « la puce » ? | La Pulga | la puce ; pulga
Quel joueur est surnommé « le Roi » au Brésil ? | Pelé | pele
Quel gardien a été le capitaine des Bleus lors du titre de 2018 ? | Hugo Lloris | lloris
Quel entraîneur a mené la France au titre de 2018 ? | Didier Deschamps | deschamps
Quel entraîneur a mené l'Argentine au titre de 2022 ? | Lionel Scaloni | scaloni
Quel joueur a marqué le but de la victoire de l'Espagne en finale de 2010 ? | Andrés Iniesta | iniesta
Quel joueur allemand a marqué en finale de la Coupe du monde 2014 ? | Mario Götze | gotze ; götze
Quel joueur français a marqué deux buts de la tête en finale 1998 ? | Zinédine Zidane | zidane ; zizou
Quel joueur a marqué le but victorieux de la finale de l'Euro 2016 ? | Éder | eder
Quel joueur croate a remporté le Ballon d'or 2018 ? | Luka Modrić | modric ; luka modric
Quel joueur a remporté le Ballon d'or 2022 ? | Karim Benzema | benzema
Quel joueur a remporté le Ballon d'or 2023 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2008 ? | Cristiano Ronaldo | ronaldo
Quel joueur a remporté le Ballon d'or 1998 ? | Zinédine Zidane | zidane
Quel joueur a remporté le Ballon d'or 1990 ? | Lothar Matthäus | matthaus
Quel joueur a remporté le Ballon d'or 2007 ? | Kaká | kaka
Quel joueur possède le plus de Ballons d'or ? | Lionel Messi | messi
Quel joueur a remporté le Soulier d'or de la Coupe du monde 2022 ? | Kylian Mbappé | mbappe
Quel joueur détient le record de buts en une seule Coupe du monde avec 13 buts ? | Just Fontaine | fontaine
Quel joueur allemand détient le record de buts en Coupe du monde ? | Miroslav Klose | klose
Comment s'appelle le trophée de la Coupe du monde masculine ? | Trophée de la FIFA | coupe du monde ; trophee de la fifa
Comment s'appelle le trophée de la Ligue des champions ? | Coupe aux grandes oreilles | grandes oreilles ; saladier
Comment s'appelle le trophée du meilleur buteur d'une Coupe du monde ? | Soulier d'or | soulier d or ; golden boot
Comment appelle-t-on la séance de tirs au but qui départage une égalité ? | Séance de tirs au but | tirs au but ; tab ; penalties
Comment appelle-t-on un coup de pied de réparation ? | Penalty | pénalty
Quelle est la durée d'une demi-finale de Coupe du monde au Qatar ? | 90 minutes | quatre-vingt-dix minutes
En quelle année a eu lieu la première Coupe du monde de football ? | 1930
En quelle année le Brésil a-t-il remporté sa première Coupe du monde ? | 1958
En quelle année le Brésil a-t-il remporté sa dernière Coupe du monde ? | 2002
En quelle année la France a-t-elle remporté sa première Coupe du monde ? | 1998
En quelle année la France a-t-elle remporté l'Euro pour la première fois ? | 1984
Quel joueur a marqué le plus de buts en un seul match de Ligue des champions ? | Lionel Messi | messi
Quel club a remporté la première Ligue des champions en 1956 ? | Real Madrid
Quel club a remporté la première Coupe d'Europe des clubs en 1956 ? | Real Madrid
Quel pays a remporté la Coupe d'Asie 2023 ? | Qatar
Quel club parisien est fondé en 1970 par la fusion de deux clubs ? | PSG | paris saint-germain
Quel est le nom du stade de l'AS Monaco ? | Louis II | stade louis ii
Quel club est le champion de France 2002 ? | Lyon | olympique lyonnais ; ol
Quelle est la couleur du maillot de l'équipe d'Italie ? | Bleu | bleue ; azzurri
Quelle est la couleur du maillot de l'équipe de France ? | Bleu | bleu
Quel est le surnom de l'équipe nationale d'Italie ? | Azzurri | les azzurri
Quel est le surnom de l'équipe nationale d'Angleterre ? | Les Three Lions | three lions
Quel est le surnom de l'équipe nationale du Brésil ? | Seleção | selecao ; la seleção
Quel pays est surnommé « les Lions de la Teranga » au football ? | Sénégal | senegal
# ── Animés et mangas ──────────────────────────────────────────────────────
Quel est le nom du héros de Naruto ? | Naruto Uzumaki | naruto
Quel est le nom du héros de One Piece ? | Monkey D. Luffy | luffy
Quel est le nom du héros de Dragon Ball ? | Son Goku | goku
Quel est le nom du héros de Bleach ? | Ichigo Kurosaki | ichigo
Quel est le nom du héros de Hunter x Hunter ? | Gon Freecss | gon
Quel est le nom du héros de Fullmetal Alchemist ? | Edward Elric | edward
Quel est le nom du héros de Demon Slayer ? | Tanjiro Kamado | tanjiro
Quel est le nom du héros de Jujutsu Kaisen ? | Yuji Itadori | itadori ; yuji
Quel est le nom du héros de My Hero Academia ? | Izuku Midoriya | deku ; midoriya
Quel est le nom du héros de Chainsaw Man ? | Denji | denji
Quel est le nom du héros de One Punch Man ? | Saitama | saitama
Quel est le nom du héros de Death Note ? | Light Yagami | light ; yagami
Quel est le nom du détective rival de Light Yagami ? | L | lawliet ; l lawliet ; ryuzaki
Quel est le nom du héros de Spy x Family ? | Loid Forger | loid
Quel est le nom de l'héroïne de Spy x Family ? | Yor Forger | yor
Quel est le nom de l'enfant de Spy x Family ? | Anya Forger | anya
Quel est le nom du héros de Code Geass ? | Lelouch Lamperouge | lelouch
Quel est le nom du héros de Cowboy Bebop ? | Spike Spiegel | spike
Quel est le nom du héros de Gintama ? | Gintoki Sakata | gintoki
Quel est le nom du héros de Mob Psycho 100 ? | Mob | shigeo kageyama ; shigeo
Quel est le nom du héros de Fairy Tail ? | Natsu Dragneel | natsu
Quel est le nom du héros de Black Clover ? | Asta
Quel est le nom du héros de Vinland Saga ? | Thorfinn
Quel est le nom du héros de Re:Zero ? | Subaru Natsuki | subaru ; natsuki
Quel est le nom du héros de Dr. Stone ? | Senku Ishigami | senku
Quel est le nom du héros de Haikyu!! ? | Shoyo Hinata | hinata ; shoyo
Quel est le nom du héros de Slam Dunk ? | Hanamichi Sakuragi | sakuragi ; hanamichi
Quel est le nom du héros de Yu-Gi-Oh! ? | Yugi Muto | yugi
Quel est le nom du héros de Pokémon ? | Sacha | ash ; ash ketchum
Quel est le nom du Pokémon jaune de Sacha ? | Pikachu
Quel est le nom du héros de Sailor Moon ? | Usagi Tsukino | usagi ; bunny
Quel est le nom du frère de Tanjiro dans Demon Slayer ? | Nezuko | nezuko
Quel est le nom du meilleur ami de Naruto ? | Sasuke Uchiha | sasuke
Quel est le nom du maître de Naruto ? | Kakashi Hatake | kakashi
Quel est le nom du renard à neuf queues dans Naruto ? | Kurama | kyubi ; kyuubi
Quel est le nom du village de Naruto ? | Konoha | konohagakure ; village de la feuille
Quel est le nom du village de Gaara ? | Suna | sunagakure
Quel est le nom de la rivale de Sakura ? | Ino | ino yamanaka
Quel est le nom du médecin de l'équipage de Luffy ? | Tony Tony Chopper | chopper
Quel est le nom du bretteur de l'équipage de Luffy ? | Roronoa Zoro | zoro
Quel est le nom de la navigatrice de l'équipage de Luffy ? | Nami
Quel est le nom du cuisinier de l'équipage de Luffy ? | Sanji
Quel est le nom du tireur de l'équipage de Luffy ? | Usopp
Quel est le nom du bateau de l'équipage de Luffy ? | Thousand Sunny | sunny
Quel est le nom de l'équipage de Luffy ? | Chapeaux de paille | chapeau de paille ; mugiwara ; straw hats
Quel est le nom du fruit du démon de Luffy ? | Gum-Gum | fruit du caoutchouc ; caoutchouc
Quel est le nom du capitaine Yonko qui a donné son chapeau à Luffy ? | Shanks | shank
Quel est le nom du personnage qui invoque Shenron ? | Son Goku | goku
Quel est le nom du dragon que l'on invoque avec les Dragon Balls ? | Shenron | shenron
Combien de Dragon Balls faut-il réunir pour invoquer Shenron ? | 7 | sept
Quel est le nom du prince Saiyan rival de Goku ? | Vegeta
Quel est le nom du maître de Goku enfant ? | Maître Roshi | roshi ; maitre roshi ; kame sennin
Quel est le nom du tournoi d'arts martiaux de Dragon Ball ? | Tenkaichi Budokai | budokai ; tournoi du monde des arts martiaux
Quel est le nom du bâton magique de Goku enfant ? | Nyoi-bô | nyoibo ; baton magique ; bâton magique
Quel est le nom du créateur de Dragon Ball ? | Akira Toriyama | toriyama
Quel est le nom du créateur de One Piece ? | Eiichiro Oda | oda
Quel est le nom du créateur de Naruto ? | Masashi Kishimoto | kishimoto
Quel est le nom du créateur de Attack on Titan ? | Hajime Isayama | isayama
Quel est le nom du scénariste de Death Note ? | Tsugumi Ohba | ohba
Quel est le nom du créateur de My Hero Academia ? | Kohei Horikoshi | horikoshi
Quel réalisateur a fait Le Voyage de Chihiro ? | Hayao Miyazaki | miyazaki
Quel réalisateur a fait Akira ? | Katsuhiro Otomo | otomo
Quel réalisateur a fait Your Name ? | Makoto Shinkai | shinkai
Quel studio a produit les films Ghibli ? | Studio Ghibli | ghibli
Quel studio a produit Demon Slayer ? | Ufotable | ufo table
Quel studio a produit Naruto ? | Pierrot
Quel studio a produit Fullmetal Alchemist: Brotherhood ? | Bones
Quel studio a produit Cowboy Bebop ? | Sunrise
Quel studio a produit One Piece ? | Toei Animation | toei
Quel studio a produit Neon Genesis Evangelion ? | Gainax
Quel studio a produit Death Note ? | Madhouse
En quelle année est sorti le premier épisode de Dragon Ball ? | 1986
En quelle année est sorti le premier épisode de Naruto ? | 2002
En quelle année est sorti le premier épisode de One Piece ? | 1999
En quelle année est sorti le premier épisode de Death Note ? | 2006
En quelle année est sorti Le Voyage de Chihiro au Japon ? | 2001
En quelle année est sorti le film Akira ? | 1988
En quelle année est sorti Your Name au Japon ? | 2016
Quel film Ghibli a remporté l'Oscar du meilleur film d'animation en 2003 ? | Le Voyage de Chihiro | voyage de chihiro ; spirited away
Quel film Ghibli raconte l'histoire d'une petite sorcière et de son chat Jiji ? | Kiki la petite sorcière | kiki
Quel film Ghibli se déroule dans une cité volante ? | Le Château dans le ciel | laputa ; chateau dans le ciel
Quel film Ghibli met en scène une princesse guerrière ? | Princesse Mononoké | mononoke
Quel est le nom du chat-bus dans Mon voisin Totoro ? | Chat-Bus | catbus ; chat bus
Quel est le nom de la créature géante de Mon voisin Totoro ? | Totoro
Quel est le nom du studio qui a produit Your Name ? | CoMix Wave Films | comix wave
Quel est le nom de la série dont les héros combattent des Titans ? | L'Attaque des Titans | attaque des titans ; shingeki no kyojin
Quel est le nom de l'organisation de chasseurs de démons dans Demon Slayer ? | Corps des pourfendeurs | pourfendeurs
Quel est le nom de la technique de respiration de Tanjiro ? | Respiration de l'eau | souffle de l'eau ; water breathing
Quel est le nom du shinigami qui laisse tomber le carnet dans Death Note ? | Ryuk
Quel est le nom du sabre principal de Zoro ? | Wado Ichimonji | wado
Quel est le nom de la série où Ichigo devient un shinigami ? | Bleach
Quelle est la couleur des cheveux de Goku en Super Saiyan ? | Doré | or ; jaune ; blond ; blonde
Quelle est la couleur des cheveux de Sasuke ? | Noir | noirs ; noire
Quel est le nom de l'héroïne de Sailor Moon ? | Usagi | usagi tsukino
Quel est le nom du héros de Prince du tennis ? | Ryoma Echizen | ryoma ; echizen
Quel est le nom du héros de Kuroko's Basket ? | Tetsuya Kuroko | kuroko
Quel est le nom du héros de Mushoku Tensei ? | Rudeus Greyrat | rudeus ; rudy
Quel est le nom du héros de Gurren Lagann ? | Simon | simon
# ── Brawl Stars ───────────────────────────────────────────────────────────
Quelle entreprise développe Brawl Stars ? | Supercell | supercell
Dans quel pays se situe le studio Supercell ? | Finlande
Quel est le premier Brawler créé dans Brawl Stars ? | Shelly
Quel Brawler est un cow-boy armé d'un revolver ? | Colt
Quel Brawler est un mineur qui lance de la dynamite ? | Dynamike | dynamite
Quel Brawler est un cactus ? | Spike
Quel Brawler est un corbeau ? | Crow
Quel Brawler est un génie ? | Gene | genie
Quel Brawler est un caméléon ? | Leon | léon
Quel Brawler est un robot ? | Rico
Quel Brawler invoque un ours ? | Nita
Quel Brawler est une pirate qui tire avec des canons ? | Penny
Quel Brawler est une tireuse d'élite ? | Piper
Quel Brawler est une diseuse de bonne aventure ? | Tara
Quel Brawler est un vampire ? | Mortis
Quel mode consiste à récolter des gemmes et à en garder 10 ? | Gem Grab | gemmes
Quel mode est un jeu de football avec un ballon ? | Brawl Ball | brawl ball
Quel mode oppose dix joueurs en solo, le dernier debout gagne ? | Showdown | solo showdown
Quel mode consiste à voler un coffre au centre de la carte ? | Heist | braquage
Quel mode consiste à éliminer une cible à abattre ? | Bounty | prime
Quel mode consiste à garder une zone au centre de la carte ? | Hot Zone | zone chaude
Quel mode oppose des duos ? | Duo Showdown | duo showdown
Quelle est la monnaie premium de Brawl Stars ? | Gemmes | gems ; gemme
Quelle est la monnaie utilisée pour améliorer les Brawlers ? | Pièces | pieces ; coins ; coin
Quel est le nom de la progression premium saisonnière ? | Brawl Pass | pass brawl
Quel est le nom de la compétition mondiale de Brawl Stars ? | Brawl Stars Championship | bsc ; championnat du monde brawl stars
Combien de joueurs s'affrontent en Showdown ? | 10 | dix
Combien de gemmes faut-il récolter pour gagner en Gem Grab ? | 10 | dix
Combien de buts faut-il marquer pour gagner en Brawl Ball ? | 2 | deux
Combien de joueurs par équipe en Gem Grab ? | 3 | trois
# ── Christianisme ─────────────────────────────────────────────────────────
Combien d'évangiles canoniques le Nouveau Testament contient-il ? | 4 | quatre
Quels sont les quatre évangélistes ? | Matthieu, Marc, Luc et Jean | matthieu marc luc jean
Combien d'apôtres Jésus a-t-il choisis ? | 12 | douze
Quel apôtre a renié Jésus trois fois ? | Pierre | saint pierre ; simon-pierre
Quel apôtre a douté de la résurrection de Jésus ? | Thomas | didyme ; saint thomas
Quel apôtre a trahi Jésus ? | Judas | judas iscariote
Quel est le nom de la mère de Jésus ? | Marie | sainte marie ; vierge marie
Quel est le nom du père adoptif de Jésus ? | Joseph
Dans quelle ville Jésus est-il né ? | Bethléem | bethleem
Dans quelle ville Jésus a-t-il grandi ? | Nazareth
Dans quel fleuve Jésus a-t-il été baptisé ? | Jourdain | le jourdain
Quel est le nom du prophète qui a baptisé Jésus ? | Jean le Baptiste | jean baptiste
Quel est le nom du premier homme selon la Genèse ? | Adam
Quel est le nom de la première femme selon la Genèse ? | Ève | eve
Quel est le nom du frère d'Abel qui l'a tué ? | Caïn | cain
Quel patriarche a construit l'arche ? | Noé | noe
Quel prophète a reçu les Dix Commandements ? | Moïse | moise
Quel est le nom de la montagne où Moïse a reçu les Dix Commandements ? | Sinaï | mont sinai ; sinai
Combien de commandements contient le Décalogue ? | 10 | dix
Combien de livres contient la Torah ? | 5 | cinq
Combien de livres contient la Bible chrétienne ? | 73 | soixante-treize
Quel est le dernier livre de la Bible ? | Apocalypse | apocalypse de jean
Quel est le premier livre de la Bible ? | Genèse | genese
Combien de psaumes contient le livre des Psaumes ? | 150 | cent cinquante
Quel roi d'Israël est considéré comme l'auteur de nombreux psaumes ? | David | roi david
Quel roi d'Israël a construit le premier Temple de Jérusalem ? | Salomon
Quel géant a été tué par David ? | Goliath | goliath
Quel est le nom du bateau construit par Noé ? | Arche | l'arche ; arche de noé
Quelle est la fête qui célèbre la naissance de Jésus ? | Noël | noel
Quelle est la fête qui célèbre la résurrection de Jésus ? | Pâques | paques
Quelle est la fête qui commémore la descente de l'Esprit saint sur les apôtres ? | Pentecôte | pentecote
Combien de jours dure le Carême ? | 40 | quarante
Quel est le nom du mercredi qui marque le début du Carême ? | Mercredi des Cendres | cendres
Quel est le nom du dimanche précédant Pâques ? | Dimanche des Rameaux | rameaux
Combien de sacrements compte l'Église catholique ? | 7 | sept
Quel sacrement scelle l'union d'un homme et d'une femme ? | Mariage
Quel sacrement pardonne les péchés ? | Réconciliation | confession ; pénitence
Quel est le nom du chemin de la souffrance de Jésus ? | Chemin de croix | chemin de croix
Combien de stations compte le chemin de croix ? | 14 | quatorze
Quel est le nom du concile qui a défini le Credo en 325 ? | Nicée | concile de nicée
Quel empereur romain a convoqué le concile de Nicée ? | Constantin | constantin ier
Quel est le nom du moine qui a affiché les 95 thèses en 1517 ? | Martin Luther | luther
Quel réformateur français a écrit l'Institution de la religion chrétienne ? | Jean Calvin | calvin
En quelle année Martin Luther a-t-il affiché les 95 thèses ? | 1517
En quelle année a eu lieu le schisme entre Rome et Constantinople ? | 1054
Quel est le nom du pape qui a fait construire la basilique Saint-Pierre ? | Jules II | jules ii
Quelle est la plus grande église du monde ? | Basilique Saint-Pierre | saint-pierre ; saint pierre
Quel est le nom de la chapelle du Vatican ornée par Michel-Ange ? | Chapelle Sixtine | sixtine
Quel peintre a réalisé le plafond de la chapelle Sixtine ? | Michel-Ange | michelangelo ; michel ange
Quel saint a fondé l'ordre des franciscains ? | François d'Assise | saint francois
Quel saint a fondé l'ordre des bénédictins ? | Benoît de Nursie | saint benoit ; benoit
Quel saint est associé à Lourdes ? | Bernadette Soubirous | bernadette
Quel est le nom du lieu de pèlerinage où Bernadette a eu des apparitions ? | Lourdes
Quelle est la ville espagnole du pèlerinage vers Saint-Jacques ? | Saint-Jacques-de-Compostelle | compostelle
Quel est le nom du théologien qui a écrit la Somme théologique ? | Thomas d'Aquin | saint thomas d'aquin
Quel docteur de l'Église a écrit Les Confessions ? | Augustin d'Hippone | saint augustin ; augustin
Quelle sainte française a été brûlée à Rouen en 1431 ? | Jeanne d'Arc | jeanne darc
Quel est le nom de la fête de la Toussaint ? | 1er novembre | Toussaint
Quel est le nom du jour de la fête de tous les saints ? | Toussaint | 1er novembre
Quel est le nom du dieu unique en trois personnes ? | Trinité | sainte trinite
Quelles sont les trois personnes de la Trinité ? | Père, Fils et Esprit saint | pere fils esprit saint
Quel est le nom de l'Ancien Testament en hébreu ? | Tanakh | tanakh
Quel est le nom du livre qui raconte la vie de Jésus ? | Évangile | evangiles
Quel évangile commence par « Au commencement était le Verbe » ? | Jean | evangile de jean
Quel évangéliste était médecin ? | Luc | saint luc
Quel évangéliste a écrit les Actes des apôtres ? | Luc | saint luc
Quel est le nom du successeur de Pierre comme chef de l'Église catholique ? | Pape | le pape
Quelle est la couleur liturgique du temps de l'Avent ? | Violet | mauve
Quelle est la couleur liturgique de la fête de Noël ? | Blanc | blanche
Quel est le nom de la grande pièce du Vatican ... Quelle est la couleur du vêtement du pape ? | Blanc | blanche
Quel est le nom de la couronne d'épines portée par Jésus ? | Couronne d'épines | couronne d'epines
Quel est le nom du lieu où Jésus a été crucifié ? | Golgotha | calvaire ; golgotha
Quel est le nom de la prière que Jésus a enseignée à ses disciples ? | Notre Père | pater ; le notre pere
Quel est le nom de la prière qui commence par « Je vous salue, Marie » ? | Ave Maria | je vous salue marie
Combien de jours Jésus a-t-il jeûné dans le désert ? | 40 | quarante
Quel est le nom du prophète qui a été avalé par un poisson ? | Jonas | jonas
Quel est le nom du prophète enlevé au ciel dans un char de feu ? | Élie | elie ; elias
Quel est le nom de la ville où Paul a reçu sa conversion ? | Damas | damascus
Quel apôtre est le patron des pêcheurs ? | Pierre | saint pierre
Quel apôtre a été décapité ? | Paul | saint paul
Quel est le nom de l'empereur romain à l'époque de la naissance de Jésus ? | Auguste | cesar auguste
Quel est le nom de la sainte qui a vu Jésus à la résurrection ? | Marie-Madeleine | marie madeleine
Quel est le nom de la fête qui marque le début de l'année liturgique ? | Avent | l'avent
Quel est le nom de la fête du Christ Roi ? | Christ Roi | christ-roi
Quel est le nom du symbole de foi chrétienne ? | Credo | symbole des apotres
Quel est le nom du pape qui a choisi le nom François ? | Jorge Mario Bergoglio | bergoglio
Quel est le nom du pape du Concile Vatican II ? | Jean XXIII | jean XXIII
Quelle est l'ancienne langue liturgique de l'Église catholique ? | Latin
Quelle est l'ancienne langue du Nouveau Testament ? | Grec | grec koine
Quelle est la langue dans laquelle les Évangiles ont été écrits ? | Grec | koinè
Quel est le nom de l'objet liturgique qui contient les hosties ? | Ciboire | ciboire
Quel est le nom de l'objet dans lequel on verse le vin de messe ? | Calice | le calice
Quel est le nom du vêtement liturgique du prêtre ? | Chasuble | chasuble
# ── Islam ────────────────────────────────────────────────────────────────
Combien de piliers compte l'islam ? | 5 | cinq
Quel est le premier pilier de l'islam ? | Shahada | chahada ; profession de foi
Quel est le deuxième pilier de l'islam ? | Salat | salat ; prière ; priere
Quel est le troisième pilier de l'islam ? | Zakat | zakat ; aumône
Quel est le quatrième pilier de l'islam ? | Sawm | sawm ; jeûne ; jeune
Quel est le cinquième pilier de l'islam ? | Hajj | hajj ; pèlerinage ; pelerinage
Combien de fois par jour les musulmans prient-ils ? | 5 | cinq
Quel est le livre sacré de l'islam ? | Coran | le coran ; quran
Combien de sourates compte le Coran ? | 114 | cent quatorze
Quelle est la première sourate du Coran ? | Al-Fatiha | fatiha ; la fatiha ; l'ouverture
Quelle est la plus longue sourate du Coran ? | Al-Baqara | baqara ; la vache
Quel est le nom de la ville sainte où se trouve la Kaaba ? | La Mecque | mecque ; makkah
Quel est le nom du bâtiment cubique de la Mecque ? | Kaaba | ka'ba ; kaba
Quel est le nom de la ville où le prophète Mahomet est mort ? | Médine | medine ; madinah
Quel est le nom du mois du jeûne ? | Ramadan | ramadhan
Quel est le nom de la fête qui marque la fin du Ramadan ? | Aïd al-Fitr | aid al fitr ; aid el fitr ; aïd el fitr
Quel est le nom de la fête du sacrifice ? | Aïd al-Adha | aid al adha ; aïd el kebir ; aid el kebir
Quel est le nom de l'ange qui a révélé le Coran à Mahomet ? | Gabriel | jibril ; djibril
Quel est le nom du premier calife de l'islam ? | Abou Bakr | abu bakr ; abu bakr as-siddiq
Quel est le nom du troisième calife de l'islam ? | Othman | uthman ; othman ibn affan
Quel est le nom du gendre de Mahomet et quatrième calife ? | Ali | ali ibn abi talib
Quel est le nom de l'année où Mahomet quitte La Mecque pour Médine ? | Hégire | hijra ; l'hégire
En quelle année a eu lieu l'Hégire ? | 622
Quelle est la religion monothéiste fondée au VIIe siècle ? | Islam | l'islam
Quel est le nom de la mosquée la plus sainte de l'islam ? | Mosquée al-Haram | masjid al-haram ; mosquée sacrée
Quel est le nom de la mosquée de Médine ? | Mosquée du Prophète | al-masjid an-nabawi ; mosquée du prophète
Quel est le nom du dôme doré de Jérusalem ? | Dôme du Rocher | dome du rocher
Quel est le nom de la mosquée d'Istanbul surnommée la mosquée bleue ? | Mosquée Sultan Ahmed | sultanahmet ; mosquee bleue
Quel est le nom du palais-forteresse de Grenade ? | Alhambra | l'alhambra
Quel est le nom de la mosquée de Cordoue ? | Mosquée de Cordoue | mezquita
Quel est le nom de l'université islamique la plus ancienne du monde encore active ? | Al-Azhar | al azhar ; university al-azhar
Quel est le nom de la mosquée des Omeyyades à Damas ? | Mosquée des Omeyyades | omeyyades ; umayyade
Quel est le nom de l'appel à la prière ? | Adhan | azan ; adan
Quel est le nom de la personne qui appelle à la prière ? | Muezzin | muezzin
Quel est le nom de la direction vers la Mecque ? | Qibla | kiblah ; kibla
Quel est le nom du chef de la prière en islam ? | Imam | l'imam
Quel est le nom du recueil des paroles et des actes de Mahomet ? | Hadith | hadiths ; sunna
Quel est le nom de la tradition des actes et des paroles de Mahomet ? | Sunna | la sunna
Quel est le nom du courant majoritaire de l'islam ? | Sunnisme | sunnite ; sunnites
Quel est le nom du courant de l'islam dont les membres suivent les descendants d'Ali ? | Chiisme | chiite ; chiites
Quel est le nom du mois où le Coran a été révélé ? | Ramadan | ramadhan
Quel est le nom de la nuit où le Coran a été révélé ? | Laylat al-Qadr | nuit du destin ; nuit du pouvoir
Quel est le nom du chapelet musulman ? | Misbaha | tasbih ; chapelet
Quel est le nom de la formule « Il n'y a de dieu qu'Allah » ? | Shahada | chahada
Quel savant perse est considéré comme le père de l'algèbre ? | Al-Khwarizmi | khwarizmi ; al khwarizmi
Quel médecin persan a écrit Le Canon de la médecine ? | Avicenne | ibn sina
Quel philosophe andalou a commenté Aristote ? | Averroès | ibn rushd
Quel explorateur marocain a écrit la Rihla ? | Ibn Battuta | ibn battouta
Quel est le nom du calendrier islamique ? | Hégire | calendrier hégirien ; hijri
Quel est le nom du prophète cité le plus souvent dans le Coran ? | Moïse | moise
Quel est le nom du prophète considéré comme le dernier de l'islam ? | Mahomet | muhammad ; mohammed ; mahomet
Quel est le nom du prophète qui a construit la Kaaba avec son fils ? | Abraham | ibrahim
Quel est le nom du prophète envoyé à Pharaon ? | Moïse | moise
Quel est le nom du prophète cité dans le Coran et qui est le père d'Isaac ? | Abraham | ibrahim
Quel est le nom du prophète qui a été jeté dans un puits par ses frères ? | Joseph | yusuf
Quel est le nom de la sourate qui porte le nom d'une femme ? | Maryam | marie
Quel est le nom de la mère de Jésus dans le Coran ? | Maryam | marie
Quel est le nom de la première femme de Mahomet ? | Khadija | khadidja
Quel est le nom de la fille de Mahomet ? | Fatima | fatimah
Quel est le nom de la femme qui a été la première à croire en Mahomet ? | Khadija | khadidja
Quel est le nom de la mosquée construite à Kairouan ? | Mosquée de Kairouan | grande mosquee kairouan
Quel est le nom du monument de Jérusalem à côté du Dôme du Rocher ? | Mosquée al-Aqsa | al-aqsa ; al aqsa
Quel est le nom du minaret de la mosquée de Samarra ? | Malwiya | minaret malwiya
Quel est le nom de la mosquée à Casablanca construite par Hassan II ? | Mosquée Hassan II | hassan ii
Quel est le nom de la sourate qui parle des abeilles ? | An-Nahl | nahl
Quel est le nom de la sourate qui parle de la vache ? | Al-Baqara | baqara
Quel est le nom de la sourate qui parle de la famille d'Imran ? | Al Imran | al-imran ; ali imran
Quel est le nom de la sourate qui parle de la femme ? | An-Nisa | nisa
Quel est le nom de la sourate qui parle de la table servie ? | Al-Maida | maida
Quel est le nom du livre des révélations de Dieu à Mahomet ? | Coran | le coran
# ── Football (suite) ─────────────────────────────────────────────────────
Quel pays a remporté la Coupe du monde 2010 ? | Espagne
Quel pays a remporté la Coupe du monde 2002 ? | Brésil
Quel pays a remporté la Coupe du monde 1974 ? | Allemagne de l'Ouest | RFA ; allemagne
Quel pays a remporté la Coupe du monde 1982 ? | Italie
Quel pays a remporté la Coupe du monde 1978 ? | Argentine
Quel pays a remporté la Coupe du monde 1958 ? | Brésil
Quel pays a remporté la Coupe du monde 1950 ? | Uruguay
Quel pays a remporté l'Euro 2012 ? | Espagne
Quel pays a remporté l'Euro 2008 ? | Espagne
Quel pays a remporté l'Euro 2004 ? | Grèce
Quel pays a remporté l'Euro 2000 ? | France
Quel pays a remporté l'Euro 1996 ? | Allemagne
Quel pays a remporté l'Euro 1992 ? | Danemark
Quel pays a remporté l'Euro 1984 ? | France
Quel club a remporté la Ligue des champions 2000 ? | Real Madrid
Quel club a remporté la Ligue des champions 2003 ? | AC Milan | milan ; ac milan
Quel club a remporté la Ligue des champions 2005 ? | Liverpool
Quel club a remporté la Ligue des champions 2008 ? | Manchester United | man utd ; man united
Quel club a remporté la Ligue des champions 2009 ? | Barcelone | fc barcelone ; barça
Quel club a remporté la Ligue des champions 2010 ? | Inter Milan | inter
Quel club a remporté la Ligue des champions 2012 ? | Chelsea
Quel club a remporté la Ligue des champions 2013 ? | Bayern Munich | bayern
Quel club a remporté la Ligue des champions 2016 ? | Real Madrid
Quel club a remporté la Ligue des champions 2017 ? | Real Madrid
Quel club a remporté la Ligue des champions 2018 ? | Real Madrid
Quel club a remporté la Ligue des champions 2019 ? | Liverpool
Quel club a remporté la Ligue des champions 2020 ? | Bayern Munich | bayern
Quel club a remporté la Ligue des champions 2021 ? | Chelsea
Quel club a remporté la Ligue des champions 2022 ? | Real Madrid
Quel club a remporté la Ligue des champions 1993 ? | Olympique de Marseille | om ; marseille
Quel club a remporté la Ligue des champions 1994 ? | AC Milan | milan ; ac milan
Quel club a remporté la Ligue des champions 1997 ? | Borussia Dortmund | dortmund
Quel club a remporté la Ligue des champions 1996 ? | Juventus | juve
Quel club a remporté la Ligue des champions 1992 ? | Barcelone | fc barcelone ; barça
Quel est le nom du stade de Lyon ? | Groupama Stadium | parc olympique lyonnais
Quel est le nom du stade de Lille ? | Stade Pierre-Mauroy | pierre mauroy
Quel est le nom du stade de Lens ? | Bollaert-Delelis | bollaert
Quel est le nom du stade de Saint-Étienne ? | Geoffroy-Guichard | geoffroy guichard
Quel est le nom du stade de Rennes ? | Roazhon Park | roazhon
Quel est le nom du stade de Nice ? | Allianz Riviera | allianz riviera
Quel est le nom du stade de Chelsea ? | Stamford Bridge
Quel est le nom du stade de Manchester United ? | Old Trafford
Quel est le nom du stade de Tottenham ? | Tottenham Hotspur Stadium | tottenham
Quel est le nom du stade de l'Atlético de Madrid ? | Metropolitano | wanda metropolitano ; civitas metropolitano
Quel club est surnommé « les Gunners » ? | Arsenal
Quel club est surnommé « les Citizens » ? | Manchester City | city
Quel club est surnommé « les Spurs » ? | Tottenham | spurs
Quel club est surnommé « les Magpies » ? | Newcastle | newcastle united
Quel club est surnommé « les Toffees » ? | Everton
Quel club est surnommé « les Hammers » ? | West Ham | west ham united
Quel club est surnommé « les Gones » ? | Olympique lyonnais | lyon ; ol
Quel club est surnommé « les Girondins » ? | Bordeaux | girondins
Quel club est surnommé « les Sang et Or » ? | RC Lens | lens
Quel club est surnommé « les Granata » ? | Torino | torino
Quel club est surnommé « les Colchoneros » ? | Atlético de Madrid | atletico ; atlético
Quel club est surnommé « les Bianconeri » ? | Juventus | juve
Quel club est surnommé « les Nerazzurri » ? | Inter Milan | inter
Quel club est surnommé « les Rossoneri » ? | AC Milan | milan
Quelle est la date de la Coupe du monde 2026 ? | 2026
Quel pays est hôte de la Coupe du monde 2022 ? | Qatar
Quel pays a organisé la Coupe du monde 2014 ? | Brésil
Quel pays a organisé la Coupe du monde 2018 ? | Russie
Quel pays a organisé la Coupe du monde 2006 ? | Allemagne
Quel pays a organisé la Coupe du monde 2002 ? | Corée du Sud et Japon | japon ; coree du sud
Quel pays a organisé la Coupe du monde 1998 ? | France
Quel pays a organisé la Coupe du monde 1994 ? | États-Unis | etats unis ; usa
# ── Animés (suite) ───────────────────────────────────────────────────────
Quel est le nom du héros de Sword Art Online ? | Kirito | kazuto kirigaya
Quel est le nom du héros de Hellsing ? | Alucard
Quel est le nom du héros de Initial D ? | Takumi Fujiwara | takumi ; fujiwara
Quel est le nom du héros de Mobile Suit Gundam ? | Amuro Ray | amuro
Quel est le nom du héros de Beyblade ? | Tyson Granger | tyson
Quel est le nom du héros de Yu Yu Hakusho ? | Yusuke Urameshi | urameshi ; yusuke
Quel est le nom du héros de Digimon Adventure ? | Taichi Yagami | taichi ; tai
Quel est le nom de l'héroïne de Card Captor Sakura ? | Sakura Kinomoto | sakura
Quel est le nom de l'héroïne de Ghost in the Shell ? | Motoko Kusanagi | kusanagi
Quel est le nom du héros de Inuyasha ? | Inuyasha | inu yasha
Quel est le nom du héros de Ao no Exorcist ? | Rin Okumura | rin
Quel est le nom du héros de Bungo Stray Dogs ? | Atsushi Nakajima | atsushi ; nakajima
Quel est le nom du héros de Noragami ? | Yato
Quel est le nom du héros de Fire Force ? | Shinra Kusakabe | shinra
Quel est le nom du professeur de Assassination Classroom ? | Koro-sensei | korosensei ; koro sensei
Quel est le nom de la protagoniste de The Promised Neverland ? | Emma
Quel est le nom de l'héroïne de Kakegurui ? | Yumeko Jabami | yumeko
Quel est le nom du héros de Golden Kamuy ? | Saichi Sugimoto | sugimoto
En quelle année est sorti le premier épisode de Sailor Moon ? | 1992
En quelle année est sorti le premier épisode de Pokémon ? | 1997
En quelle année est sorti le premier épisode de Hunter x Hunter (1999) ? | 1999
En quelle année est sorti le premier épisode de Sword Art Online ? | 2012
En quelle année est sorti le premier épisode de Demon Slayer ? | 2019
En quelle année est sorti le premier épisode de Attack on Titan ? | 2013
En quelle année est sorti le premier épisode de Fullmetal Alchemist: Brotherhood ? | 2009
En quelle année est sorti Neon Genesis Evangelion ? | 1995
En quelle année est sorti Cowboy Bebop ? | 1998
En quelle année est sorti Jujutsu Kaisen ? | 2020
En quelle année est sorti Mon voisin Totoro ? | 1988
En quelle année est sorti Princesse Mononoké ? | 1997
Quel est le type du Pokémon Pikachu ? | Électrique | electrique
Quel est le nom de l'évolution de Pikachu ? | Raichu
Quel est le nom du Pokémon bleu tortue de la première génération ? | Carapuce | squirtle
Quel est le nom du Pokémon psychique de la première génération créé par génétique ? | Mewtwo
Combien de Pokémon compte la première génération ? | 151 | cent cinquante et un | cent-cinquante-et-un
Quel est le nom de la capacité de Totoro ? | Chat-Bus
Quel est le nom du gardien des animaux dans Mon voisin Totoro ? | Totoro
Quel studio a produit Attack on Titan saison 1 ? | Wit Studio | wit
Quel est le nom du studio qui a produit Spirited Away ? | Studio Ghibli | ghibli
# ── Christianisme (suite) ────────────────────────────────────────────────
Quel est le nom de la mère de Jean-Baptiste ? | Élisabeth | elisabeth
Quelle est la ville natale d'Abraham ? | Ur | ur en chaldée
Quel pape a convoqué le concile Vatican II ? | Jean XXIII | jean 23
Quel pape a été élu en 1978 et est originaire de Pologne ? | Jean-Paul II | jean paul ii ; jean-paul 2
Quel pape a démissionné en 2013 ? | Benoît XVI | benoit xvi ; benoit 16
Quel pape a été élu en 2013 et vient d'Argentine ? | François | francois ; bergoglio
Quelle est la date de Noël ? | 25 décembre | 25 decembre ; 25 dec
Quelle est la date de l'Annonciation ? | 25 mars | 25 mars
Quelle est la date de l'Assomption ? | 15 août | 15 aout
Quelle est la date de la Toussaint ? | 1er novembre | 1 novembre ; 1er novembre
Quel est le premier évangile du Nouveau Testament ? | Matthieu | saint matthieu
Combien de pains Jésus a-t-il multipliés pour nourrir la foule ? | 5 | cinq
Combien de poissons Jésus a-t-il multipliés pour nourrir la foule ? | 2 | deux
Combien de tribus d'Israël ? | 12 | douze
Quel patriarche est le père des douze tribus d'Israël ? | Jacob | israel
Quel est le nom du frère de Moïse ? | Aaron | aaron
Quelle prostituée a aidé les espions de Josué à Jéricho ? | Rahab | rahab
Quel juge d'Israël a été trahi par Dalila ? | Samson
Quelle reine a sauvé les juifs de Perse ? | Esther
Quel est le nom du livre de la Bible qui raconte l'histoire de Ruth ? | Ruth
Combien de plaies ont frappé l'Égypte ? | 10 | dix
# ── Islam (suite) ────────────────────────────────────────────────────────
Quel est le nom du rite de tourner autour de la Kaaba ? | Tawaf | tawaf
Quel est le nom de la pierre noire de la Kaaba ? | Hajar al-Aswad | pierre noire ; hajar aswad
Quel est le nom du puits de la Mecque ? | Zamzam | zam zam
Quelles sont les deux collines entre lesquelles on marche pendant le pèlerinage ? | Safa et Marwa | safa marwa ; as-safa ; marwa
Quel est le nom de la plaine où se tient le pèlerinage ? | Arafat | mont arafat ; arafat
Quel est le nom de la sourate qui raconte l'histoire de Joseph ? | Yusuf | youssef ; joseph
Quel est le nom de la sourate du Pèlerinage ? | Al-Hajj | hajj
Quel est le nom de la sourate de la Lumière ? | An-Nur | nour
Quel est le nom de la sourate de la Caverne ? | Al-Kahf | kahf ; la caverne
Quel est le nom de la sourate qui porte le nom du prophète Jonas ? | Yunus | younous
Quel est le nom de la sourate qui porte le nom du prophète Hud ? | Hud
Quel est le nom du verset du Trône ? | Ayat al-Kursi | al-kursi ; kursi
Quel est le nom de l'ange de la mort ? | Azraël | azrael ; malak al-mawt
Quel est le nom de l'ange qui doit souffler dans la trompe du jugement ? | Israfil | israfil
Quel joueur a inscrit le but en or de la finale de l'Euro 2000 ? | David Trezeguet | trezeguet
Quel pays a remporté la Ligue des nations 2019 ? | Portugal
Quel pays a remporté la Coupe des confédérations 2017 ? | Allemagne
Quel club a remporté la Coupe du monde des clubs 2023 ? | Manchester City | man city
Quel club a remporté la Coupe du monde des clubs 2016 ? | Real Madrid
Quel joueur est le meilleur buteur de l'histoire du FC Barcelone ? | Lionel Messi | messi
Quel joueur brésilien est surnommé « le Phénomène » ? | Ronaldo | ronaldo nazario
Quel est le nom de l'équipe de Naruto dirigée par Kakashi ? | Équipe 7 | team 7 ; equipe 7
Quelle est l'attaque signature de Naruto ? | Rasengan
Quelle est l'attaque signature de Goku ? | Kamehameha
Quelle est l'attaque signature de Luffy ? | Gomu Gomu no Pistol | gomu gomu no pistol ; pistolet
Quel est le nom de la technique de foudre de Kakashi ? | Chidori
Quel studio a produit Hunter x Hunter (1999) ? | Nippon Animation
Quel prophète a eu la vision des ossements desséchés ? | Ézéchiel | ezechiel
Quel livre de la Bible commence par « Au commencement » ? | Genèse | genese
Quel est le nom de la fête de la naissance du prophète Mahomet ? | Mawlid | mawlid ; mawlid an-nabi
Quel est le premier mois de l'année islamique ? | Muharram
Quel est le douzième mois du calendrier islamique ? | Dhou al-Hijja | dhu al-hijja ; dhul hijja
Quel est le dixième mois du calendrier islamique ? | Chawwal | shawwal
Combien de mois compte l'année lunaire islamique ? | 12 | douze
Quel est le nom de la sourate qui affirme l'unicité de Dieu ? | Al-Ikhlas | ikhlas ; sincérité
Combien de versets compte la sourate Al-Ikhlas ? | 4 | quatre
"""

HARD = """
# ── Football (très difficiles) ────────────────────────────────────────────
Quel joueur a marqué le but de la victoire de l'Allemagne en finale de la Coupe du monde 1974 ? | Gerd Müller | müller ; muller
Quel gardien a remporté la Coupe du monde 1990 avec l'Allemagne ? | Bodo Illgner | illgner
Quel pays a été éliminé en finale de la Coupe du monde 1982 par l'Italie ? | Allemagne | RFA ; allemagne de l'ouest
Quel club a remporté la première Coupe d'Europe des vainqueurs de coupe en 1961 ? | Fiorentina | ACF Fiorentina
Quel club a remporté la Coupe de l'UEFA en 2001 ? | Liverpool | liverpool fc
Quel est le nom du stade de Porto ? | Dragão | estadio do dragao ; estádio do dragão
Quel est le nom du stade de Benfica ? | Da Luz | estádio da luz ; estadio da luz
Quel est le nom du stade de l'Ajax ? | Johan Cruyff Arena | cruyff
Quel est le nom du stade du Club de Bruges ? | Jan Breydel | jan breydelstadion
Quel est le nom du stade du Standard de Liège ? | Maurice Dufrasne | sclessin ; stade de sclessin
Quel club belge est surnommé les Rouches ? | Standard de Liège | standard ; le standard
Quel est le nom du stade de Naples ? | Diego Armando Maradona | stadio maradona ; san paolo
Quel joueur a remporté le Ballon d'or 1956 ? | Stanley Matthews | matthews
Quel joueur a remporté le Ballon d'or 1963 ? | Lev Yachine | yachine ; yashin
Quel joueur a remporté le Ballon d'or 1982 ? | Paolo Rossi | rossi
Quel joueur a remporté le Ballon d'or 1987 ? | Ruud Gullit | gullit
Quel joueur a remporté le Ballon d'or 1989 ? | Marco van Basten | van basten
Quel joueur a remporté le Ballon d'or 1995 ? | George Weah | weah
Quel joueur a remporté le Ballon d'or 2004 ? | Andriy Shevchenko | chevtchenko ; sheva
Quel joueur a remporté le Ballon d'or 2011 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2013 ? | Cristiano Ronaldo | ronaldo
Quel joueur a remporté le Ballon d'or 2019 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2021 ? | Lionel Messi | messi
Quel est le nom de l'entraîneur qui a mené le Real Madrid au titre de 2014 ? | Carlo Ancelotti | ancelotti
Quel entraîneur a remporté la Ligue des champions avec le Real Madrid en 2002 ? | Vicente del Bosque | del bosque
Quel entraîneur a remporté la Coupe du monde 1998 avec la France ? | Aimé Jacquet | jacquet
Quel est le nom du gardien espagnol vainqueur de la Coupe du monde 2010 ? | Iker Casillas | casillas
Quel est le nom du joueur qui a inscrit le but de la finale de la Coupe du monde 2010 pour l'Espagne ? | Andrés Iniesta | iniesta
Quel est le nom du gardien légendaire de l'équipe de France de 1986 ? | Joël Bats | bats
Quel est le nom de l'équipe qui a inventé le « Total Football » ? | Ajax | ajax amsterdam
Quel est le nom du pays qui a organisé la Coupe du monde 1938 ? | France
Quel est le nom du tournoi de la Copa Libertadores ? | Copa Libertadores | libertadores
Quel est le nom du club de Corinthians ? | Corinthians | sport club corinthians paulista
Quel est le surnom du club de Lille ? | Les Dogues | dogues
Quel est le nom du gardien marocain de la Coupe du monde 2022 ? | Yassine Bounou | bounou ; bono
Quel est le nom du gardien de la Croatie finaliste en 2018 ? | Danijel Subašić | subasic
Quel pays a été finaliste de la Coupe du monde 2018 ? | Croatie
Quel pays a été finaliste de la Coupe du monde 2006 ? | France
Quel pays a été finaliste de la Coupe du monde 2010 ? | Pays-Bas | hollande
Quel pays a été finaliste de la Coupe du monde 1990 ? | Argentine
Quel pays a été éliminé en demi-finale de la Coupe du monde 2018 par la France ? | Belgique
Quel est le nom du trophée de l'Euro ? | Coupe Henri Delaunay | henri delaunay
Quel est le nom du meilleur buteur de l'histoire de la Ligue des champions ? | Cristiano Ronaldo | ronaldo
Quel club a remporté le premier titre de la Ligue des champions en 1956 ? | Real Madrid
Quel club a remporté la Coupe de l'UEFA 1990 ? | Juventus | juve
# ── Animés et mangas (très difficiles) ────────────────────────────────────
Quel est le nom du créateur de Berserk ? | Kentaro Miura | miura
Quel est le nom du mangaka de Vagabond ? | Takehiko Inoue | inoue
Quel est le nom du créateur de Ghost in the Shell ? | Masamune Shirow | shirow
Quel est le nom du studio de Cowboy Bebop ? | Sunrise | sunrise
Quel est le nom du créateur de Pokémon ? | Satoshi Tajiri | tajiri
Quel est le nom du créateur de Sailor Moon ? | Naoko Takeuchi | takeuchi
Quel est le nom du mangaka de Yu Yu Hakusho ? | Yoshihiro Togashi | togashi
Quel est le nom du mangaka de Hunter x Hunter ? | Yoshihiro Togashi | togashi
Quel est le nom du créateur de Ranma ½ ? | Rumiko Takahashi | takahashi
Quel est le nom du créateur de Inuyasha ? | Rumiko Takahashi | takahashi
Quel est le nom du créateur de Fullmetal Alchemist ? | Hiromu Arakawa | arakawa
Quel est le nom du créateur de Chainsaw Man ? | Tatsuki Fujimoto | fujimoto
Quel est le nom du créateur de Mob Psycho 100 ? | One | one
Quel est le nom du créateur de Gintama ? | Hideaki Sorachi | sorachi
Quel est le nom du créateur de Dr Stone ? | Riichiro Inagaki | inagaki
Quel est le nom du studio de Evangelion ? | Gainax | khara
Quel est le nom du compositeur de la bande originale de Cowboy Bebop ? | Yoko Kanno | kanno
Quel est le nom du compositeur de la musique de Mon voisin Totoro ? | Joe Hisaishi | hisaishi
Quel est le nom du compositeur de Princesse Mononoké ? | Joe Hisaishi | hisaishi
Quel est le nom du compositeur de Naruto ? | Yasuharu Takanashi | takanashi
Quel est le nom du studio d'animation de Mob Psycho 100 ? | Bones | bones
Quel est le nom du studio d'animation de One Punch Man ? | Madhouse | madhouse
Quel est le nom du studio d'animation de Hunter x Hunter (2011) ? | Madhouse | madhouse
Quel est le nom du studio d'animation de Jujutsu Kaisen ? | MAPPA | mappa
Quel est le nom du studio d'animation de Chainsaw Man ? | MAPPA | mappa
Quel est le nom du studio d'animation de Dr Stone ? | TMS Entertainment | tms
Quel est le nom du studio d'animation de Haikyu!! ? | Production I.G | production ig
Quel est le nom du studio d'animation de Sword Art Online ? | A-1 Pictures | a1 pictures
Quel est le nom de l'héroïne de Madoka Magica ? | Madoka Kaname | madoka
Quel est le nom de l'héroïne de Steins;Gate ? | Kurisu Makise | makise
Quel est le nom du héros de Steins;Gate ? | Rintaro Okabe | okabe ; okarin
Quel est le nom du héros de Serial Experiments Lain ? | Lain Iwakura | lain
Quel est le nom du héros de Trigun ? | Vash the Stampede | vash
Quel est le nom du héros de Dorohedoro ? | Caiman | kaiman
Quel est le nom du héros de Parasyte ? | Shinichi Izumi | izumi ; shinichi
Quel est le nom du héros de Tokyo Ghoul ? | Ken Kaneki | kaneki
Quel est le nom du héros de Claymore ? | Clare | claire
Quel est le nom du héros de Samurai Champloo ? | Mugen | mugen
Quel est le nom de la série dans laquelle on trouve les Quincy ? | Bleach | bleach
Quel est le nom du héros de Vagabond ? | Miyamoto Musashi | musashi
Quel est le nom du héros de Mushishi ? | Ginko | ginko
Quel est le nom du héros de Hikaru no Go ? | Hikaru Shindo | shindo
Quel est le nom du héros de Eyeshield 21 ? | Sena Kobayakawa | kobayakawa
Quel est le nom du héros de Kaguya-sama ? | Miyuki Shirogane | shirogane
Quel est le nom du héros de Blue Lock ? | Yoichi Isagi | isagi
Quel est le nom du héros de Oshi no Ko ? | Aqua Hoshino | aqua ; hoshino
Quel est le nom du héros de Frieren ? | Frieren | frieren ; fern
Quel est le nom de la série où le héros est un chasseur de primes nommé Spike ? | Cowboy Bebop
Quel est le nom du héros de Mirai Nikki ? | Yuno Gasai | gasai
Quel est le nom du héros de Kill la Kill ? | Ryuko Matoi | matoi
Quel est le nom du héros de Mahoutsukai no Yome ? | Chise Hatori | hatori
Quel est le nom de l'héroïne de Your Lie in April ? | Kaori Miyazono | miyazono
Quel est le nom du héros de Gunnm (Battle Angel Alita) ? | Alita | gally
Quel est le nom du héros de Nana ? | Nana Osaki | osaki
Quel est le nom du héros de Akira ? | Kaneda | kaneda ; shotaro kaneda
Quel est le nom de la ville dans Akira ? | Neo-Tokyo | néo-tokyo ; neo tokyo
Quel est le nom de la compagnie de Goku dans Dragon Ball ? | Capsule Corp | capsule corporation
Quel est le nom de la planète d'origine des Saiyans ? | Vegeta | planete vegeta
Quel est le nom du frère de Goku ? | Raditz | radditz
Quel est le nom du frère d'Itachi ? | Sasuke | sasuke
# ── Brawl Stars (très difficiles) ─────────────────────────────────────────
En quelle année Brawl Stars est-il sorti dans le monde ? | 2018
Quel mode oppose des équipes en manches avec élimination ? | Knockout
Quel mode est joué par des équipes de trois qui se disputent une cible ? | Bounty | prime
Quel est le nom de la monnaie gagnée en jouant pour les récompenses ? | Trophées | trophees ; trophy
Quel mode consiste à récolter le plus de points en tenant une zone ? | Hot Zone | zone chaude
Quel mode consiste à capturer des gemmes au centre de la carte ? | Gem Grab | gemmes
Quel Brawler est un chef d'équipe au bazooka ? | Barley | barley
# ── Christianisme (très difficiles) ───────────────────────────────────────
Quel concile a défini le dogme de la Trinité en 381 ? | Constantinople | concile de constantinople
Quel est le nom du concile qui s'est tenu de 1962 à 1965 ? | Vatican II | concile vatican ii
Quel est le nom du grand schisme occidental ? | Schisme d'Occident | grand schisme
Quel est le nom du pape qui a excommunié Luther ? | Léon X | leon x ; leon 10
Quel est le nom du traité qui a mis fin aux guerres de religion en France en 1598 ? | Édit de Nantes | edit de nantes
Quel roi de France a révoqué l'édit de Nantes en 1685 ? | Louis XIV | louis 14
Quel est le nom de l'ordre fondé par Ignace de Loyola ? | Jésuites | compagnie de jesus
Quel est le nom du saint patron de l'Irlande ? | Patrick | saint patrick
Quel est le nom du saint patron des boulangers ? | Honoré | saint honore
Quel saint est représenté avec un dragon ? | Georges | saint georges
Quel saint a donné son manteau à un pauvre ? | Martin | saint martin
Quel est le nom de l'ancienne abbaye bénédictine du Mont-Saint-Michel ? | Mont-Saint-Michel | saint michel
Quel est le nom de l'évangile apocryphe qui parle de l'enfance de Jésus ? | Protévangile de Jacques | protevangile
Quel est le nom du premier concile œcuménique ? | Nicée | concile de nicee
Quel concile a défini le Credo de Nicée-Constantinople ? | Constantinople | concile de constantinople
Quel est le nom de l'hérésie qui nie la divinité du Christ selon Arius ? | Arianisme | arianisme
Quel est le nom du moine qui a traduit la Bible en latin ? | Jérôme | saint jerome ; jerome
Quel est le nom de la traduction latine de la Bible ? | Vulgate | la vulgate
Quel est le nom de la traduction grecque de l'Ancien Testament ? | Septante | la septante
Quel est le nom du manuscrit biblique le plus ancien ? | Codex Sinaiticus | sinaiticus ; codex sinai
Quel est le nom de la ville où a été découvert un ensemble de manuscrits en 1947 ? | Qumrân | qumran
Quel est le nom des manuscrits découverts à Qumrân ? | Manuscrits de la mer Morte | rouleaux de la mer morte ; mer morte
Quel est le nom de la dernière lettre de Paul dans le Nouveau Testament ? | Philémon | lettre a philemon
Quel est le nombre de lettres de Paul dans le Nouveau Testament ? | 13 | treize
Quel est le nom de l'empereur romain qui a fait persécuter les chrétiens en 303 ? | Dioclétien | diocletien
Quel est le nom du premier empereur romain chrétien ? | Constantin | constantin ier
Quel est le nom du symbole du Christ en grec ? | Ichthus | icthus ; ichtus ; poisson
Quel est le nom de l'alphabet grec utilisé pour Christ ? | Chi-Rho | chi rho ; khi rho
Quel est le nom des quatre animaux qui symbolisent les évangélistes ? | Tétramorphe | tetramorphe
Quel est l'animal qui symbolise saint Marc ? | Lion | le lion
Quel est l'animal qui symbolise saint Luc ? | Taureau | le taureau
Quel est l'animal qui symbolise saint Jean ? | Aigle | l'aigle
Quel est l'animal qui symbolise saint Matthieu ? | Ange | homme ; l'ange ; ange
Quel est le nom du plus ancien texte chrétien hors du Nouveau Testament ? | Didachè | didache
Quel est le nom de la montagne de la Transfiguration ? | Thabor | mont thabor
Quel est le nom du jardin où Jésus a prié avant son arrestation ? | Gethsémani | gethsemani ; gethsemane
Quel est le nom du prophète qui a annoncé la venue du Messie en Bethléem ? | Michée | michee
Quel est le nom de l'ancien royaume d'Israël du nord ? | Israël | royaume d'israel
Quel est le nom du roi qui a juré de faire tuer tous les enfants de Bethléem ? | Hérode | herode
Quel est le nom du mage en Matthieu qui offre de l'or ? | Melchior | melchior
Quel est le nom du mage qui offre de la myrrhe ? | Balthazar | balthasar
# ── Islam (très difficiles) ──────────────────────────────────────────────
Quel est le nom de la sourate la plus courte du Coran ? | Al-Kawthar | kawthar ; al kawthar
Quel est le nom de la sourate qui parle de la Fourmi ? | An-Naml | naml
Quel est le nombre de versets de la sourate Al-Fatiha ? | 7 | sept
Quel est le nombre de versets de la sourate Al-Baqara ? | 286 | deux cent quatre-vingt-six
Quel est le nom de la sourate qui porte le nom d'une araignée ? | Al-Ankabut | ankabut ; l'araignee
Quel est le nom du hadith qui dit que les actes valent par leurs intentions ? | Innamal a'malu binniyyat | niyyah | intention
Quel est le nom de la sourate qui parle de l'événement ? | Al-Waqi'a | waqia
Quel est le nom de la plus haute ascension de Mahomet ? | Miʿraj | mi'raj ; miraj ; ascension nocturne
Quel est le nom du voyage nocturne de Mahomet de La Mecque à Jérusalem ? | Isra | al-isra ; isra
Quel est le nom du compagnon qui a compilé le Coran sous le calife Abou Bakr ? | Zayd ibn Thabit | zayd
Quel est le nom du compagnon qui a fait fixer le Coran dans une version unique ? | Othman | uthman
Quel est le nom de la ville d'origine de Mahomet ? | La Mecque | mecque
Quel est le nom du clan de Mahomet ? | Quraych | qouraych ; quraysh
Quel est le nom du premier muezzin de l'islam ? | Bilal | bilal ibn rabah
Quel est le nom de la bataille décisive gagnée par Mahomet en 624 ? | Badr | bataille de badr
Quel est le nom de la bataille de 625 entre musulmans et Mecquois ? | Uhud | ohud ; bataille d'uhud
Quel est le nom du traité signé à Hudaybiyya ? | Traité de Hudaybiyya | hudaybiyya
Quel est le nom de la mosquée construite par Ibn Tulun au Caire ? | Mosquée d'Ibn Tulun | ibn tulun
Quel est le nom de la plus ancienne mosquée au Caire ? | Mosquée Amr ibn al-As | amr ibn al as ; mosquee amr
Quel est le nom de la ville où se trouve la mosquée Zitouna ? | Tunis | zitouna
Quel est le nom de la mosquée de Kairouan construite au VIIe siècle ? | Grande Mosquée de Kairouan | kairouan
Quel est le nom du premier calife de la dynastie des Omeyyades ? | Muawiya | mu'awiya ; moawiya
Quel est le nom du calife de la dynastie des Abbassides qui a fondé Bagdad ? | Al-Mansur | mansour
Quel est le nom de la dynastie qui a fondé Bagdad ? | Abbassides | abbassides ; abbasides
Quel est le nom du sultan qui a conquis Constantinople en 1453 ? | Mehmed II | mehmet ii ; mehmed
Quel est le nom du théologien ash'arite célèbre au XIe siècle ? | Al-Ghazali | ghazali ; al ghazali
Quel est le nom du savant qui a compilé le Sahih al-Bukhari ? | Al-Bukhari | boukhari ; bukhari
Quel est le nom du savant qui a compilé le Sahih Muslim ? | Muslim ibn al-Hajjaj | muslim
Quel est le nom du plus grand philosophe musulman de Cordoue ? | Averroès | ibn rushd
Quel est le nom du mathématicien qui a donné son nom à l'algorithme ? | Al-Khawarizmi | khwarizmi
Quel est le nom du plus grand poète persan du Moyen Âge ? | Rumi | jalal al-din rumi ; roumi
Quel est le nom de la capitale de l'Empire omeyyade ? | Damas | damascus
Quel est le nom de la première mosquée de l'islam ? | Quba | mosquée de quba ; masjid quba
# ── Football (très difficiles, suite) ────────────────────────────────────
Quel est le surnom de l'équipe nationale des Pays-Bas ? | Oranje | les oranje
Quel est le surnom de l'équipe nationale de Belgique ? | Diables rouges | les diables rouges
Quel est le surnom de l'équipe nationale d'Allemagne ? | Die Mannschaft | la mannschaft ; mannschaft
Quel est le surnom de l'équipe nationale du Portugal ? | Les Quinas | selecao das quinas ; quinas
Quel est le nom de la compétition des nations européennes créée en 2018 ? | UEFA Nations League | ligue des nations ; nations league
Quel joueur a remporté le Ballon d'or 1957 ? | Alfredo Di Stéfano | di stefano ; di stéfano
Quel joueur a remporté le Ballon d'or 1958 ? | Raymond Kopa | kopa
Quel joueur a remporté le Ballon d'or 1960 ? | Luis Suárez | suarez
Quel joueur a remporté le Ballon d'or 1964 ? | Denis Law | law
Quel joueur a remporté le Ballon d'or 1968 ? | George Best | best
Quel joueur a remporté le Ballon d'or 1972 ? | Franz Beckenbauer | beckenbauer
Quel joueur a remporté le Ballon d'or 1978 ? | Kevin Keegan | keegan
Quel joueur a remporté le Ballon d'or 1980 ? | Karl-Heinz Rummenigge | rummenigge
Quel joueur a remporté le Ballon d'or 1986 ? | Igor Belanov | belanov
Quel joueur a remporté le Ballon d'or 1991 ? | Jean-Pierre Papin | papin
Quel joueur a remporté le Ballon d'or 1993 ? | Roberto Baggio | baggio
Quel joueur a remporté le Ballon d'or 1994 ? | Hristo Stoichkov | stoichkov
Quel joueur a remporté le Ballon d'or 2002 ? | Ronaldo | ronaldo brésilien ; ronaldo le brésilien
Quel joueur a remporté le Ballon d'or 2003 ? | Pavel Nedvěd | nedved ; nedved
Quel joueur a remporté le Ballon d'or 2005 ? | Ronaldinho
Quel joueur a remporté le Ballon d'or 2006 ? | Fabio Cannavaro | cannavaro
Quel joueur a remporté le Ballon d'or 2009 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2014 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2015 ? | Lionel Messi | messi
Quel joueur a remporté le Ballon d'or 2016 ? | Cristiano Ronaldo | ronaldo
Quel joueur a remporté le Ballon d'or 2017 ? | Cristiano Ronaldo | ronaldo
Quel joueur a remporté le Ballon d'or 1958 et est français ? | Raymond Kopa | kopa
# ── Animés (très difficiles, suite) ──────────────────────────────────────
Quel est le nom du créateur de Fairy Tail ? | Hiro Mashima | mashima
Quel est le nom du créateur de Black Clover ? | Yūki Tabata | tabata ; yuki tabata
Quel est le nom du créateur de Sword Art Online ? | Reki Kawahara | kawahara
Quel est le nom du créateur de Tokyo Ghoul ? | Sui Ishida | ishida
Quel est le nom du créateur de Spy x Family ? | Tatsuya Endo | endo
Quel est le nom du créateur de Jujutsu Kaisen ? | Gege Akutami | akutami
Quel est le nom du créateur de Demon Slayer ? | Koyoharu Gotouge | gotouge
Quel est le nom du créateur de Bleach ? | Tite Kubo | kubo
Quel est le nom du créateur de Haikyu!! ? | Haruichi Furudate | furudate
Quel est le nom du créateur de Vinland Saga ? | Makoto Yukimura | yukimura
Quel studio a produit Sword Art Online ? | A-1 Pictures | a1 pictures ; a-1
Quel studio a produit Hunter x Hunter (2011) ? | Madhouse
Quel studio a produit Dragon Ball Z ? | Toei Animation | toei
# ── Christianisme (très difficiles, suite) ────────────────────────────────
Quel est le nom de la bataille de 1571 entre chrétiens et ottomans ? | Lépante | bataille de lepante ; lepante
Quel roi franc s'est converti au christianisme vers 496 ? | Clovis | clovis ier
Quel ordre militaire a été dissous en 1312 ? | Templiers | ordre du temple
Quel roi de France a mené la septième croisade en 1248 ? | Louis IX | saint louis ; louis 9
Quelle chapelle royale de Paris abrite des vitraux du XIIIe siècle ? | Sainte-Chapelle | sainte chapelle
Quelle sainte est patronne des missions ? | Thérèse de Lisieux | therese de lisieux ; sainte therese
Quel saint est considéré comme le premier évêque de Paris ? | Denis | saint denis
# ── Islam (très difficiles, suite) ────────────────────────────────────────
Quel historien a écrit la Muqaddima ? | Ibn Khaldoun | ibn khaldoun
Quelle dynastie a construit l'Alhambra ? | Nasrides | nasrides ; nasrite ; nasride
Quelle dynastie a régné sur Cordoue au Xe siècle ? | Omeyyades | omeyyades ; umayyades
Quelle dynastie a fondé Le Caire en 969 ? | Fatimides | fatimides ; fatimide
Quel empire a pris Constantinople en 1453 ? | Ottoman | ottomans ; empire ottoman
Quel sultan a conquis l'Égypte en 1517 ? | Sélim Ier | selim ier ; selim 1er ; selim 1
Quelle bataille de 732 a arrêté l'avancée musulmane en Gaule ? | Poitiers | bataille de poitiers ; tours
Quel savant a écrit le Kitab al-Manazir (Traité d'optique) ? | Ibn al-Haytham | alhazen ; al-haytham
Quel architecte ottoman a conçu la mosquée Süleymaniye ? | Mimar Sinan | sinan
Quel est le titre du livre de Malik ibn Anas, base de la jurisprudence malikite ? | Al-Muwatta | muwatta ; mouwatta
Quel est le nom du fondateur de l'école hanafite ? | Abou Hanifa | abu hanifa ; abou hanifa ; al-nu'man
Quel est le nom du fondateur de l'école malikite ? | Malik ibn Anas | malik
Quel est le nom du fondateur de l'école chafiite ? | Al-Shafi'i | shafii ; chafii ; al chafii
Quel est le nom du fondateur de l'école hanbalite ? | Ahmad ibn Hanbal | hanbal ; ahmad ibn hanbal
"""


# Questions à thèmes : même format que le reste de la banque
from bot.quiz_questions_extra import parse as _parse  # noqa: E402

NORMAL_LINES = [line.strip() for line in NORMAL.strip().splitlines() if line.strip() and not line.strip().startswith("#")]
HARD_LINES = [line.strip() for line in HARD.strip().splitlines() if line.strip() and not line.strip().startswith("#")]

THEMES_NORMAL = _parse(NORMAL_LINES)
THEMES_HARD = _parse(HARD_LINES)

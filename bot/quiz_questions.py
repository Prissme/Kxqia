"""English question bank. Line format: question | answer | alias ; alias"""

from bot.quiz_questions_extra import parse

NORMAL = """
What is the capital of Australia? | Canberra
What is the capital of Canada? | Ottawa
What is the capital of Japan? | Tokyo
What is the capital of Spain? | Madrid
What is the capital of Italy? | Rome
What is the capital of Portugal? | Lisbon | lisboa
What is the capital of Egypt? | Cairo
What is the capital of Morocco? | Rabat
What is the capital of Norway? | Oslo
What is the capital of Greece? | Athens
What is the largest ocean in the world? | Pacific | pacific ocean
What is the smallest country in the world? | Vatican City | vatican
What is the largest country in the world by area? | Russia
In which country is Machu Picchu? | Peru
Which river flows through Paris? | The Seine | seine
Which river flows through Liège? | The Meuse | meuse
What is the highest mountain in the world? | Mount Everest | everest
On which continent is the Sahara desert? | Africa
Which country is shaped like a boot? | Italy
In which country is the city of Marrakech? | Morocco
In what year did humans first walk on the Moon? | 1969
In what year did the Berlin Wall fall? | 1989
In what year did the French Revolution begin? | 1789
In what year did World War I begin? | 1914
In what year did World War II end? | 1945
In what year did Belgium become independent? | 1830
In what year did Christopher Columbus reach the Americas? | 1492
Which French emperor was exiled to Saint Helena? | Napoleon | napoleon bonaparte ; bonaparte
Which ancient people built the pyramids of Giza? | The Egyptians | egyptians ; ancient egyptians
Which French king was nicknamed the Sun King? | Louis XIV | louis 14
Which ocean liner sank in 1912 after hitting an iceberg? | Titanic
Which planet is known as the Red Planet? | Mars
What is the largest planet in the solar system? | Jupiter
Which planet is closest to the Sun? | Mercury
What is the chemical symbol for gold? | Au
What is the chemical symbol for iron? | Fe
What is the chemical formula of water? | H2O
Which gas do plants absorb for photosynthesis? | Carbon dioxide | co2
How many bones does an adult human skeleton have? | 206
What is the largest organ of the human body? | The skin | skin
Which organ pumps blood around the body? | The heart | heart
At what temperature in Celsius does water boil at sea level? | 100 | one hundred
Who developed the theory of relativity? | Einstein | albert einstein
Which scientist discovered penicillin? | Fleming | alexander fleming
What is the fastest land animal? | The cheetah | cheetah
What is the largest animal in the world? | The blue whale | blue whale
How many legs does a spider have? | 8 | eight
What is the only mammal that can truly fly? | The bat | bat
Who painted the Mona Lisa? | Leonardo da Vinci | da vinci ; leonardo ; vinci
Who wrote Les Misérables? | Victor Hugo | hugo
Who wrote Romeo and Juliet? | Shakespeare | william shakespeare
Who wrote The Little Prince? | Antoine de Saint-Exupéry | saint exupery
Which Dutch painter cut off part of his own ear? | Van Gogh | vincent van gogh
Which Belgian cartoonist created Tintin? | Hergé | herge
What is the name of Tintin's dog? | Snowy | milou
Which deaf composer wrote the Ninth Symphony with the Ode to Joy? | Beethoven | ludwig van beethoven
How many strings does a classical guitar have? | 6 | six
In which Paris museum is the Mona Lisa displayed? | The Louvre | louvre
In Greek mythology, who is the king of the gods? | Zeus
In Roman mythology, who is the god of war? | Mars
How many players does a football team have on the pitch? | 11 | eleven
Which country won the 2018 FIFA World Cup? | France
How often are the Summer Olympic Games held, in years? | 4 | four ; every four years
In which sport is a shuttlecock used? | Badminton
How many squares are on a chessboard? | 64 | sixty four
Which chess piece moves in an L shape? | The knight | knight
How many cards are in a standard deck without jokers? | 52 | fifty two
Which colour do you get by mixing blue and yellow? | Green
How many sides does a hexagon have? | 6 | six
What is 12 × 12? | 144
What is the currency of Japan? | The yen | yen
What is the currency of the United Kingdom? | The pound sterling | pound sterling ; pound
What is the capital of Germany? | Berlin
What is the capital of Austria? | Vienna | wien
What is the capital of Belgium? | Brussels
What is the capital of the Netherlands? | Amsterdam
What is the capital of Sweden? | Stockholm
What is the capital of Denmark? | Copenhagen
What is the capital of Finland? | Helsinki
What is the capital of Poland? | Warsaw
What is the capital of Hungary? | Budapest
What is the capital of Ireland? | Dublin
What is the capital of Brazil? | Brasilia
What is the capital of Argentina? | Buenos Aires
What is the capital of China? | Beijing | peking
What is the capital of India? | New Delhi | delhi
What is the capital of Russia? | Moscow
What is the capital of South Korea? | Seoul
What is the capital of Thailand? | Bangkok
What is the capital of Kenya? | Nairobi
What is the capital of Cuba? | Havana
What is the capital of Mexico? | Mexico City | mexico
What is the capital of Chile? | Santiago
What is the capital of Wallonia? | Namur
Which river flows through Cairo? | The Nile | nile
Which river flows through London? | The Thames | thames
Which river flows through Rome? | The Tiber | tiber
Which river flows through both Vienna and Budapest? | The Danube | danube
What is the highest mountain in Western Europe? | Mont Blanc
What is the largest lake in Africa? | Lake Victoria | victoria
What is the largest island in the world? | Greenland
What is the largest hot desert in the world? | The Sahara | sahara
Which sea separates Europe from Africa? | The Mediterranean | mediterranean ; mediterranean sea
Which mountain range separates France from Spain? | The Pyrenees | pyrenees
Which country is nicknamed the Land of the Rising Sun? | Japan
In which country is the ancient city of Petra? | Jordan
In which country is the Taj Mahal? | India
In which city is the Colosseum? | Rome
In which city is the Sagrada Família? | Barcelona
In which city is the Statue of Liberty? | New York | new york city
In which city is the Atomium? | Brussels
Which ocean borders the east coast of the United States? | The Atlantic | atlantic ; atlantic ocean
What is the largest country in South America? | Brazil
In which country is Mount Kilimanjaro? | Tanzania
Which country is famous for its fjords? | Norway
What is the official language of Brazil? | Portuguese
Which Belgian city is nicknamed the Fiery City? | Liège | liege
What is the largest port in Europe? | Rotterdam
In which Belgian city did Rubens live and work? | Antwerp
Who was the first president of the United States? | George Washington | washington
Which American president was assassinated in 1963? | Kennedy | john kennedy ; john f kennedy ; jfk
Who made the appeal of 18 June 1940 from London? | De Gaulle | charles de gaulle
On which day of July is the French national holiday? | 14 | 14 july ; 14th ; fourteenth
Which queen of Egypt was linked to Julius Caesar and Mark Antony? | Cleopatra
Which Carthaginian general crossed the Alps with elephants? | Hannibal
Which Macedonian king conquered the Persian Empire? | Alexander the Great | alexander
In what year did the Western Roman Empire fall? | 476
In which city was Joan of Arc burned at the stake? | Rouen
Which country gave the Statue of Liberty to the United States? | France
In what year was the Berlin Wall built? | 1961
Who was the first human in space? | Gagarin | yuri gagarin
Who was the first person to walk on the Moon? | Neil Armstrong | armstrong
In what year did the September 11 attacks take place? | 2001
In what year did euro banknotes and coins enter circulation? | 2002
Who was the British prime minister during most of World War II? | Churchill | winston churchill
Who led Nazi Germany? | Hitler | adolf hitler
Which leader guided India to independence through non-violence? | Gandhi | mahatma gandhi
Who was the first Black president of South Africa? | Mandela | nelson mandela
Which British queen reigned for seventy years? | Elizabeth II | queen elizabeth ; elizabeth 2 ; elizabeth
Which civilization built Machu Picchu? | The Incas | incas ; inca
Which pharaoh is famous for his golden funeral mask? | Tutankhamun | tutankhamen ; king tut
Who was the first king of the Belgians? | Leopold I | leopold 1 ; leopold
Which Roman city was buried by the eruption of Vesuvius? | Pompeii
Which planet is famous for its spectacular rings? | Saturn
What is the name of the star at the centre of our solar system? | The Sun | sun
What is the Earth's natural satellite? | The Moon | moon
Which planet is farthest from the Sun? | Neptune
What is the name of our galaxy? | The Milky Way | milky way
How many planets are in the solar system? | 8 | eight
What is the most abundant gas in Earth's atmosphere? | Nitrogen
Which gas do we breathe to live? | Oxygen
What is the chemical symbol for silver? | Ag
What is the chemical symbol for sodium? | Na
What is the chemical symbol for copper? | Cu
What is the chemical symbol for lead? | Pb
What is the lightest chemical element? | Hydrogen
What is the chemical formula of table salt? | NaCl
What is the chemical formula of carbon dioxide? | CO2
What is the hardest precious stone? | Diamond | the diamond
What is the unit of force called? | The newton | newton
What is the unit of frequency called? | The hertz | hertz
What is the unit of power called? | The watt | watt
Which scientist discovered gravity after seeing an apple fall? | Newton | isaac newton
Who proposed the theory of evolution by natural selection? | Darwin | charles darwin
Who is credited with inventing the light bulb? | Edison | thomas edison
Which scientist developed the rabies vaccine? | Pasteur | louis pasteur
Which blood cells carry oxygen? | Red blood cells | red cells ; erythrocytes
How many chromosomes do humans have? | 46 | forty six
How many teeth does an adult have, wisdom teeth included? | 32 | thirty two
Which organs allow us to breathe? | The lungs | lungs ; lung
Which egg-laying mammal has a duck-like bill? | The platypus | platypus
How many hearts does an octopus have? | 3 | three
What is the largest big cat in the world? | The tiger | tiger
Which insect produces honey? | The bee | bee ; honeybee
What is the largest bird in the world? | The ostrich | ostrich
Which flightless bird lives in Antarctica? | The penguin | penguin
Are dolphins fish or mammals? | Mammals | mammal ; they are mammals
What is the transformation of a caterpillar into a butterfly called? | Metamorphosis
What is molten rock that comes out of a volcano called? | Lava
Which scale measures the intensity of earthquakes? | Richter | richter scale ; the richter scale
At what temperature does water freeze, in Celsius? | 0 | zero
Which planet is nicknamed the Evening Star? | Venus
What is the largest land mammal? | The elephant | elephant ; african elephant
Which metal is liquid at room temperature? | Mercury
How many days are in a leap year? | 366
Which instrument measures atmospheric pressure? | A barometer | barometer
Who wrote Germinal? | Zola | emile zola
Who wrote The Three Musketeers? | Alexandre Dumas | dumas
Who wrote Madame Bovary? | Flaubert | gustave flaubert
Who wrote The Red and the Black? | Stendhal
Who wrote The Hunchback of Notre-Dame? | Victor Hugo | hugo
Who wrote Harry Potter? | J. K. Rowling | rowling ; jk rowling
Who wrote The Lord of the Rings? | Tolkien | j r r tolkien ; jrr tolkien
Who wrote 1984? | George Orwell | orwell
Who wrote Le Petit Nicolas, illustrated by Sempé? | Goscinny | rene goscinny
Who is Asterix's best friend? | Obelix
What is the name of the druid in Asterix's village? | Getafix | panoramix
What is the name of Obelix's dog? | Dogmatix | idefix
Which captain is Tintin's best friend? | Haddock | captain haddock
Which Belgian cartoonist created the Smurfs? | Peyo
Which cartoonist created Gaston Lagaffe? | Franquin | andre franquin
What is the name of Lucky Luke's horse? | Jolly Jumper
Who painted the Water Lilies? | Monet | claude monet
Who painted The Scream? | Munch | edvard munch
Who painted The Persistence of Memory? | Dalí | dali ; salvador dali
Which sculptor made The Thinker? | Rodin | auguste rodin
Who painted The Birth of Venus? | Botticelli
Who painted The Night Watch? | Rembrandt
Who painted Liberty Leading the People? | Delacroix | eugene delacroix
Which Belgian painter wrote "This is not a pipe" in a painting? | Magritte | rene magritte
Who composed The Magic Flute? | Mozart
Who composed Boléro? | Ravel | maurice ravel
Who composed Swan Lake? | Tchaikovsky | tchaikovski
Which Belgian singer wrote "Ne me quitte pas"? | Jacques Brel | brel
Which singer performed "La Vie en rose"? | Édith Piaf | edith piaf ; piaf
Which Liverpool band sang "Hey Jude"? | The Beatles | beatles
Who is known as the King of Pop? | Michael Jackson
Who directed Titanic? | James Cameron | cameron
Who directed Jurassic Park? | Spielberg | steven spielberg
Which Disney film features the lion Simba? | The Lion King | lion king
Which director made Pulp Fiction? | Tarantino | quentin tarantino
Which actor plays Jack Sparrow? | Johnny Depp | depp
Which city hosts a famous film festival on the Croisette? | Cannes
In which Brazilian city is the most famous carnival held? | Rio de Janeiro | rio
Which Greek cheese is made from sheep's and goat's milk? | Feta
Which Spanish dish is made with rice and saffron? | Paella
Which fruit is the main ingredient of guacamole? | Avocado
Which country hosted the 2024 Summer Olympics? | France
Which sport is played at Roland-Garros? | Tennis
What surface is Roland-Garros played on? | Clay
How many players does a basketball team have on court? | 5 | five
How many players does a rugby union team have on the pitch? | 15 | fifteen
How many players does a volleyball team have on court? | 6 | six
How many minutes does a football match last without extra time? | 90 | ninety
What is the length of a marathon, to the nearest kilometre? | 42 | forty two
How many rings are in the Olympic symbol? | 5 | five
What colour is the Tour de France leader's jersey? | Yellow
Which country hosted the 2022 FIFA World Cup? | Qatar
Which country won the 2022 FIFA World Cup? | Argentina
Which Portuguese footballer is nicknamed CR7? | Cristiano Ronaldo | ronaldo
Which Liège football club plays in red? | Standard | standard liege ; standard de liege
In which sport does Usain Bolt compete? | Athletics | track and field
How many points is a try worth in rugby union? | 5 | five
How many sets must a man win to take a Grand Slam tennis match? | 3 | three
Which sport is practised in a dojo with a gi and coloured belts? | Judo
In which sport is the Super Bowl played? | American football | football
How many days are in a week? | 7 | seven
Which is the shortest month of the year? | February
How many months of the year have 31 days? | 7 | seven
What is the square root of 81? | 9 | nine
What is 15 × 15? | 225
What is 7 × 8? | 56
What is 100 divided by 4? | 25
What is the value of pi rounded to two decimal places? | 3.14 | 3,14
How many sides does an octagon have? | 8 | eight
What is a triangle with three equal sides called? | Equilateral
How many degrees is a right angle? | 90 | ninety
What is the sum of the angles of a triangle, in degrees? | 180
What number does the Roman numeral X represent? | 10 | ten
What number does the Roman numeral D represent? | 500 | five hundred
Who founded Microsoft with Paul Allen? | Bill Gates | gates
Who co-founded Apple and unveiled the first iPhone? | Steve Jobs | jobs
Who founded Facebook? | Mark Zuckerberg | zuckerberg
What does the acronym WWW stand for? | World Wide Web
Which programming language is named after a snake? | Python
Which company owns YouTube? | Google | alphabet
Which blue-bird social network was renamed X? | Twitter
Which moustached plumber is Nintendo's mascot? | Mario | super mario
What is the falling-blocks game created by Alexey Pajitnov called? | Tetris
What is the green exploding monster in Minecraft called? | A creeper | creeper
Which yellow electric Pokémon is the series' mascot? | Pikachu
Which Finnish company created Brawl Stars? | Supercell
Which Supercell game uses elixir to deploy cards? | Clash Royale
Which company created Fortnite? | Epic Games | epic
How do you say "thank you" in French? | Merci
How do you say "cat" in French? | Chat
How do you say "hello" in Spanish? | Hola
How do you say "thank you" in German? | Danke
How do you say "thank you" in Italian? | Grazie
How many stars are on the flag of the European Union? | 12 | twelve
What is the colour in the middle of the Belgian flag? | Yellow
How many stars are on the flag of the United States? | 50 | fifty
What is the currency of the United States? | The dollar | dollar ; us dollar
What is the currency of Switzerland? | The Swiss franc | swiss franc ; franc
Which season comes after summer? | Autumn | fall
Which is the most powerful chess piece? | The queen | queen
In which board game do you buy streets and railways? | Monopoly
How many colours are in a rainbow? | 7 | seven
Which colour do you get by mixing red and blue? | Purple | violet
Which famous detective lives at 221B Baker Street? | Sherlock Holmes | sherlock
Which character's nose grows when he lies? | Pinocchio
Which princess loses a glass slipper at the ball? | Cinderella
How many dwarfs accompany Snow White? | 7 | seven
Which superhero is Peter Parker? | Spider-Man | spiderman
Which superhero is Bruce Wayne? | Batman
What is Superman's civilian surname? | Kent | clark kent
Who is Luke Skywalker's father in Star Wars? | Darth Vader | vader ; anakin skywalker ; anakin
Which young wizard has a lightning-shaped scar on his forehead? | Harry Potter | harry
""".strip().splitlines()

HARD = """
What is the capital of Kazakhstan? | Astana | nur sultan
What is the capital of Myanmar (Burma)? | Naypyidaw | nay pyi taw ; naypyitaw
What is the capital of Mongolia? | Ulaanbaatar | ulan bator
What is the capital of Burkina Faso? | Ouagadougou
What is the capital of New Zealand? | Wellington
What is the capital of Nigeria? | Abuja
What is the capital of Switzerland? | Bern | berne
What is the capital of Turkey? | Ankara
What is the longest river in Europe? | The Volga | volga
What is the deepest lake in the world? | Lake Baikal | baikal
Which desert spans Mongolia and northern China? | The Gobi | gobi ; gobi desert
Which strait separates Spain from Morocco? | Strait of Gibraltar | gibraltar
Which country has the most islands in the world? | Sweden
Which country has the most time zones, overseas territories included? | France
What is the most populous country in Africa? | Nigeria
What is the longest river in France? | The Loire | loire
In what year was the Battle of Waterloo fought? | 1815
In what year did the Ottomans capture Constantinople? | 1453
In what year was the Battle of Marignano fought? | 1515
In what year was Charlemagne crowned emperor? | 800
In what year was the Treaty of Rome, which created the EEC, signed? | 1957
Which treaties ended the Thirty Years' War in 1648? | Westphalia | peace of westphalia ; treaty of westphalia ; treaties of westphalia
Who was the first Roman emperor? | Augustus | octavian
Who was the last tsar of Russia? | Nicholas II | nicholas 2
Who discovered radioactivity in 1896? | Becquerel | henri becquerel
Who discovered the electron in 1897? | Thomson | j j thomson ; joseph john thomson
Who was the first woman to win a Nobel Prize? | Marie Curie | curie
Which Belgian invented the saxophone? | Adolphe Sax | sax
What is the atomic number of gold? | 79
What is the chemical symbol for tungsten? | W
What is the chemical symbol for potassium? | K
Apart from mercury, which element is liquid at 20 °C? | Bromine
What is the largest moon of Saturn? | Titan
Which of Jupiter's Galilean moons is closest to the planet? | Io
What is the longest bone in the human body? | The femur | femur
What is the smallest bone in the human body? | The stapes | stapes ; stirrup
A lack of which vitamin causes scurvy? | Vitamin C | c
Who wrote The Flowers of Evil? | Baudelaire | charles baudelaire
Who wrote The Stranger? | Camus | albert camus
Who wrote Don Quixote? | Cervantes | miguel de cervantes
Who wrote The Divine Comedy? | Dante | dante alighieri
Who painted Guernica? | Picasso | pablo picasso
Who painted Las Meninas? | Velázquez | velazquez ; diego velazquez
Who composed The Four Seasons? | Vivaldi | antonio vivaldi
Which architect designed the Sagrada Família? | Gaudí | gaudi ; antoni gaudi
How many letters are in the Greek alphabet? | 24 | twenty four
What is 17 × 23? | 391
What is the smallest prime number greater than 100? | 101
What is the capital of Colombia? | Bogotá | bogota
What is the capital of Peru? | Lima
What is the capital of Venezuela? | Caracas
What is the capital of Ecuador? | Quito
What is the capital of Uruguay? | Montevideo
What is the capital of Paraguay? | Asunción | asuncion
What is the capital of Iceland? | Reykjavik
What is the capital of Estonia? | Tallinn
What is the capital of Latvia? | Riga
What is the capital of Lithuania? | Vilnius
What is the capital of Slovakia? | Bratislava
What is the capital of Slovenia? | Ljubljana
What is the capital of Croatia? | Zagreb
What is the capital of Serbia? | Belgrade
What is the capital of Bulgaria? | Sofia
What is the capital of Romania? | Bucharest
What is the capital of Ukraine? | Kyiv | kiev
What is the capital of Georgia, the Caucasus country? | Tbilisi
What is the capital of Armenia? | Yerevan
What is the capital of Azerbaijan? | Baku
What is the capital of Uzbekistan? | Tashkent
What is the capital of Pakistan? | Islamabad
What is the capital of Nepal? | Kathmandu
What is the capital of Vietnam? | Hanoi
What is the capital of Cambodia? | Phnom Penh
What is the capital of Laos? | Vientiane
What is the capital of Malaysia? | Kuala Lumpur
What is the capital of the Philippines? | Manila
What is the capital of Ethiopia? | Addis Ababa
What is the capital of Tanzania? | Dodoma
What is the capital of Ivory Coast? | Yamoussoukro
What is the capital of Cameroon? | Yaoundé | yaounde
What is the capital of Madagascar? | Antananarivo
What is the capital of Angola? | Luanda
What is the capital of Mozambique? | Maputo
What is the capital of Saudi Arabia? | Riyadh
What is the capital of Iran? | Tehran
What is the capital of Iraq? | Baghdad
What is the highest mountain in Africa? | Kilimanjaro | mount kilimanjaro
What is the highest mountain in South America? | Aconcagua
What is the highest mountain in North America? | Denali | mount mckinley ; mckinley
What is the largest freshwater lake in the world by surface area? | Lake Superior | superior
What is the deepest point in the oceans? | Mariana Trench | the mariana trench ; challenger deep
What is the longest river in Asia? | The Yangtze | yangtze ; yangtse
Which river flows through Prague? | The Vltava | vltava ; moldau
Which river flows through Florence? | The Arno | arno
Which treaty officially ended World War I with Germany? | Versailles | treaty of versailles
In what year did the October Revolution take place in Russia? | 1917
In what year was the Battle of Hastings? | 1066
In what year was the Great Fire of London? | 1666
In what year was American independence declared? | 1776
In what year did Napoleon die? | 1821
In what year did the American Civil War begin? | 1861
In what year was Julius Caesar assassinated, BC? | 44
Which royal dynasty included Louis XIV? | Bourbon | the bourbons ; bourbons
Which royal dynasty included Charlemagne? | Carolingian | the carolingians ; carolingians
Which 1805 battle was Napoleon's greatest victory? | Austerlitz
Which 1805 naval battle saw the death of Admiral Nelson? | Trafalgar
Which American president launched the New Deal? | Roosevelt | franklin roosevelt ; franklin d roosevelt ; fdr
Which philosopher wrote "I think, therefore I am"? | Descartes | rene descartes
Who wrote The Social Contract? | Rousseau | jean jacques rousseau
Who wrote The Spirit of the Laws? | Montesquieu
Who wrote Candide? | Voltaire
Who wrote the Critique of Pure Reason? | Kant | immanuel kant
Who wrote Thus Spoke Zarathustra? | Nietzsche | friedrich nietzsche
Who wrote Das Kapital? | Karl Marx | marx
Which Greek philosopher was sentenced to drink hemlock? | Socrates
Which philosopher wrote The Republic? | Plato
Which philosopher tutored Alexander the Great? | Aristotle
What is the chemical symbol for mercury? | Hg
What is the chemical symbol for tin? | Sn
What is the atomic number of iron? | 26
What is the lightest noble gas? | Helium
What is the most abundant metal in the Earth's crust? | Aluminium | aluminum
Which astronomer proposed the heliocentric model in 1543? | Copernicus | nicolaus copernicus
Who discovered Jupiter's four largest moons in 1610? | Galileo | galileo galilei
Which astronomer established the laws of planetary motion? | Kepler | johannes kepler
Who created the periodic table of elements? | Mendeleev | dmitri mendeleev
Which monk is considered the father of genetics thanks to his peas? | Mendel | gregor mendel
Who invented movable-type printing in Europe? | Gutenberg | johannes gutenberg
Who invented the cinématographe in 1895? | The Lumière brothers | lumiere brothers ; lumiere ; the lumieres
Which Belgian chemist developed the soda ash process? | Solvay | ernest solvay
How many pairs of chromosomes do humans have? | 23 | twenty three
Which hormone regulates blood sugar? | Insulin
What is the largest volcano in the solar system? | Olympus Mons
What is the closest star to the Sun? | Proxima Centauri | proxima
Who wrote In Search of Lost Time? | Proust | marcel proust
Who wrote Bel-Ami? | Maupassant | guy de maupassant
Who is the author of The Odyssey? | Homer
Who wrote Crime and Punishment? | Dostoevsky | dostoyevsky ; fyodor dostoevsky
Who wrote War and Peace? | Tolstoy | leo tolstoy
Who wrote Pride and Prejudice? | Jane Austen | austen
Who wrote Moby-Dick? | Melville | herman melville
Who wrote One Hundred Years of Solitude? | Gabriel García Márquez | garcia marquez ; marquez
Who wrote The Trial? | Kafka | franz kafka
Who wrote The Name of the Rose? | Umberto Eco | eco
Who painted The Kiss with gold leaf? | Klimt | gustav klimt
Who painted The Raft of the Medusa? | Géricault | gericault
Who painted Luncheon on the Grass? | Manet | edouard manet
Which sculptor made the David in Florence? | Michelangelo | michel ange
Which engineer gave his name to the Paris tower of 1889? | Gustave Eiffel | eiffel
Who composed the opera Carmen? | Bizet | georges bizet
Who composed The Rite of Spring? | Stravinsky | igor stravinsky
Who composed the opera La Traviata? | Verdi | giuseppe verdi
Who composed Clair de lune? | Debussy | claude debussy
Who directed Citizen Kane? | Orson Welles | welles
Who directed 2001: A Space Odyssey? | Kubrick | stanley kubrick
Who directed Psycho? | Hitchcock | alfred hitchcock
Who directed Seven Samurai? | Kurosawa | akira kurosawa
Who directed Parasite, the 2019 Palme d'Or winner? | Bong Joon-ho | bong joon ho ; bong
How many countries are members of the United Nations? | 193
How many permanent members does the UN Security Council have? | 5 | five
Which city hosts the NATO headquarters? | Brussels
""".strip().splitlines()

QUESTIONS_EN = parse(NORMAL)
HARD_QUESTIONS_EN = parse(HARD)

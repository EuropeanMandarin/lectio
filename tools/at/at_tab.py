# Handtabellen zu Exodus 3. Griechisch: Auswahl unter den im NT belegten Bestimmungen (Teilstring) oder neue Form (Grundform, Bestimmung)
AKK='Substantiv, Akkusativ, Singular, Maskulinum'; EN='Eigenname, undekliniert'
GWAHL={(2,10):'Maskulinum',(4,12):'Maskulinum',(4,19):'Nominativ',(8,27):'Akkusativ',(12,11):'Nominativ',(12,13):'Nominativ',(12,14):'Nominativ',(12,20):'Neutrum',(12,33):'Neutrum',(13,28):'Nominativ',(13,29):'Nominativ',(15,30):'Nominativ',(15,33):'Nominativ',(15,34):'Nominativ',(16,33):'Nominativ',(17,31):'Akkusativ',(18,29):'Femininum',(20,9):'Neutrum',(20,12):'Neutrum',(20,13):'Indikativ',(21,5):'Maskulinum',(22,8):'Akkusativ',(22,10):'Akkusativ'}
GFEST={(10,6):('Φαραώ',AKK),(11,12):('Φαραώ',AKK),(18,13):('Φαραώ',AKK),(19,7):('Φαραώ','Substantiv, Nominativ, Singular, Maskulinum'),(15,36):('μνημόσυνον','Substantiv, Nominativ, Singular, Neutrum'),(5,6):('λύω','2. Person Singular, Imperativ Aorist Medium'),(9,17):('θλίβω','3. Person Plural, Indikativ Präsens Aktiv')}
def S(k,n,g): return f'Substantiv, {k}, {n}, {g}'
GP='Genitiv','Plural','Maskulinum'
GNEU={'ποιμαίνων':('ποιμαίνω','Partizip Präsens Aktiv, Nominativ, Singular, Maskulinum'),'Ἰοθὸρ':('Ἰοθόρ',EN),'γαμβροῦ':('γαμβρός',S('Genitiv','Singular','Maskulinum')),'ἱερέως':('ἱερεύς',S('Genitiv','Singular','Maskulinum')),'Χωρήβ':('Χωρήβ',EN),'φλογὸς':('φλόξ',S('Genitiv','Singular','Femininum')),'βάτος':('βάτος',S('Nominativ','Singular','Maskulinum')),
'κατεκαίετο':('κατακαίω','3. Person Singular, Indikativ Imperfekt Passiv'),'ἴδεν':('ὁράω','3. Person Singular, Indikativ Aorist Aktiv'),'ἴδον':('ὁράω','1. Person Singular, Indikativ Aorist Aktiv'),'προσάγει':('προσάγω','3. Person Singular, Indikativ Präsens Aktiv'),'Μωυσῆ':('Μωϋσῆς',S('Vokativ','Singular','Maskulinum')),'ἐγγίσῃς':('ἐγγίζω','2. Person Singular, Konjunktiv Aorist Aktiv'),
'ἀπέστρεψεν':('ἀποστρέφω','3. Person Singular, Indikativ Aorist Aktiv'),'εὐλαβεῖτο':('εὐλαβέομαι','3. Person Singular, Indikativ Imperfekt Medium'),'κατεμβλέψαι':('κατεμβλέπω','Infinitiv Aorist Aktiv'),'ἀκήκοα':('ἀκούω','1. Person Singular, Indikativ Perfekt Aktiv'),'ἐργοδιωκτῶν':('ἐργοδιώκτης',S(*GP)),'ὀδύνην':('ὀδύνη',S('Akkusativ','Singular','Femininum')),
'ῥέουσαν':('ῥέω','Partizip Präsens Aktiv, Akkusativ, Singular, Femininum'),**{a:(b,S(*GP)) for a,b in(('Χαναναίων','Χαναναῖος'),('Χετταίων','Χετταῖος'),('Ἀμορραίων','Ἀμορραῖος'),('Φερεζαίων','Φερεζαῖος'),('Γεργεσαίων','Γεργεσαῖος'),('Εὑαίων','Εὑαῖος'),('Ἰεβουσαίων','Ἰεβουσαῖος'),('Ἐβραίων','Ἑβραῖος'))},
'θλιμμὸν':('θλιμμός',S('Akkusativ','Singular','Maskulinum')),'ἐξάξεις':('ἐξάγω','2. Person Singular, Indikativ Futur Aktiv'),'ἐξάξω':('ἐξάγω','1. Person Singular, Indikativ Futur Aktiv'),'λατρεύσετε':('λατρεύω','2. Person Plural, Indikativ Futur Aktiv'),'ἐξελεύσομαι':('ἐξέρχομαι','1. Person Singular, Indikativ Futur Medium'),'ἐρωτήσουσίν':('ἐρωτάω','3. Person Plural, Indikativ Futur Aktiv'),
'συνάγαγε':('συνάγω','2. Person Singular, Imperativ Aorist Aktiv'),'ὦπταί':('ὁράω','3. Person Singular, Indikativ Perfekt Passiv'),'Ἐπισκοπῇ':('ἐπισκοπή',S('Dativ','Singular','Femininum')),'ἐπέσκεμμαι':('ἐπισκέπτομαι','1. Person Singular, Indikativ Perfekt Medium'),'συμβέβηκεν':('συμβαίνω','3. Person Singular, Indikativ Perfekt Aktiv'),'Ἀναβιβάσω':('ἀναβιβάζω','1. Person Singular, Indikativ Futur Aktiv'),
'κακώσεως':('κάκωσις',S('Genitiv','Singular','Femininum')),'εἰσελεύσῃ':('εἰσέρχομαι','2. Person Singular, Indikativ Futur Medium'),'πορευσώμεθα':('πορεύομαι','1. Person Plural, Konjunktiv Aorist Medium'),'θύσωμεν':('θύω','1. Person Plural, Konjunktiv Aorist Aktiv'),'προήσεται':('προΐημι','3. Person Singular, Indikativ Futur Medium'),'κραταιᾶς':('κραταιός','Adjektiv, Genitiv, Singular, Femininum'),
'Αἰγυπτίους':('Αἰγύπτιος','Adjektiv, Akkusativ, Plural, Maskulinum'),'πᾶσι':('πᾶς','Adjektiv, Dativ, Plural, Neutrum'),'θαυμασίοις':('θαυμάσιος','Adjektiv, Dativ, Plural, Neutrum'),'ἀποτρέχητε':('ἀποτρέχω','2. Person Plural, Konjunktiv Präsens Aktiv'),'ἀπελεύσεσθε':('ἀπέρχομαι','2. Person Plural, Indikativ Futur Medium'),'κενοί':('κενός','Adjektiv, Nominativ, Plural, Maskulinum'),'γερουσία':('γερουσία',S('Nominativ','Singular','Femininum')),
'ἐξαποστελεῖ':('ἐξαποστέλλω','3. Person Singular, Indikativ Futur Aktiv'),'γείτονος':('γείτων',S('Genitiv','Singular','Femininum')),'συσκήνου':('σύσκηνος',S('Genitiv','Singular','Femininum')),'ἐπιθήσετε':('ἐπιτίθημι','2. Person Plural, Indikativ Futur Aktiv'),'σκυλεύσατε':('σκυλεύω','2. Person Plural, Imperativ Aorist Aktiv')}
# neue Grundformen: Kopfzeile, Kurzbedeutungen (einmalig von KI, am Wörterbuch oder an der Textbibel geprüft; Unbelegtes fällt weg)
GLEM={'Ἰοθόρ':('Ἰοθόρ','Jethro'),'γαμβρός':('γαμβρός, -οῦ, ὁ','Schwiegervater'),'Χωρήβ':('Χωρήβ','Horeb'),'κατεμβλέπω':('κατεμβλέπω','hinblicken, ansehen'),'ἐργοδιώκτης':('ἐργοδιώκτης, -ου, ὁ','Aufseher, Treiber, Fronvogt'),'Χαναναῖος':('Χαναναῖος, -ου, ὁ','Kanaaniter'),'Χετταῖος':('Χετταῖος, -ου, ὁ','Hethiter'),'Ἀμορραῖος':('Ἀμορραῖος, -ου, ὁ','Amoriter'),'Φερεζαῖος':('Φερεζαῖος, -ου, ὁ','Pheresiter'),'Γεργεσαῖος':('Γεργεσαῖος, -ου, ὁ','Girgasiter'),'Εὑαῖος':('Εὑαῖος, -ου, ὁ','Heviter'),'Ἰεβουσαῖος':('Ἰεβουσαῖος, -ου, ὁ','Jebusiter'),
'θλιμμός':('θλιμμός, -οῦ, ὁ','Bedrückung, Druck'),'προΐημι':('προΐημι','fortschicken, loslassen, entlassen'),'ἀποτρέχω':('ἀποτρέχω','weglaufen, davonlaufen'),'σύσκηνος':('σύσκηνος, -ου, ὁ, ἡ','Zeltgenosse, Hausgenosse'),'σκυλεύω':('σκυλεύω','berauben, die Rüstung abziehen, plündern')}
# Latein: unflektierte Namen, Völkernamen ohne Beleg im Formenlexikon, Berichtigungen am Modell
LNAME={'Jethro':'Iethro','Madian':'Madian','Horeb':'Horeb','Abraham':'Abraham','Isaac':'Isaac','Jacob':'Iacob','Israël':'Israhel'}
LVOLK={'Chananæi':('Chananaeus','Kanaaniter'),'Hethæi':('Hethaeus','Hethiter'),'Amorrhæi':('Amorrhaeus','Amoriter'),'Pherezæi':('Pherezaeus','Pheresiter'),'Hevæi':('Hevaeus','Heviter'),'Jebusæi':('Iebusaeus','Jebusiter')}
LNAMG={'Iethro':'Jethro','Madian':'Midian','Horeb':'Horeb'}
LKORR={(1,'deserti'):('N','Genitiv','Singular'),(16,'seniores'):('N','Akkusativ','Plural'),(4,'videndum'):'Gerundium, Akkusativ'}
LNOTE={(16,'seniores'):'Von uns berichtigt: Das Modell wählte den Vokativ. Im Hebräischen steht hier das Akkusativzeichen (אֶת־זִקְנֵי).',(1,'deserti'):'Von uns berichtigt: Das Modell wählte das Partizip „verlassen“; hier ist das Substantiv gemeint, wie im Hebräischen (הַמִּדְבָּר).',(9,'venit'):'Das Modell wählte das Präsens. Die Form erlaubt beides, das Hebräische hat hier das Perfekt (בָּאָה).'}
LOFFEN={(9,'venit')}
LLEM={'comburo':'verbrennen','calceamentum':'Schuh, Schuhwerk','spolio':'berauben, plündern','hospita':'Gastfreundin, Wirtin, Hausgenossin','appropio':'sich nähern, herannahen','aspicio':'ansehen','memorialis':'Andenken, Erinnerung','memoriale':'Denkmal, Andenken','mino':'treiben, antreiben','pasco':'weiden','interior':'der innere','spatiosus':'geräumig','fluo':'fließen','argenteus':'silbern','aureus':'golden','rubus':'Brombeerstrauch, Dornbusch'}
# Hebräisch: Strong-Schlüssel -> Eintrag im Gesenius-Buhl, Grundform, Kurzbedeutung
HT='''4872|184083|מֹשֶׁה|Mose
7462 b|186968|רעה|weiden
6629|186014|צֹאן|Kleinvieh
3503|182549|יִתְרוֹ|Jethro
2859 a|181887|חֹתֵן|Schwiegervater
3548|182607|כֹּהֵן|Priester
4080|183228|מִדְיָן|Midian
5090 a|184294|נהג|führen, treiben
310 a|179202|אַחַר|hinter, nach
4057 b|183207|מִדְבָּר|Wüste, Steppe
935|179854|בוא|kommen, hineingehen
413|179309|אֶל|zu, nach
2022|180946|הַר|Berg, Gebirge
2722|-|חֹרֵב|Horeb
4397|183556|מַלְאָךְ|Bote, Engel
3068|182101|יהוה|Jahwe
3827|182933|לַבָּה|Flamme
784|179697|אֵשׁ|Feuer
m|183648|מִן|von, aus
4480 a|183648|מִן|von, aus
8432|188052|תָּוֶךְ|Mitte
5572|184828|סְנֶה|Dornstrauch, Dornbusch
2009|180929|הִנֵּה|siehe
1197 a|180049|בער|brennen
369|179262|אַיִן|nicht, nicht vorhanden sein
398|179291|אכל|essen, fressen, verzehren
5493|184734|סור|weichen, abbiegen
4994|184198|נָא|doch, bitte
4758|183945|מַרְאֶה|Erscheinung, Anblick
1419 a|-|גָּדוֹל|groß
2088|181025|זֶה|dieser
4069|183219|מַדּוּעַ|warum
3808|182908|לֹא|nicht
3588 a|182649|כִּי|daß, denn, weil
408|179300|אַל|nicht
7126|186599|קרב|sich nähern, nahen
1988|180905|הֲלֹם|hierher
5394|184627|נשׁל|ausziehen, abfallen
5275|184494|נַעַל|Sandale, Schuh
5921 a|185208|עַל|auf, über
7272|186755|רֶגֶל|Fuß
4725|183908|מָקוֹם|Ort
834 a|179746|אֲשֶׁר|
859 a|179768|אַתָּה|du
5975|185268|עמד|stehen
127|179017|אֲדָמָה|Erdboden, Boden
6944|186406|קֹדֶשׁ|Heiligkeit, Heiliges
1931|180844|הוּא|er, sie
595|179506|אָנֹכִי|ich
1|178883|אָב|Vater
85|178967|אַבְרָהָם|Abraham
3327|182363|יִצְחָק|Isaak
3290|182327|יַעֲקֹב|Jakob
5641|184903|סתר|verbergen
6440|185779|פָּנִים|Gesicht, Angesicht
3372|182407|ירא|sich fürchten
5027|184229|נבט|blicken, hinblicken
6040|185337|עֳנִי|Elend
5971 a|185266|עַם|Volk
4714|183895|מִצְרַיִם|Ägypten
4713|183895|מִצְרַיִם|Ägypten, Ägypter
6818|186259|צְעָקָה|Geschrei
8085|187743|שׁמע|hören
5065|184270|נגשׂ|treiben, drängen
3045|182084|ידע|wissen, kennen
4341|183499|מַכְאֹב|Schmerz
3381|182418|ירד|hinabsteigen
5337|184564|נצל|herausreißen, retten
3027|182063|יָד|Hand
5927|185219|עלה|hinaufsteigen, heraufführen
2896 a|181925|טוֹב|gut
7342|186828|רָחָב|weit, geräumig
2100|181038|זוב|fließen
2461|181435|חָלָב|Milch
1706|180611|דְּבַשׁ|Honig
3669 a|182756|כְּנַעֲנִי|Kanaaniter
2850|181878|חִתִּי|Hethiter
567|179474|אֱמֹרִי|Amoriter
6522|185895|פְּרִזִּי|Pheresiter
2340|181291|חִוִּי|Heviter
2983|182018|יְבוּסִי|Jebusiter
6258|185577|עַתָּה|jetzt, nun
1121 a|179998|בֵּן|Sohn
3478|182471|יִשְׂרָאֵל|Israel
1571|180467|גַּם|auch
3906|183036|לַחַץ|Bedrückung, Drangsal
3905|183035|לחץ|drängen, bedrängen
3212|180897|הלך|gehen
1980|180897|הלך|gehen
7971|187643|שׁלח|schicken, senden, entlassen
6547|185922|פַּרְעֹה|Pharao
3318|182357|יצא|herausgehen, herausführen
4310|183467|מִי|wer
5973 a|185264|עִם|mit, bei
226|179120|אוֹת|Zeichen
5647|184913|עבד|dienen, verehren
4100|183245|מָה|was
8034|187703|שֵׁם|Name
3541|182602|כֹּה|so
5750|185036|עוֹד|noch, wiederum
5769|185057|עוֹלָם|Ewigkeit
2143|181085|זֵכֶר|Gedenken
1755|180667|דּוֹר|Geschlecht, Generation
622|179530|אסף|sammeln, versammeln
2205|181150|זָקֵן|alt, Ältester
6485 a|185850|פקד|heimsuchen, sich kümmern
6213 a|185525|עשׂה|machen, tun
6963 a|186422|קוֹל|Stimme
4428|183590|מֶלֶךְ|König
5680|184946|עִבְרִי|Hebräer
7136 a|186610|קרה|begegnen
1870|180780|דֶּרֶךְ|Weg, Reise
7969|187693|שָׁלֹשׁ|drei
3117|182148|יוֹם|Tag
2076|181012|זבח|schlachten, opfern
589|179500|אֲנִי|ich
5414|184647|נתן|geben, zulassen
2389|181351|חָזָק|stark
5221|184444|נכה|schlagen
3605|182672|כֹּל|Gesamtheit, alles, jeder
6381|185722|פלא|wunderbar sein, Wunder
7130|186603|קֶרֶב|Inneres, Mitte
3651 c|182733|כֵּן|so
2580|181581|חֵן|Gunst
5869 a|185170|עַיִן|Auge
7387|186885|רֵיקָם|leer, mit leeren Händen
7592|187324|שׁאל|bitten, fordern, fragen
802|179709|אִשָּׁה|Weib, Frau
7934|187610|שָׁכֵן|Nachbar
1481 a|180363|גור|als Fremdling weilen, wohnen
1004 b|179932|בַּיִת|Haus
3627|182698|כְּלִי|Gerät, Gefäß
3701|182791|כֶּסֶף|Silber
2091|181029|זָהָב|Gold
8071|187219|שִׂמְלָה|Kleid, Gewand
7760 a|187184|שׂים|setzen, legen
1323|180190|בַּת|Tochter
559|179468|אמר|sagen
7200|186682|ראה|sehen
7121|186595|קרא|rufen
1961|180875|היה|sein, werden
430|179327|אֱלֹהִים|Gott
853|179761|אֵת|
776|179682|אֶרֶץ|Land, Erde
b|179785|בְּ|in, an
c|180983|וְ|und
d|180796|הַ|der
l|182907|לְ|zu, für'''
HT=[z.split('|') for z in HT.split('\n')]

import unicodedata as _U
GNEU={_U.normalize('NFC',k):v for k,v in GNEU.items()}
GMEHR=dict(z.split('=') for z in '''Μαδιάμ=Midian|φλόξ=Flamme|βάτος=Dornstrauch, Dornbusch|προσάγω=herbeiführen, herankommen|ἀποστρέφω=abwenden|εὐλαβέομαι=sich in Acht nehmen, sich scheuen, sich hüten|κάκωσις=Mißhandlung, schlechte Behandlung, Elend|κραυγή=Geschrei|ὀδύνη=Schmerz|ἐξαιρέω=herausnehmen, befreien|Αἰγύπτιος=ägyptisch, Ägypter|ῥέω=fließen|γάλα=Milch|μέλι=Honig|κἀγώ=und ich|δεῦρο=hierher, komm|Φαραώ=Pharao|μνημόσυνον=Andenken, Denkmal|γερουσία=Rat der Alten, Senat|ἐπισκοπή=Besichtigung, Besuch|συμβαίνω=sich ereignen, sich zutragen|ἀναβιβάζω=hinaufführen, hinaufbringen|εἰσακούω=anhören, hören, gehorchen|Ἑβραῖος=Hebräer|κραταιός=stark, gewaltig|θαυμάσιος=wunderbar|ἐναντίον=gegenüber, vor|γείτων=Nachbar|ἀργυροῦς=silbern|ἱματισμός=Kleidung|προΐημι=wegschicken, preisgeben, gestatten|κατεμβλέπω=hineinsehen|θλιμμός=Drücken|σύσκηνος=in demselben Zelte|ἀποτρέχω=fortlaufen, davonlaufen|Γεργεσαῖος=Girgasiter'''.split('|'))
LLEM.update(dict(z.split('=') for z in '''moyses=Mose|socer=Schwiegervater|flamma=Flamme|medium=Mitte|cerno=sehen, wahrnehmen|pergo=sich aufmachen, fortfahren|adsum=dabei sein, da sein|afflictio=Pein, Bedrängnis|clamor=Geschrei, Ruf|duritia=Härte|praesum=vorstehen|dolor=Schmerz|Aegyptius=ägyptisch, Ägypter|Israhel=Israel|lac=Milch|mel=Honig|opprimo=unterdrücken, bedrängen|Pharao=Pharao|visito=besuchen|accido=sich ereignen, eintreten|ingredior=hineingehen, eintreten|Hebraeus=Hebräer, hebräisch|nos=wir|solitudo=Einsamkeit, Einöde|validus=stark, kräftig|cunctus=gesamt, sämtlich|mirabilis=wunderbar|vacuus=leer|vicinus=Nachbar, benachbart|hospita=Gast, Fremde|ac=und'''.split('|')))
LKOPF={'moyses':'Mōysēs','Israhel':'Israel','Iethro':'Iethro'}
LNOTE[1,'deserti']='Von uns berichtigt: Das Modell wählte das Partizip „verlassen“. Hier steht das Wort als Substantiv, „der Wüste“, wie im Hebräischen (הַמִּדְבָּר).'

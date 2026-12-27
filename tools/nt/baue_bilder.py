from PIL import Image,ImageDraw,ImageEnhance
import glob,sys
D='/tmp/claude-tool-results/bb8f6561-18af-5c5b-92f8-17ef724964db/'
def q(e): return Image.open(glob.glob(D+f'*{e}*.jpg')[0]).convert('RGB')
G={k:q(k) for k in()}
sl={'762pyu':-.11,'c689r4':-.11,'3ftu2w':-.11,'q93izw':-.11,'zqdnji':-.10,'6iiahb':-.10,'p27yka':-.10,'humxif':-.12,'th1mpw':-.11,'zwo2bv':-.13,'dfgyik':-.13,'7vql9d':-.15,'g9gxfz':-.16,'jrnjqd':-.17,'jxztt4':-.17,'lajz7o':-.17,'ji6crc':-.19}
def gerade(e):
    m=q(e); k=sl[e]; w,h=m.size; extra=int(abs(k)*w)
    return m.transform((w,h+extra),Image.AFFINE,(1,0,0,k,1,0),Image.BICUBIC,fillcolor=(0,0,0))
if __name__=='__main__':
    C=Image.new('RGB',(1950,1300),'#555');d=ImageDraw.Draw(C)
    for i,e in enumerate(sl):
        m=gerade(e);s=min(315/m.width,400/m.height);m=m.resize((int(m.width*s),int(m.height*s)));x,y=i%6*325,i//6*430
        dd=ImageDraw.Draw(m)
        for t in range(1,10):
            dd.line((m.width*t/10,0,m.width*t/10,m.height),fill='#fff' if t==5 else '#888');dd.line((0,m.height*t/10,m.width,m.height*t/10),fill='#fff' if t==5 else '#888')
        C.paste(m,(x,y));d.text((x+4,y+405),e,fill='white')
    C.save('/home/claude/work/schief.png')

# ---------- Zuschnitt und Ausgabe ----------
import json,os
Z='/home/claude/lectio/'; os.makedirs(Z+'bilder/nt',exist_ok=True)
W='https://thedigitalwalters.org/Data/WaltersManuscripts/html/%s/'; WL=['CC BY-NC-SA 3.0','https://creativecommons.org/licenses/by-nc-sa/3.0/deed.de']
CM='https://commons.wikimedia.org/wiki/File:'; SA=['CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/deed.de']; PD=['gemeinfrei',None]
A={'W522':'Evangeliar W.522, Konstantinopel, spätes 11. Jh.','W531':'Evangeliar W.531, Konstantinopel, Mitte 12. Jh.','W533':'Apostelgeschichte und Briefe, W.533, byzantinisch, frühes 12. Jh.'}
aus={'grc':{},'la':{},'rev':[]}
def raus(l,b,m,titel,alt,ang,u,liz,hell=1,ty=.3,maxh=900):
    if hell!=1: m=ImageEnhance.Brightness(m).enhance(hell)
    s=min(1,maxh/m.height,820/m.width); m=m.resize((round(m.width*s),round(m.height*s)),Image.LANCZOS)
    n=f'{l}-{b.lower()}'; m.save(f'{Z}bilder/nt/{n}.webp',quality=82,method=6)
    k=min(m.width,m.height); y=int((m.height-k)*ty); m.crop(((m.width-k)//2,y,(m.width+k)//2,y+k)).resize((112,112),Image.LANCZOS).save(f'{Z}bilder/nt/k-{n}.webp',quality=78,method=6)
    return {'f':n,'b':m.width,'h':m.height,'titel':titel,'alt':alt,'angabe':ang,'u':u,'liz':liz[0],'lizu':liz[1]}
def walters(b,e,hs,fol,titel,alt,ty=.3,box=(0,0,1,1)):
    m=q(e); w,h=m.size; m=m.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    aus['grc'][b]=raus('grc',b,m,titel,alt,f'{A[hs]}, fol. {fol}. The Walters Art Museum, Baltimore',W%hs,WL,ty=ty)
walters('MAT','c491cab0','W522','11v','Der Evangelist Matthäus','Matthäus sitzt auf Goldgrund und schreibt; über ihm ein roter Vorhang an einer Löwenmaske.')
walters('MRK','80e1bd96','W531','60r','Der Evangelist Markus','Markus sitzt vor einem Lesepult und hält ein aufgeschlagenes Buch; links ein Haus mit rotem Dach.',.45)
walters('LUK','872118f5','W531','103r','Der Evangelist Lukas','Lukas sitzt auf rotem Kissen und schreibt; vor ihm ein Lesepult.')
walters('JHN','123caaad','W531','174r','Der Evangelist Johannes','Der alte Johannes sitzt mit einer Schriftrolle am Pult; oben weist eine Hand aus dem Himmel auf ihn.',.5)
aus['grc']['ACT']=raus('grc','ACT',q('9e9598c2').crop((8,150,1040,803)),'Pfingsten (Ausschnitt)','Apostel sitzen im Kreis auf Goldgrund; von der Taube in der Mitte gehen Strahlen mit Feuerzungen zu ihnen.','Mosaik im Kloster Hosios Loukas, Böotien, 11. Jh. Der obere linke Teil ist verloren',CM+'Katholikon_(Hosios_Loukas)_-_Pentecost_mosaic.jpg',PD,ty=.8)
P='Paulus'; steht='Paulus steht mit einem Buch in der Hand auf Goldgrund.'
for b,e,fol,t,alt,ty in [('ROM','1d015988','133v',P,steht,.1),('1CO','c10f5546','165r','Miniatur zum Beginn des 1. Korintherbriefs','Zwei Heilige stehen auf Goldgrund nebeneinander.',.2),('GAL','16709347','216v','Miniatur zum Beginn des Galaterbriefs','Paulus steht links und spricht zu einer dicht gedrängten Gruppe von Männern.',.2),
 ('EPH','f8d77fd4','227v',P,steht,.1),('PHP','01b5c675','239r','Miniatur zum Beginn des Philipperbriefs','Ein junger Bischof und Paulus wenden sich im Gespräch einander zu.',.1),('COL','4e8acf08','247v','Miniatur zum Beginn des Kolosserbriefs','Ein Bischof und Paulus wenden sich im Gespräch einander zu.',.1),
 ('1TH','43a97c87','255v','Kopfleiste zum Beginn des 1. Thessalonicherbriefs','Drei Brustbilder in goldenen Kreisen, in der Mitte Paulus.',0),('2TH','dc2578a5','262v','Miniatur zum Beginn des 2. Thessalonicherbriefs','Drei Heilige stehen nebeneinander auf Goldgrund, rechts Paulus mit Buch.',0),
 ('2TI','854e6e31','276v',P,steht,.1),('TIT','9b6f6dea','283r',P,'Brustbild des Paulus mit rotem Buch auf Goldgrund.',.2),('PHM','c943256c','287r','Miniatur zum Beginn des Philemonbriefs','Paulus wendet sich mit erhobener Hand einem Bischof zu.',.1),('HEB','1b9ccdf6','291r','Miniatur zum Beginn des Hebräerbriefs','Paulus spricht zu einer Gruppe von Männern; oben ein Brustbild mit Heiligenschein.',.2),
 ('JAS','a6aea53b','89r','Der Apostel Jakobus','Jakobus als alter Bischof mit Buch auf Goldgrund.',.1),('1PE','5c9e8737','98r','Der Apostel Petrus','Petrus mit grauem Haar steht auf Goldgrund.',.1),('2PE','42a97a56','107v','Der Apostel Petrus','Petrus in blauem und braunem Gewand steht auf Goldgrund.',.1),
 ('1JN','8f6022f3','116r','Johannes','Der alte Johannes schreitet lesend mit offenem Buch über Goldgrund.',.1),('2JN','4d7a6a13','125r','Johannes','Der alte Johannes steht mit einem Buch auf Goldgrund.',.1),('3JN','be1d7373','127r','Johannes','Der alte Johannes hält ein aufgeschlagenes Buch.',.1),('JUD','150e4958','129r','Miniatur zum Beginn des Judasbriefs','Ein bärtiger Heiliger in blauem und violettem Gewand auf Goldgrund.',.1)]: walters(b,e,'W533',fol,t,alt,ty)
def glas(b,e,box,foto,szene,alt,hell=1,ty=.3):
    m=gerade(e); w,h=m.size; m=m.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    aus['la'][b]=raus('la',b,m,szene,alt,'Paulusfenster (Fenster 4), Kathedrale von Chartres, 13. Jh. Foto: Micheletb',CM+f'Chartres_04_-00{foto}.jpg',SA,hell,ty,700)
for b,e,t,alt in[('LUK','49bd1b42','Lukas auf den Schultern des Jeremia','Lukas sitzt auf den Schultern des bärtigen Propheten Jeremia; Name im Bogen.'),('MAT','4dfd302c','Matthäus auf den Schultern des Jesaja','Matthäus in Blau sitzt auf den Schultern des alten Jesaja vor rotem Glas.'),('JHN','036c9b6b','Johannes auf den Schultern des Ezechiel','Johannes in Grün sitzt auf den Schultern des Ezechiel vor rotem Glas.'),('MRK','2af0438b','Markus auf den Schultern des Daniel','Markus in Rotbraun sitzt auf den Schultern des jungen Daniel; Name im Bogen.')]:
    aus['la'][b]=raus('la',b,q(e),t,alt,'Südliches Querhaus, Kathedrale von Chartres, 13. Jh. Foto: Vladimir Renard',CM+'Chartres_Rose_Sud_122_lancettes.jpg',SA,ty=.62)
glas('ACT','3ftu2w',(.03,.10,.94,.91),1,'Paulus wirft die Schlange ins Feuer','Paulus schüttelt die Schlange ins Feuer, die Männer von Malta weichen zurück.',1.35)
glas('ROM','p27yka',(.03,.10,.90,.91),2,'Paulus predigt','Paulus spricht mit erhobenem Finger zu drei Männern.',1.4,.1)
glas('1CO','humxif',(.01,.13,.99,.93),3,'Paulus tauft','Paulus tauft einen jungen Mann in einem Taufbecken.',1.2)
glas('2CO','q93izw',(.05,.08,.97,.93),2,'Die Flucht aus Damaskus im Korb','Paulus wird in einem Korb die Stadtmauer hinabgelassen.',1.35)
glas('GAL','zqdnji',(.03,.08,.92,.95),2,'Petrus empfängt Paulus und Barnabas','Petrus steht mit einem Buch rechts und empfängt zwei Männer.',1.35,.1)
glas('EPH','th1mpw',(.05,.08,.92,.92),3,'Paulus spricht zu den Menschen','Paulus mit einem Buch spricht zu drei Männern.',1.2,.1)
glas('PHP','jxztt4',(.07,.13,.94,.92),5,'Petrus und Paulus taufen','Ein Apostel steht mit erhobener Hand an einem roten Taufbecken voller Menschen.',1.15,.2)
glas('COL','7vql9d',(.02,.10,.95,.92),4,'Ein Apostel predigt','Ein Apostel steht nachdenklich vor einer sitzenden Gruppe.',1.1,.1)
glas('1TH','zwo2bv',(.04,.13,.96,.91),3,'Paulus heilt','Paulus beugt sich über einen Kranken im Bett.',1.2)
glas('2TH','dfgyik',(.05,.12,.86,.92),3,'Ein Engel führt Paulus','Ein Engel mit goldenen Flügeln geht Paulus voran.',1.35,.1)
glas('1TI','762pyu',(.0,.04,.94,.93),1,'Die Bekehrung des Saulus','Saulus stürzt kopfüber von einem weißen Pferd.',1.35)
glas('2TI','ji6crc',(.08,.13,.96,.86),6,'Plautilla gibt Paulus ihren Schleier','Auf dem Weg zur Hinrichtung reicht Plautilla dem Paulus ihren Schleier; hinter ihm ein Mann mit Schwert.',1.05,.1)
glas('TIT','c689r4',(.03,.07,.94,.95),1,'Paulus im Boot','Paulus sitzt mit zwei Männern in einem Boot auf bunten Wellen.',1.2)
glas('PHM','6iiahb',(.04,.13,.96,.91),2,'Paulus segnet einen Mann','Paulus streckt die Hand über einen am Boden sitzenden Mann aus.',1.25)
glas('HEB','g9gxfz',(.02,.12,.97,.86),4,'Paulus und Lukas erwecken Patroklus','Paulus und Lukas beugen sich zu einem Mann, den andere aufrichten.',1.05)
glas('1PE','lajz7o',(.04,.10,.96,.90),5,'Petrus und Paulus vor Nero','Petrus und Paulus stehen vor dem thronenden Kaiser Nero.',1.1,.15)
glas('2PE','jrnjqd',(.03,.13,.96,.86),5,'Der Sturz des Simon Magus','Simon stürzt vom Turm, Petrus und Paulus sehen zu.',1.1)
m=q('e1d1a9a5'); aus['la']['JAS']=raus('la','JAS',m.crop((5,15,752,1060)),'Der Apostel Jakobus der Jüngere','Jakobus mit grünem Heiligenschein und Buch; oben sein Name.','Apostelfenster, Liebfrauenkirche Ravensburg, 1419. Foto: Andreas Praefcke',CM+'RV_Liebfrauenkirche_Apostelfenster_5_Johannes_Jakobus_minor.jpg',PD,ty=.2)
J=lambda n:CM+f'Vitrail_Chartres-048_rectifi%C3%A9_-{n}.JPG'; JA='Johannesfenster (Fenster 48), Kathedrale von Chartres, 13. Jh. Foto: Michelet-密是力'
aus['la']['1JN']=raus('la','1JN',q('cfb3288d').crop((25,30,1090,1078)),'Christus erscheint Johannes','Johannes und Christus stehen einander gegenüber, zwischen Bäumen, in einem Vierpass.',JA,J('croix_5'),PD,ty=.4)
aus['la']['2JN']=raus('la','2JN',q('4847f5e4').crop((30,20,880,1195)),'Johannes schreibt','Johannes sitzt über eine Schriftrolle gebeugt.',JA,J('cercle_2'),PD,ty=.45)
aus['la']['3JN']=raus('la','3JN',q('db8e500d').crop((30,20,880,1180)),'Johannes macht zerbrochene Edelsteine heil','Johannes hält Edelsteine in der Hand, drei Männer sehen ihm zu.',JA,J('cercle_4'),PD,ty=.4)
aus['la']['JUD']=raus('la','JUD',q('de20962f').crop((203,25,1072,890)),'Die Apostel Simon und Judas','Zwei Apostel knien betend zwischen bunten Bäumen.','Fenster der Apostel Simon und Judas (Fenster 1), Kathedrale von Chartres, 13. Jh. Foto: Michelet-密是力',CM+'Chartres-001_4b.jpg',PD)
B=[('26d4da7c',(212,198,870,1020),'1r','Johannes empfängt das Buch',7),('a15c0e7e',(192,196,838,1002),'4v','Johannes schreibt an Ephesus und Smyrna',14),('afbdf261',(214,202,846,1008),'9r','Johannes schreibt an Laodizea',23),('08f93175',(168,186,836,1002),'10v','Der Thron und die Ältesten',26),('c403a515',(180,216,838,1014),'13v','Das Lamm auf dem Thron',32),('c0c80bd3',(204,452,844,1000),'14r','Der erste Reiter',33),('b796c496',(166,214,826,1010),'18v','Die Anbetung des Lammes',42),('17d8a1d8',(194,192,838,1006),'19v','Die sieben Engel mit den Posaunen',44),('ea28ab27',(190,156,848,972),'23r','Die fünfte Posaune',51),('5770fcd1',(192,402,830,978),'25v','Der Engel mit dem Buch',56),('6a93a156',(296,190,830,586),'26v','Johannes erhält Buch und Messrute',58),('6f07235c',(208,178,852,996),'29v','Die Frau und der Drache',64),('d62489b7',(184,632,842,1026),'32v','Das Tier aus dem Meer',70),('38a590d7',(184,190,822,988),'37r','Der Menschensohn auf der Wolke',79),('c8c55caa',(204,186,850,992),'38v','Die sieben Engel mit den Schalen',82),('1afba044',(208,192,852,996),'40v','Die vierte bis sechste Schale',86),('19986f82',(180,196,820,992),'43r','Die Frau auf dem Tier',91),('82e148ec',(194,206,836,994),'46r','Der Engel mit dem Mühlstein',97),('355f2f67',(206,384,840,1000),'48v','Der Reiter auf dem weißen Pferd und die Vögel',102),('e8d03657',(184,176,840,1030),'53r','Das Jüngste Gericht',111),('e2746841',(184,176,812,980),'55r','Das neue Jerusalem',115),('a0d147f7',(178,194,820,1024),'57r','Der Strom des Lebens',119)]
for i,(e,box,fol,t,p) in enumerate(B): aus['rev'].append(raus('rev',f'{i+1}',q(e).crop(box),t,t+'. Buchmalerei mit Goldgrund.',f'Bamberger Apokalypse, Reichenau, um 1010, fol. {fol}. Staatsbibliothek Bamberg, Msc.Bibl.140',f'https://www.bavarikon.de/object/bav:SBB-KHB-00000SBB00000063?p={p}&lang=de',PD,maxh=820))
json.dump(aus,open(Z+'data/nt-bilder.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    fs=[(l,b,x) for l in('grc','la') for b,x in aus[l].items()]+[('rev',str(i+1),x) for i,x in enumerate(aus['rev'])]
    C=Image.new('RGB',(13*150,6*200),'#444');d=ImageDraw.Draw(C)
    for i,(l,b,x) in enumerate(fs):
        m=Image.open(f"{Z}bilder/nt/{x['f']}.webp").convert('RGB');m.thumbnail((145,180));C.paste(m,(i%13*150,i//13*200));d.text((i%13*150,i//13*200+183),l+' '+b,fill='white')
    C.save('/home/claude/work/alle.png');print(len(fs),len(aus['grc']),len(aus['la']))

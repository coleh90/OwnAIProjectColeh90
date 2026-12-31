"""Search geograph's public feed (all CC BY-SA 2.0): contact sheet of small pictures and a list.   geo.py find "words" ...   |   geo.py get id ...  (saves the 640 px picture and its credit)"""
import sys,json,time,urllib.request,urllib.parse,os,csv,io
from PIL import Image,ImageDraw
H='/home/claude/bracknell/next/trains_old/photos/'; UA={'User-Agent':'PhotoReference/1.0 (generic client)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
db=H+'found.json'; D=json.load(open(db)) if os.path.exists(db) else {}
if sys.argv[1]=='find':
    new=[]; tag=sys.argv[2]
    for q in sys.argv[3:]:
        try: j=json.loads(get('https://www.geograph.org.uk/syndicator.php?format=JSON&perpage=40&q='+urllib.parse.quote_plus(q)))
        except Exception as e: print(q,'refused',e); continue
        print(q,'|',j.get('description','nothing'),len(j.get('items',[])))
        for i in j.get('items',[]):
            if i['guid'] not in D: new.append(i['guid'])
            D[i['guid']]=dict(t=i['title'],a=i['author'],l=i['link'],d=i.get('imageTaken'),th=i['thumb'],lic=i['licence'],lat=i.get('lat'),lon=i.get('long'),desc=(i.get('description') or '')[:300])
        time.sleep(1.2)
    json.dump(D,open(db,'w')); new=list(dict.fromkeys(new))[:96]; S=Image.new('RGB',(12*122,8*134),'white'); dr=ImageDraw.Draw(S)
    for k,g in enumerate(new):
        print(g,D[g]['t'],'|',D[g]['d'],'|',D[g]['lat'],D[g]['lon'])
        try: im=Image.open(io.BytesIO(get(D[g]['th']))).convert('RGB')
        except Exception as e: print(g,e); continue
        S.paste(im,((k%12)*122,(k//12)*134)); dr.text(((k%12)*122+2,(k//12)*134+121),g,fill='black'); time.sleep(.1)
    S.save(H+'thumbs/%s.jpg'%tag,quality=88)
else:
    for g in sys.argv[2:]:
        d=D[g]; b=get(d['th'].replace('_120x120','')); open(H+'geograph_%s.jpg'%g,'wb').write(b); im=Image.open(H+'geograph_%s.jpg'%g); print(g,im.size,d['t'],d['d'],d['a'],d['desc'])
        p='/home/claude/bracknell/next/trains_old/photos/credits.csv'; new=not os.path.exists(p); f=csv.writer(open(p,'a'))
        if new: f.writerow(['file','geograph id','title','author','taken','link','licence','use'])
        f.writerow(['photos/geograph_%s.jpg'%g,g,d['t'],d['a'],d['d'],d['l'],d['lic'],'looked at only; nothing copied into the model']); time.sleep(.8)

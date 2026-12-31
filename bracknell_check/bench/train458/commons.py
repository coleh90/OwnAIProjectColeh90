"""Wikimedia Commons, politely: list a category or a search, get a picture at a given width with its credit line.
python -I commons.py cat "Category name" | search "words" | get "File:Name.jpg" [width]      pictures go to ../photos/, credits to ../photos/credits.csv (open licences only)"""
import sys, json, time, urllib.request, urllib.parse, os, csv, re
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photos', ''); UA = {'User-Agent': 'TrainShapeStudy/1.0 (offline 3D modelling research; generic client)'}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and k < 1: time.sleep(20); continue
            raise
def api(**q): q.update(format='json', maxlag=5); return json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))
def main():
    what, arg = sys.argv[1], sys.argv[2]
    if what == 'cat':
        c = ''
        while True:
            j = api(action='query', list='categorymembers', cmtitle='Category:' + arg, cmlimit=200, cmtype='file|subcat', **({'cmcontinue': c} if c else {}))
            for m in j.get('query', {}).get('categorymembers', []): print(m['title'])
            c = j.get('continue', {}).get('cmcontinue')
            if not c: break
            time.sleep(1.5)
    elif what == 'search':
        j = api(action='query', list='search', srsearch=arg, srnamespace=sys.argv[3] if len(sys.argv) > 3 else 6, srlimit=50)
        if 'error' in j: print(j['error'])
        for m in j.get('query', {}).get('search', []): print(m['title'])
    else:
        w = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
        j = api(action='query', titles=arg, prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=w); p = list(j['query']['pages'].values())[0]
        if 'imageinfo' not in p: print('not there', arg); return
        i = p['imageinfo'][0]; m = i['extmetadata']; g = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); lic = g('LicenseShortName')
        if not re.search(r'CC|Public domain|PD|GFDL|OGL|FAL', lic): print('licence not open:', lic); return
        f = re.sub(r'[^A-Za-z0-9_.-]+', '_', arg.replace('File:', '')); open(H + f, 'wb').write(get(i.get('thumburl') or i['url']))
        new = not os.path.exists(H + 'credits.csv'); o = csv.writer(open(H + 'credits.csv', 'a'))
        if new: o.writerow(['file', 'title', 'author', 'taken', 'link', 'licence', 'use'])
        o.writerow([f, arg, g('Artist')[:120], g('DateTimeOriginal')[:40], i['descriptionurl'], lic, 'looked at only; nothing copied into the model']); print(f, i['width'], i['height'], '|', g('DateTimeOriginal')[:30], '|', g('Artist')[:60], '|', lic, '|', g('ImageDescription')[:200].replace('\n', ' '))
main()

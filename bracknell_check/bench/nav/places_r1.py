"""Tab: the list of all places.  Numbers open a group and jump, letters look for a name ("ret" finds The Golden Retriever), 0 turns the page, Backspace or Tab goes back.  Y: the names of the streets one walks or rides into, off or on.  U: the older trains, and back.     Claude (helper menu), 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET: tried against a pretend game only (next/menu/test).
walk_r7 calls tick() in every picture right after it has read its keys, and acts only on the keys tick() gives back: none while the list is open.  Beside this file: places_r1.json (the places), streets_r1.json + streets_r1.bin (names every 5 m).
Nothing is saved or changed in the project.  A place is only offered when its building stands in the map ('need' = name of an actor); looked up once at the start of each game."""
import array, bisect, json, math, os, re, sys, unreal, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); PER = 9          # so many places on a page: the keys 1 to 9
ONE_BLOCK = True          # the list is one text with line breaks (its lines cannot come in a wrong order).  False: a text for each line, as H does
EDGE = None               # names of streets: None = upper left, where all other texts are (sure).  A number = at the lower edge: 1.0 where Unreal puts debug texts right, 1.5 where it puts them wrong by the Windows display scale of 150 % (Epic's UE-54346, "won't fix").  try_texts() shows which one is right
SHOW, REST, DWELL, AGAIN = 3.0, 20.0, 1.2, 120.0          # seconds a street's name stays, seconds until the next one may come, seconds one must be in the new street, seconds until the same name may come again (back in the street after passing a shop)
INK = (1.0, .95, .75)
S = globals().get('S') or dict(names=True)
def _fresh(): S.update(open=False, group=None, page=0, find='', rows=[], text='', shown='', said=0.0, down=set(), held=set(), t=-1.0, fails=0, off=False, there=S.get('there'), places=None, focus=0, ask=0.0, was='', since=0.0, told='', last=99.0, show=None, at=None, yaw=None, old=None, lock=False, land={}, groups=[], trial=0.0, when={})
_fresh()
def _json(n):
    with open(os.path.join(HERE, n), encoding='utf-8') as f: return json.load(f)
try: DATA = _json('places_r1.json')
except Exception as e: DATA = dict(groups=[], places=[]); unreal.log_warning('no list of places: %r' % e)
try:
    MAP = _json('streets_r1.json'); GRID = array.array('H')
    with open(os.path.join(HERE, 'streets_r1.bin'), 'rb') as f: GRID.frombytes(zlib.decompress(f.read()))
    if sys.byteorder == 'big': GRID.byteswap()
    assert len(GRID) == MAP['nx'] * MAP['ny'], 'streets_r1.bin does not belong to streets_r1.json'
except Exception as e: MAP = None; GRID = None; unreal.log_warning('no names of streets: %r' % e)


# ---------------------------------------------------------------- keys and texts
KEY = {}
def _key(n):
    if n not in KEY: k = unreal.Key(); k.set_editor_property('key_name', n); KEY[n] = k
    return KEY[n]
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
DIGITS = {n: i for i, n in enumerate(('Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine'))}
NUMBERS = dict(DIGITS, **{'NumPad' + n: i for n, i in DIGITS.items()})
TYPED = tuple(LETTERS) + tuple(NUMBERS) + ('BackSpace', 'Tab', 'Enter', 'SpaceBar'); CLOSED = ('Tab', 'Enter', 'Y', 'U'); QUIET = set(LETTERS) | set(NUMBERS) | {'SpaceBar', 'Up', 'Down', 'Left', 'Right'}
def _say(w, s, secs=4.0, key='walkplaces2'): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(INK[0], INK[1], INK[2], 1.0), secs, key)
def _put(w, text):
    """the list on the screen (or nothing): it goes away by itself when nobody writes it again"""
    if ONE_BLOCK: _say(w, text or ' ', 1.6 if text else .01, 'walkplaces'); return
    L = text.split('\n') if text else []
    for i in range(13): _say(w, L[-1 - i] if i < len(L) else ' ', 1.6 if i < len(L) else .01, 'walkplaces%02d' % i)
def _mute(M, name):
    """another module's own key reader says 'not pressed' while the list is open, and for a key typed into the list until it is let go"""
    f = getattr(M, name, None)
    if f is None or hasattr(f, 'menu'): return
    def quiet(n, f=f): return _key('None') if (S['open'] and n in QUIET) or n in S['held'] else f(n)
    quiet.menu = f; setattr(M, name, quiet)


# ---------------------------------------------------------------- which places are in the map
def labels():
    """names of all actors of the open map, also of those the game has not loaded because they are far away"""
    try: d = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); d = d[1] if isinstance(d, tuple) else d; return {str(q.label) for q in d or ()}
    except Exception as e: unreal.log_warning('places: the map gave no list: %r' % e); return set()
S['there'] = labels() or S['there']          # the first look, when walking is switched on; begin() looks again
def _has(L, q, need):
    """need: '' or a name, or several of which one is enough; a star at the end = begins with"""
    for n in (need if isinstance(need, list) else [need]):
        if not n or n in L: return True
        if n[-1] == '*': i = bisect.bisect_left(q, n[:-1]); ok = i < len(q) and q[i].startswith(n[:-1])
        else: ok = False
        if ok: return True
    return False
def _plain(s): return re.sub(r"[^a-z0-9& ]+", '', s.lower().replace('-', ' ').replace('.', ' ')).replace('  ', ' ')
def _choose(L):
    """the places that can be offered, and those one can walk past (for the names)"""
    q = sorted(L); P = {}
    for i, r in enumerate(DATA['places']):
        if _has(L, q, r.get('need')): n = _plain(r['name']); P[i] = dict(r, plain=n, words=n.split() + _plain(' '.join(r.get('also', ()))).split())
    S['places'] = list(P.values()); S['groups'] = [(g, [P[i] for i in I if i in P]) for g, I in DATA['groups']]; S['land'] = {}
    for r in S['places']:
        if not r.get('spot'): continue
        x, y, d = r['spot'][:3]; n = (r['spot'] + [r['name']])[3]          # a fourth word: said in another way than in the list
        for i in range(int((x - d) // 10000), int((x + d) // 10000) + 1):
            for j in range(int((y - d) // 10000), int((y + d) // 10000) + 1): S['land'].setdefault((i, j), []).append((x, y, d, n))
def _find(t):
    """names in which every typed word begins a word come first, then those that have the letters anywhere"""
    q = _plain(t).split(); A, B = [], []
    if not q: return []
    for r in S['places']:
        if all(any(w.startswith(k) for w in r['words']) for k in q): A.append((0 if r['plain'].startswith(q[0]) else 1, r))
        elif _plain(t).strip() in r['plain']: B.append(r)
    return [r for _, r in sorted(A, key=lambda k: k[0])] + B


# ---------------------------------------------------------------- the list
def _page(L): n = max(1, -(-len(L) // PER)); S['page'] %= n; return L[S['page'] * PER:S['page'] * PER + PER], n
def _draw():
    """the text of the list as it stands now (twelve lines at most); rows = what the keys 1 to 9 do"""
    if S['find']:
        A = _find(S['find']); L, n = _page(A); head = 'Looking for "%s":  %s' % (S['find'], 'nothing by that name' if not A else '%d place%s' % (len(A), '' if len(A) == 1 else 's')); foot = ('0  next page      ' if n > 1 else '') + 'Backspace  one letter less      Tab  back'; T = [r['name'] for r in L]; S['rows'] = [('go', r) for r in L]
    elif S['group'] is not None:
        head, A = S['groups'][S['group']]; L, n = _page(A); foot = ('0  next page      ' if n > 1 else '') + 'Backspace or Tab  back to the groups'; T = [r['name'] for r in L]; S['rows'] = [('go', r) for r in L]
    else:
        G = [(i, g, len(A)) for i, (g, A) in enumerate(S['groups']) if A]; L, n = _page(G); head = 'PLACES      press a number, or type the beginning of a name'; foot = ('0  more      ' if n > 1 else '') + 'Tab  close'; T = ['%s   (%d)' % (g, k) for i, g, k in L]; S['rows'] = [('open', i) for i, g, k in L]
    if n > 1: head += '      page %d of %d' % (S['page'] + 1, n)
    S['text'] = '\n'.join([head] + ['%d   %s' % (i + 1, t) for i, t in enumerate(T)] + [foot])
def _open(w, pc):
    S.update(open=True, group=None, page=0, find='', focus=2, show=None); S['held'] = set()
    for i in range(48): _say(w, ' ', .01, 'walk%02d' % i)          # the list of the key H makes room
    if not S['lock']: pc.set_ignore_move_input(True); S['lock'] = True          # the walking keys rest; the mouse goes on looking
    _draw()
def _close(w, pc):
    S['open'] = False; S['held'] = {k for k in S['down'] if k in QUIET}; _put(w, None)
    if S['lock']: pc.set_ignore_move_input(False); S['lock'] = False
def _back(w, pc):
    if S['find']: S.update(find='', page=0)
    elif S['group'] is not None: S.update(group=None, page=0)
    else: _close(w, pc); return
    _draw()
def _typed(w, pc, p, new, G):
    """what the keys do while the list is open"""
    for k in TYPED:
        if k not in new: continue
        if k == 'Tab': _back(w, pc)
        elif k == 'BackSpace':
            if S['find']: S['find'] = S['find'][:-1]; S['page'] = 0; _draw()
            else: _back(w, pc)
        elif k == 'SpaceBar':
            if S['find'] and S['find'][-1] != ' ': S['find'] += ' '
        elif k in NUMBERS or k == 'Enter':
            i = NUMBERS.get(k, 1)
            if k == 'Enter' and not S['find']: _back(w, pc)
            elif i == 0: S['page'] += 1; _draw()
            elif i <= len(S['rows']):
                what, r = S['rows'][i - 1]
                if what == 'open': S.update(group=r, page=0); _draw()
                else: _go(w, pc, p, r, G)
        elif len(S['find']) < 24: S['find'] += k.lower(); S['page'] = 0; _draw()
        if not S['open']: return
def _go(w, pc, p, r, G):
    _close(w, pc); mv = p.get_component_by_class(unreal.FloatingPawnMovement)
    if mv: mv.set_editor_property('velocity', unreal.Vector(0.0, 0.0, 0.0)); mv.set_editor_property('acceleration', 1400.0); mv.set_editor_property('deceleration', 2200.0)          # as on foot, also when he came flying
    G['jump'](pc, p, (r['name'], *[float(v) for v in r['at']])); S['at'] = None


# ---------------------------------------------------------------- the name of where one is
def street(x, y):
    """(name, kind) from the grid; kind: r a street, p a path, a a park, a wood, a group of shops"""
    if MAP is None: return '', ''
    i, j = int((x - MAP['x0']) // MAP['cell']), int((y - MAP['y0']) // MAP['cell'])
    if not (0 <= i < MAP['nx'] and 0 <= j < MAP['ny']): return '', ''
    k = GRID[j * MAP['nx'] + i]; return MAP['names'][k], MAP['kinds'][k] if k else ''
STATIONS = ((-111000.0, -95600.0, 12500.0, 'Bracknell station'), (77700.0, -38200.0, 12500.0, 'Martins Heron station'), (-570700.0, 428600.0, 9000.0, 'Crowthorne station'))
def _stop(x, y):
    best = min(((math.hypot(a - x, b - y), n) for a, b, n in MAP['stops']), default=(9e9, '')) if MAP else (9e9, ''); return best[1] + ' (bus stop)' if best[0] < 2600.0 else ''
def where(x, y, how='foot', still=False):
    """how: foot, fly, bus, train, car"""
    if how == 'train': return next((n for a, b, d, n in STATIONS if math.hypot(a - x, b - y) < d), '') if still else ''
    n, k = street(x, y)
    if how == 'bus' and still: return _stop(x, y) or (n if k == 'r' else '')
    if how in ('bus', 'car'): return n if k == 'r' else ''
    if how == 'fly': q = n.rpartition(', ')[2] if k == 'r' and ', ' in n else n if k == 'a' else ''; return 'over ' + ('the town centre' if q == 'town centre' else q) if q else ''
    L = [(math.hypot(a - x, b - y) / d, t) for a, b, d, t in S['land'].get((int(x // 10000), int(y // 10000)), ())]; b = min(L, default=(9.0, ''))
    return b[1] if b[0] < 1.0 else n
def _names(w, pc, p, dt, G):
    """four times a second: has he come into another street?  Its name, three seconds, at most every twenty"""
    S['ask'] += dt; S['last'] += dt
    if S['ask'] >= .25:
        a = p.get_actor_location(); R, C = G.get('RIDE'), G.get('CAR'); ride = R is not None and R.S.get('bus') is not None; how = ('train' if R.S.get('kind') == 'train' else 'bus') if ride else 'car' if C is not None and C.S.get('car') else 'fly' if G['S'].get('fly') else 'foot'
        far = S['at'] is None or math.hypot(a.x - S['at'][0], a.y - S['at'][1]) > 6000.0 or how != S['at'][2] and 'fly' in (how, S['at'][2]); S['at'] = (a.x, a.y, how); n = where(a.x, a.y, how, ride and R.S.get('still', 0.0) > .5); step = S['ask']; S['ask'] = 0.0
        if far: S.update(was=n, told=n, since=0.0, show=None)          # after a jump the place's own name is on the screen already
        elif n != S['was']: S.update(was=n, since=0.0)
        else: S['since'] += step
        if n and n == S['was'] and n != S['told'] and S['since'] >= DWELL and S['last'] >= REST:
            S['told'] = n
            if S['t'] - S['when'].get(n, -999.0) < AGAIN: return
            S['last'] = 0.0; S['when'][n] = S['t']
            if EDGE: S.update(show=[n, 0.0], yaw=None)
            else: _say(w, n, SHOW, 'walkstreet')
    if S['show']: _edge(w, pc, dt)
def _at_edge(w, pc, x, y, n, f, k=1.0, turn=0.0):
    """a text at x, y (shares of the picture), by hanging it far away in that direction; f: see EDGE.  False: no picture to write into"""
    vx, vy = pc.get_viewport_size(); ok = False
    for dx, c in ((2.0, (0.0, 0.0, 0.0)), (0.0, INK)):          # a dark copy behind it: readable on a light road
        q = pc.deproject_screen_position_to_world((vx * x + dx) / f, (vy * y + dx) / f) if vx and vy else None
        if not q: return ok
        a, d = q; u, v = math.cos(math.radians(turn)), math.sin(math.radians(turn)); unreal.SystemLibrary.draw_debug_string(w, unreal.Vector(a.x + (d.x * u - d.y * v) * 20000.0, a.y + (d.x * v + d.y * u) * 20000.0, a.z + d.z * 20000.0), n, None, unreal.LinearColor(c[0], c[1], c[2], k), 0.0); ok = True
    return ok
def _edge(w, pc, dt):
    """the name at the lower edge: written anew in every picture, because it hangs in front of the eyes"""
    n, t = S['show']; S['show'][1] = t + dt; r = pc.get_control_rotation().yaw; turn = (r - S['yaw'] + 180.0) % 360.0 - 180.0 if S['yaw'] is not None else 0.0; S['yaw'] = r          # he is turning: where the edge will be in the next picture
    if t >= SHOW: S['show'] = None
    elif not _at_edge(w, pc, .035, .93, n, EDGE, max(0.0, min(1.0, t / .25 + .05, (SHOW - t) / .4)), turn if abs(turn) < 25.0 else 0.0): _say(w, n, SHOW, 'walkstreet'); S['show'] = None
def try_texts(secs=30.0):
    """for one picture of the running game: which of the two switches above are right?  Shows the first page of the list in one text, and three lines at the lower edge that say which EDGE they were written with"""
    S['trial'] = float(secs)
def _trial(w, pc, dt):
    S['trial'] -= dt; _draw(); _put(w, S['text'] + '\n(five or more lines under each other: ONE_BLOCK is right)')
    for i, f in enumerate((1.0, 1.25, 1.5)): _at_edge(w, pc, .035 + .2 * i, .93, 'lower edge with EDGE = %.2f' % f, f)


# ---------------------------------------------------------------- the older trains (next/trains_old), when they are in the map
OLDER = ('Live trains player 2010', 'Live trains player Crowthorne 2010')
def _older_there(L): return any(n in (L or ()) for n in OLDER) and os.path.isfile(os.path.join(HERE, 'trains_old_r1.py'))
def _older(L, G):
    """their module, if the file is there and their sleeping players stand in the map; else None, and U does nothing"""
    if not _older_there(L): return None
    try:
        import trains_old_r1 as OLD
        R = G.get('RIDE')
        if R is not None: OLD.patch_ride(R.R1, R); R.KINDS.update(OLD.MID)          # one can get on them too (the second word again: ride_r2 may have been loaded anew)
        return OLD
    except Exception as e: unreal.log_warning('the older trains: %r' % e); return None
def _trains(w, G):
    if S['old'] is None: return
    R = G.get('RIDE')
    if R is not None and R.S.get('bus') is not None and R.S.get('kind') == 'train': _say(w, 'Get off first (B), then U changes the trains'); return
    try: t = S['old'].toggle(w)
    except Exception as e: S['old'] = None; unreal.log_warning('the older trains: %r' % e); return
    _say(w, t[:1].upper() + t[1:] + ('     (U again: the trains of today)' if '2010' in t else ''), 6.0)
def after_clock(w, hour):
    """last line of walk_r7.clock(): the older trains follow the time of day as well"""
    if S['old'] is not None:
        try: S['old'].after_clock(w, hour)
        except Exception as e: unreal.log_warning('the older trains kept their own time: %r' % e)


# ---------------------------------------------------------------- every picture
def lines():
    """for the list of the key H (written for the first time before the first picture)"""
    if S['off']: return []
    return (['Tab  the list of all places: a number, or the first letters of a name, takes you there'] if DATA['places'] else []) + (['Y  the names of the streets you come into: off or on'] if MAP else []) + (['U  the trains of about 2010, U again: the trains of today'] if _older_there(S['there']) else [])
def begin(w, pc, G):
    """a new game: everything from the beginning; the names switch stays as he left it"""
    _fresh(); L = labels() or S['there'] or {a.get_actor_label() for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}; S['there'] = L; _choose(L); S['old'] = _older(L, G)
    for m, n in (('GRASS', '_key'), ('LOOK', '_key'), ('CAR', 'key'), ('TOUR', '_key')):
        if G.get(m) is not None: _mute(G[m], n)
def tick(w, pc, p, dt, new, G):
    """from walk_r7 in every picture: new = the keys just pressed, G = walk_r7's own names.  Gives back the keys walk_r7 may act on"""
    try: return _tick(w, pc, p, dt, new, G)
    except Exception as e:
        S['fails'] += 1; unreal.log_warning('list of places, fault %d: %r' % (S['fails'], e))
        try:
            if S['open'] or S['lock']: _close(w, pc)
        except Exception: S.update(open=False, lock=False)
        S['off'] = S['fails'] >= 5; return new
def _tick(w, pc, p, dt, new, G):
    t = unreal.GameplayStatics.get_time_seconds(w)
    if S['places'] is None or t < S['t'] - .5 or G['S'].get('clk') == 0.0: begin(w, pc, G)          # clk: walk_r7 has just begun a new game
    S['t'] = t
    if S['off']: return new
    now = {k for k in (TYPED if S['open'] else CLOSED) if pc.is_input_key_down(_key(k))}; hit = now - S['down']; S['down'] = now
    if S['held']: S['held'] = {k for k in S['held'] if pc.is_input_key_down(_key(k))}          # typed letters count for nobody until they are let go
    if S['open']:
        _typed(w, pc, p, hit, G); S['said'] += dt
        if S['open']:
            if S['focus'] > 0: S['focus'] -= 1; S['focus'] == 0 and _focus()
            if S['said'] > .8 or S['text'] != S['shown']: S.update(said=0.0, shown=S['text']); _put(w, S['text'])
        return set()
    if ('Tab' in hit or 'Enter' in hit) and not any(pc.is_input_key_down(_key(k)) for k in ('LeftAlt', 'RightAlt', 'LeftControl', 'RightControl')):          # Alt + Tab belongs to Windows
        R, C, T = G.get('RIDE'), G.get('CAR'), G.get('TOUR')
        if R is not None and R.S.get('bus') is not None: _say(w, 'Get off first (B, and B again), then Tab for the list of places')
        elif C is not None and C.S.get('car'): _say(w, 'Get out of the car first (F), then Tab for the list of places')
        else:
            if T is not None and T.S.get('on'): T.stop(w, pc, p)
            S['down'] = {k for k in TYPED if pc.is_input_key_down(_key(k))}; _open(w, pc); S.update(said=0.0, shown=S['text']); _put(w, S['text']); return set()
    if 'Y' in hit and MAP:
        S['names'] = not S['names']; S['show'] = None
        if S['names']: a = p.get_actor_location(); n = where(a.x, a.y); S['told'] = n; _say(w, 'names of the streets on' + ('.  You are here: ' + n if n else ''))
        else: _say(w, 'names of the streets off')
    if 'U' in hit: _trains(w, G)
    if S['trial'] > 0.0: _trial(w, pc, dt)
    if S['names'] and not (G.get('TOUR') is not None and G['TOUR'].S.get('on')): _names(w, pc, p, dt, G)
    return new - S['held'] if S['held'] else new
def _focus():
    """Tab can hand the keyboard to another part of Unreal's window: the picture takes it back"""
    try: unreal.WidgetLibrary.set_focus_to_game_viewport()
    except Exception as e: S['nofocus'] = repr(e)

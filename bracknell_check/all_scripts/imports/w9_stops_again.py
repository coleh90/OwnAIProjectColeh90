"""Five bus stops put right after the checker's walk (27 December 2026): Goodwood Crescent gets the dark green shelter of Buckler's Park instead of two poles, double poles at Goodwood Crescent and Deepdale go, no shelter at Brants Bridge (Broad Lane), bare lamp post at Broadrick Heath, Priory Lane's pole farther east.   Claude, for Project Bracknell.   NOT RUN YET.
Needs the new stops7.json and stops7_shapes.json beside it.  Open editor, no game running:   import w9_stops_again as a;  a.go()   -> 20 s later, new job: a.look() -> save.
Only the five squares are stood again (the volumes 'T4 stops <square>' are replaced), then the words (all signs, a few seconds a square), the shelter lamps' list and the clear panes."""
import importlib, w9_stops7 as s, w9_stop_glass as g
SQ = ('E484_N165', 'E486_N168', 'E487_N170', 'E488_N168', 'E488_N170')
def go():
    importlib.reload(s); importlib.reload(g); s.scan(); K = sorted(s.J('stops7.json')); s.kit()
    for sq in SQ: i = K.index(sq); s.stand(i, i + 1)
    s.words(); s.night(); print('panes', g.go()); print('made; look() in a later job (20 s): the new volumes are filled only when this job has ended')
def look(): s.look()

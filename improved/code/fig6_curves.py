"""Read the end points of the four curves of Figure 6 (October 2026 PDF, page 32) from the vector drawing.
Diagnostic for the reading of the stopping rule, not the main output. Usage: python3 -I fig6_curves.py <pdf>"""
import fitz, sys, math
doc = fitz.open(sys.argv[1]); pg = doc[31]
words = pg.get_text('words')
# axis labels: x ticks 0..8, y ticks 10^0..10^5 (printed as "100" ... "105" in the text layer)
for w in words:
    if w[4] in ('0', '2', '4', '6', '8', '100', '101', '102', '103', '104', '105'):
        print('label', w[4], 'x %.2f-%.2f y %.2f-%.2f' % (w[0], w[2], w[1], w[3]))
for d in pg.get_drawings():
    pts = []
    for it in d['items']:
        if it[0] == 'l':
            pts += [it[1], it[2]]
        elif it[0] == 'c':
            pts += [it[1], it[4]]
    if len(pts) > 20:
        xs = [p.x for p in pts]; ys = [p.y for p in pts]
        i_last = max(range(len(pts)), key=lambda i: pts[i].x)
        print('path color', d.get('color'), 'n', len(pts), 'x %.2f-%.2f' % (min(xs), max(xs)),
              'y %.2f-%.2f' % (min(ys), max(ys)), 'end (x %.2f, y %.2f)' % (pts[i_last].x, pts[i_last].y),
              'dashes', d.get('dashes'))

#!/usr/bin/env python3
"""The plain map under /atlas/: no borders, roads or modern names. Writes
  site/atlas/land.json   Ireland (one shape, no border), the nearest coasts of Britain, loughs and main rivers
  site/atlas/relief.webp hill shading, black with transparency, drawn over the land
Run by hand, only to change the map: python3 tools/basemap.py <cache folder>. Needs shapely, numpy and pillow.
The cache folder is filled by this script. Sources (credited on the map):
  Republic's coast: geoBoundaries IRL ADM0, from OpenStreetMap (ODbL). Northern Ireland and Britain: geoBoundaries GBR ADM2,
  from the Office for National Statistics (OGL v3). Loughs and rivers: Natural Earth (public domain).
  Heights: Terrain Tiles on AWS (Mapzen; SRTM, EU-DEM and others).
"""
import json, math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape, box, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union

C = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'atlas')
GB = 'https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/'
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
Z, X0, X1, Y0, Y1 = 9, 239, 249, 156, 172   # elevation tiles, inclusive
SKIP = {'Poulaphouca Reservoir'}             # made in 1940


def get(name, url):
    p = os.path.join(C, name)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run(['curl', '-sfL', '-m', '120', '-o', p, url], check=True)
    return p


feats = lambda name, url: json.load(open(get(name, url)))['features']
lon = lambda x: x / 2 ** Z * 360 - 180
lat = lambda y: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / 2 ** Z))))
W, E_, N, S_ = lon(X0), lon(X1 + 1), lat(Y0), lat(Y1 + 1)
view = box(W, 49.5, 1, 57.5)                 # wide enough that Britain never stops at a straight edge

# ---------- land ----------
roi = unary_union([shape(f['geometry']).buffer(0) for f in feats('irl.json', GB + 'IRL/ADM0/geoBoundaries-IRL-ADM0.geojson')])
uk = unary_union([shape(f['geometry']).buffer(0) for f in feats('gADM2.json', GB + 'GBR/ADM2/geoBoundaries-GBR-ADM2.geojson')]).intersection(view)
ni_box = Polygon([(-8.3, 53.9), (-5.35, 53.9), (-5.35, 54.75), (-5.9, 55.35), (-7.6, 55.35), (-8.3, 54.8)])
parts = list(getattr(uk, 'geoms', [uk]))
ni = unary_union([p for p in parts if ni_box.contains(p.representative_point())])
gb = unary_union([p for p in parts if not ni_box.contains(p.representative_point())])
both = unary_union([roi, ni])
seam = roi.buffer(.012).intersection(ni.buffer(.012))          # close the sliver left along the border, and only there
isle = unary_union([both, both.buffer(.012).buffer(-.012).intersection(seam)])


def tidy(g, tol, area):
    ps = [Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > 2e-4]) for p in getattr(g, 'geoms', [g]) if p.area > area]
    return MultiPolygon(ps).simplify(tol).buffer(0)


isle, gb = tidy(isle, .0012, 2e-5), tidy(gb, .004, 2e-4)
lakes, rivers = [], []
for n, u in (('lakes.json', 'ne_10m_lakes'), ('lakes_eu.json', 'ne_10m_lakes_europe')):
    for f in feats(n, NE + u + '.geojson'):
        if not f['geometry'] or f['properties'].get('name') in SKIP: continue
        g = shape(f['geometry']).buffer(0)
        if isle.contains(g.representative_point()): lakes.append(g)
for n, u in (('rivers.json', 'ne_10m_rivers_lake_centerlines'), ('ne.json', 'ne_10m_rivers_europe')):
    for f in feats(n, NE + u + '.geojson'):
        if not f['geometry']: continue
        g = shape(f['geometry'])
        if g.intersects(isle): rivers.append(g.intersection(isle.buffer(-.004)))


def rnd(c): return [rnd(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 4), round(c[1], 4)]
def feat(k, g): m = mapping(g); return {'type': 'Feature', 'properties': {'k': k}, 'geometry': {'type': m['type'], 'coordinates': rnd(m['coordinates'])}}


json.dump({'type': 'FeatureCollection', 'bounds': [[round(S_, 5), round(W, 5)], [round(N, 5), round(E_, 5)]],
           'features': [feat('far', gb), feat('land', isle), feat('river', unary_union(rivers)), feat('lake', unary_union(lakes))]},
          open(os.path.join(OUT, 'land.json'), 'w'), separators=(',', ':'))

# ---------- relief ----------
h = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.float32)
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1):
        p = get('tiles/%d-%d.png' % (x, y), 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png' % (Z, x, y))
        a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
        h[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
h = np.maximum(h, 0)
cell = 156543 / 2 ** Z * math.cos(math.radians(53.5))
gy, gx = np.gradient(h * 5 / cell)                              # heights exaggerated five times
nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
az, alt = math.radians(315), math.radians(45)
light = nz * (math.sin(alt) + math.cos(alt) * (-gx * math.sin(az) + gy * math.cos(az)))
shade = np.clip((math.sin(alt) - light) / math.sin(alt), 0, 1) * .75 + np.clip(h / 1000, 0, 1) * .3
alpha = (np.clip(shade, 0, 1) * 255).astype(np.uint8)
# only Ireland gets hills; Britain is a flat shape for bearings
mask = Image.new('L', (alpha.shape[1], alpha.shape[0]), 0)
px = lambda c: [((x + 180) / 360 * 2 ** Z * 256 - X0 * 256, (1 - math.asinh(math.tan(math.radians(y))) / math.pi) / 2 * 2 ** Z * 256 - Y0 * 256) for x, y in c]
for p in isle.geoms: ImageDraw.Draw(mask).polygon(px(p.exterior.coords), fill=1)
alpha *= np.asarray(mask)
img = np.zeros(alpha.shape + (4,), np.uint8); img[..., 3] = alpha
im = Image.fromarray(img, 'RGBA')
im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(OUT, 'relief.webp'), quality=60, alpha_quality=60, method=4)
for f in ('land.json', 'relief.webp'): print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')

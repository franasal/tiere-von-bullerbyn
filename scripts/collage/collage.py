"""Composes one collage per animal group from the cut-outs.

Usage: python collage.py <cutout dir> <output dir>
  <cutout dir> holds <folder>/<name>.png as written by ausschneiden.swift
  (folder and name as in public/animal-images/<folder>/<name>.jpg).
Writes <output dir>/<group>.webp (wide screens) and <group>-schmal.webp (phones).
Needs Pillow and numpy.

How it is designed (after the usual advice for cut-out collages):
- One look for all photos: every animal becomes black ink on cream paper, with the
  contrast evened out, so photos from different days and light belong together.
- One focal point: the hero animal is clearly the biggest; the others are smaller.
- Packed like a word cloud: biggest first, each one as close to the bottom centre as
  it fits without covering the others, so every animal stays fully visible.
- Paper stickers with a black keyline and hard shadow, like the rest of the site.
- Animals cut off by their photo stand on the bottom edge (the header's torn paper
  hides the cut) or lean against the left or right edge; close-ups cut on three sides
  become round portraits.
"""
import json
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GROUPS = {  # same grouping as galleryAnimals in AnimalIdentifier.vue
    'pigs': ['pig', 'wild_boar'],
    'goat': ['goat'],
    'sheep': ['sheep'],
    'equine': ['equine'],
    'cow': ['cow'],
    'dog': ['dog', 'cat'],
}
INK = np.array([24, 20, 17], float)
PAPER = np.array([255, 251, 243], float)
GRID = 6  # collision check on a grid of GRID x GRID pixels
# hand-tuning per animal (name as in animals.json): hero, badge, scale
TWEAKS = {}


# ---------- loading ----------

def load_cutouts(cut_dir):
    info = json.load(open(os.path.join(ROOT, 'src/data/animals.json'), encoding='utf-8'))['info']
    groups = {g: [] for g in GROUPS}
    seen = set()
    for name, animal in info.items():
        url = (animal.get('image_url') or '').strip('/')
        parts = url.split('/')
        if len(parts) < 2:
            continue
        path = os.path.join(cut_dir, parts[-2], os.path.splitext(parts[-1])[0] + '.png')
        if not os.path.exists(path) or path in seen:
            continue
        seen.add(path)
        group = next((g for g, s in GROUPS.items() if animal.get('species') in s), None)
        if not group:
            continue
        im = Image.open(path).convert('RGBA')
        im.thumbnail((1000, 1000), Image.LANCZOS)
        cut = cut_edges(im)
        tweak = TWEAKS.get(name, {})
        if tweak.get('badge', cut['top'] or (cut['left'] and cut['right'])):
            im = badge(im)
            cut = dict(bottom=False, left=False, right=False, top=False, badge=True)
        groups[group].append(dict(name=name, im=duotone(im), cut=cut, tweak=tweak))
    return groups


def cut_edges(im):
    """Sides where the subject touched the photo's border (a straight cut)."""
    a = im.getchannel('A').point(lambda v: 255 if v > 128 else 0)
    w, h = a.size
    def share(box, length):
        return a.crop(box).histogram()[255] / max(1, length * 2)
    return {
        'bottom': share((0, h - 2, w, h), w) > 0.15,
        'left': share((0, 0, 2, h), h) > 0.15,
        'right': share((w - 2, 0, w, h), h) > 0.15,
        'top': share((0, 0, w, 2), w) > 0.15,
    }


def badge(im):
    """A round portrait for close-ups that cannot stand as a cut-out."""
    w, h = im.size
    d = min(w, h)
    left, top = (w - d) // 2, 0 if h > w else (h - d) // 2
    tile = Image.new('RGBA', (d, d), (236, 226, 210, 255))
    tile.alpha_composite(im.crop((left, top, left + d, top + d)))
    mask = Image.new('L', (d * 4, d * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    tile.putalpha(mask.resize((d, d), Image.LANCZOS))
    return tile


def duotone(im):
    """Black ink on cream paper, contrast evened out per animal."""
    alpha = im.getchannel('A')
    g = np.asarray(im.convert('L'), float)
    inside = np.asarray(alpha) > 128
    lo, hi = np.percentile(g[inside], [3, 97]) if inside.any() else (0, 255)
    g = np.clip((g - lo) / max(1.0, hi - lo), 0, 1) ** 0.95
    rgb = INK + (PAPER - INK) * g[..., None]
    out = Image.fromarray(rgb.astype('uint8'), 'RGB').convert('RGBA')
    out.putalpha(alpha)
    return out


# ---------- stickers ----------

def sticker(im, scale, tilt):
    """Paper sticker: cream edge, black keyline, hard black shadow. Returns image, mask, pad."""
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    edge = max(5, round(0.022 * max(im.size)))
    line = max(2, round(edge * 0.3))
    shadow = max(4, round(edge * 0.8))
    pad = edge + line + shadow + 4
    w, h = im.size
    alpha = Image.new('L', (w + 2 * pad, h + 2 * pad), 0)
    alpha.paste(im.getchannel('A'), (pad, pad))
    def grow(r):
        m = alpha.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda v: 255 if v > 5 else 0)
        return m.filter(ImageFilter.GaussianBlur(0.8))
    paper, keyline = grow(edge), grow(edge + line)
    out = Image.new('RGBA', alpha.size, (0, 0, 0, 0))
    ink = Image.new('RGBA', alpha.size, (*INK.astype(int), 255))
    out.paste(ink, (shadow, shadow), keyline)
    out.paste(ink, (0, 0), keyline)
    out.paste(Image.new('RGBA', alpha.size, (*PAPER.astype(int), 255)), (0, 0), paper)
    out.alpha_composite(im, (pad, pad))
    out = out.rotate(tilt, resample=Image.BICUBIC, expand=True)
    # collision mask without the shadow, so neighbours may tuck into it
    body = keyline.rotate(tilt, resample=Image.BILINEAR, expand=True)
    return out, body, pad


def grid_mask(mask):
    w, h = mask.size
    small = mask.resize((max(1, w // GRID), max(1, h // GRID)), Image.BILINEAR)
    return np.asarray(small) > 100


# ---------- packing ----------

def pack(animals, W, H, seed, density):
    """Word-cloud packing: biggest first, each as near the bottom centre as it fits."""
    def area(a):
        return float((np.asarray(a['im'].getchannel('A')) > 128).sum())
    # the hero: a tweak, else a big animal cut at the bottom (stands on the edge), else the biggest
    hero = next((a for a in animals if a['tweak'].get('hero')), None) or max(
        animals, key=lambda a: (not a['cut'].get('badge'), a['cut']['bottom'], area(a)))
    gw, gh = W // GRID, H // GRID
    for attempt in range(14):
        rnd = random.Random(seed)
        rest = [a for a in animals if a is not hero]
        rnd.shuffle(rest)
        n = len(animals)
        # relative sizes: hero clearly biggest, then a gentle spread
        weights = {id(hero): 2.4 if n > 3 else 1.6}
        for i, a in enumerate(rest):
            weights[id(a)] = (1.25 if i < 2 and n > 6 else 1.0) * rnd.uniform(0.85, 1.1)
        for a in animals:
            weights[id(a)] *= a['tweak'].get('scale', 1) * (0.6 if a['cut'].get('badge') else 1)
        total_w = sum(weights.values())
        order = [hero] + sorted(rest, key=lambda a: -weights[id(a)])
        target_area = density * W * H
        occupied = np.zeros((gh, gw), bool)
        placed = []
        for a in order:
            share = weights[id(a)] / total_w
            scale = (target_area * share / area(a)) ** 0.5
            tilt = 0 if a['cut'].get('badge') else rnd.uniform(-3, 3)
            img, body, pad = sticker(a['im'], scale, tilt)
            m = grid_mask(body)
            mh, mw = m.shape
            if mw > gw or mh > gh:
                break
            spot = find_spot(occupied, m, a['cut'], gw, gh, mw, mh, m.sum(), rnd, first=not placed)
            if spot is None and (a['cut']['left'] or a['cut']['right']):
                # the corner is taken: stand on the bottom edge instead
                relaxed = dict(a['cut'], left=False, right=False, bottom=True)
                spot = find_spot(occupied, m, relaxed, gw, gh, mw, mh, m.sum(), rnd, first=False)
            if spot is None and a['cut']['bottom'] and attempt >= 6:
                # the bottom edge is full: tuck it in anywhere
                free = dict(a['cut'], left=False, right=False, bottom=False)
                spot = find_spot(occupied, m, free, gw, gh, mw, mh, m.sum(), rnd, first=False)
            if spot is None:
                break
            x, y = spot
            x0, y0, x1, y1 = max(0, x), max(0, y), min(gw, x + mw), min(gh, y + mh)
            occupied[y0:y1, x0:x1] |= m[y0 - y:y1 - y, x0 - x:x1 - x]
            placed.append(dict(img=img, x=x * GRID, y=y * GRID, bottom=y + mh))
        else:
            return placed
        density *= 0.92
    raise RuntimeError('could not pack ' + seed)


def find_spot(occupied, m, cut, gw, gh, mw, mh, own, rnd, first):
    """Nearest free position to the bottom centre; cut-off animals keep to their edge."""
    overhang = int(mh * 0.06)
    if cut['bottom']:
        ys = [gh - mh + overhang]
    elif first:
        ys = [gh - mh]
    else:
        ys = range(0, gh - mh + 1)
    xs = range(0, gw - mw + 1)
    cx, cy = gw / 2, gh
    candidates = sorted(((x, y) for y in ys for x in xs),
                        key=lambda p: ((p[0] + mw / 2 - cx) / gw) ** 2 * 0.3 + ((p[1] + mh - cy) / gh) ** 2
                        + rnd.uniform(0, 0.004))
    for x, y in candidates:
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(gw, x + mw), min(gh, y + mh)
        if x1 <= x0 or y1 <= y0:
            continue
        sub = m[y0 - y:y1 - y, x0 - x:x1 - x]
        if (occupied[y0:y1, x0:x1] & sub).sum() <= own * 0.1:
            return x, y
    return None


def compose(animals, W, H, seed, density):
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    placed = pack(animals, W, H, seed, density)
    for p in sorted(placed, key=lambda p: p['bottom']):  # lower ones in front
        paste_clipped(canvas, p['img'], p['x'], p['y'])
    return canvas


def paste_clipped(canvas, im, x, y):
    W, H = canvas.size
    left, top = max(0, -x), max(0, -y)
    right, bottom = min(im.width, W - x), min(im.height, H - y)
    if right > left and bottom > top:
        canvas.alpha_composite(im.crop((left, top, right, bottom)), (x + left, y + top))


def main():
    cut_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    groups = load_cutouts(cut_dir)
    only = sys.argv[3:]  # optional: group names to build
    # wide: computer screens; narrow: phones
    for variant, W, H in (('', 1800, 760), ('-schmal', 1000, 820)):
        for group, animals in groups.items():
            if not animals or (only and group not in only):
                continue
            img = compose(animals, W, H, seed=group + variant, density=0.62)
            bbox = img.getchannel('A').getbbox()  # trim empty paper around the group
            if bbox:
                img = img.crop((max(0, bbox[0] - 6), max(0, bbox[1] - 6), min(W, bbox[2] + 6), H))
            out = os.path.join(out_dir, group + variant + '.webp')
            img.save(out, 'WEBP', quality=82, method=6)
            print(f'{group + variant}: {len(animals)} animals, {img.size[0]}x{img.size[1]}, '
                  f'{os.path.getsize(out) // 1024} KB')


if __name__ == '__main__':
    main()

'''
Iterated Mobius transformations, after Anne M. Burns (2008),
"Iterated Mobius transformations", J. Math. and the Arts 2(4), 171-188.
Section numbers in the comments refer to that paper.

A Mobius map z -> (az + b)/(cz + d) is stored as a 2x2 numpy array, so
"do B, then A" is just the matrix product A @ B.

Run:  python burns_ifs.py     (writes PNGs into ./output)
'''

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import EllipseCollection


# ---------- building the maps (section 3) ----------

def tangent_r(n):
    '''Radius that makes n circles touch each other and the unit circle (3.2).'''
    return np.sin(np.pi / n) / (1 + np.sin(np.pi / n))


def unit_circle_map(abs_u=1.0, arg_u=0.0, arg_v=0.0):
    '''U(z) = (uz + v)/(conj(v)z + conj(u)), |u|^2 - |v|^2 = 1 (3.3).
    Sends the unit disk to itself, but pushes the inside around.'''
    if abs_u < 1:
        raise ValueError("abs_u must be at least 1")
    u = abs_u * np.exp(1j * arg_u)
    v = np.sqrt(abs_u**2 - 1) * np.exp(1j * arg_v)
    return np.array([[u, v], [v.conjugate(), u.conjugate()]])


def make_ifs(n, r=None, h=None, s=None, abs_u=1.0, arg_u=0.0, arg_v=0.0, steiner=False,
             centre_u=False):
    '''The seven-parameter system. Returns an array of maps, shape (count, 2, 2).

    n        circles around the edge
    r, h     their radius and distance from the origin (default: tangent)
    s        radius of the centre circle (default: tangent, 0 = no centre circle)
    steiner  False: S_k = T_k U (3.4)     True: B_k = U T_k (6.1)
    centre_u apply U to the centre circle's map too. Section 3.4 says to, but
             the printed Figures 7 and 8 only match when it is left out.
    '''
    r = tangent_r(n) if r is None else r
    h = 1 - r if h is None else h
    s = 1 - 2 * r if s is None else s

    # T_k: shrink by r, slide out by h, rotate by k/n of a turn
    turns = np.exp(2j * np.pi * np.arange(n) / n)
    T = [np.array([[w * r, w * h], [0, 1]]) for w in turns]
    if s > 0:
        T.append(np.array([[s, 0], [0, 1]], dtype=complex))
    T = np.array(T)

    U = unit_circle_map(abs_u, arg_u, arg_v)
    if steiner:
        return U @ T
    S = T @ U
    if s > 0 and not centre_u:
        S[-1] = T[-1]
    return S


# ---------- the two ways to iterate (section 2) ----------

def iterate(maps, depth):
    '''Deterministic method: list of stages, stage k holds every k-fold product.
    Stage k has len(maps)**k matrices, so keep depth small.'''
    stages = [maps]
    for _ in range(depth - 1):
        # every map times every word so far
        stages.append((maps[:, None] @ stages[-1][None]).reshape(-1, 2, 2))
    return stages


def circles(M):
    '''Centre and radius of the image of the unit circle under each matrix.'''
    a, b, c, d = M[..., 0, 0], M[..., 0, 1], M[..., 1, 0], M[..., 1, 1]
    size = abs(d)**2 - abs(c)**2
    centre = (b * d.conj() - a * c.conj()) / size
    radius = abs(a * d - b * c) / abs(size)
    return centre, radius


def random_points(maps, walkers=20_000, steps=200, skip=20, seed=0):
    '''Random method: many points each hop to a randomly chosen map's image.'''
    rng = np.random.default_rng(seed)
    z = np.zeros(walkers, dtype=complex)
    out = []
    for i in range(steps + skip):
        m = maps[rng.integers(len(maps), size=walkers)]
        z = (m[:, 0, 0] * z + m[:, 0, 1]) / (m[:, 1, 0] * z + m[:, 1, 1])
        if i >= skip:           # the first few have not reached the limit set yet
            out.append(z)
    return np.concatenate(out)


# ---------- drawing ----------

def draw_outlines(ax, M, lw=0.4, color="black"):
    c, r = circles(M)
    ax.add_collection(EllipseCollection(
        2 * r, 2 * r, np.zeros(len(r)), units="xy", facecolors="none",
        edgecolors=color, linewidths=lw,
        offsets=np.column_stack((c.real, c.imag)), transOffset=ax.transData))


def draw_limit_set(ax, maps, size=900, lim=1.02, **kw):
    z = random_points(maps, **kw)
    hits, _, _ = np.histogram2d(z.imag, z.real, bins=size, range=[[-lim, lim]] * 2)
    ax.imshow(hits > 0, cmap="binary", origin="lower", extent=[-lim, lim, -lim, lim])


def frame(ax, title="", lim=1.02):
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)


def render_disks(stages, palette, background, size=1200, lim=1.05, alpha=1.0):
    '''Filled disks shaded from centre to edge (5.1), see-through if alpha < 1 (5.2).

    palette: one (centre colour, edge colour) pair per stage, RGB from 0 to 1.
    Returns a (size, size, 3) image.'''
    img = np.ones((size, size, 3)) * np.array(background, dtype=float)
    px = size / (2 * lim)                       # pixels per unit
    for M, (inner, outer) in zip(stages, palette):
        inner, outer = np.array(inner), np.array(outer)
        c, r = circles(M)
        for j in np.argsort(-r):                # big ones first
            R = r[j] * px
            if R < 0.3:
                continue
            x, y = (c[j].real + lim) * px, (lim - c[j].imag) * px
            x0, x1 = max(int(x - R - 1), 0), min(int(x + R + 2), size)
            y0, y1 = max(int(y - R - 1), 0), min(int(y + R + 2), size)
            if x0 >= x1 or y0 >= y1:
                continue
            yy, xx = np.ogrid[y0:y1, x0:x1]
            dist = np.hypot(xx + 0.5 - x, yy + 0.5 - y)
            cover = (np.clip(R - dist + 0.5, 0, 1) * alpha)[..., None]   # smooth edge
            t = np.clip(dist / R, 0, 1)[..., None]
            patch = img[y0:y1, x0:x1]
            patch += cover * (inner * (1 - t) + outer * t - patch)
    return np.clip(img, 0, 1)


# ---------- what to make ----------

def paper_check(path):
    '''Redraw some of the paper's black-and-white figures to compare by eye.

    Titles marked * use a different angle from the printed caption, because the
    caption's angle does not reproduce the printed picture.'''
    pi = np.pi
    fig, axes = plt.subplots(3, 4, figsize=(13, 10.5))
    ax = axes.ravel()

    for i in range(3):
        for M in iterate(make_ifs(5), i + 1):
            draw_outlines(ax[i], M)
        draw_outlines(ax[i], np.eye(2, dtype=complex)[None])
        frame(ax[i], f"Fig 4, stage {i + 1}")

    draw_outlines(ax[3], make_ifs(12, abs_u=1.1, steiner=True), lw=0.8)
    draw_outlines(ax[3], np.eye(2, dtype=complex)[None], lw=0.8)
    frame(ax[3], "Fig 17(a), Steiner circles (mirrored)")

    six = dict(n=6, r=0.5, h=0.5, s=0)
    limit_sets = [
        ("Fig 6(c)*  arg u = 2pi/5", make_ifs(**six, abs_u=1.2, arg_u=2 * pi / 5)),
        ("Fig 6(d)", make_ifs(**six, abs_u=1.32, arg_v=3 * pi / 10)),
        ("Fig 6(f)*  arg v = 7pi/5", make_ifs(**six, abs_u=1.3, arg_v=7 * pi / 5)),
        ("Fig 7(b)", make_ifs(5, abs_u=1.01)),
        ("Fig 7(c)*  arg v = 3pi/10", make_ifs(5, abs_u=1.1, arg_v=3 * pi / 10)),
        ("Fig 8(b)", make_ifs(9, s=1 - tangent_r(9), abs_u=1.1)),
        ("Fig 8(c)", make_ifs(9, s=1 - tangent_r(9), abs_u=1.1, arg_u=pi)),
    ]
    for a, (name, maps) in zip(ax[4:], limit_sets):
        draw_limit_set(a, maps)
        frame(a, name)

    draw_outlines(ax[11], iterate(make_ifs(12, r=0.5, h=0.51, s=0.42, abs_u=1.432), 3)[-1], lw=0.15)
    frame(ax[11], "Fig 10(a) settings (does not match yet)", lim=1.06)

    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def colour_pieces(folder):
    '''Two pieces of our own. Change the numbers and colours and rerun.'''
    # shaded beads, solid
    maps = make_ifs(7, r=0.2, h=0.78, s=0.5, abs_u=1.06, arg_u=np.pi / 7)
    palette = [((0.16, 0.30, 0.42), (0.05, 0.08, 0.16)),
               ((0.35, 0.75, 0.72), (0.05, 0.22, 0.32)),
               ((1.00, 0.72, 0.55), (0.60, 0.18, 0.28)),
               ((1.00, 0.97, 0.85), (0.85, 0.50, 0.35))]
    plt.imsave(folder / "beads.png", render_disks(iterate(maps, 4), palette, (0.03, 0.04, 0.09)))

    # overlapping see-through disks
    maps = make_ifs(8, r=0.42, h=0.55, s=0.3, abs_u=1.12, arg_v=np.pi / 3)
    palette = [((0.10, 0.35, 0.60), (0.10, 0.20, 0.45)),
               ((0.55, 0.25, 0.65), (0.25, 0.45, 0.75)),
               ((1.00, 0.85, 0.60), (0.90, 0.40, 0.50))]
    plt.imsave(folder / "glass.png",
               render_disks(iterate(maps, 3), palette, (0.97, 0.95, 0.91), alpha=0.3))


if __name__ == "__main__":
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    paper_check(out / "paper_check.png")
    colour_pieces(out)
    print("saved to", out)

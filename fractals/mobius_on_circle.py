'''
mobius_on_circle: the image of a circle under a Mobius map, from the
pseudocode in Indra's Pearls. Uses mobius_on_point from box 8.
'''

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from dataclasses import dataclass

inf = float("inf")
tiny = 1e-12 # anything smaller counts as 0, to allow for rounding


@dataclass
class Matrix:
    a: complex
    b: complex
    c: complex
    d: complex

@dataclass
class Circle:
    cen: complex
    rad: float


# same as box 8
def mobius_on_point(T, z):
    if z == inf:
        return T.a / T.c if abs(T.c) > 0 else inf
    den = T.c * z + T.d
    if abs(den) < tiny: # z is the pole, so it goes to infinity
        return inf
    return (T.a * z + T.b) / den


def mobius_on_circle(T, C):
    # step 1: z is the point that lands on the new centre. It is the mirror
    # image, across C, of the point -d/c that T sends to infinity.
    if abs(T.c) < tiny:
        z = C.cen # T only scales, rotates and shifts, so centre goes to centre
    else:
        gap = T.d / T.c + C.cen # from the pole -d/c to the centre
        if abs(gap) < tiny:
            z = inf # the pole is the centre, and its mirror image is infinity
        else:
            z = C.cen - C.rad**2 / np.conj(gap)

    # step 2: the new centre
    Q = mobius_on_point(T, z)
    if Q == inf:
        return Circle(inf, inf) # C goes through the pole, so its image is a line

    # step 3: cen + rad is on C, so its image is on the new circle
    s = abs(Q - mobius_on_point(T, C.cen + C.rad))
    return Circle(Q, s)


'''
Demo: touching circles, one inside each hexagon from box 3, and their images
'''
def draw(ax, circles, title, lim):
    for i, C in enumerate(circles):
        color = "red" if i == 0 else "blue"
        ax.add_patch(mpatches.Circle((C.cen.real, C.cen.imag), C.rad,
                                     facecolor="none", edgecolor=color, linewidth=0.8))
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.set_title(title)


if __name__ == "__main__":
    N = 12
    centers = [3*k + (1.5 + 1.5*np.sqrt(3)*1j)*l
               for k in range(-N, N+1) for l in range(-N, N+1)]
    centers.sort(key=abs) # puts the circle at the origin first
    before = [Circle(c, 1.5) for c in centers]

    T = Matrix(0, 1, 1, 0) # z -> 1/z
    after = [mobius_on_circle(T, C) for C in before]

    fig, ax = plt.subplots(1, 2, figsize=(13, 6.5))
    draw(ax[0], before, "circles C", 10)
    draw(ax[1], after, "T(C) for T(z) = 1/z", 0.72)
    fig.tight_layout()
    plt.show()

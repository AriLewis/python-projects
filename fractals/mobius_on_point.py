'''
Box 8: mobius_on_point using the previously set up hexagonal grid from box 3 in the complex plane
'''

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from dataclasses import dataclass

inf = float("inf")


'''
Setting up the matrix, mapping the transformatin
'''
@dataclass
class Matrix:
    a: complex
    b: complex
    c: complex
    d: complex

def mobius_on_point(T,z):
    if z == inf:
        return T.a / T.c if abs(T.c) > 0 else inf
    den = T.c * z + T.d
    if abs(den) < 1e-12: # z is the pole, so it goes to infinity
        return inf
    return (T.a * z + T.b) / den

#mapping z to A(B(z))
def compose(A,B):
    return Matrix(
        A.a*B.a + A.b*B.c, # a, b, c, d
        A.a*B.b + A.b*B.d,
        A.c*B.a + A.d*B.c,
        A.c*B.b + A.d*B.d)

def key(T):
    # scaling a matrix doesn't change its map, so divide by d (or by c when d = 0)
    s = T.d if abs(T.d) > 1e-12 else T.c
    a, b, c, d = T.a/s, T.b/s, T.c/s, T.d/s
    return tuple(round(x, 5) + 0.0 for z in (a, b, c, d) for x in (z.real, z.imag))


'''
setting up the origin point, generators, and bounds
'''

sqr3 = np.sqrt(3)
rot = np.exp(1j * np.pi / 3)

seed = np.array([0.3+0.2j, 1.2+0.2j, 1.2+0.6j, 0.7+0.6j, 0.7+1.2j, 0.3+1.2j])
seed_center = seed.mean()

# In the book, it uses T and R as variabes for transformations. 
R = Matrix(rot, 0, 0, 1) # z -> w z
Rinv = Matrix(1/rot, 0, 0, 1)
T = Matrix(1, 3, 0, 1) # z -> z+3
Tinv = Matrix(1, -3, 0, 1)
gens = [R, Rinv, T, Tinv]

W = 10 # half width visable window
M = 4 #leeway on the graph

identity = Matrix(1, 0, 0, 1)
found = {key(identity): identity}
queue = [identity]

# iterating the matrix over symmetric grid
while queue:
    g = queue.pop(0)
    for h in gens:
        new = compose(h,g)
        k = key(new)
        if k in found:
            continue
        c = mobius_on_point(new, seed_center)
        if abs(c.real) > W + M or abs(c.imag) > W + M:
            continue 
        found[k] = new
        queue.append(new)

print("symmetries found:", len(found))

fig, ax = plt.subplots(figsize=(8,8))

# box 3 hexagonal grid
vertex = np.array([[1.5, 0.0, -1.5, -1.5, 0.0, 1.5],
     [sqr3/2, sqr3, sqr3/2, -sqr3/2, -sqr3, -sqr3/2]])
    
gen = np.array([[3.0, 1.5],
        [0.0, 1.5 * sqr3]]) # columns of a 2x2 matrix
N = 12
for k_ in range(-N, N+1):
    for l_ in range(-N, N+1):
        cen = gen @ np.array([k_, l_]) # center
        if abs(cen[0]) > W + 2 or abs(cen[1]) > W + 2:
            continue
        verts = (vertex + cen[:, None]).T
        ax.add_patch(mpatches.Polygon(verts, closed = True, facecolor = "none", edgecolor ="black"))
    
for g in found.values():
    pts = np.array([mobius_on_point(g,z) for z in seed])
    verts = np.column_stack((pts.real, pts.imag))
    color = "red" if g is identity else "blue"
    ax.add_patch(mpatches.Polygon(verts, closed= True, facecolor = color, edgecolor ="gray", alpha = 0.8))


ax.set_xlim(-W, W)
ax.set_ylim(-W, W)
ax.set_aspect("equal")
ax.set_title("Image under symm group")
plt.show()



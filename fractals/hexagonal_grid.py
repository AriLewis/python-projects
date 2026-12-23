'''
Box 3: Drawing a hexagonal grid
'''

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as mpatches



sqr3 = np.sqrt(3)
# 2x6 matrix
vertex = np.array([[1.5, 0.0, -1.5, -1.5, 0.0, 1.5],
     [sqr3/2, sqr3, sqr3/2, -sqr3/2, -sqr3, -sqr3/2]])
    
gen = np.array([[3.0, 1.5],
        [0.0, 1.5 * sqr3]]) # columns of a 2x2 matrix

W = 10 #half width of visible window
N = 12 # search range for (k, l), larger than needed.

fig, ax = plt.subplots(figsize = (8,8))

for k in range(-N, N+1):
    for l in range(-N, N+1):
        cen = gen @ np.array([k, l]) # center
        if abs(cen[0]) > W + 2 or abs(cen[1]) > W + 2:
            continue
        verts = (vertex + cen[:, None]).T
        color = "red" if (k, l) == (0, 0) else "lightyellow"
        ax.add_patch(mpatches.Polygon(verts, closed = True, facecolor = color, edgecolor ="black"))

ax.set_xlim(-W, W)
ax.set_ylim(-W, W)
ax.set_aspect("equal")
ax.set_title("hexagonal grid")
plt.show()


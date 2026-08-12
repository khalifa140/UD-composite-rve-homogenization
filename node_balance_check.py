"""
Node-pairing pre-flight verification for periodic boundary conditions.
Implements Algorithm 2 from the manuscript.

Checks that opposite faces of the RVE mesh contain matching node
positions, which is required before EasyPBC can apply periodic
constraint equations.

Note: This function requires an active Abaqus/CAE session with a
meshed model and instance.

Dependencies: abaqus, abaqusConstants (Abaqus Python environment)
"""
from abaqus import *
from abaqusConstants import *

def check_node_balance(model_name, inst_name, meshsens):
    node_seq = mdb.models[model_name].rootAssembly.instances[inst_name].nodes
    coords = []
    for n in node_seq:
        coords.append((n.label,
                       n.coordinates[0],
                       n.coordinates[1],
                       n.coordinates[2]))
    if not coords:
        return False

    Xmax = max(c[1] for c in coords)
    Xmin = min(c[1] for c in coords)
    Ymax = max(c[2] for c in coords)
    Ymin = min(c[2] for c in coords)
    Zmax = max(c[3] for c in coords)
    Zmin = min(c[3] for c in coords)
    ms   = meshsens

    def on_face(c, axis, val, others):
        coord_val = c[axis + 1]
        if abs(coord_val - val) > ms:
            return False
        for ax, lo, hi in others:
            v = c[ax + 1]
            if abs(v - lo) <= ms or abs(v - hi) <= ms:
                return False
        return True

    fronts = [c for c in coords if on_face(c, 0, Xmax,
              [(1, Ymin, Ymax), (2, Zmin, Zmax)])]
    backs  = [c for c in coords if on_face(c, 0, Xmin,
              [(1, Ymin, Ymax), (2, Zmin, Zmax)])]
    tops   = [c for c in coords if on_face(c, 1, Ymax,
              [(0, Xmin, Xmax), (2, Zmin, Zmax)])]
    bots   = [c for c in coords if on_face(c, 1, Ymin,
              [(0, Xmin, Xmax), (2, Zmin, Zmax)])]
    lefts  = [c for c in coords if on_face(c, 2, Zmax,
              [(0, Xmin, Xmax), (1, Ymin, Ymax)])]
    rights = [c for c in coords if on_face(c, 2, Zmin,
              [(0, Xmin, Xmax), (1, Ymin, Ymax)])]

    df = abs(len(fronts) - len(backs))
    dt = abs(len(tops)   - len(bots))
    dl = abs(len(lefts)  - len(rights))

    print('  fronts=%-5d backs=%-5d diff=%d' % (len(fronts),len(backs),df))
    print('  tops=%-5d   bots=%-5d  diff=%d' % (len(tops),len(bots),dt))
    print('  lefts=%-5d  rights=%-5d diff=%d' % (len(lefts),len(rights),dl))

    if df != 0 or dt != 0 or dl != 0:
        print('  NOT BALANCED (count mismatch)')
        return False

    def verify_pairing(face_a, face_b, ax1, ax2, label):
        unmatched = 0
        for na in face_a:
            found = False
            v1 = na[ax1 + 1]
            v2 = na[ax2 + 1]
            for nb in face_b:
                if (abs(nb[ax1 + 1] - v1) <= ms and
                    abs(nb[ax2 + 1] - v2) <= ms):
                    found = True
                    break
            if not found:
                unmatched += 1
        if unmatched > 0:
            print('  PAIRING FAIL %s: %d unmatched nodes'
                  % (label, unmatched))
        return unmatched == 0

    pair_fb = verify_pairing(fronts, backs,  1, 2, 'front-back')
    pair_tb = verify_pairing(tops,   bots,   0, 2, 'top-bot')
    pair_lr = verify_pairing(lefts,  rights, 0, 1, 'left-right')

    balanced = pair_fb and pair_tb and pair_lr
    if balanced:
        print('  BALANCED + PAIRED OK')
    else:
        print('  NOT BALANCED (pairing failed)')
    return balanced
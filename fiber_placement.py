"""
Hexagonal-seeded Monte Carlo fiber placement algorithm.
Implements Algorithm 1 from the manuscript.

Usage:
    interior, all_circles = place_fibers_mc(
        target_vf=0.55, L=50.0, r=3.0, seed_val=42, min_gap=0.25)

Dependencies: Python standard library only (random, math)
"""
import random
import math

MC_STEPS = 100000  # Number of Monte Carlo perturbation steps

def periodic_dist_sq(ax, ay, bx, by, L):
    dx = abs(ax - bx)
    dy = abs(ay - by)
    if dx > L * 0.5: dx = L - dx
    if dy > L * 0.5: dy = L - dy
    return dx * dx + dy * dy

def place_fibers_mc(target_vf, L, r, seed_val, min_gap=0.25):
    random.seed(seed_val)
    fiber_area = math.pi * r * r
    n_needed = int(round(target_vf * L * L / fiber_area))
    spacing = 2.0 * r + min_gap
    row_h = spacing * math.sqrt(3.0) / 2.0
    cands = []
    for j in range(int(L / row_h) + 3):
        for i in range(int(L / spacing) + 3):
            x = i * spacing + (j % 2) * spacing * 0.5
            y = j * row_h
            cands.append((x % L, y % L))
    interior = []
    for cx, cy in cands:
        ok = True
        for px, py in interior:
            dx = abs(cx - px); dy = abs(cy - py)
            if dx > L / 2.0: dx = L - dx
            if dy > L / 2.0: dy = L - dy
            if math.hypot(dx, dy) < spacing - 0.05:
                ok = False; break
        if ok: interior.append((cx, cy))
        if len(interior) >= n_needed: break
    min_dist_sq = (2.0 * r + min_gap) ** 2
    for _ in range(MC_STEPS):
        idx = random.randint(0, len(interior) - 1)
        cx, cy = interior[idx]
        nx = (cx + random.uniform(-0.6, 0.6)) % L
        ny = (cy + random.uniform(-0.6, 0.6)) % L
        ok = True
        for i, (px, py) in enumerate(interior):
            if i == idx: continue
            dx = abs(nx - px); dy = abs(ny - py)
            if dx > L / 2.0: dx = L - dx
            if dy > L / 2.0: dy = L - dy
            if (dx * dx + dy * dy) < min_dist_sq:
                ok = False; break
        if ok: interior[idx] = (nx, ny)

    achieved_vf = len(interior) * fiber_area / (L * L)
    print('    Placed: %d/%d fibers, Vf=%.4f (target=%.4f)'
          % (len(interior), n_needed, achieved_vf, target_vf))

    all_circles = list(interior)
    for cx, cy in interior:
        cl = (cx - r) < 0; cr = (cx + r) > L
        cb = (cy - r) < 0; ct = (cy + r) > L
        if cl: all_circles.append((cx + L, cy))
        if cr: all_circles.append((cx - L, cy))
        if cb: all_circles.append((cx, cy + L))
        if ct: all_circles.append((cx, cy - L))
        if cl and cb: all_circles.append((cx + L, cy + L))
        if cl and ct: all_circles.append((cx + L, cy - L))
        if cr and cb: all_circles.append((cx - L, cy + L))
        if cr and ct: all_circles.append((cx - L, cy - L))
    return interior, all_circles
"""Local DynaMesh: prepare a closed slab of the masked area for ZBrush.

DynaMesh always remeshes a whole SubTool and needs a closed volume, so it
cannot work on the masked area alone. This step cuts the masked faces plus a
margin of rings out of the source, gives that open piece a back side (an
inward copy) and side walls, and writes the closed slab as an OBJ. ZBrush
imports the slab into the working duplicate and DynaMeshes it; the front
side of that result is the DynaMesh surface of the masked area. Phase 1 of
mode 5 keeps the part of it that lies on the masked surface and joins it to
the mask border with a transition band (core_patch), exactly as the regular
layout does with ZRemesher's block.

First report line, read by the ZScript:
    LQR_STATUS:SLAB RRRRR QQQQQQQQ
RRRRR is the suggested DynaMesh resolution and QQQQQQQQ the number of
DynaMesh quads the slab should come back with at the wanted density. The
ZScript corrects the resolution once from the face count it actually gets.
"""
import math
import os
from pathlib import Path
import shutil

import numpy as np

import lqr_validate as validation

# Slab thickness and the margin around the mask, in DynaMesh edge lengths.
THICKNESS = 3.0
MARGIN = 4.0
MAX_RINGS = 40
MIN_RESOLUTION = 16
MAX_RESOLUTION = 4096
MAX_SLAB_QUADS = 4000000


def job_prefix(prefix, mode):
    """The follow-up job of a prepare job: next serial number, given mode."""
    pieces = prefix.split("_")
    if len(pieces) != 7:
        raise ValueError("Unexpected job filename prefix")
    pieces[2] = str(int(float(pieces[2])) + 1)
    pieces[4] = str(mode)
    return "_".join(pieces)


def _face_areas(v, f, counts):
    """Area of every face (fan triangulation, exact for planar polygons)."""
    area = np.zeros(len(f))
    for k in np.unique(counts):
        rows = np.nonzero(counts == k)[0]
        sub = f[rows, :k]
        a = v[sub[:, 0]]
        for j in range(1, k - 1):
            area[rows] += 0.5 * np.linalg.norm(np.cross(v[sub[:, j]] - a, v[sub[:, j + 1]] - a), axis=1)
    return area


def _directed_edges(f, counts):
    out = []
    for k in np.unique(counts):
        rows = np.nonzero(counts == k)[0]
        sub = f[rows, :k]
        out.append(np.stack([sub, np.roll(sub, -1, axis=1)], axis=2).reshape(-1, 2))
    return np.concatenate(out) if out else np.zeros((0, 2), dtype=np.int64)


def _open_edges(f, counts):
    """Directed edges whose reverse is not in the face set (the piece border)."""
    edges = _directed_edges(f, counts)
    key = np.minimum(edges[:, 0], edges[:, 1]) * (int(edges.max()) + 1 if len(edges) else 1) \
        + np.maximum(edges[:, 0], edges[:, 1])
    _, inverse, count = np.unique(key, return_inverse=True, return_counts=True)
    return edges[count[inverse] == 1]


def _vertex_normals(v, f, counts, used):
    normal = np.zeros_like(v)
    for k in np.unique(counts):
        rows = np.nonzero(counts == k)[0]
        sub = f[rows, :k]
        a = v[sub[:, 0]]
        for j in range(1, k - 1):
            # Cross product length is twice the area: area-weighted normals.
            n = np.cross(v[sub[:, j]] - a, v[sub[:, j + 1]] - a)
            for c in (0, j, j + 1):
                np.add.at(normal, sub[:, c], n)
    length = np.linalg.norm(normal[used], axis=1)
    if (length <= 0).any():
        raise ValueError("The masked area has vertices without a usable normal")
    normal[used] /= length[:, None]
    return normal


def edge_length(big, selected, outside_band, target_faces):
    """DynaMesh edge length: the target, or the density around the mask."""
    sel_area = float(_face_areas(big.v, big.f[selected], big.counts[selected]).sum())
    if sel_area <= 0:
        raise ValueError("The masked surface must have nonzero area")
    if target_faces:
        return math.sqrt(sel_area / target_faces), sel_area
    rows = outside_band if len(outside_band) else selected
    area = float(_face_areas(big.v, big.f[rows], big.counts[rows]).sum())
    # A triangle counts as half a quad, as in the face recommendation.
    quads = float(np.where(big.counts[rows] == 3, 0.5, 1.0).sum())
    if area <= 0 or quads <= 0:
        raise ValueError("The area around the mask has no usable faces")
    return math.sqrt(area / quads), sel_area


def build_slab(big, piece, h):
    """Closed slab of the piece faces: front, inward back copy, side walls."""
    f, counts = big.f[piece], big.counts[piece]
    used = np.unique(f)
    used = used[used >= 0]
    normal = _vertex_normals(big.v, f, counts, used)
    local = np.full(len(big.v), -1, dtype=np.int64)
    local[used] = np.arange(len(used))
    front = big.v[used]
    back = front - THICKNESS * h * normal[used]
    n = len(used)
    lines = ["# LocalQuadRetopo DynaMesh slab"]
    lines += ["v %.9g %.9g %.9g" % tuple(p) for p in front]
    lines += ["v %.9g %.9g %.9g" % tuple(p) for p in back]
    faces = []
    for row, k in zip(f, counts):
        ids = local[row[:k]] + 1
        faces.append("f " + " ".join(map(str, ids)))
        faces.append("f " + " ".join(map(str, (ids + n)[::-1])))
    border = _open_edges(f, counts)
    for a, b in border:
        a, b = int(local[a]) + 1, int(local[b]) + 1
        faces.append(f"f {b} {a} {a + n} {b + n}")
    lines += faces
    points = np.vstack([front, back])
    tri_area = float(_face_areas(big.v, f, counts).sum())
    wall = float(sum(np.linalg.norm(big.v[a] - big.v[b]) for a, b in border)) * THICKNESS * h
    return "\n".join(lines) + "\n", points, 2.0 * tri_area + wall, len(border)


def prepare(args, mod):
    """Mode 4: AFTER holds the masked faces, BEFORE the whole SubTool."""
    import lqr_local

    big = lqr_local.BigObj(mod.BEFORE)
    if big.has_extras:
        raise ValueError("This build supports geometry, OBJ groups and polypaint only "
                         "(the SubTool has UVs, normals or materials)")
    sv, sf, _ = validation.parse_obj(mod.AFTER)
    if not sf:
        raise ValueError("The mask does not cover any face of this mesh")
    selected = lqr_local.find_selection(big, sv, sf)
    share = len(selected) / max(len(big.f), 1)
    if share > args.ratio or len(selected) >= len(big.f):
        raise ValueError(f"Selection covers {share:.1%}; exceeds the locality limit")
    sel_verts = np.unique(big.f[selected])
    sel_verts = sel_verts[sel_verts >= 0]
    band_verts = lqr_local.grow(big, selected, lqr_local.RINGS)
    is_selected = np.zeros(len(big.f), dtype=bool)
    is_selected[selected] = True
    band = np.nonzero(lqr_local.touching(big.f, band_verts) & ~is_selected)[0]
    target = None if args.target_k < 0.0995 else max(1, round(1000 * args.target_k))
    h, sel_area = edge_length(big, selected, band, target)

    # Grow the margin until it is MARGIN edge lengths wide (in source rings).
    border = _open_edges(big.f[selected], big.counts[selected])
    if len(border):
        ring = float(np.median(np.linalg.norm(big.v[border[:, 0]] - big.v[border[:, 1]], axis=1)))
    else:
        ring = h
    rings = int(min(MAX_RINGS, max(3, math.ceil(MARGIN * h / max(ring, 1e-12)))))
    piece_verts = lqr_local.grow(big, selected, rings)
    piece = np.nonzero(lqr_local.touching(big.f, piece_verts))[0]
    if len(piece) >= len(big.f):
        # The margin reached the whole SubTool: the slab is the whole mesh.
        piece = np.arange(len(big.f))

    text, points, slab_area, walls = build_slab(big, piece, h)
    extent = float((points.max(axis=0) - points.min(axis=0)).max())
    resolution = int(min(MAX_RESOLUTION, max(MIN_RESOLUTION, round(extent / h))))
    quads = int(round(slab_area / (h * h)))
    if quads > MAX_SLAB_QUADS:
        raise ValueError(f"The DynaMesh slab would need about {quads} faces; make the mask smaller "
                         "or lower the face density, then run again")

    slab = mod.artifact("slab.obj")
    mod.publish_bytes(slab, text.encode("ascii"))
    # Hand the source and the selection to the follow-up job (mode 5), whose
    # own after.obj will be ZBrush's DynaMesh of the slab.
    follow = job_prefix(mod.PREFIX, 5)
    os.replace(mod.BEFORE, follow + "before.obj")
    shutil.copyfile(mod.AFTER, follow + "selection.obj")
    mod.publish(mod.REPORT,
                f"LQR_STATUS:SLAB {resolution:05d} {min(quads, 99999999):08d}\n"
                f"LocalQuadRetopo DynaMesh slab\n"
                f"Masked faces: {len(selected)}; slab faces: {len(piece)} front, {walls} wall quads; "
                f"margin rings: {rings}\n"
                f"Target edge length: {h:.6g}; masked area: {sel_area:.6g}; slab extent: {extent:.6g}\n"
                f"Follow-up job: {follow}\n")

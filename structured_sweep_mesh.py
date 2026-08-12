"""
Structured sweep meshing with Z-edge count locking for PBC compatibility.
Implements the meshing strategy described in Section 4.5 of the manuscript,
including Listing 1 (Z-edge seeding by count, not by size).

Note: This function requires an active Abaqus/CAE session with a
composite part containing fiber and matrix cells.

Dependencies: abaqus, abaqusConstants, regionToolset, mesh
"""
from abaqus import *
from abaqusConstants import *
import regionToolset
import mesh

def robust_mesh_pbc(part, rve_size, depth, mesh_size=None):
    if mesh_size is None:
        mesh_size = MESH_SIZE

    for es in [0.05, 0.02, 0.01]:
        try: part.removePrecisionEdges(edgeSize=es)
        except: pass

    try:
        part.setMeshControls(
            regions=part.cells,
            technique=SWEEP,
            algorithm=MEDIAL_AXIS,
            elemShape=WEDGE)
        part.setElementType(
            regions=regionToolset.Region(cells=part.cells),
            elemTypes=(mesh.ElemType(
                elemCode=C3D6, elemLibrary=STANDARD),))

        n_z = max(3, int(round(depth / mesh_size)))
        print('    Z-layers: %d  mesh_size: %.4f' % (n_z, mesh_size))

        z_edge_points = []
        for edge in part.edges:
            verts = edge.getVertices()
            if len(verts) >= 2:
                c0 = part.vertices[verts[0]].pointOn[0]
                c1 = part.vertices[verts[-1]].pointOn[0]
                dz = abs(c1[2] - c0[2])
                dx = abs(c1[0] - c0[0])
                dy = abs(c1[1] - c0[1])
                if dz > depth * 0.8 and dx < 1e-6 and dy < 1e-6:
                    mid = ((c0[0] + c1[0]) / 2.0,
                           (c0[1] + c1[1]) / 2.0,
                           (c0[2] + c1[2]) / 2.0)
                    z_edge_points.append(mid)

        if z_edge_points:
            z_args = [((p[0], p[1], p[2]),) for p in z_edge_points]
            z_edges = part.edges.findAt(*z_args)
            part.seedEdgeByNumber(
                edges=z_edges, number=n_z, constraint=FIXED)
            print('    Seeded %d Z-edges x %d'
                  % (len(z_edge_points), n_z))

        tol_face = 1e-4
        boundary_edge_labels = set()
        for face in part.faces:
            pt = face.pointOn[0]
            on_xy_boundary = (
                abs(pt[0] - 0.0)      < tol_face or
                abs(pt[0] - rve_size) < tol_face or
                abs(pt[1] - 0.0)      < tol_face or
                abs(pt[1] - rve_size) < tol_face
            )
            if on_xy_boundary:
                for edge_idx in face.getEdges():
                    boundary_edge_labels.add(edge_idx)

        print('    XY boundary face edges: %d'
              % len(boundary_edge_labels))

        if boundary_edge_labels:
            bnd_edge_pts = []
            for edge in part.edges:
                if edge.index in boundary_edge_labels:
                    pt = edge.pointOn[0]
                    bnd_edge_pts.append((pt[0], pt[1], pt[2]))
            if bnd_edge_pts:
                try:
                    bnd_args = [((p[0], p[1], p[2]),)
                                for p in bnd_edge_pts]
                    bnd_edges = part.edges.findAt(*bnd_args)
                    part.seedEdgeBySize(
                        edges=bnd_edges,
                        size=mesh_size,
                        deviationFactor=0.1,
                        constraint=FINER)
                    print('    Seeded %d XY boundary edges at %.4f'
                          % (len(bnd_edge_pts), mesh_size))
                except Exception as e:
                    print('    XY boundary edge seed failed: %s'
                          % str(e))

        all_edge_mids = []
        for edge in part.edges:
            pt = edge.pointOn[0]
            all_edge_mids.append((pt[0], pt[1], pt[2]))

        if all_edge_mids:
            try:
                all_args = [((p[0], p[1], p[2]),)
                            for p in all_edge_mids]
                all_edges = part.edges.findAt(*all_args)
                part.seedEdgeBySize(
                    edges=all_edges,
                    size=mesh_size,
                    deviationFactor=0.1,
                    constraint=FINER)
                print('    Seeded ALL %d edges at %.4f'
                      % (len(all_edge_mids), mesh_size))
            except Exception as e:
                print('    !! All-edge seeding: %s' % str(e))

        part.seedPart(
            size=mesh_size,
            deviationFactor=0.1,
            minSizeFactor=0.1)
        part.generateMesh()
        print('    Meshed (SWEEP C3D6): %d elem'
              % len(part.elements))
        return True

    except Exception as e:
        print('    !! Sweep mesh failed: %s' % str(e))
        return False
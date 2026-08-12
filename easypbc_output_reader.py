"""
EasyPBC output reader with axis remapping from Abaqus convention
to composite convention.
Implements Listing 3 from the manuscript.

The EasyPBC plugin reports properties using Abaqus global axis labels.
Because the composite fiber direction is aligned with the global Z axis,
the EasyPBC outputs must be remapped:
    EasyPBC E33 -> Composite E11 (longitudinal)
    EasyPBC E11 -> Composite E22 (transverse)
    EasyPBC E22 -> Composite E33 (transverse)
    (similar remapping for G and v)

Dependencies: os (standard library)
"""
import os

def read_easypbc_output(model_name):
    fname = os.path.join(OUTPUT_DIR,
                         model_name + '_elastic_properties(easycopy).txt')
    if not os.path.exists(fname):
        return None
    try:
        with open(fname, 'r') as f:
            v = [l.strip() for l in f if l.strip()]
        if len(v) < 10:
            return None
        _f = lambda x: 0.0 if x == 'N/A' else float(x)
        E11_mdl = _f(v[0]); E22_mdl = _f(v[1]); E33_mdl = _f(v[2])
        G12_mdl = _f(v[3]); G13_mdl = _f(v[4]); G23_mdl = _f(v[5])
        v12_mdl = _f(v[6]); v13_mdl = _f(v[7]); v23_mdl = _f(v[9])
        E1  = E33_mdl; E2  = E11_mdl; E3  = E22_mdl
        G12 = G13_mdl; G13 = G23_mdl; G23 = G12_mdl
        v12 = v13_mdl * (E33_mdl / E11_mdl) if E2 > 0 else 0.0
        v13 = v23_mdl * (E33_mdl / E22_mdl) if E3 > 0 else 0.0
        v23 = v12_mdl
        return {
            'E1': E1, 'E2': E2, 'E3': E3,
            'G12': G12, 'G13': G13, 'G23': G23,
            'v12': v12, 'v13': v13, 'v23': v23,
            '_E11_mdl': E11_mdl, '_E22_mdl': E22_mdl,
            '_E33_mdl': E33_mdl,
            '_G12_mdl': G12_mdl, '_G13_mdl': G13_mdl,
            '_G23_mdl': G23_mdl,
            '_v12_mdl': v12_mdl, '_v13_mdl': v13_mdl,
            '_v23_mdl': v23_mdl,
        }
    except Exception as e:
        print('  !! Read error: %s' % str(e))
        return None
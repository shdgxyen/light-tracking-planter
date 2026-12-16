"""Compact decorative aroid. The axes and dimensions are in cm, Z-up."""
import numpy as np


# Azimuth, starting radius/height, tip radius/height, arch, half-width,
# lateral bow, initial/final roll, leaf midtone and variegation amount.
_LEAVES = [
    ( 11, 2.56, 4.18, 9.03, 4.32, 1.92, 2.12,  .54,  11,-22,( 39,134, 69), .44),
    ( 89, 2.32, 4.86, 8.25, 5.96, 1.75, 2.05, -.48, -10, 17,( 54,150, 64), .05),
    (158, 2.23, 4.95, 8.89, 4.65, 2.24, 2.28,  .56,   4, 22,( 30,120, 65), .15),
    (226, 2.57, 4.00, 8.58, 3.64, 1.98, 2.13, -.45,  -6,-26,( 36,142, 72), .38),
    (296, 2.61, 4.79, 8.88, 5.34, 1.69, 2.32,  .25, -11,  8,( 46,136, 60), .06),
    ( 48, 1.66, 6.27, 7.62, 8.94, 1.83, 2.00, -.26,   4, 19,( 71,161, 63), .15),
    (123, 1.68, 6.11, 6.50,10.32, 1.78, 1.90,  .15,  16,-17,( 40,143, 67), .38),
    (199, 1.67, 6.28, 7.08, 8.92, 1.62, 2.07, -.38, -14, 17,( 64,165, 74), .12),
    (271, 1.51, 6.02, 6.99, 9.83, 1.84, 2.01,  .50,   7,-23,( 54,156, 60), .27),
    (339, 1.04, 7.51, 4.91,12.89, 1.16, 1.77, -.33, -16, 26,( 88,176, 64), .20),
    (148,  .76, 7.87, 3.20,14.59,  .80, 1.43, -.28,  19,-25,(119,188, 66), .11),
]
_UP = np.array([0., 0., 1.])
_PI = np.pi


def _unit(v):
    return v / np.maximum(1.e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def _triangles(points, normals, colors):
    attrs = np.concatenate((points, normals, colors / 255.), axis=-1)
    a, b = attrs[:-1, :-1], attrs[1:, :-1]
    c, d = attrs[1:, 1:], attrs[:-1, 1:]
    return np.stack([a, b, c, a, c, d], axis=2).reshape(-1, 9)


def _petiole(d, t, foot, axis, idx):
    # Each petiole flares near the crown and bends into its blade's midrib.
    n = 7
    root = .31 * foot * [1., 1., 0.]
    p1 = root + _UP * foot[2] * .47 + t * .08 * np.sin(idx)
    p2 = foot - axis * min(.89, foot[2] * .19)
    s = np.linspace(0., 1., 9)[:, None]
    curve = (1-s)**3*root + 3*s*(1-s)**2*p1 + 3*s*s*(1-s)*p2 + s**3*foot
    tangent = _unit(np.gradient(curve, axis=0))
    e = _unit(np.cross(t, tangent))
    f = np.cross(e, tangent)
    a = np.linspace(0., 2.*_PI, n+1)[None, :, None]
    normals = e[:, None, :]*np.cos(a) + f[:, None, :]*np.sin(a)
    r = (.061 + .085*(1.-s)**1.5)[:, None, :]
    points = curve[:, None, :] + r * normals
    points[0, :, 2] = 0.
    colors = (np.array([80., 148., 58.]) * (.46 + .54*s[:, None, :]) *
              (.95+.12*np.cos(a-.73)))
    return _triangles(points, normals, colors)


def _leaf(spec, idx):
    angle, r0, z0, r1, z1, arch, width, bend, roll0, roll1, rgb, var = spec
    a = np.radians(angle)
    d = np.array([np.cos(a), np.sin(a), 0.])
    t = np.cross(_UP, d)
    foot = r0*d + z0*_UP
    axis = _unit((r1-r0)*d + bend*_PI*t + (z1-z0+4*arch)*_UP)
    petiole = _petiole(d, t, foot, axis, idx)

    # Curved transverse grid follows four small pairs of lateral veins.
    u0 = np.array([0., .019, .057, .11, .161, .185, .208, .27, .322, .344,
                   .366, .418, .477, .498, .519, .58, .631, .652, .673,
                   .73, .797, .86, .918, .968, 1.])[:, None, None]
    w = np.array([.027, .089, .216, .392, .556, .735, .889, 1.])
    v = np.r_[-w[::-1], 0., w][None, :, None]
    side = np.abs(v)
    u = u0 + (.14*side + .045*v*np.sin(idx+1.))*np.sin(_PI*u0)
    sine = np.maximum(0., np.sin(_PI*u))
    center = (foot + (r1-r0)*u*d + bend*sine*t +
              ((z1-z0)*u + 4.*arch*u*(1.-u))*_UP)
    axis = _unit((r1-r0)*d + bend*_PI*np.cos(_PI*u)*t +
                 ((z1-z0) + 4.*arch*(1.-2.*u))*_UP)
    normal = _unit(np.cross(axis, t))
    trans = np.cross(normal, axis)
    angle = np.radians(roll0*(1.-u)+roll1*u)
    span = trans*np.cos(angle) + normal*np.sin(angle)
    rise = normal*np.cos(angle) - trans*np.sin(angle)

    # Wide, rounded base, tapered tip, a gentle fold, a rib and rippled margins.
    shape = (sine**.69 * (1.24-.56*u) + .043*(1.-u) + .004*u)
    shape *= 1. + .028*v*np.sin(8.*u+idx) + .017*np.sin(17.*u-.7*idx)
    ridge = np.exp(-((v/.035)**2))
    offset = (.166*side - .288*side**4 + .035*ridge +
              .039*side**3*np.sin(15.*u + idx + 1.35*v))
    points = center + width*shape*(span*v + rise*offset)
    normals = _unit(np.cross(np.gradient(points, axis=0),
                             np.gradient(points, axis=1)))

    tone = np.asarray(rgb, float)
    lit = (.75 + .25*sine**.55 + .1*u - .17*side**2 + .04*v +
           .033*np.sin(24.*u0 + .4*idx))
    colors = tone*lit + np.array([14., 7., -3.])*sine*(1.-side)
    veins = np.zeros_like(u0)
    veins[[5, 9, 13, 17]] = 1.
    patches = (.5 + .5*np.sin(idx*2.43 + 19.*u0 + 2.4*v))**3
    mottled = var*patches*(1.-side**1.4)*sine
    strength = (.65*ridge + .11*(1.-side) + .18*veins*(1.-side**1.5) +
                .70*mottled) * (.54 + .46*sine**.3)
    colors += (np.array([228., 238., 151.])-colors)*np.minimum(.80, strength)
    return petiole, _triangles(points, normals, np.clip(colors, 0., 255.))


def build():
    """Return triangle soup, with position, unit normal and sRGB per vertex."""
    return np.ascontiguousarray(np.concatenate(
        [mesh for i, spec in enumerate(_LEAVES) for mesh in _leaf(spec, i)]
    ), dtype=np.float32)

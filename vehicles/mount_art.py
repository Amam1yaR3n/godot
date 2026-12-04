"""Offline native-pixel geometry, lighting and cast shadows for riding animals."""
from math import cos, sin, pi, tau

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-8)


class Model:
    def __init__(self):
        self.parts = []

    def loft(self, rings, material, group, guide=(1,0,0)):
        """Elliptical cross sections sweep from root to tip, including curved plumes and toes."""
        rows = np.array(rings, dtype=float)
        spine = rows[:,:3]
        axis = unit(np.gradient(spine, axis=0))
        across = unit(guide - axis * (axis @ guide)[:,None])
        normal = np.cross(axis, across)
        angles = np.arange(14)*tau/14
        vertices = (spine[:,None,:] + across[:,None,:]*rows[:,3,None,None]*np.cos(angles)[None,:,None]
                    + normal[:,None,:]*rows[:,4,None,None]*np.sin(angles)[None,:,None])
        normals = unit(np.cross(np.roll(vertices,-1,axis=1)-np.roll(vertices,1,axis=1),
                                np.gradient(vertices,axis=0)))
        ids = np.arange(len(rows)*14).reshape(-1,14)
        a,b = ids[:-1], np.roll(ids[:-1],-1,axis=1)
        triangles = np.stack([a,b,a+14,b,b+14,a+14],axis=-1).reshape(-1,3)
        self.parts.append((vertices.reshape(-1,3), normals.reshape(-1,3), triangles, material, group))

    def egg(self, xyz, radii, mat, group):
        x,y,z = xyz
        rx,ry,rz = radii
        self.loft([(x,y+ry*cos(a),z,max(.01,rx*sin(a)),max(.01,rz*sin(a)))
                   for a in np.linspace(pi,0,10)],mat,group)

    def tube(self, coords, widths, mat, group):
        self.loft([(*p,r,r) for p,r in zip(coords,widths)],mat,group)

    def plume(self, base, tip, width, thick, arch, mat, group, guide=(1,0,0)):
        a,b = np.array(base), np.array(tip)
        rows = []
        for t,r in [(0,.04),(.20,.76),(.46,1),(.70,.78),(.88,.38),(1,.02)]:
            p = a+(b-a)*t
            p[2] += arch*sin(pi*t)
            rows.append((*p,width*r,thick*r))
        self.loft(rows,mat,group,guide)


def hull_side(points):
    hull = []
    for point in points:
        while len(hull) >= 2:
            a, b = hull[-2:]
            if (b[0]-a[0])*(point[1]-a[1]) > (b[1]-a[1])*(point[0]-a[0]):
                break
            hull.pop()
        hull.append(point)
    return hull[:-1]


def ground_shadow(model, heading, size, origin, bob, contact_materials):
    angle = (heading-2)*pi/4
    c, s = cos(angle), sin(angle)
    cast = Image.new("L", size)
    contact = Image.new("L", size)
    pen, toes = ImageDraw.Draw(cast), ImageDraw.Draw(contact)
    density = round(53 - 2.5*bob)
    for vertices, _, _, material, _ in model.parts:
        x, y, z = vertices.T
        projected = np.column_stack((c*x-s*y+.125*z, .6*(s*x+c*y)+.075*z))
        rings = (2*projected + origin).round().astype(int).reshape(-1,14,2)
        # Planted feet cast a sharper, darker shadow while they carry weight.
        toe_density = round(87 - 3.8*max(0, z.mean()-2)) if material in contact_materials else 0
        for bottom, top in zip(rings,rings[1:]):
            points = sorted(set(map(tuple, np.concatenate([bottom,top]).tolist())))
            outline = hull_side(points) + hull_side(reversed(points))
            if len(outline) >= 3:
                pen.polygon(outline, fill=density)
                if toe_density > density:
                    toes.polygon(outline, fill=toe_density)
    return ImageChops.lighter(cast.filter(ImageFilter.GaussianBlur(.65)),contact)


def surfaces(model, heading, size, origin, colors):
    W,H = size
    angle = (heading-2)*pi/4
    c,s = cos(angle),sin(angle)
    basis = np.array([[c,-s,0],[.6*s,.6*c,-.8],[.8*s,.8*c,.6]])
    depth = np.full((H,W),-1e6)
    color = np.zeros((H,W,4),dtype=np.uint8)
    owner = np.zeros((H,W),int)
    for vertices,normals,triangles,mat,group in model.parts:
        p = vertices @ basis.T
        p[:,:2] = p[:,:2]*2 + origin
        light = normals @ (basis[0]*-.49 + np.array([-.24*s,-.24*c,.83]))
        tri = p[triangles]
        a,b,d = tri[:,0],tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
        area = b[:,0]*d[:,1]-d[:,0]*b[:,1]
        lower = np.floor(tri[:,:,:2].min(axis=1)).astype(int)
        upper = np.ceil(tri[:,:,:2].max(axis=1)).astype(int)
        width,height = (upper-lower).max(axis=0)+1
        j,i = np.indices((height,width))
        x,y = lower[:,0,None,None]+i,lower[:,1,None,None]+j
        dx,dy = x+.5-a[:,0,None,None],y+.5-a[:,1,None,None]
        inv = np.divide(1,area,out=np.zeros_like(area),where=abs(area)>1e-8)[:,None,None]
        u = (dx*d[:,1,None,None]-dy*d[:,0,None,None])*inv
        v = (dy*b[:,0,None,None]-dx*b[:,1,None,None])*inv
        valid = (abs(area[:,None,None])>1e-8)&(u>=0)&(v>=0)&(u+v<=1)&(x>=0)&(y>=0)&(x<W)&(y<H)
        faces,iy,ix = np.where(valid)
        if not faces.size:
            continue
        xs,ys = x[faces,iy,ix],y[faces,iy,ix]
        u,v = u[valid],v[valid]
        z = a[faces,2]+b[faces,2]*u+d[faces,2]*v
        np.maximum.at(depth,(ys,xs),z)
        front = z>=depth[ys,xs]
        xs,ys = xs[front],ys[front]
        li = light[triangles[faces]]
        shade = li[:,0]+(li[:,1]-li[:,0])*u+(li[:,2]-li[:,0])*v
        color[ys,xs,:3] = colors[mat][np.digitize(shade[front],[-.42,-.06,.37,.76])]
        color[ys,xs,3] = 255
        owner[ys,xs] = group
    return color,owner,depth,basis

"""Geometry shared by the massing study and the two auditorium roof shells."""
from math import sin, pi

# Centre, half span, back and front eaves, springing height, arch rise, crown.
SHELLS = ((-43,188,-167,5,103,85,44), (23,209,-61,78,80,63,38))

def point(shell, u, v):
    cx,r,n,s,z,arch,crown=shell
    flat=1-u*u
    return (round(cx+r*u), round(n+(s-n)*v+(1-2*v)*19*u*u),
            round(z+arch*flat + crown*sin(pi*v)*(0.45+0.55*flat) + 10*u))

def panels(shell):
    rows=6
    for i in range(20):
        a,c=-1+i/10,-1+(i+1)/10
        for j in range(rows):
            t,s=j/rows,(j+1)/rows
            yield i,j,[point(shell,a,t),point(shell,c,t),point(shell,c,s),point(shell,a,s)]

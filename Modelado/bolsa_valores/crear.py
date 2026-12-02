"""Bolsa de valores: lote 30 x 30 m, atrio central de vidrio bajo un techo volado, pantalla de cotizaciones y alas de piedra y vidrio."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from finanzas import *

random.seed(41)
BASE, H = .75, 3.5
# Two office wings of stone frames and glass either side of the atrium.
WY0, WY1 = -3.0, 11.5
for name, x0, x1 in [('Ala_izquierda', -12.4, -5.6), ('Ala_derecha', 5.6, 12.4)]:
    cube(name + '_zocalo', ((x0 + x1) / 2, (WY0 + WY1) / 2, BASE / 2), (x1 - x0 + .3, WY1 - WY0 + .3, BASE), stonewhite, .015)
    top = glass_floors(name, x0, x1, WY0, WY1, BASE, 4, H, desks=3)
    roof_kit(x0, x1, WY0, WY1, top, units=2)
    for x in [x0, x1]:
        cube(name + '_pilastra', (x, WY0, (BASE + top) / 2), (.9, .9, top - BASE + .3), stonewhite, .012)
        cube(name + '_pilastra', (x, WY1, (BASE + top) / 2), (.9, .9, top - BASE + .3), stonewhite, .012)
    # Stone fins down the front between the bays.
    for k in range(1, 3):
        x = x0 + k * (x1 - x0) / 3
        cube(name + '_aleta', (x, WY0 - .25, (BASE + top) / 2), (.45, .5, top - BASE), stonewhite)
WTOP = BASE + 4 * H

# Atrium: taller glass hall with floors seen through it, under a broad flat roof overhanging all round.
AX0, AX1, AY0, AY1 = -5.6, 5.6, -4.6, 9.5
cube('Atrio_zocalo', (0, (AY0 + AY1) / 2, BASE / 2), (AX1 - AX0, AY1 - AY0, BASE), stonewhite, .015)
ATOP = glass_floors('Atrio', AX0, AX1, AY0, AY1, BASE, 5, H, desks=4, sides=(True, False, False, False))
for x in [AX0 + .3, AX1 - .3]:
    cube('Pilar_atrio', (x, AY0, (BASE + ATOP) / 2), (.6, .6, ATOP - BASE), silver)
cube('Techo_volado', (0, (AY0 + AY1) / 2 - .6, ATOP + .35), (AX1 - AX0 + 4.0, AY1 - AY0 + 3.0, .5), stonewhite, .03)
cube('Canto_techo', (0, AY0 - 2.1, ATOP + .35), (AX1 - AX0 + 4.0, .08, .54), silver)
for x in [-4.5, 4.5]:
    rod('Tirante_techo', (x, AY0 - 1.9, ATOP + .1), (x * .8, AY0 + .2, ATOP - 3.0), .06, silver, 8)
chart_logo(0, AY0 - .14, BASE + 3 * H + .9, 4.4)
# Stock ticker across the front above the entrance: a dark screen with a blue line running over it.
TZ = BASE + H + .6
cube('Pantalla', (0, AY0 - .25, TZ), (AX1 - AX0 - .4, .2, 1.3), ticker, .01)
pts = [(-5.0, .0), (-4.2, .3), (-3.5, -.1), (-2.7, .35), (-2.0, .05), (-1.2, .42), (-.5, -.15), (.3, .2), (1.0, .0), (1.8, .38), (2.6, .1), (3.4, .45), (4.1, .15), (5.0, .5)]
for (xa, za), (xb, zb) in zip(pts, pts[1:]):
    rod('Linea_cotizaciones', (xa, AY0 - .37, TZ - .25 + za), (xb, AY0 - .37, TZ - .25 + zb), .045, tickerline, 6)
cube('Marquesina', (0, AY0 - 1.4, BASE + 3.1), (8.0, 2.8, .2), silver, .01)
for x in [-1.4, 0, 1.4]: cube('Marco_puerta', (x, AY0 - .08, BASE + 1.5), (.10, .14, 2.9), bronze)
building = list(asset.objects)

lot(30, 30)
for i in range(5):
    cube('Escalon', (0, AY0 - .6 - (4 - i) * .45, .15 * (i + 1) / 2), (10.2 - i * .12, .45, .15 * (i + 1)), stonewhite, .008)
for s in [-1, 1]:
    flagpole(s * 6.6, -11.8, 8.0, chart_logo)
    planter(s * 9.5, -6.6, 5.2, 1.0, 9)
    planter(s * 13.9, 4.0, 1.0, 13.0, 18)
    tree(s * 12.8, -12.8, h=5.2, crown=1.6, leaves=320, clip=14.9)
    tree(s * 12.8, 13.0, h=5.2, crown=1.6, leaves=280, clip=14.9)
    lamp(s * 3.8, -13.8, 3.6)
    cube('Banca', (s * 9.5, -8.0, .45), (2.6, .5, .1), deskmat)
for x in [-2.4, -1.2, 0, 1.2, 2.4]:
    cube('Bolardo', (x, -14.3, .45), (.16, .16, .74), dark)

finish('Bolsa_Valores_41', 'Bolsa_Valores_41', 30, 90000, [
    ('01_Perspectiva.png', (64, -82, 64), (0, 0, 8), 42),
    ('02_Frente.png', (0, -100, 16), (0, 0, 10), 36),
    ('03_Posterior.png', (-64, 82, 64), (0, 0, 8), 42),
], building)

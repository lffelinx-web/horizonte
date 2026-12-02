"""Banco comercial: lote 20 x 20 m, tres plantas de piedra, cuerpo central más alto con el letrero azul y escalinata."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from finanzas import *

random.seed(38)
X0, X1, Y0, Y1 = -7.6, 7.6, -3.4, 7.6
BASE, H, FLOORS = .6, 3.55, 3
TOP = BASE + FLOORS * H

# Plinth and the two stone wings with punched windows.
cube('Zocalo', (0, (Y0 + Y1) / 2, BASE / 2), (X1 - X0 + .3, Y1 - Y0 + .3, BASE), stonewhite, .015)
cube('Cuerpo', (0, (Y0 + Y1) / 2, (BASE + TOP) / 2), (X1 - X0, Y1 - Y0, TOP - BASE), stonewhite)
for x0, x1 in [(X0, -3.4), (3.4, X1)]:
    punched('Frente', 'X', Y0, x0, x1, BASE, FLOORS, H, 2)
punched('Trasera', 'X', Y1, X0, X1, BASE, FLOORS, H, 6)
punched('Izquierda', 'Y', X0, Y0, Y1, BASE, FLOORS, H, 4)
punched('Derecha', 'Y', X1, Y0, Y1, BASE, FLOORS, H, 4)
# Cornice bands between floors and at the top.
for f in range(1, FLOORS + 1):
    z = BASE + f * H - .05
    for y, d in [(Y0 - .08, 1), (Y1 + .08, 1)]:
        cube('Imposta', (0, y, z), (X1 - X0 + .2, .18, .16), stonewhite)
    for x in [X0 - .08, X1 + .08]:
        cube('Imposta', (x, (Y0 + Y1) / 2, z), (.18, Y1 - Y0 + .2, .16), stonewhite)
roof_kit(X0, X1, Y0, Y1, TOP, units=3)

# Central bay: projecting, taller, glazed full height under the blue sign.
BX0, BX1, BY0 = -3.4, 3.4, -4.6
BTOP = TOP + 2.2
for x in [BX0 + .45, BX1 - .45]:
    cube("Pilar_central", (x, (BY0 + Y0) / 2 + .1, (BASE + BTOP - 1.8) / 2), (.9, Y0 - BY0 + .4, BTOP - 1.8 - BASE), stonewhite, .015)
cube('Remate_central', (0, (BY0 + Y0) / 2 + .1, BTOP - .9), (BX1 - BX0, Y0 - BY0 + .4, 1.8), stonewhite, .015)
cube('Panel_azul', (0, BY0 - .12, BTOP - 2.55), (4.7, .14, 1.6), navy, .01)
bank_logo(0, BY0 - .22, BTOP - 2.55, 1.3)
cube('Cornisa_central', (0, (BY0 + Y0) / 2 + .1, BTOP + .1), (BX1 - BX0 + .4, Y0 - BY0 + .7, .25), stonewhite, .015)
ribbon('Vidriera_central', 'X', BY0 + .25, BX0 + .9, BX1 - .9, BASE + .05, BTOP - 3.45, 4, clear)
for f in range(1, FLOORS):
    cube('Antepecho_central', (0, BY0 + .2, BASE + f * H), (BX1 - BX0 - 1.8, .25, .30), stonewhite)
for z in [BASE + f * H + .25 for f in range(FLOORS)]:
    cube('Losa_visible', (0, (BY0 + Y0) / 2 + .3, z - .2), (BX1 - BX0 - 1.85, Y0 - BY0 - .2, .12), flooring)
    for x in [-1.2, 1.2]: cube('Luz_vestibulo', (x, (BY0 + Y0) / 2 + .3, z + 2.9), (1.2, .3, .04), officeglow)
cube('Fondo_vestibulo', (0, Y0 - .02, (BASE + BTOP - 3.4) / 2), (BX1 - BX0 - 1.8, .04, BTOP - 3.4 - BASE), deskmat)
for x in [-.75, .75]: cube('Marco_puerta', (x, BY0 + .12, BASE + 1.5), (.10, .14, 3.0), bronze)
cube('Dintel_puerta', (0, BY0 + .12, BASE + 3.0), (1.6, .14, .10), bronze)
penthouse = cube("Cuarto_maquinas", (0, 3.6, TOP + 1.0), (5.2, 4.2, 1.6), stonewhite, .015)
building = list(asset.objects)

# Wide stairs up to the plinth, planters and cypresses at the entrance, trees at the corners.
lot(20, 20)
for i in range(4):
    cube('Escalon', (0, BY0 - .45 - (3 - i) * .45, .15 * (i + 1) / 2), (7.4 - i * .2, .45, .15 * (i + 1)), stonewhite, .008)
cube('Descanso', (0, BY0 - .2, BASE / 2), (7.6, .5, BASE), stonewhite)
for s in [-1, 1]:
    planter(s * 5.6, -5.6, 3.6, .9, 6)
    cypress(s * 3.9, -6.4, 3.3)
    planter(s * 9.1, 2.0, .9, 9.5, 14)
    tree(s * 8.3, -8.3, h=4.8, crown=1.45, leaves=300, clip=9.95)
    lamp(s * 4.6, -9.2, 3.4)
for x in [-2.2, -.8, .8, 2.2]:
    cube('Bolardo', (x, -9.5, .45), (.16, .16, .74), dark)

finish('Banco_Comercial_38', 'Banco_Comercial_38', 20, 40000, [
    ('01_Perspectiva.png', (44, -56, 44), (0, 0, 5), 27),
    ('02_Frente.png', (0, -70, 10), (0, 0, 6), 23),
    ('03_Posterior.png', (-44, 56, 44), (0, 0, 5), 27),
], building)

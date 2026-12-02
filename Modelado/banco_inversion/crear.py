"""Banco de inversión: lote 20 x 20 m, oficinas de vidrio azul en cuatro plantas, marco de piedra con la gráfica y marquesina."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from finanzas import *

random.seed(39)
X0, X1, Y0, Y1 = -7.6, 7.6, -3.0, 7.6
BASE, H, FLOORS = .45, 3.4, 4

cube('Zocalo', (0, (Y0 + Y1) / 2, BASE / 2), (X1 - X0 + .3, Y1 - Y0 + .3, BASE), stonewhite, .015)
TOP = glass_floors('Oficinas', X0, X1, Y0, Y1, BASE, FLOORS, H, desks=4)
roof_kit(X0, X1, Y0, Y1, TOP, units=3)
cube('Cuarto_maquinas', (2.5, 4.0, TOP + 1.0), (5.0, 3.6, 1.7), stonewhite, .015)
# Stone corner piers frame the glass box.
for x in [X0, X1]:
    for y in [Y0, Y1]:
        cube('Pilastra_esquina', (x, y, (BASE + TOP) / 2), (.7, .7, TOP - BASE + .3), stonewhite, .012)

# The stone portal in the middle of the front, rising above the roof, with the navy panel and the chart.
PX0, PX1, PY = -3.3, 3.3, Y0 - .75
PTOP = TOP + 1.6
for x in [PX0 + .4, PX1 - .4]:
    cube("Aleta_portico", (x, PY + .45, (BASE + PTOP - .9) / 2), (.8, 1.2, PTOP - .9 - BASE), stonewhite, .015)
cube('Dintel_portico', (0, PY + .45, PTOP - .45), (PX1 - PX0, 1.2, .9), stonewhite, .015)
cube('Panel_azul', (0, PY + .1, BASE + 2 * H + 2.2), (4.6, .25, 5.6), navy, .01)
chart_logo(0, PY - .06, BASE + 2 * H + 2.4, 2.2)
for z in [BASE + 2 * H - .7, PTOP - 1.0]:
    cube('Moldura_panel', (0, PY, z), (4.9, .3, .18), silver)
# Entrance: glass doors under a thin cantilevered canopy.
cube('Marquesina', (0, Y0 - 1.9, BASE + 3.25), (7.6, 3.6, .22), stonewhite, .015)
cube('Canto_marquesina', (0, Y0 - 3.7, BASE + 3.25), (7.6, .08, .26), silver)
for x in [-2.6, -1.3, 0, 1.3, 2.6]:
    cyl('Foco_marquesina', (x, Y0 - 1.9, BASE + 3.12), .1, .04, warm, 8)
ribbon('Puertas', 'X', PY + .9, PX0 + .85, PX1 - .85, BASE, BASE + 2.95, 4, clear)
for x in [-.6, .6]: rod('Tirador', (x, PY + .8, BASE + 1.0), (x, PY + .8, BASE + 1.9), .03, bronze, 8)
building = list(asset.objects)

lot(20, 20)
for i in range(3):
    cube('Escalon', (0, Y0 - 1.3 - (2 - i) * .45, .15 * (i + 1) / 2), (7.0, .45, .15 * (i + 1)), stonewhite, .008)
for s in [-1, 1]:
    planter(s * 6.2, -5.2, 2.8, .9, 6)
    planter(s * 9.1, 2.3, .9, 9.0, 14)
    tree(s * 8.4, -8.4, h=4.9, crown=1.45, leaves=300, clip=9.95)
    lamp(s * 4.4, -9.2, 3.4)
cube('Banca', (-6.2, -6.2, .45), (2.2, .5, .1), deskmat)
cube('Banca', (6.2, -6.2, .45), (2.2, .5, .1), deskmat)
for x in [-1.8, 0, 1.8]:
    cube('Bolardo', (x, -9.5, .45), (.16, .16, .74), dark)

finish('Banco_Inversion_39', 'Banco_Inversion_39', 20, 40000, [
    ('01_Perspectiva.png', (44, -56, 44), (0, 0, 6), 28),
    ('02_Frente.png', (0, -70, 12), (0, 0, 8), 24),
    ('03_Posterior.png', (-44, 56, 44), (0, 0, 6), 28),
], building)

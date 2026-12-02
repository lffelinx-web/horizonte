"""Banco central: lote 30 x 30 m, edificio de piedra con pórtico de columnas, ático con el escudo, escalinata y astas."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from finanzas import *

random.seed(40)
X0, X1, Y0, Y1 = -12.2, 12.2, -4.0, 11.6
BASE, H = 1.2, 3.9
TOP = BASE + 3 * H
graypanel = plain('39_Panel_gris_banco', (.30, .32, .34), .55)

# Raised plinth, the main stone block with tall windows rising through two floors, and an upper floor.
cube('Zocalo', (0, (Y0 + Y1) / 2, BASE / 2), (X1 - X0 + .5, Y1 - Y0 + .5, BASE), stonewhite, .02)
cube('Cuerpo', (0, (Y0 + Y1) / 2, (BASE + TOP) / 2), (X1 - X0, Y1 - Y0, TOP - BASE), stonewhite)
for x0, x1 in [(X0, -5.4), (5.4, X1)]:
    punched('Frente_alto', 'X', Y0, x0, x1, BASE, 1, 2 * H, 4, sill=.8, head=.7)
    punched('Frente_superior', 'X', Y0, x0, x1, BASE + 2 * H, 1, H, 4, sill=.9, head=.8)
punched('Trasera', 'X', Y1, X0, X1, BASE, 3, H, 10)
punched('Izquierda', 'Y', X0, Y0, Y1, BASE, 3, H, 6)
punched('Derecha', 'Y', X1, Y0, Y1, BASE, 3, H, 6)
# Vertical stone ribs between the tall windows and a heavy cornice.
for x0, x1 in [(X0, -5.4), (5.4, X1)]:
    for k in range(5):
        x = x0 + k * (x1 - x0) / 4
        cube('Nervio', (x, Y0 - .18, BASE + H), (.34, .36, 2 * H), stonewhite)
cube('Cornisa', (0, (Y0 + Y1) / 2, TOP + .05), (X1 - X0 + .7, Y1 - Y0 + .7, .35), stonewhite, .02)
cube('Imposta_principal', (0, Y0 - .2, BASE + 2 * H), (X1 - X0 + .3, .4, .28), stonewhite)
roof_kit(X0 + .3, X1 - .3, Y0 + .3, Y1 - .3, TOP + .22, units=4)
# Attic storey set back, with a band of windows.
AX0, AX1, AY0, AY1 = -6.2, 6.2, -1.2, 7.0
ATOP = TOP + 3.6
cube('Atico', (0, (AY0 + AY1) / 2, (TOP + ATOP) / 2), (AX1 - AX0, AY1 - AY0, ATOP - TOP), stonewhite)
ribbon('Ventanas_atico', 'X', AY0, AX0 + .6, AX1 - .6, TOP + .9, ATOP - .8, 8, blueglass)
cube('Remate_atico', (0, (AY0 + AY1) / 2, ATOP + .12), (AX1 - AX0 + .4, AY1 - AY0 + .4, .28), stonewhite, .015)

# Portico: six round columns before a glazed entrance, the entablature with the grey panel and the bank's front.
PX0, PX1, PY = -5.4, 5.4, -7.2
for x in [PX0 + .5 + k * (PX1 - PX0 - 1.0) / 5 for k in range(6)]:
    cyl('Base_columna', (x, PY + .6, BASE + .18), .62, .36, stonewhite, 16)
    cyl('Columna', (x, PY + .6, (BASE + .36 + TOP - 2.4) / 2), .48, TOP - 2.4 - BASE - .36, stonewhite, 16)
    cyl('Capitel', (x, PY + .6, TOP - 2.28), .62, .24, stonewhite, 16)
cube('Entablamento', (0, (PY + Y0) / 2, TOP - 1.2), (PX1 - PX0 + .6, Y0 - PY + 1.2, 2.16), stonewhite, .02)
cube('Panel_gris', (0, PY - .62, TOP - 1.25), (5.2, .12, 1.6), graypanel, .01)
bank_logo(0, PY - .72, TOP - 1.25, 1.35)
cube('Piso_portico', (0, (PY + Y0) / 2, BASE + .02), (PX1 - PX0, Y0 - PY + .6, .06), flooring)
ribbon('Vidriera_entrada', 'X', Y0 - .05, -3.6, 3.6, BASE + .05, TOP - 2.45, 6, clear)
for x in [-1.3, 0, 1.3]: cube('Marco_puerta', (x, Y0 - .16, BASE + 1.7), (.10, .14, 3.3), bronze)
cube('Dintel_puerta', (0, Y0 - .16, BASE + 3.35), (2.8, .14, .10), bronze)
for x in [-2.6, 0, 2.6]: cyl('Lampara_portico', (x, (PY + Y0) / 2, TOP - 2.35), .22, .06, warm, 10)
building = list(asset.objects)

# Grand stairs, flagpoles with the bank's flag, cypresses, planters and trees.
lot(30, 30)
for i in range(8):
    cube('Escalon', (0, PY - .4 - (7 - i) * .45, .15 * (i + 1) / 2), (12.6 - i * .12, .45, .15 * (i + 1)), stonewhite, .008)
for s in [-1, 1]:
    cube('Pedestal_escalinata', (s * 6.9, PY - 1.9, .7), (1.0, 3.8, 1.4), stonewhite, .015)
    flagpole(s * 8.4, -11.8, 8.5, bank_logo)
    for x in [s * 9.8, s * 11.3]:
        cypress(x, -6.0, 3.4)
    planter(s * 10.6, -9.2, 5.0, 1.0, 9)
    planter(s * 13.9, 4.0, 1.0, 13.0, 18)
    tree(s * 12.8, -12.8, h=5.2, crown=1.6, leaves=320, clip=14.9)
    tree(s * 12.8, 13.0, h=5.2, crown=1.6, leaves=280, clip=14.9)
    lamp(s * 4.0, -13.8, 3.6)
for x in [-2.4, -1.2, 0, 1.2, 2.4]:
    cube('Bolardo', (x, -14.3, .45), (.16, .16, .74), dark)

finish('Banco_Central_40', 'Banco_Central_40', 30, 90000, [
    ('01_Perspectiva.png', (64, -82, 64), (0, 0, 7), 40),
    ('02_Frente.png', (0, -100, 14), (0, 0, 9), 34),
    ('03_Posterior.png', (-64, 82, 64), (0, 0, 7), 40),
], building)

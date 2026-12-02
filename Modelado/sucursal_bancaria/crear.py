"""Sucursal bancaria: lote 10 x 10 m, una planta alta, fachada de piedra clara con franja azul y escaparate de vidrio."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from finanzas import *

random.seed(37)
X0, X1, Y0, Y1 = -3.9, 3.9, -2.2, 4.5
TOP = 4.6

# Building on a low stone plinth.
cube('Zocalo', (0, (Y0 + Y1) / 2, .15), (X1 - X0, Y1 - Y0, .30), stonewhite, .012)
cube('Muro_izquierdo', (X0 + .15, (Y0 + Y1) / 2, 2.45), (.30, Y1 - Y0, TOP - .30), stonewhite)
cube('Muro_trasero', (0, Y1 - .15, 2.45), (X1 - X0, .30, TOP - .30), stonewhite)
# Right side: glazed between a stone sill and the upper band.
cube('Antepecho_derecho', (X1 - .15, (Y0 + Y1) / 2 + .3, .45), (.30, Y1 - Y0 - .6, .30), stonewhite)
cube('Banda_derecha', (X1 - .15, (Y0 + Y1) / 2, 3.93), (.30, Y1 - Y0, 1.35), stonewhite)
ribbon('Ventanal_lateral', 'Y', X1, -1.6, Y1 - .55, .60, 3.25, 5, clear)
cube('Pilastra_trasera_derecha', (X1 - .22, Y1 - .3, 2.45), (.50, .60, TOP - .30), stonewhite, .01)
# Front: stone corner piers, the upper band with the blue sign, the shop window below.
for x in [X0 + .25, X1 - .25]:
    cube('Pilastra_frontal', (x, Y0 + .05, 2.45), (.56, .62, TOP - .30), stonewhite, .012)
cube('Banda_frontal', (0, Y0 + .15, 3.93), (X1 - X0 - 1.0, .30, 1.35), stonewhite)
cube('Panel_azul', (0, Y0 - .06, 3.95), (6.3, .14, 1.05), navy, .01)
cube('Remate_panel', (0, Y0 - .10, 3.39), (6.5, .14, .07), silver)
bank_logo(0, Y0 - .17, 3.95, .95)
ribbon('Escaparate_izquierdo', 'X', Y0 + .12, X0 + .55, -.95, .32, 3.26, 3, clear)
ribbon('Escaparate_derecho', 'X', Y0 + .12, .95, X1 - .55, .32, 3.26, 3, clear)
# Glass doors in a bronze frame.
ribbon('Puerta_acceso', 'X', Y0 + .12, -.95, .95, .32, 3.26, 2, clear)
for x in [-.95, .95]: cube('Marco_puerta', (x, Y0 + .02, 1.79), (.10, .16, 2.95), bronze)
cube('Dintel_puerta', (0, Y0 + .02, 2.62), (2.0, .16, .10), bronze)
for x in [-.18, .18]: rod('Tirador', (x, Y0 - .05, 1.0), (x, Y0 - .05, 1.85), .03, bronze, 8)
cube('Felpudo', (0, Y0 - .55, .08), (1.8, .9, .02), dark)
# Banking hall: tellers' counter, two desks, warm ceiling lights.
interior(X0 + .3, X1 - .3, Y0 + .3, Y1 - .3, .30, desks=2, lights=3)
cube('Mostrador_cajas', (0, 2.9, .85), (5.2, .7, 1.1), stonewhite)
cube('Cubierta_mostrador', (0, 2.9, 1.43), (5.3, .8, .06), bronze)
for x in [-1.7, 0, 1.7]: cube('Mampara_caja', (x, 2.7, 1.75), (1.2, .03, .6), clear)
cube('Logo_interior', (0, Y1 - .32, 2.6), (1.6, .05, .9), navy)
# Cash machine set into the right wall by the front.
cube('Cajero', (X1 + .10, -1.15, 1.05), (.24, .80, 1.70), silver, .01)
cube('Pantalla_cajero', (X1 + .23, -1.15, 1.45), (.02, .42, .32), screen)
cube('Teclado_cajero', (X1 + .30, -1.15, 1.05), (.16, .42, .05), dark)
cube('Marquesina_cajero', (X1 + .32, -1.15, 2.05), (.68, 1.0, .08), navy)
roof_kit(X0, X1, Y0, Y1, TOP, units=2)
building = list(asset.objects)

# Lot: paving, two planters by the door, a tree, shrubs along the side and a street lamp.
lot(10, 10)
planter(-2.45, -3.25, 1.7, .62, 3)
planter(2.45, -3.25, 1.7, .62, 3)
planter(4.42, 1.6, .62, 4.4, 7)
planter(-4.42, 1.6, .62, 4.4, 7)
tree(-4.0, -3.8, h=4.3, crown=1.25, leaves=320, clip=4.95)
lamp(4.35, -4.35, 3.3)
for x in [-1.2, 1.2]:
    cube('Bolardo', (x, -4.45, .45), (.16, .16, .74), dark)

finish('Sucursal_Bancaria_37', 'Sucursal_Bancaria_37', 10, 15000, [
    ('01_Perspectiva.png', (26, -32, 26), (0, 0, 2.4), 15),
    ('02_Frente.png', (0, -40, 6), (0, 0, 2.6), 12.5),
    ('03_Posterior.png', (-26, 32, 26), (0, 0, 2.4), 15),
], building)

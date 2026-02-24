fila = 5
columna = 10
DIRECCIONES= (
    (-1, 0),   # arriba
    (1, 0),    # abajo
    (0, -1),   # izquierda
    (0, 1),    # derecha
)

mapa = [["." for _ in range (columna)] for _ in range (fila)] 
pos_raton = (4,0)
pos_gato= (4,9)
pos_salida = ()
mapa [pos_raton[0]][pos_raton[1]] = "R"
mapa [4][9] = "G"
mapa [0][4] = "E"

for fila in mapa: 
    print(" ".join(fila))


for i in DIRECCIONES:
    verificar = (pos_raton[0]+ i[0], pos_raton[1]+ i[1])
    print(verificar)


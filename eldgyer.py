from __future__ import annotations #usamos anotaciones para mejorar la legibilidad del códigoy referenciar el tipo de dato que ingresa o sale de una función.
from dataclasses import dataclass #simplificar la definicieon de clases 
import random


#aqui definimos en una lista fija los ocho pasos posibles que puede se puede dar en el juego
#Cada elemento de la lista tiene la cual va a ser la operación a aplicar para variar su posición en el formato (fila,columa)
DIRECCIONES_RATON = (
    (-1, 0),   # arriba
    (1, 0),    # abajo
    (0, -1),   # izquierda
    (0, 1),    # derecha
    (-1, -1),  # diag arriba-izq
    (-1, 1),   # diag arriba-der
    (1, -1),   # diag abajo-izq
    (1, 1),    # diag abajo-der
)

DIRECCIONES_GATO = DIRECCIONES_RATON[:4] #el gato solo puede moverse en las cuatro direcciones, los primeros 4 elemntos de DIRECCIONES_RATON
limite_turnos = 100 #Limite máximo de turnos para evitar loops infinitos. Solamente frena si se llega al valor

#creamos una clase inmutable para representar el estado del juego, con las posiciones del ratón y el gato, las dimensiones del tablero, los obstáculos y el turno actual
@dataclass(frozen=True)
class GameState:
    rows: int
    cols: int
    pos_raton: tuple[int, int]
    pos_gato: tuple[int, int]
    pos_salida: tuple[int, int]
    obstaculos: frozenset[tuple[int, int]] = frozenset() #conjunto inmutable de posiciones de obstáculos, usamos frozenset para garantizar que no se puedan modificar después de la creación del estado
    turno: int = 0 #Nota personal:los campos con valores predeterminados deben ir al final de la definición de la clase.
# hacemos una función para verificar si una posición dada está dentro de los límites del tablero, teniendo en cuenta el número de filas y columnas
def en_limite(rows: int, cols: int, pos: tuple[int, int]) -> bool:
    r, c = pos
    return 0 <= r < rows and 0 <= c < cols #devuelve TRUE si pos esta dentro del tablero.    

#hacemos una función para verificar si una posición dada está ocupada por un obstáculo.
def bloqueado(state: GameState, pos: tuple[int, int]) -> bool:
    return pos in state.obstaculos  #devuelve true si pos esta ocupada por un obstaculo 

#creamos una función para verificar si una posición dada está en el borde del tablero
def en_borde(rows: int, cols: int, pos: tuple[int, int]) -> bool:
    r, c = pos
    return r == 0 or r == rows - 1 or c == 0 or c == cols - 1 #devuelve TRUE si la posición está en el borde del tablero, es decir, si la fila es 0 o la última fila, o si la columna es 0 o la última columna

#Creamos una función para validar el estado inicial del juego, verificando que las posiciones del ratón, el gato y la salida estén dentro de los límites del tablero, que la salida esté en el borde, y que ninguna de estas posiciones esté ocupada por un obstáculo.
#def validate_state(state: GameState) -> None:
    #if not en_limite(state.rows, state.cols, state.pos_raton): #verificamos si el ratón esta dentro del tablero
        #raise ValueError("ratón fuera del tablero")
    #if not en_limite(state.rows, state.cols, state.pos_gato): #verificamos si el gato esta dentro del tablero
        #raise ValueError("gato fuera del tablero")
    #if not en_limite(state.rows, state.cols, state.pos_salida): #verificamos si la salida esta dentro del tablero
        #raise ValueError("salida fuera del tablero")
    #if not en_borde(state.rows, state.cols, state.pos_salida): #verificamos si la salida esta en el borde del tablero
        #raise ValueError("La salida (pos_salida) debe estar en el borde (puerta)")
    #if state.pos_raton in state.obstaculos: #verificamos si el ratón esta sobre un obstáculo
        #raise ValueError("ratón no puede estar sobre un obstáculo")
    #if state.pos_gato in state.obstaculos: #verificamos si el gato esta sobre un obstáculo
        #raise ValueError("gato no puede estar sobre un obstáculo")
    #if state.pos_salida in state.obstaculos: #verificamos si la salida esta sobre un obstáculo
        #raise ValueError("salida no puede estar sobre un obstáculo")
    #if state.pos_gato == state.pos_salida:
        #raise ValueError("el gato no puede estar en la puerta (pos_salida)")
    #lanza ValueError con un mensaje específico si alguna de las condiciones anteriores no se cumple.

#hacemos una función para obtener las posiciones vecinas por el cualse puede desplazar desde su posición actual.
def vecinos_raton(state: GameState, pos: tuple[int, int]) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = [] #creamos una lista vacia 
    pr, pc = pos #agregamos la posición fila columna a dos variables para facilitar su uso
    #verificamos posiciones posibles
    for dr, dc in DIRECCIONES_RATON: #para cada elemento de la lista de direcciones posibles, aplicamos:
        nr, nc = pr + dr, pc + dc #calculamos la nueva posición sumando la dirección a la posición actual
        npos = (nr, nc) #creamos una tupla con la nueva posición
        if en_limite(state.rows, state.cols, npos) and not bloqueado(state, npos): #verificamos si la nueva posición está dentro del tablero y no está bloqueada por un obstáculo
            result.append(npos) #si la posición es válida, la agregamos a la lista de resultados
    return result #devolvemos la lista de posiciones vecinas válidas

#hacemos una función para obtener las posiciones vecinas por el cualse puede desplazar desde su posición actual.
def vecinos_gato(state: GameState, pos: tuple[int, int]) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = [] #creamos una lista vacia 
    pr, pc = pos #agregamos la posición fila columna a dos variables para facilitar su uso
    #verificamos posiciones posibles
    for dr, dc in DIRECCIONES_GATO: #para cada elemento de la lista de direcciones posibles, aplicamos:
        nr, nc = pr + dr, pc + dc #calculamos la nueva posición sumando la dirección a la posición actual
        npos = (nr, nc) #creamos una tupla con la nueva posición
        if (
            en_limite(state.rows, state.cols, npos)
            and not bloqueado(state, npos)
            and npos != state.pos_salida   # el gato NO puede entrar a la puerta
        ): #verificamos si la nueva posición está dentro del tablero y no está bloqueada por un obstáculo
            result.append(npos) #si la posición es válida, la agregamos a la lista de resultados
    return result #devolvemos la lista de posiciones vecinas válidas

#creamos una función para renderizar el estado del juego en un formato de texto
#donde cada celda del tablero se representa con un símbolo específico:
# '.' para vacío, 
# '🐭' para el ratón, 
# '🐱' para el gato y 
# '📦' para los obstáculos.
# '🚪' para la salida.
def render(state: GameState) -> str:
    grid = [[". " for _ in range(state.cols)] for _ in range(state.rows)] #creamos una base llena de "." (vacío) con las dimensiones del tablero
    # colocamos los obstaculos en la matriz agregando un "#" en las posiciones correspondientes a los obstáculos definidos en el estado del juego
    for (r, c) in state.obstaculos:
        if en_limite(state.rows, state.cols, (r, c)): #verificamos que la posición del obstáculo esté dentro de los límites
            grid[r][c] = "📦" #si la posición es válida, colocamos un "📦" en esa celda para representar el obstáculo

    #colocar la posicion del gato y el raton en la matriz agregando "🐭" para el ratón y "🐱" para el gato en sus posiciones definidas en el estado del juego
    rr, rc = state.pos_raton #agregamos la posición del ratón a dos variables para facilitar su uso
    gr, gc = state.pos_gato #agregamos la posición del gato a dos variables para facilitar su uso
    grid[rr][rc] = "🐭" #colocamos un "🐭" en la posición del ratón para representarlo en la matriz
    grid[gr][gc] = "🐱" #colocamos un "🐱" en la posición del gato para representarlo en la matriz

    #colocar la posición de la salida en la matriz agregando una "🚪" en la posición de salida 
    er, ec = state.pos_salida #agregamos la posición de la salida a dos variables para facilitar su uso
    grid[er][ec] = "🚪" #colocamos una "🚪" en la posición de la salida para representarla en la matriz

    lines = [" ".join(row) for row in grid] #creamos una lista de líneas donde cada línea es una cadena que representa una fila del tablero, uniendo los símbolos con espacios para mejorar la legibilidad
    header = f"Turno: {state.turno}/{limite_turnos}" #creamos un encabezado que muestra el turno actual y el número máximo de turnos permitidos en el juego
    return header + "\n" + "\n".join(lines) #devolvemos una cadena que combina el encabezado y las líneas del tablero, separadas por saltos de línea

#creamos una función para verificar si el gato ha atrapado al ratón
def capturado(state: GameState) -> bool:
    return state.pos_gato == state.pos_raton #devuelve TRUE si la posición del gato es igual a la posición del ratón, el gato atrapo al rotón

#cramos una función para verificar si el ratón alcanzo la salida
def escapado(state: GameState) -> bool:
    return state.pos_raton == state.pos_salida #devuelve TRUE si la posición del ratón es igual a la posición de salida.

#creamos una función para verificar si el juego ha terminado
def terminado(state: GameState) -> bool:
    return capturado(state) or escapado(state) #devuelve TRUE si el gato atrapó al ratón o si el ratón escapó.

#creamos una función de evaluación para el estado del juego, asigna un PUNTAJE 
def evaluar(state: GameState) -> int:
    # Terminales primero (reglas absolutas)
    if escapado(state): #si el ratón escapó, asignamos un puntaje muy alto positivo para indicar un resultado favorable para el ratón
        return 10_000 #el guion bajo se usa solamente para mejorar la legibilidad de números grandes, no afecta el valor numérico.
    if capturado(state): #si el gato atrapó al ratón, asignamos un puntaje muy alto negativo para indicar un resultado desfavorable para el ratón
        return -10_000 #el guion bajo se usa solamente para mejorar la legibilidad de números grandes, no afecta el valor numérico.

    # Heurística para  estados no terminales
    d_gato = distancia_manhattan(state.pos_gato, state.pos_raton) #calculamos la distancia de Manhattan entre el gato y el ratón, lo que representa qué tan cerca está el gato de atrapar al ratón.
    d_salida = distancia_chebyshev(state.pos_raton, state.pos_salida) #calculamos la distancia de Chebyshev entre el ratón y la salida, lo que representa qué tan cerca está el ratón de escapar. 

    return d_gato - d_salida #devuelve la diferencia entre la distancia del gato al ratón y la distancia del ratón a la salida.

#cremos una función de movimiento aleatorio para el ratón.
def mover_aleatorio_raton(state: GameState, pos_actual: tuple[int, int]) -> tuple[int, int]:
    opciones = vecinos_raton(state, pos_actual) #obtenemos las posiciones vecinas válidas desde la posición actual
    if not opciones: #si no hay posiciones validas se queda quieto
        return pos_actual
    return random.choice(opciones) #seleccionamos y devolvemos una posición aleatoria de las opciones válidas

#cremos una función de movimiento aleatorio para el gato.
def mover_aleatorio_gato(state: GameState, pos_actual: tuple[int, int]) -> tuple[int, int]:
    opciones = vecinos_gato(state, pos_actual) #obtenemos las posiciones vecinas válidas desde la posición actual
    if not opciones: #si no hay posiciones validas se queda quieto
        return pos_actual
    return random.choice(opciones) #seleccionamos y devolvemos una posición aleatoria de las opciones válidas

def mover_raton_usuario(state: GameState, pos_actual: tuple[int, int]) -> tuple[int, int]:
    # Mover el ratón según la dirección ingresada por el usuario
    direccion = input(f"Tu turno. Ingresa la dirección para mover (W/A/S/D): ").upper() 
    if direccion == "W":
        posible_pos = (pos_actual[0] - 1, pos_actual[1])
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
    elif direccion == "A":
        posible_pos = (pos_actual[0], pos_actual[1] - 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "S":
        posible_pos = (pos_actual[0] + 1, pos_actual[1])
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "D":
        posible_pos = (pos_actual[0], pos_actual[1] + 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:            
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "Q":
        posible_pos = (pos_actual[0] - 1, pos_actual[1] - 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "E":
        posible_pos = (pos_actual[0] - 1, pos_actual[1] + 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "Z":
        posible_pos = (pos_actual[0] + 1, pos_actual[1] - 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "C":
        posible_pos = (pos_actual[0] + 1, pos_actual[1] + 1)
        if posible_pos in vecinos_raton(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_raton_usuario(state, pos_actual)
            return nueva_pos 
    else:
        print("Movimiento no válido. Intenta de nuevo.")
        nueva_pos = mover_raton_usuario(state, pos_actual)
        return nueva_pos

def mover_gato_usuario(state: GameState, pos_actual: tuple[int, int]) -> tuple[int, int]:
    # Mover el gato según la dirección ingresada por el usuario
    direccion = input(f"Tu turno. Ingresa la dirección para mover (W/A/S/D): ").upper() 
    if direccion == "W":
        posible_pos = (pos_actual[0] - 1, pos_actual[1])
        if posible_pos in vecinos_gato(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
    elif direccion == "A":
        posible_pos = (pos_actual[0], pos_actual[1] - 1)
        if posible_pos in vecinos_gato(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_gato_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "S":
        posible_pos = (pos_actual[0] + 1, pos_actual[1])
        if posible_pos in vecinos_gato(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_gato_usuario(state, pos_actual)
            return nueva_pos
    elif direccion == "D":
        posible_pos = (pos_actual[0], pos_actual[1] + 1)
        if posible_pos in vecinos_gato(state, pos_actual):
            nueva_pos = posible_pos
            return nueva_pos
        else:            
            print("Movimiento no válido. Intenta de nuevo.")
            nueva_pos = mover_gato_usuario(state, pos_actual)
            return nueva_pos
    else:
        print("Movimiento no válido. Intenta de nuevo.")
        nueva_pos = mover_gato_usuario(state, pos_actual)
        return nueva_pos

#creamos una función para calcular la distancia de Manhattan entre dos posiciones.
def distancia_manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    ar, ac = a #primera coordenada
    br, bc = b #segunda coordenada
    return abs(ar - br) + abs(ac - bc) #define como la suma de las diferencias absolutas de sus coordenadas.

#creamos una función para calcular la distancia de Chebyshev entre dos posiciones.
def distancia_chebyshev(a: tuple[int, int], b: tuple[int, int]) -> int:
    ar, ac = a #primera coordenada
    br, bc = b #segunda coordenada
    return max(abs(ar - br), abs(ac - bc)) #devuelve el máximo de las diferencias absolutas de sus coordenadas.

#creamos nuestra función Minimax para evaluar los posibles movimientos futuros del ratón y el gato.
def minimax(state: GameState, profundidad: int, turno_raton: bool) -> int:
    # Caso base: estado terminal o profundidad agotada
    if terminado(state) or profundidad == 0:
        return evaluar(state)

    if turno_raton: 
        # MAX: el ratón quiere el valor más alto
        mejor_valor = -10**9 #inicializamos el mejor valor con un número muy bajo para asegurarnos de que cualquier valor evaluado será mayor
        for nuevo_pos in vecinos_raton(state, state.pos_raton): #iteramos sobre las posiciones vecinas válidas para el ratón desde su posición actual
            siguiente = actualizar_estado(state, nuevo_pos_raton=nuevo_pos, avanza_turno=False) #creamos un nuevo estado del juego con la nueva posición del ratón, sin avanzar el turno (avanza_turno=False)
            valor = minimax(siguiente, profundidad - 1, turno_raton=False) #llamamos recursivamente a minimax para evaluar el nuevo estado, disminuyendo la profundidad en 1 y cambiando el turno al gato (turno_raton=False)
            if valor > mejor_valor: #si el valor evaluado es mayor que el mejor valor encontrado hasta ahora.
                mejor_valor = valor #actualizamos el mejor valor con el valor evaluado
        return mejor_valor #devolvemos el mejor valor encontrado para el turno del ratón, que representa la mejor evaluación posible desde ese estado considerando las decisiones futuras del gato.
    else:
        # MIN: el gato quiere el valor más bajo
        mejor_valor = 10**9 #inicializamos el mejor valor con un número muy alto para asegurarnos de que cualquier valor evaluado será menor
        for nuevo_pos in vecinos_gato(state, state.pos_gato): #iteramos sobre las posiciones vecinas válidas para el gato desde su posición actual
            siguiente = actualizar_estado(state, nuevo_pos_gato=nuevo_pos, avanza_turno=True) #creamos un nuevo estado del juego con la nueva posición del gato, avanzando el turno 
            valor = minimax(siguiente, profundidad - 1, turno_raton=True) #llamamos recursivamente a minimax para evaluar el nuevo estado, disminuyendo la profundidad en 1 y cambiando el turno al ratón
            if valor < mejor_valor: #si el valor evaluado es menor que el mejor valor encontrado hasta ahora.
                mejor_valor = valor #actualizamos el mejor valor con el valor evaluado
        return mejor_valor #devolvemos el mejor valor encontrado para el turno del gato, que representa la mejor evaluación posible desde ese estado considerando las decisiones futuras del ratón.

#creamos funciones para determinar el mejor movimiento para el ratón 
def mejor_movimiento_raton(state: GameState, profundidad: int) -> tuple[int, int]: 
    opciones = vecinos_raton(state, state.pos_raton) #obtenemos las posiciones vecinas válidas desde la posición actual del ratón
    if not opciones: #si no hay posiciones validas se queda quieto
        return state.pos_raton

    mejor_pos = opciones[0] #inicializamos la mejor posición con la primera posición vecina válida
    mejor_valor = -10**9 #inicializamos el mejor valor con un número muy bajo para asegurarnos de que cualquier valor evaluado será mayor

    for op in opciones: #iteramos sobre las posiciones vecinas válidas para el ratón desde su posición actual
        siguiente = actualizar_estado(state, nuevo_pos_raton=op, avanza_turno=False) #creamos un nuevo estado del juego con la nueva posición del ratón, sin avanzar el turno
        puntuacion = evaluar(siguiente) #evaluamos el nuevo estado del juego para obtener su puntuación
        #print(f"Evaluando movimiento del ratón a {op} con puntuación {puntuacion}") #imprimimos el movimiento evaluado y su puntuación para depuración
        if puntuacion == 10_000: #si la puntuación es 10_000, significa que el ratón escapó en ese movimiento, lo cual es el mejor resultado posible para el ratón.
            return op #devuelve inmediatamente esa posición como el mejor movimiento para el ratón, ya que no hay nada mejor que escapar.
        else:
            valor = minimax(siguiente, profundidad - 1, turno_raton=False) #llamamos recursivamente a minimax para evaluar el nuevo estado, disminuyendo la profundidad en 1 y cambiando el turno al gato
            #print(f"Evaluando movimiento del ratón a {op} con valor {valor}") #imprimimos el movimiento evaluado y su valor para depuración
            if valor > mejor_valor: #si el valor evaluado es mayor que el mejor valor encontrado hasta ahora.
                mejor_valor = valor #actualizamos el mejor valor con el valor evaluado
                mejor_pos = op #actualizamos la mejor posición con la posición actual
            elif valor == mejor_valor: #si el valor evaluado es igual al mejor valor encontrado hasta ahora, podemos elegir entre ambos movimientos de manera aleatoria para agregar variedad a las decisiones del ratón.
                dist_op= distancia_chebyshev(op, state.pos_salida) #calculamos la distancia de chevysev desde la posición actual al objetivo (salida)    
                dist_mejor= distancia_chebyshev(mejor_pos, state.pos_salida) #calculamos la distancia de chevysev desde la mejor posición encontrada hasta ahora al objetivo (salida)
                if dist_op < dist_mejor: #si la nueva posición es más cercana al objetivo que la mejor posición encontrada hasta ahora
                    mejor_pos = op #actualizamos la mejor posición con la nueva posición

    return mejor_pos #devolvemos la mejor posición encontrada para el ratón, que es la posición vecina que maximiza la evaluación minimax considerando las decisiones futuras del gato.

#creamos funciones para determinar el mejor movimiento para el gato
def mejor_movimiento_gato(state: GameState, profundidad: int) -> tuple[int, int]:
    opciones = vecinos_gato(state, state.pos_gato) #obtenemos las posiciones vecinas válidas desde la posición actual del gato
    if not opciones: #si no hay posiciones validas se queda quieto
        return state.pos_gato

    mejor_pos = opciones[0] #inicializamos la mejor posición con la primera posición vecina válida
    mejor_valor = 10**9 #inicializamos el mejor valor con un número muy alto para asegurarnos de que cualquier valor evaluado será menor

    for op in opciones: #iteramos sobre las posiciones vecinas válidas para el gato desde su posición actual
        siguiente = actualizar_estado(state, nuevo_pos_gato=op, avanza_turno=True) #creamos un nuevo estado del juego con la nueva posición del gato, avanzando el turno
        puntuacion = evaluar(siguiente) #evaluamos el nuevo estado del juego para obtener su puntuación
        #print(f"Evaluando movimiento del gato a {op} con puntuación {puntuacion}") #imprimimos el movimiento evaluado y su puntuación para depuración
        if puntuacion == -10_000: #si la puntuación es -10_000, significa que el gato atrapó al ratón en ese movimiento, lo cual es el mejor resultado posible para el gato.
            return op #devolvemos la posición del movimiento que atrapa al ratón
        else:
            valor = minimax(siguiente, profundidad - 1, turno_raton=True) #llamamos recursivamente a minimax para evaluar el nuevo estado, disminuyendo la profundidad en 1 y cambiando el turno al ratón
            #print(f"Evaluando movimiento del gato a {op} con valor {valor}") #imprimimos el movimiento evaluado y su valor para depuración
            if valor < mejor_valor: #si el valor evaluado es menor que el mejor valor encontrado hasta ahora.
                mejor_valor = valor #actualizamos el mejor valor con el valor evaluado
                mejor_pos = op #actualizamos la mejor posición con la posición actual
            elif valor == mejor_valor: #si el valor evaluado es igual al mejor valor encontrado hasta ahora, podemos elegir entre ambos movimientos de manera aleatoria para agregar variedad a las decisiones del gato.
                dist_op= distancia_manhattan(op, state.pos_raton) #calculamos la distancia de manhattan desde la posición actual al objetivo (ratón)    
                dist_mejor= distancia_manhattan(mejor_pos, state.pos_raton) #calculamos la distancia de manhattan desde la mejor posición encontrada hasta ahora al objetivo (ratón)
                if dist_op < dist_mejor: #si la nueva posición es más cercana al objetivo que la mejor posición encontrada hasta ahora
                    mejor_pos = op #actualizamos la mejor posición con la nueva posición

    return mejor_pos #devolvemos la mejor posición encontrada para el gato, que es la posición vecina que minimiza la evaluación minimax considerando las decisiones futuras del ratón.
    
#creamos una función para mover el gato hacia el ratón utilizando la estrategia de perseguirlo, es decir, el gato se moverá hacia la posición vecina que minimice la distancia de Manhattan al ratón.
def mover_gato_perseguidor(state: GameState) -> tuple[int, int]:
    opciones = vecinos_gato(state, state.pos_gato) #obtenemos las posiciones vecinas válidas desde la posición actual del gato
    if not opciones: #si no hay posiciones validas se queda quieto
        return state.pos_gato

    mejor_opcion = opciones[0] #inicializamos la mejor opción con la primera posición vecina válida
    mejor_distancia = distancia_manhattan(mejor_opcion, state.pos_raton) #calculamos la distancia de Manhattan desde la mejor opción al ratón

    for op in opciones[1:]: #iteramos sobre las demás opciones vecinas válidas, comenzando desde la segunda posición
        d = distancia_manhattan(op, state.pos_raton) #calculamos la distancia de Manhattan desde la opción actual al ratón
        if d < mejor_distancia: #si la distancia de la opción actual es menor que la mejor distancia encontrada hasta ahora.
            mejor_opcion = op #actualizamos la mejor opción con la opción actual
            mejor_distancia = d #actualizamos la mejor distancia con la distancia de la opción actual        

    return mejor_opcion #devolvemos la mejor opción encontrada, que es la posición vecina que minimiza la distancia al ratón.

#Creamos el siguiente estado, sin modificar GameState
def actualizar_estado(
    state: GameState, #tomamos el estado actual del juego como entrada
    *, #usamos un asterisco para indicar que los siguientes parámetros deben ser pasados como argumentos con nombre, para mejorar la claridad al llamar a la función.
    nuevo_pos_raton: tuple[int, int] | None = None, #tomamos la nueva posición del ratón como un argumento opcional, si no se proporciona, se mantendrá la posición actual del ratón en el estado.
    nuevo_pos_gato: tuple[int, int] | None = None, #tomamos la nueva posición del gato como un argumento opcional, si no se proporciona, se mantendrá la posición actual del gato en el estado.
    avanza_turno: bool = False,
) -> GameState: 
    pos_raton = state.pos_raton if nuevo_pos_raton is None else nuevo_pos_raton #actualizamos la posicieon del ratón, en caso que tengamos nueva posición
    pos_gato = state.pos_gato if nuevo_pos_gato is None else nuevo_pos_gato #actualizamos la posición del gato, en caso que tengamos nueva posición
    turno = state.turno + 1 if avanza_turno else state.turno #si avanza_turno es True, incrementamos el turno en 1, de lo contrario mantenemos el mismo turno

    return GameState(
        rows=state.rows,
        cols=state.cols,
        pos_raton=pos_raton,
        pos_gato=pos_gato,
        pos_salida=state.pos_salida,
        obstaculos=state.obstaculos,
        turno=turno,
    ) 
    #devolvemos un nuevo estado del juego.
    #Este enfoque mantiene la inmutabilidad de GameState al crear un nuevo objeto en lugar de modificar el existente.

#función principal
def main() -> None:
    print("Bienvenido al juego del gato y el ratón 🐭🐱\n") #mensaje de bienvenida al juego
    print("Elegí tu personaje o presiona 3 si queres que la computadora juegue solo:\n1. Ratón\n2. Gato\n3. Computadora vs Computadora\n")
    personaje = input("Ingresa el número del personaje que deseas controlar (1, 2 o 3): ")
    while personaje not in {"1", "2", "3"}: #validamos que la entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
        print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
        personaje = input("Ingresa el número del personaje que deseas controlar (1, 2 o 3): ")
    if personaje == "1": #si el usuario eligió controlar al ratón, asignamos el nombre JERRY al ratón y TOM al gato, y luego solicitamos al usuario que elija la inteligencia del gato
        nombre_raton = input("Ingresa el nombre de tu ratón: ") #solicitamos al usuario que ingrese el nombre de su ratón
        nombre_gato = "TOM"
        print(f"Has elegido controlar a {nombre_raton} 🐭. El gato se llamará {nombre_gato} 🐱.\n")
        print("Elige la inteligencia del gato:\n1. tonto\n2. promedio\n3. genio\n")
        inteligencia_gato = input("Ingresa el número de inteligencia deseada (1, 2 o 3): ") 
        while inteligencia_gato not in {"1", "2", "3"}: #validamos que la entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
            print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
            inteligencia_gato = input("Ingresa el número de la inteligencia deseada (1, 2 o 3): ") 
        if inteligencia_gato == "1": #si el usuario eligió la inteligencia 1, asignamos un valor de 2 a la variable inteligencia
            inteligencia_gato = 2
        elif inteligencia_gato == "2": #si el usuario eligió la inteligencia 2, asignamos un valor de 5 a la variable inteligencia
            inteligencia_gato = 5
        else: #si el usuario eligió la inteligencia 3, asignamos un valor de 20 a la variable inteligencia 
            inteligencia_gato = 20
    elif personaje == "2": #si el usuario eligió controlar al gato, asignamos el nombre TOM al gato y JERRY al ratón, y luego solicitamos al usuario que elija la inteligencia del ratón
        nombre_gato = input("Ingresa el nombre de tu gato: ") #solicitamos al usuario que ingrese el nombre de su gato
        nombre_raton = "JERRY"
        print(f"Has elegido controlar a {nombre_gato} 🐱. El ratón se llamará {nombre_raton} 🐭.\n")
        print("Elige la inteligencia del ratón:\n1. tonto\n2. promedio\n3. genio\n")
        inteligencia_raton = input("Ingresa el número de inteligencia deseada (1, 2 o 3): ") 
        while inteligencia_raton not in {"1", "2", "3"}: #validamos que la entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
            print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
            inteligencia_raton = input("Ingresa el número de la inteligencia deseada (1, 2 o 3): ") 
        if inteligencia_raton == "1": #si el usuario eligió la inteligencia 1, asignamos un valor de 2 a la variable inteligencia
            inteligencia_raton = 2
        elif inteligencia_raton == "2": #si el usuario eligió la inteligencia 2, asignamos un valor de 5 a la variable inteligencia
            inteligencia_raton = 5
        else: #si el usuario eligió la inteligencia 3, asignamos un valor de 20 a la variable inteligencia
            inteligencia_raton = 20
    else: #si el usuario eligió computadora vs computadora, asignamos el nombre JERRY al ratón y TOM al gato, y luego solicitamos al usuario que elija la inteligencia de ambos personajes
        nombre_raton = "JERRY"
        nombre_gato = "TOM"
        print("Has elegido que la computadora controle ambos personajes. El ratón se llamará JERRY 🐭 y el gato se llamará TOM 🐱.\n")    
        print("Elige la inteligencia del ratón:\n1. tonto\n2. promedio\n3. genio\n")
        inteligencia_raton = input("Ingresa el número de inteligencia deseada (1, 2 o 3): ") 
        while inteligencia_raton not in {"1", "2", "3"}: #validamos que _ratonla entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
            print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
            inteligencia_raton = input("Ingresa el número de la inteligencia deseada (1, 2 o 3): ") 
        if inteligencia_raton == "1": #si el usuario eligió la inteligencia 1, asignamos un valor de 2 a la variable inteligencia
            inteligencia_raton = 2
        elif inteligencia_raton == "2": #si el usuario eligió la inteligencia 2, asignamos un valor de 5 a la variable inteligencia
            inteligencia_raton = 5
        else: #si el usuario eligió la inteligencia 3, asignamos un valor de 20 a la variable inteligencia
            inteligencia_raton = 20
        print("Elige la inteligencia del gato:\n1. tonto\n2. promedio\n3. genio\n") 
        inteligencia_gato = input("Ingresa el número de la inteligencia deseada (1, 2 o 3): ") 
        while inteligencia_gato not in {"1", "2", "3"}: #validamos que la entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
            print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
            inteligencia_gato = input("Ingresa el número de la inteligencia deseada (1, 2 o 3): ") 
        if inteligencia_gato == "1": #si el usuario eligió la inteligencia 1, asignamos un valor de 2 a la variable inteligencia
            inteligencia_gato = 2
        elif inteligencia_gato == "2": #si el usuario eligió la inteligencia 2, asignamos un valor de 5 a la variable inteligencia
            inteligencia_gato = 5
        else: #si el usuario eligió la inteligencia 3, asignamos un valor de 20 a la variable inteligencia 
            inteligencia_gato = 20
    print("Elige el tamaño del mapa:\n1. Pequeño (7x7)\n2. Estandar (9x9)\n3. Ampliado (11x11)\n") #mensaje para elegir el tamaño del mapa
    tamanho = input("Ingresa el número del tamanho deseado (1, 2 o 3): ") #solicitamos al usuario que ingrese el número del tamanho deseado
    while tamanho not in {"1", "2", "3"}: #validamos que la entrada del usuario sea válida, es decir, que sea "1", "2" o "3"
        print("Entrada no válida. Por favor, ingresa 1, 2 o 3.") #mensaje de error si la entrada no es válida
        tamanho = input("Ingresa el número del tamanho deseado (1, 2 o 3): ") #solicitamos nuevamente al usuario que ingrese el número del tamanho deseado
    if tamanho == "1": #si el usuario eligió el tamanho 1, configuramos un tablero de 7x7 con una posición inicial para el ratón, el gato, la salida y algunos obstáculos
        state = GameState(
            rows=7,
            cols=7,
            pos_raton=(6, 1),   # ratón en la pared
            pos_gato=(3, 5),    # gato libre (no en la puerta)
            pos_salida=(0, 3),  # puerta
            obstaculos=frozenset({
                (2, 1), (1, 5), (3, 2), (4, 4), (5, 2),
                }),
            turno=0,
        )
    elif tamanho == "2": #si el usuario eligió el tamanho 2, configuramos un tablero de 9x9 con una posición inicial para el ratón, el gato, la salida y algunos obstáculos
        state = GameState(
            rows=9,
            cols=9,
            pos_raton=(8, 1),   # ratón en la pared
            pos_gato=(4, 5),    # gato libre (no en la puerta)
            pos_salida=(0, 4),  # puerta
            obstaculos=frozenset({
                (0, 2), (1, 6), (2, 3), (0, 5), (3, 0), (3, 7),
                (8, 4), (5, 2), (5, 6), (6, 3), (6, 5), (7, 7),
            }),
            turno=0,
        )
    else: #si el usuario eligió el tamanho 3, configuramos un tablero de 11x11 con una posición inicial para el ratón, el gato, la salida y algunos obstáculos        
        state = GameState(
            rows=11,
            cols=11,
            pos_raton=(10, 1),  # ratón en la pared
            pos_gato=(5, 7),    # gato libre (no en la puerta)
            pos_salida=(0, 5),  # puerta
            obstaculos=frozenset({
                (1, 2), (1, 8), (2, 4), (0, 7), (3, 1), (3, 6),
                (4, 3), (4, 10), (10, 5), (6, 2), (6, 7), (7, 4), 
                (7, 9), (8, 6), (8, 0),
            }),
            turno=0,
        )
    #validate_state(state)

    print(render(state)) #imprimimos el estado inicial del juego
    print("Puntaje inicial:", evaluar(state)) #imprimimos el puntaje inicial del estado del juego

    while not terminado(state) and state.turno < limite_turnos: #mientras el juego no haya terminado y no se haya alcanzado el límite de seguridad, continuamos con los turnos del ratón y el gato
        # Turno del ratón
        if personaje == "1": #si el usuario eligió controlar al ratón, solicitamos al usuario que ingrese la dirección en la que desea mover al ratón ("w" para arriba,"a" para izquierda, "s" para abajo, "d" para derecha y "q","e", "z" y "c" para diagonales, tenemos que convertir todo en mayuscula y procesar en mayuscula para facilitar la entrada del usuario y evitar errores de mayúsculas/minúsculas.
            nuevo_raton = mover_raton_usuario(state, state.pos_raton)  #llamamos a mover_raton con el estado actual del juego, la posición actual del ratón.
        else: #si el usuario no eligió controlar al ratón, el ratón se moverá de manera aleatoria o utilizando la estrategia minimax dependiendo de la inteligencia elegida por el usuario 
            if state.turno == 0: #en el primer turno, el ratón se moverá de manera aleatoria para agregar variedad al inicio del juego, luego usará la estrategia minimax para tomar decisiones más informadas en los siguientes turnos.
                nuevo_raton = mover_aleatorio_raton(state, state.pos_raton) #llama a mover_aleatorio para obtener una nueva posición aleatoria
            elif random.randint(1, inteligencia_raton) == 1: #en los siguientes turnos, el ratón tendrá una probabilidad de 1 en "inteligencia_raton" de hacer un movimiento aleatorio, lo que agrega variedad a las decisiones del ratón dependiendo de la inteligencia elegida por el usuario.
                nuevo_raton = mover_aleatorio_raton(state, state.pos_raton) #llama a mover_aleatorio para obtener una nueva posición aleatoria
                print("\nRatón se confundió") #imprime la nueva posición del ratón después de su movimiento aleatorio
            else: #si el número aleatorio no es 1, el ratón usará la estrategia minimax para tomar
                profundidad = 4 # profundidad de búsqueda para el minimax, se puede ajustar para mejorar el rendimiento o la calidad de las decisiones del ratón
                nuevo_raton = mejor_movimiento_raton(state, profundidad) # llama a mejor_movimiento_raton para obtener la mejor posición para el ratón utilizando el algoritmo minimax con la profundidad especificada
        state = actualizar_estado(state, nuevo_pos_raton=nuevo_raton, avanza_turno=False) #actualiza el estado del juego con la nueva posición del ratón, sin avanzar el turno (avanza_turno=False)
        print("\nRatón se movió a:", state.pos_raton) #imprime la nueva posición del ratón después de su movimiento
        print("Puntaje actual:", evaluar(state)) #imprimimos el puntaje del estado del juego después del movimiento del ratón
        print(render(state)) #imprime el estado actualizado del juego después del movimiento del ratón

        if terminado(state): #si el juego ha terminado después del movimiento del ratón, salimos del bucle para mostrar el resultado final
            break

        # Turno del gato 
        if personaje == "2": #si el usuario eligió controlar al gato
            nuevo_gato = mover_gato_usuario(state, state.pos_gato)  #llamamos a mover_gato con el estado actual del juego, la posición actual del gato.
        else:   
            if random.randint(1, inteligencia_gato) == 1: #el gato tendrá una probabilidad de 1 en "inteligencia_gato" de hacer un movimiento aleatorio, lo que agrega variedad a las decisiones del gato dependiendo de la inteligencia elegida por el usuario.
                nuevo_gato = mover_aleatorio_gato(state, state.pos_gato) #llama a mover_aleatorio para obtener una nueva posición aleatoria para el gato
                print("\nGato se confundió") #imprime la nueva posición del gato después de su movimiento aleatorio
            else: #si el número aleatorio no es 1, el gato usará la estrategia minimax para tomar decisiones más informadas en su turno.
                profundidad = 4 # profundidad de búsqueda para el minimax, se puede ajustar para mejorar el rendimiento o la calidad de las decisiones del gato
                nuevo_gato = mejor_movimiento_gato(state, profundidad) # llama a mejor_movimiento_gato para obtener la mejor posición para el gato utilizando el algoritmo minimax con la profundidad especificada
        state = actualizar_estado(state, nuevo_pos_gato=nuevo_gato, avanza_turno=True) #actualiza el estado del juego con la nueva posición del gato, avanzando el turno (avanza_turno=True)
        print("\nGato se movió a:", state.pos_gato) #imprime la nueva posición del gato después de su movimiento
        print("Puntaje actual:", evaluar(state)) #imprimimos el puntaje del estado del juego después del movimiento del ratón
        print(render(state)) #imprime el estado actualizado del juego después del movimiento del gato

    # Resultado final una vez que el juego ha terminado o se ha alcanzado el límite de seguridad, mostramos el resultado final indicando si el ratón escapó, si el gato atrapó al ratón o si se llegó al límite de seguridad sin un resultado claro.
    if escapado(state):
        print(f"\nGAME OVER \nResultado: {nombre_raton} ESCAPÓ ✅")
    elif capturado(state):
        print(f"\nGAME OVER \nResultado: {nombre_gato} ATRAPÓ a {nombre_raton} ✅")
    else:
        print(f"\nGAME OVER \nResultado: {nombre_gato} y {nombre_raton} murieron de agotamiento.")

#inicialmos el programa llamando a la función principal
if __name__ == "__main__":
    main()    
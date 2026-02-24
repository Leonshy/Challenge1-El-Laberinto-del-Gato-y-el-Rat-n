# README.md — Laberinto del Gato y el Ratón (Minimax)

## 1. Descripción del proyecto
Este proyecto implementa un juego/simulador en consola de persecución entre un gato y un ratón en un tablero bidimensional.
Objetivo del juego:
Ratón (MAX): escapar llegando a una salida fija en el borde (pos_salida).
Gato (MIN): atrapar al ratón (pos_gato == pos_raton).
La lógica de decisión principal está basada en el algoritmo Minimax, aplicado a ambos jugadores (ratón y gato), con una función de evaluación heurística.
El juego incluye:
modo usuario vs IA (controlando ratón o gato)
modo IA vs IA
niveles de “inteligencia” (mezcla de movimientos aleatorios + Minimax)
mapas de distintos tamaños
renderizado en consola con emojis (🐭, 🐱, 🚪, 📦)

## 2. Funcionalidades principales

**Terreno de juego**
Tablero bidimensional modelado con GameState (dataclass inmutable).
Posiciones definidas para:
pos_raton
pos_gato
pos_salida (puerta fija en el borde)
Obstáculos (obstaculos) usando frozenset.

**Reglas de movimiento**
Ratón: 8 direcciones (incluye diagonales) → DIRECCIONES_RATON
Gato: 4 direcciones (arriba/abajo/izquierda/derecha) → DIRECCIONES_GATO
El gato no puede entrar en la puerta (pos_salida).

**Comportamiento inteligente**
Movimientos aleatorios (mover_aleatorio_raton, mover_aleatorio_gato)
Estrategia simple de persecución (mover_gato_perseguidor)
Decisiones con Minimax:
minimax(...)
mejor_movimiento_raton(...)
mejor_movimiento_gato(...)

**Finalización del juego**
El juego termina cuando:
escapado(state) → el ratón llega a la salida
capturado(state) → el gato atrapa al ratón
o se alcanza un límite de seguridad (limite_turnos) para evitar bucles infinitos

## 3. Tecnologías
Librerías usadas
dataclasses (estándar de Python)
random (estándar de Python)
__future__.annotations (estándar de Python)
No se utilizan librerías externas de IA ni motores de juego.

## 4. Cómo ejecutar
Requisitos
Python 3.10+ (recomendado)
Ejecución
python eldgyer.py

## 5. Cómo jugar (controles)
Al iniciar, el programa permite elegir:
Controlar al Ratón
Controlar al Gato
Computadora vs Computadora
Controles del ratón (8 direcciones)
W = arriba
A = izquierda
S = abajo
D = derecha
Q = diagonal arriba-izquierda
E = diagonal arriba-derecha
Z = diagonal abajo-izquierda
C = diagonal abajo-derecha
Controles del gato (4 direcciones)
W, A, S, D

## 6. Lógica de IA (resumen)
Minimax (aplicado a ambos)
Ratón = MAX: busca maximizar el score
Gato = MIN: busca minimizar el score
Heurística (evaluar)
Para estados no terminales, el score se calcula con:
distancia del gato al ratón (Manhattan)
menos distancia del ratón a la salida (Chebyshev)
Esto favorece que el ratón:
esté lejos del gato
y cerca de la salida
Desempate (tie-breaker)
En caso de empate de valor Minimax:
Ratón: prefiere la jugada que lo deja más cerca de la salida
Gato: prefiere la jugada que lo deja más cerca del ratón
Esto reduce comportamientos erráticos (como retroceder sin necesidad).

## 7. Notas de implementación
Lo más importante del diseño
Estado del juego centralizado en GameState
Creación de nuevos estados con actualizar_estado(...) (sin mutar el estado actual)
Diferenciación clara de movimientos:
ratón (8 direcciones)
gato (4 direcciones)
Minimax aplicado a ambos jugadores
Observaciones útiles
La heurística influye directamente en el estilo de juego
En algunos mapas pueden darse partidas largas si varias jugadas tienen scores similares
El desempate ayuda a que las decisiones sean más consistentes

## 8. Estructura lógica del archivo
Constantes de movimiento (DIRECCIONES_RATON, DIRECCIONES_GATO)
GameState
Funciones utilitarias (en_limite, bloqueado, en_borde)
Vecinos (vecinos_raton, vecinos_gato)
Render (render)
Estados terminales (capturado, escapado, terminado)
Distancias (distancia_manhattan, distancia_chebyshev)
Evaluación (evaluar)
Movimientos aleatorios / usuario
Minimax + selección de mejor movimiento
actualizar_estado
main()

## 9. Limitaciones actuales / mejoras futuras
Limitaciones
La heurística puede generar partidas largas en ciertos mapas
No hay poda alfa-beta (optimización)
validate_state puede quedar desactivada en algunas versiones de prueba
Algunas entradas de usuario pueden refactorizarse para reducir repetición
Mejoras futuras
Poda alpha-beta
Más mapas / generación procedural
Guardar estadísticas (victorias ratón/gato)
Configuración de dificultad (profundidad de Minimax)
Tests unitarios para funciones clave (vecinos_*, evaluar, terminado)

## 10. Autoría
Desarrollado como un proyecto en Python enfocado en modelado de estados, decisiones por turnos e inteligencia de juego con Minimax.
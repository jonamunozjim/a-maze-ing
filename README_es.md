*Este proyecto ha sido creado como parte del currículo de 42 por jmunoz-j, apaniagu.*

<div align="right">
  <strong>Languages:</strong>
  <a href="README.md">English</a> ｜ 
  <a href="README_es.md">Español</a>
</div>

# A-Maze-Ing

## Descripción

**A-Maze-Ing** es un generador de laberintos, solucionador de caminos más cortos y visualizador interactivo en terminal escrito en Python (`3.10+`). Lee los parámetros del laberinto desde un archivo de configuración, genera tanto un laberinto perfecto (un único camino entre la entrada y la salida) como un tablero jugable con bucles (estilo Pac-Man), exporta la cuadrícula en codificación hexadecimal de muros junto con la entrada, la salida y el camino más corto, y renderiza el resultado de forma interactiva en la terminal.

La lógica principal de generación y búsqueda de caminos está aislada dentro de un paquete reutilizable llamado `mazegen` para que pueda compilarse, instalarse mediante `pip` e importarse en otros proyectos, mientras que `a_maze_ing.py` orquesta la validación por línea de comandos (CLI), el análisis de la configuración, la gestión de advertencias/errores, la escritura de archivos de salida y el menú interactivo.

## Instrucciones

### 1. Entorno y Dependencias

Crea y activa un entorno virtual, luego instala el paquete en modo editable junto con `flake8`, `mypy` y `build`:

```bash
make venv
source venv/bin/activate
make install
```

> **Nota de empaquetado (`pyproject.toml`):** `project.license` está configurado como una cadena de texto (`"MIT"`) junto con `license-files = ["LICENSE.md"]` para mantener la compatibilidad con la validación moderna de `setuptools` durante `make install` y `make build`.

### 2. Ejecución del Programa

Ejecuta el punto de entrada pasando un archivo de configuración como argumento (en el repositorio se incluye un archivo `config.txt` por defecto):

```bash
make run
# o directamente:
python3 a_maze_ing.py config.txt
```

### 3. Depuración, Linting y Limpieza

```bash
make debug        # Ejecutar bajo pdb con config.txt
make lint         # Ejecutar comprobaciones de flake8 y mypy
make lint-strict  # Ejecutar flake8 y mypy --strict
make clean        # Eliminar caché, bytecode y archivos generados en la compilación
```

### 4. Compilación del Paquete `mazegen`

Genera el paquete distribuible wheel y el archivo fuente (`mazegen-*.whl` / `mazegen-*.tar.gz`) desde la raíz del repositorio:

```bash
make build
```

### 5. Controles Interactivos y Funcionalidades

* **Menú Principal (`a_maze_ing.py`):**
  * `1`: Regenerar un nuevo laberinto con una nueva semilla aleatoria.
  * `2`: Mostrar u ocultar el camino más corto (marcadores `· `) en la cuadrícula.
  * `3`: Cambiar el modo de generación entre camino único (`PERFECT=True`) y tablero con bucles (`PERFECT=False`, modo Pac-Man).
  * `4`: Rotar los colores de los muros (códigos de color ANSI `31`–`36`).
  * `5`: Abrir el submenú de selección de temas (`1. Retro Terminal`, `2. Galaxy`, `3. Space Invaders`) con validación de entrada.
  * `6`: Entrar en el modo jugable (`W` arriba, `S` abajo, `A` izquierda, `D` derecha, `0` volver al menú), incluyendo una animación de celebración al llegar a la salida.
  * `7`: Salir del programa y restaurar el estado de la pantalla/cursor de la terminal.
* **Flujos de Advertencias y Errores:** Los avisos de generación (como una cuadrícula demasiado pequeña para el patrón centrado `"42"` o celdas de entrada/salida superpuestas) se recopilan en `MazeGenerator.warning` tras ejecutar `generate()` y se muestran mediante `print_warning`, mientras que los errores fatales en `exit_with_error` se escriben en `sys.stderr`.

## Formato del Archivo de Configuración

El archivo de configuración utiliza un par `CLAVE=VALOR` por línea. Las líneas vacías y las que comienzan con `#` se ignoran (los comentarios `#` en línea y las claves duplicadas o desconocidas generan errores).

### Claves Obligatorias

| Clave | Descripción | Ejemplo |
| :--- | :--- | :--- |
| `WIDTH` | Ancho del laberinto en número de celdas (entero positivo) | `WIDTH=10` |
| `HEIGHT` | Alto del laberinto en número de celdas (entero positivo) | `HEIGHT=10` |
| `ENTRY` | Coordenadas `x,y` de la celda de entrada dentro de los límites y distintas de `EXIT` | `ENTRY=1,3` |
| `EXIT` | Coordenadas `x,y` de la celda de salida dentro de los límites y distintas de `ENTRY` | `EXIT=2,3` |
| `OUTPUT_FILE` | Ruta del archivo de salida donde se escriben la cuadrícula hexadecimal y la solución | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` para un laberinto de camino único o `False` para un tablero jugable con bucles | `PERFECT=False` |

### Claves Opcionales

* `SEED`: Semilla entera para una generación aleatoria reproducible (si se omite, se genera una semilla aleatoria).

## Algoritmo de Generación de Laberintos

* **Algoritmo elegido:** *Recursive backtracker* (excavación aleatoria en profundidad sobre una cuadrícula de máscaras de bits donde los bits `1`, `2`, `4` y `8` representan los muros cerrados `NORTE`, `ESTE`, `SUR` y `OESTE`) para construir un árbol de expansión, seguido de la apertura de bucles y reducción de callejones sin salida en el modo no perfecto (`Pac-Man`), además de Búsqueda en Anchura (`BFS`) para calcular el camino más corto desde la entrada hasta la salida.

* **Por qué lo elegimos:** El *recursive backtracker* produce de forma natural un laberinto conectado de camino único cuando `PERFECT=True`, respetando al mismo tiempo las celdas prebloqueadas para el patrón centrado `"42"` (cuando las dimensiones son de al menos `9` de ancho por `7` de alto y no colisionan con la entrada/salida). Cuando `PERFECT=False`, abrir pasillos en las esquinas/centro, añadir bucles aleatorios y romper callejones sin salida de 3 muros crea conectividad de múltiples rutas, revirtiendo cualquier apertura de muro que pudiera crear un área abierta de $3 \times 3$.

## Reutilización de Código (`mazegen`)

Módulo reutilizable de generación y resolución de laberintos.

### Instalación

Instala el paquete compilado (`.whl` o `.tar.gz`) o instálalo en modo editable desde el repositorio:

```bash
# Instalar desde el paquete wheel compilado
pip install mazegen-1.0.0-py3-none-any.whl

# O instalar desde la distribución fuente
pip install mazegen-1.0.0.tar.gz

# O instalar en modo editable para desarrollo local
pip install -e .
```

### Uso Rápido

Importa los componentes del generador y el solucionador en tu proyecto de Python:

```python
from mazegen import MazeGenerator, MazeSolver

# Ejemplo de inicialización (ajusta los parámetros según tu API)
generator = MazeGenerator(width=20, height=20)
maze = generator.generate()

solver = MazeSolver(maze)
solution = solver.solve()
```

### Compilación desde el Código Fuente

Para generar los archivos de distribución (`.whl` y `.tar.gz`) de forma local utilizando el módulo estándar `build` de Python:

```bash
pip install build
python3 -m build
```

Los artefactos generados se guardarán en el directorio `dist/`.

Consulta el archivo `LICENSE.md` en la raíz del repositorio para conocer los términos de reutilización y distribución.

## Cuadrícula Visual y Modo Jugable (`visualizer.py`)

* **Expansión de la cuadrícula (`maze_grid` a `visual_grid`):** La cuadrícula lógica de máscaras de bits de tamaño `width x height` (`maze_grid`) se expande a una cuadrícula de caracteres de `(2 * height + 1) x (2 * width + 1)` (`visual_grid`). Cada celda lógica `(x, y)` se mapea a coordenadas impares `(2 * x + 1, 2 * y + 1)`, mientras que las posiciones intermedias adyacentes representan muros o pasillos abiertos según los bits `NORTH`, `EAST`, `SOUTH` y `WEST` de la celda, junto con la entrada, la salida, las celdas `"42"` y los marcadores del camino más corto (`· `) cuando están activados.
* **Actualizaciones en modo jugable:** Cuando `playable` está activo, el icono del jugador comienza en la celda de entrada y se mueve con `W`, `A`, `S` y `D` a través de los pasillos abiertos válidos. En cada paso, se restaura el contenido guardado de la celda anterior (`prev_cell`), se guarda el símbolo existente de la celda de destino en `prev_cell`, se dibuja el icono del jugador en la nueva posición y, al alcanzar la salida, se activa la animación de finalización.

## Arquitectura

```mermaid
flowchart TD
    subgraph CFG["1. Entrada y Configuración"]
        C1["config.txt<br/>CLAVE=VALOR"] --> C2["config_parser.py<br/>Valida WIDTH, HEIGHT, ENTRY,<br/>EXIT, OUTPUT, PERFECT, SEED"]
    end

    subgraph ORCH["2. Orquestador CLI: a_maze_ing.py"]
        O1["Punto de entrada CLI y Menú<br/>Valida argumentos, errores stderr,<br/>menú interactivo 1-7"]
    end

    subgraph PKG["3. Paquete Reutilizable: mazegen"]
        G1["MazeGenerator.generate()<br/>Cuadrícula WxH, máscaras N/E/S/O,<br/>patrón '42' y advertencias"]
        G2["MazeGenerator.solve()<br/>BFS desde ENTRY hasta EXIT<br/>('N', 'E', 'S', 'W')"]
        G1 --> G2
    end

    subgraph EXP["4. Exportación y Auditoría"]
        E1["output_writer.py<br/>maze.txt: HEX + E/S + camino"]
        E2["maze_analyzer.py<br/>Comprobaciones de coherencia y bucles"]
    end

    subgraph VIS["5. Visualización: visualizer.py"]
        V1["maze_grid -> visual_grid<br/>(2*H+1) x (2*W+1) en coords impares"]
        V2["themes.py<br/>Retro, Galaxy, Space Invaders"]
        V3["key_input.py<br/>TTY frente a alternativa input()"]
    end

    subgraph PLAY["6. Modo Jugable"]
        P1["Movimiento WASD<br/>Valida paso, usa prev_cell<br/>y restaura celda anterior"]
        P2["Estado de Victoria<br/>Animación al alcanzar EXIT"]
        P1 --> P2
    end

    C2 -->|"MazeConfig"| O1
    O1 -->|"config"| G1
    G1 -->|"grid, blocked_42, warning"| O1
    G2 -->|"solution_str"| O1
    O1 -->|"grid + path"| E1
    O1 -->|"grid, path, theme"| V1
    V2 -.-> V1
    V3 -.-> P1
    V1 -->|"playable"| P1
```

## Equipo y Gestión del Proyecto

* **Roles del equipo:** `jmunoz-j` y `apaniagu` colaboraron en la implementación, configuración/análisis sintáctico, renderizado visual, empaquetado y pruebas de A-Maze-Ing.

* ***jmunoz-j***: Analizador de configuración y gestión de errores, orquestador CLI (`a_maze_ing.py`) y exportación del archivo de laberinto en hexadecimal (`output_writer.py`).

* ***apaniagu***: Algoritmo de generación de laberintos, resolución del camino más corto (`solve()`), gestión del patrón `"42"` y el paquete reutilizable `mazegen`.

* **Responsabilidades compartidas (`jmunoz-j` y `apaniagu`):** Visualización (incluyendo temas), entrada de teclado/terminal, `Makefile`, pruebas finales y `README.md`.

* **Cronograma planificado frente al progreso real:** El desarrollo avanzó desde el análisis de configuración, generación de laberintos por máscaras de bits, resolución mediante BFS y exportación hexadecimal, hasta la visualización interactiva ANSI, temas, modo jugable, empaquetado con `Makefile`/`pyproject.toml`, y correcciones de errores específicas en los flujos del menú, cumplimiento de `flake8`/`mypy`, ciclo de vida de `MazeGenerator.warning` y salida por `stderr`.

* **Herramientas utilizadas:** Python 3 (`venv`), `make`, `pip`, `setuptools` (`build`), `flake8`, `mypy`, `pdb`, `termios`/`tty` y Git.

## Recursos

* Documentación de Python sobre `dataclasses`, `collections.deque`, `random`, `sys` y control de terminal (`termios`, `tty`, secuencias de escape ANSI).

* Documentación de empaquetado en Python (`pyproject.toml`, `setuptools`, PEP 621 / PEP 639) y referencias sobre recorrido de grafos (Búsqueda en Profundidad / *recursive backtracker* y Búsqueda en Anchura).

* **Uso de IA:** Se utilizaron herramientas de IA durante el desarrollo para depurar problemas de formato de `flake8`, resolver errores de configuración de licencia en `pyproject.toml`, refinar el manejo de advertencias de `MazeGenerator` y el uso del flujo `stderr`, revisar casos límite y estructurar la documentación. Todo el código, las pruebas y los cambios finales fueron revisados y verificados por el equipo.
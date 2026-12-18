"""Definición modular de trazos para las letras personalizadas del Grupo 5B.

Cada letra se representa como una lista de trazos (polilíneas) en coordenadas
normalizadas (u, v) dentro de [0.0, 1.0] x [0.0, 1.0], donde:
  - u avanza hacia la derecha (eje +X en turtlesim)
  - v avanza hacia arriba (eje +Y en turtlesim)

Entre trazos distintos el controlador levanta el lápiz (/turtle1/set_pen off=1),
se desplaza al inicio del siguiente trazo y vuelve a bajar el lápiz (off=0).

Iniciales del Grupo 5B (Robótica 2026-II):
  - Ariel Giovanni Cárdenas Santisteban -> A, G, C, S
  - Kennet Jared Cruz Machuca           -> K, J, C, M
"""

from typing import Dict, List, Tuple

Point2D = Tuple[float, float]
Stroke = List[Point2D]

# Tamaño por defecto de cada letra en unidades del lienzo de turtlesim (11.08 x 11.08)
DEFAULT_LETTER_WIDTH = 1.6
DEFAULT_LETTER_HEIGHT = 2.4


def _build_letter_A() -> List[Stroke]:
    """Trazo de la letra A (Ariel): dos piernas diagonales y barra central."""
    return [
        [(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)],
        [(0.22, 0.42), (0.78, 0.42)],
    ]


def _build_letter_G() -> List[Stroke]:
    """Trazo de la letra G (Giovanni): contorno rectangular redondeado y barra interior."""
    return [
        [
            (0.95, 0.85),
            (0.75, 1.0),
            (0.25, 1.0),
            (0.0, 0.8),
            (0.0, 0.2),
            (0.25, 0.0),
            (0.85, 0.0),
            (1.0, 0.15),
            (1.0, 0.48),
            (0.55, 0.48),
        ]
    ]


def _build_letter_C() -> List[Stroke]:
    """Trazo de la letra C (Cárdenas / Cruz): arco abierto hacia la derecha."""
    return [
        [
            (1.0, 0.85),
            (0.75, 1.0),
            (0.25, 1.0),
            (0.0, 0.8),
            (0.0, 0.2),
            (0.25, 0.0),
            (0.75, 0.0),
            (1.0, 0.15),
        ]
    ]


def _build_letter_S() -> List[Stroke]:
    """Trazo de la letra S (Santisteban): doble curva estilizada."""
    return [
        [
            (0.95, 0.88),
            (0.75, 1.0),
            (0.22, 1.0),
            (0.0, 0.82),
            (0.0, 0.62),
            (0.22, 0.50),
            (0.78, 0.50),
            (1.0, 0.36),
            (1.0, 0.16),
            (0.78, 0.0),
            (0.22, 0.0),
            (0.0, 0.12),
        ]
    ]


def _build_letter_K() -> List[Stroke]:
    """Trazo de la letra K (Kennet): asta vertical y dos diagonales."""
    return [
        [(0.0, 0.0), (0.0, 1.0)],
        [(0.95, 1.0), (0.0, 0.5), (1.0, 0.0)],
    ]


def _build_letter_J() -> List[Stroke]:
    """Trazo de la letra J (Jared): barra superior y gancho inferior."""
    return [
        [(0.15, 1.0), (1.0, 1.0)],
        [(0.65, 1.0), (0.65, 0.22), (0.45, 0.0), (0.15, 0.0), (0.0, 0.22)],
    ]


def _build_letter_M() -> List[Stroke]:
    """Trazo de la letra M (Machuca): polilínea continua de cuatro segmentos."""
    return [
        [(0.0, 0.0), (0.0, 1.0), (0.5, 0.45), (1.0, 1.0), (1.0, 0.0)],
    ]


LETTER_BUILDERS: Dict[str, List[Stroke]] = {
    'A': _build_letter_A(),
    'G': _build_letter_G(),
    'C': _build_letter_C(),
    'S': _build_letter_S(),
    'K': _build_letter_K(),
    'J': _build_letter_J(),
    'M': _build_letter_M(),
}


def get_letter_strokes(
    letter: str,
    origin_x: float,
    origin_y: float,
    width: float = DEFAULT_LETTER_WIDTH,
    height: float = DEFAULT_LETTER_HEIGHT,
) -> List[Stroke]:
    """Convierte los trazos normalizados de una letra a coordenadas del lienzo.

    Ajusta el origen (esquina inferior izquierda) para asegurar que la letra
    permanezca dentro de los límites seguros de la ventana de turtlesim.
    """
    if letter not in LETTER_BUILDERS:
        raise ValueError(f'Letra no soportada: {letter}')

    # Mantener margen seguro respecto a los bordes de turtlesim (0.0 a 11.08)
    safe_x = max(1.0, min(origin_x, 10.0 - width))
    safe_y = max(1.0, min(origin_y, 10.0 - height))

    world_strokes: List[Stroke] = []
    for stroke in LETTER_BUILDERS[letter]:
        world_strokes.append(
            [(safe_x + u * width, safe_y + v * height) for (u, v) in stroke]
        )
    return world_strokes

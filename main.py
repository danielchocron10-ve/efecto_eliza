# Autores: John Llanos y Daniel Chocron
# Propósito: punto de entrada del programa; crea a Eliza y la inicia.

from cliente_api import ClienteAPI
from eliza import Eliza
from gestor_archivos import GestorArchivos


def main() -> None:
    """Crea a Eliza con sus colaboradores externos y la inicia.

    ClienteAPI y GestorArchivos se crean aquí y se entregan a Eliza porque
    la relación con ellos es de asociación: existen fuera de Eliza.

    Returns:
        None.

    Eficiencia:
        O(1) propio; el trabajo real ocurre en Eliza.iniciar(). No usa
        estructuras de datos porque solo conecta los objetos principales.
    """
    eliza = Eliza(ClienteAPI(), GestorArchivos())
    eliza.iniciar()


if __name__ == "__main__":
    main()

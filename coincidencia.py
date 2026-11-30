# Autores: John Llanos y Daniel Chocron
# Propósito: agrupar el resultado de encontrar una frase clave en la entrada.

from __future__ import annotations


class Coincidencia:
    """Resultado de una búsqueda: qué grupo, qué frase y qué palabra.

    Attributes:
        grupo: GrupoEntrada que coincidió.
        frase: FraseClave encontrada.
        palabra: Palabra capturada por el comodín, o None.

    Eficiencia:
        Ocupa O(1): guarda referencias, no copias. Es más clara que una
        tupla porque cada dato tiene nombre.
    """

    def __init__(self, grupo: GrupoEntrada, frase: FraseClave,
                 palabra: str | None = None) -> None:
        """Crea la coincidencia.

        Args:
            grupo: Grupo de entrada que coincidió.
            frase: Frase clave encontrada.
            palabra: Palabra capturada por el comodín, si existe.

        Returns:
            None.

        Eficiencia:
            O(1), solo asigna tres referencias.
        """
        self.grupo = grupo
        self.frase = frase
        self.palabra = palabra

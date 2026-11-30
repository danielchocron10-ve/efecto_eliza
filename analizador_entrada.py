# Autores: John Llanos y Daniel Chocron
# Propósito: revisar la entrada del usuario según las prioridades.

from __future__ import annotations

from coincidencia import Coincidencia
from frase_clave import FraseClave
from grupos import GrupoEntrada


class AnalizadorEntrada:
    """Convierte el texto del usuario en una lista de coincidencias.

    Attributes:
        __grupos: Grupos de entrada ordenados por prioridad (agregación).

    Eficiencia:
        Lista ordenada una sola vez: recorrerla respeta las prioridades y
        permite detenerse en el primer grupo que coincide.
    """

    def __init__(self, grupos: list[GrupoEntrada]) -> None:
        """Crea el analizador con grupos que vienen de la API.

        Args:
            grupos: Grupos de entrada.

        Returns:
            None.

        Eficiencia:
            O(G log G), por ordenar G grupos una sola vez.
        """
        self.__grupos = sorted(grupos, key=lambda grupo: grupo.prioridad)

    def normalizar(self, texto: str) -> str:
        """Pasa el texto a minúsculas, sin tildes ni signos de puntuación.

        Args:
            texto: Texto original.

        Returns:
            Palabras normalizadas separadas por un espacio.

        Eficiencia:
            O(c), con c caracteres. Reutiliza FraseClave para que la entrada
            y las frases se normalicen exactamente igual.
        """
        return " ".join(FraseClave(texto).patron)

    def analizar(self, texto: str) -> list[Coincidencia]:
        """Busca la coincidencia principal y, además, la freudiana.

        Args:
            texto: Texto original del usuario.

        Returns:
            Lista con la coincidencia de mayor prioridad y, si es distinta,
            la freudiana. Vacía si no hay coincidencias.

        Eficiencia:
            O(F·n·m) en el peor caso, con F frases en total, n palabras del
            texto y m palabras por frase. Se detiene en el primer grupo.
        """
        if not self.normalizar(texto):
            return []
        resultado = []
        for grupo in self.__grupos:
            coincidencia = grupo.buscar(texto)
            if coincidencia is not None:
                resultado.append(coincidencia)
                break  # Regla general: no se revisan las prioridades siguientes.
        # Excepción de la prioridad 3: se revisa siempre para detectar personas.
        freudiana = self.__buscar_freudiano(texto)
        if freudiana is not None and all(c.grupo is not freudiana.grupo for c in resultado):
            resultado.append(freudiana)
        return resultado

    def __buscar_freudiano(self, texto: str) -> Coincidencia | None:
        """Revisa el grupo de prioridad 3.

        Args:
            texto: Texto original del usuario.

        Returns:
            La coincidencia freudiana, o None.

        Eficiencia:
            O(G + F3·n·m): ubica el grupo y revisa sus F3 frases.
        """
        for grupo in self.__grupos:
            if grupo.accion == "actualizar relaciones":
                return grupo.buscar(texto)
        return None

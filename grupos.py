# Autores: John Llanos y Daniel Chocron
# Propósito: definir los grupos de frases de entrada y de mensajes de salida.

from __future__ import annotations

import random

from coincidencia import Coincidencia
from frase_clave import FraseClave


class GrupoFrases:
    """Superclase con los datos comunes de un grupo del JSON.

    Attributes:
        _nombre: Nombre del grupo, igual al del JSON.
        _prioridad: Prioridad del grupo.
        _accion: Acción especial del grupo, o None.

    Eficiencia:
        Ocupa O(1). La herencia evita repetir estos datos en las subclases.
    """

    def __init__(self, nombre: str, prioridad: int, accion: str | None = None) -> None:
        """Crea el grupo.

        Args:
            nombre: Nombre del grupo.
            prioridad: Prioridad del grupo.
            accion: Acción especial, si existe.

        Returns:
            None.

        Eficiencia:
            O(1), solo asigna atributos.
        """
        self._nombre = nombre
        self._prioridad = prioridad
        self._accion = accion

    @property
    def nombre(self) -> str:
        """Devuelve el nombre del grupo (solo lectura).

        Returns:
            Nombre del grupo.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._nombre

    @property
    def prioridad(self) -> int:
        """Devuelve la prioridad del grupo (solo lectura).

        Returns:
            Prioridad del grupo.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._prioridad

    @property
    def accion(self) -> str | None:
        """Devuelve la acción del grupo (solo lectura).

        Returns:
            Acción del grupo o None.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._accion

    def es_despedida(self) -> bool:
        """Indica si este grupo termina el programa.

        Returns:
            True si la acción es "Fin del programa".

        Eficiencia:
            O(k), con k caracteres de la acción; es una comparación corta.
        """
        return self._accion == "Fin del programa"


class GrupoEntrada(GrupoFrases):
    """Grupo de frases clave que se buscan en la entrada.

    Attributes:
        __frases: Frases clave creadas por este grupo (composición).

    Eficiencia:
        Usa una lista porque las frases se recorren en el orden del JSON;
        no hace falta acceso por clave.
    """

    def __init__(self, nombre: str, prioridad: int, accion: str | None,
                 textos: list[str]) -> None:
        """Crea el grupo y sus frases clave.

        Args:
            nombre: Nombre del grupo.
            prioridad: Prioridad del grupo.
            accion: Acción especial, si existe.
            textos: Textos de las frases clave.

        Returns:
            None.

        Eficiencia:
            O(F·c), con F frases de c caracteres; se hace una sola vez.
        """
        super().__init__(nombre, prioridad, accion)
        self.__frases = [FraseClave(texto) for texto in textos]

    @property
    def frases(self) -> tuple[FraseClave, ...]:
        """Devuelve las frases del grupo sin permitir modificar la lista.

        Returns:
            Tupla con las frases.

        Eficiencia:
            O(F), porque copia las F referencias a una tupla.
        """
        return tuple(self.__frases)

    def buscar(self, texto: str) -> Coincidencia | None:
        """Busca la primera frase del grupo que aparezca en el texto.

        Args:
            texto: Texto del usuario.

        Returns:
            Una Coincidencia, o None si ninguna frase aparece.

        Eficiencia:
            O(F·n·m) en el peor caso; termina en la primera coincidencia.
        """
        for frase in self.__frases:
            if frase.coincide(texto):
                return Coincidencia(self, frase, frase.extraer_palabra(texto))
        return None


class GrupoSalida(GrupoFrases):
    """Grupo de mensajes posibles de respuesta.

    Attributes:
        __mensajes: Mensajes del grupo.

    Eficiencia:
        Usa una lista porque random.choice necesita acceso por índice en O(1).
    """

    def __init__(self, nombre: str, prioridad: int, accion: str | None,
                 mensajes: list[str]) -> None:
        """Crea el grupo de salida.

        Args:
            nombre: Nombre del grupo.
            prioridad: Prioridad del grupo.
            accion: Acción especial, si existe.
            mensajes: Mensajes posibles; no debe estar vacía.

        Returns:
            None.

        Raises:
            ValueError: Si no hay mensajes.

        Eficiencia:
            O(M), porque copia los M mensajes para proteger la lista interna.
        """
        super().__init__(nombre, prioridad, accion)
        if not mensajes:
            raise ValueError(f"El grupo {nombre} no tiene mensajes.")
        self.__mensajes = list(mensajes)

    def elegir_mensaje(self) -> str:
        """Elige un mensaje al azar.

        Returns:
            Uno de los mensajes del grupo.

        Eficiencia:
            O(1), porque la lista permite acceso directo por índice.
        """
        return random.choice(self.__mensajes)

# Autores: John Llanos y Daniel Chocron
# Propósito: guardar y cargar en texto la información de las personas.

from __future__ import annotations

import os

from persona import Persona


class GestorArchivos:
    """Persistencia en archivos de texto UTF-8.

    Formato: una línea por persona, con cuatro campos separados por TAB:

        TIPO<TAB>relacion<TAB>nombre<TAB>origen

    TIPO es USUARIO o RELACION y un dato desconocido se escribe "-". El
    tabulador es un separador seguro porque nombres, lugares y relaciones se
    guardan como palabras, sin espacios en blanco. Ejemplo:

        USUARIO<TAB>usuario<TAB>John<TAB>Caracas
        RELACION<TAB>abuela<TAB>Alicia<TAB>-

    Attributes:
        __carpeta: Carpeta donde se guardan las conversaciones.

    Eficiencia:
        Lee y escribe en O(p), con p personas; el formato por líneas permite
        saltar una línea dañada sin perder las demás.
    """

    def __init__(self, carpeta: str | None = None) -> None:
        """Crea el gestor.

        Args:
            carpeta: Carpeta de trabajo. Por defecto, "conversaciones" junto
                al código.

        Returns:
            None.

        Eficiencia:
            O(r), con r caracteres en la ruta.
        """
        base = os.path.dirname(os.path.abspath(__file__))
        self.__carpeta = carpeta or os.path.join(base, "conversaciones")

    def existe(self, nombre: str) -> bool:
        """Indica si existe un archivo en la carpeta.

        Args:
            nombre: Nombre del archivo, por ejemplo "John.txt".

        Returns:
            True si el archivo existe.

        Eficiencia:
            O(1) desde el programa; la búsqueda la hace el sistema operativo.
        """
        return os.path.isfile(self.__ruta(nombre))

    def guardar(self, base: BaseConocimiento) -> None:
        """Guarda al usuario y a las personas de la base.

        Escribe primero un archivo temporal y luego lo reemplaza, para que
        una falla a mitad de la escritura no dañe el archivo anterior.

        Args:
            base: Base de conocimiento que se guarda.

        Returns:
            None.

        Raises:
            OSError: Si no se puede escribir; lo maneja Eliza.

        Eficiencia:
            O(p·c), con p personas de c caracteres por línea.
        """
        os.makedirs(self.__carpeta, exist_ok=True)
        ruta = self.__ruta(base.usuario.nombre_archivo())
        temporal = f"{ruta}.tmp"
        try:
            with open(temporal, "w", encoding="utf-8", newline="\n") as archivo:
                archivo.write(base.usuario.a_linea() + "\n")
                for persona in base.personas:
                    archivo.write(persona.a_linea() + "\n")
            os.replace(temporal, ruta)
        except OSError:
            if os.path.exists(temporal):
                os.remove(temporal)
            raise

    def cargar(self, nombre: str) -> list[Persona]:
        """Carga las personas de un archivo y salta las líneas dañadas.

        Args:
            nombre: Nombre del archivo.

        Returns:
            Lista de personas válidas; vacía si no se pudo leer.

        Eficiencia:
            O(L·c), con L líneas de c caracteres. Lee línea por línea para
            no mantener todo el texto en memoria.
        """
        personas = []
        danadas = 0
        try:
            with open(self.__ruta(nombre), "r", encoding="utf-8") as archivo:
                for linea in archivo:
                    if not linea.strip():
                        continue
                    try:
                        personas.append(Persona.desde_linea(linea))
                    except ValueError:
                        danadas += 1
        except (OSError, UnicodeDecodeError):
            print(f"Aviso: no se pudo leer {nombre}. Continúo sin esos datos.")
            return []
        if danadas:
            print(f"Aviso: se ignoraron {danadas} línea(s) dañada(s) en {nombre}.")
        return personas

    def __ruta(self, nombre: str) -> str:
        """Construye la ruta de un archivo dentro de la carpeta.

        Args:
            nombre: Nombre del archivo.

        Returns:
            Ruta completa. basename impide salir de la carpeta.

        Eficiencia:
            O(r), con r caracteres en la ruta.
        """
        return os.path.join(self.__carpeta, os.path.basename(nombre))

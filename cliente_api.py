# Autores: John Llanos y Daniel Chocron
# Propósito: descargar los JSON del repositorio y convertirlos en objetos.

from __future__ import annotations

import json
import urllib.request

from frase_clave import FraseClave
from grupos import GrupoEntrada, GrupoSalida


class ClienteAPI:
    """Acceso por HTTP GET a los datos del proyecto.

    Attributes:
        __url_base: URL de la carpeta que contiene los JSON.

    Eficiencia:
        Cada archivo se descarga una sola vez al iniciar, por lo que la
        conversación no depende de la red.
    """

    def __init__(self, url_base: str =
                 "https://raw.githubusercontent.com/FernandoSapient/BPTSP05_2627-1/main/") -> None:
        """Crea el cliente.

        Args:
            url_base: URL de la carpeta con los archivos JSON.

        Returns:
            None.

        Eficiencia:
            O(u), con u caracteres en la URL.
        """
        self.__url_base = url_base.rstrip("/") + "/"

    def obtener_json(self, archivo: str) -> dict:
        """Descarga un archivo JSON y lo convierte en diccionario.

        Args:
            archivo: Nombre sin extensión, por ejemplo "entrada".

        Returns:
            El contenido del JSON.

        Raises:
            ConnectionError: Si falla la descarga o el JSON no es válido.

        Eficiencia:
            O(b), con b bytes descargados. El diccionario da acceso a cada
            grupo por nombre en O(1) promedio.
        """
        url = f"{self.__url_base}{archivo}.json"
        try:
            with urllib.request.urlopen(url, timeout=10) as respuesta:
                contenido = respuesta.read().decode("utf-8-sig")
            datos = json.loads(contenido)
        # urllib puede dejar pasar errores de varias capas (URL, red, HTTP, JSON).
        # KeyboardInterrupt no entra aquí porque no hereda de Exception.
        except Exception as error:
            raise ConnectionError(f"No se pudo obtener {archivo}.json") from error
        if not isinstance(datos, dict):
            raise ConnectionError(f"{archivo}.json no tiene el formato esperado.")
        return datos

    def cargar_entrada(self) -> list[GrupoEntrada]:
        """Crea los grupos de entrada ordenados por prioridad.

        Returns:
            Lista de GrupoEntrada de la prioridad 1 a la 12.

        Raises:
            ConnectionError: Si la descarga falla.
            ValueError: Si un grupo tiene una estructura inválida.

        Eficiencia:
            O(F·c + G log G): crea F frases y ordena G grupos una sola vez.
        """
        grupos = []
        for nombre, datos in self.obtener_json("entrada").items():
            textos = self.__leer_frases(nombre, datos)
            prioridad = datos.get("Prioridad")
            if not isinstance(prioridad, int):
                raise ValueError(f"El grupo {nombre} no tiene prioridad válida.")
            grupos.append(GrupoEntrada(nombre, prioridad, datos.get("Acción"), textos))
        return sorted(grupos, key=lambda grupo: grupo.prioridad)

    def cargar_salida(self) -> dict[str, GrupoSalida]:
        """Crea los grupos de salida indexados por nombre.

        Returns:
            Diccionario {nombre: GrupoSalida}.

        Raises:
            ConnectionError: Si la descarga falla.
            ValueError: Si falta "Conversacional" o un grupo es inválido.

        Eficiencia:
            O(M), con M mensajes. El diccionario permite ubicar la respuesta
            de un grupo en O(1) promedio.
        """
        grupos = {}
        for nombre, datos in self.obtener_json("salida").items():
            mensajes = self.__leer_frases(nombre, datos)
            grupos[nombre] = GrupoSalida(
                nombre, datos.get("Prioridad", 0), datos.get("Acción"), mensajes
            )
        if "Conversacional" not in grupos:
            raise ValueError("Falta el grupo Conversacional en salida.json.")
        return grupos

    def cargar_reconocedores(self, archivo: str) -> dict:
        """Separa las preguntas y las frases de reconocimiento de un JSON.

        Args:
            archivo: "personas" o "lugares".

        Returns:
            Diccionario con las claves "preguntas" (dict[str, list[str]]) y
            "frases" (dict[str, list[FraseClave]]).

        Raises:
            ConnectionError: Si la descarga falla.
            ValueError: Si falta alguna de las preguntas o un grupo es inválido.

        Eficiencia:
            O(F·c), con F frases. Los diccionarios dan acceso O(1) promedio
            a cada grupo.
        """
        preguntas = {}
        frases = {}
        for nombre, datos in self.obtener_json(archivo).items():
            textos = self.__leer_frases(nombre, datos)
            if nombre.startswith("Preguntar"):
                preguntas[nombre] = textos
            elif nombre.startswith("Reconocer"):
                frases[nombre] = [FraseClave(texto) for texto in textos]
        if not {"Preguntar usuario", "Preguntar relación"} <= set(preguntas):
            raise ValueError(f"Faltan preguntas en {archivo}.json.")
        return {"preguntas": preguntas, "frases": frases}

    @staticmethod
    def __leer_frases(nombre: str, datos: dict) -> list[str]:
        """Valida un grupo del JSON y devuelve sus frases.

        Args:
            nombre: Nombre del grupo, para el mensaje de error.
            datos: Diccionario del grupo.

        Returns:
            Lista de frases del grupo.

        Raises:
            ValueError: Si "Frases clave" no es una lista de textos no vacía.

        Eficiencia:
            O(F), con F frases; revisa cada una una vez.
        """
        frases = datos.get("Frases clave") if isinstance(datos, dict) else None
        if not isinstance(frases, list) or not frases:
            raise ValueError(f"El grupo {nombre} no tiene frases.")
        if not all(isinstance(frase, str) for frase in frases):
            raise ValueError(f"El grupo {nombre} tiene frases inválidas.")
        return frases

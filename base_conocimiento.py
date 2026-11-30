# Autores: John Llanos y Daniel Chocron
# Propósito: almacenar y completar los datos de las personas mencionadas.

from __future__ import annotations

import re

from frase_clave import FraseClave
from persona import Persona, Usuario


class BaseConocimiento:
    """Información recopilada sobre el usuario y sus relaciones.

    Attributes:
        __usuario: Usuario de la conversación (composición).
        __personas: Personas mencionadas (composición).
        __frases_nombre: Frases para reconocer nombres.
        __frases_lugar: Frases para reconocer lugares y gentilicios.
        __pendiente: Pregunta abierta (persona, campo), o None.

    Eficiencia:
        Usa una lista porque una conversación menciona pocas personas y
        conserva el orden para preguntar; buscar en ella es O(p).
    """

    def __init__(self, frases_nombre: dict[str, list[FraseClave]],
                 frases_lugar: dict[str, list[FraseClave]]) -> None:
        """Crea la base con un usuario vacío.

        Args:
            frases_nombre: Grupos "Reconocer usuario" y "Reconocer relación".
            frases_lugar: Grupos "Reconocer lugar" y "Reconocer gentilicio".

        Returns:
            None.

        Eficiencia:
            O(F log F), por ordenar las F frases una sola vez.
        """
        self.__usuario = Usuario()
        self.__personas = []
        self.__frases_nombre = BaseConocimiento.__ordenar(frases_nombre)
        self.__frases_lugar = BaseConocimiento.__ordenar(frases_lugar)
        self.__pendiente = None

    @property
    def usuario(self) -> Usuario:
        """Devuelve al usuario (solo lectura).

        Returns:
            El usuario de la conversación.

        Eficiencia:
            O(1), acceso directo.
        """
        return self.__usuario

    @property
    def personas(self) -> tuple[Persona, ...]:
        """Devuelve las personas sin permitir modificar la lista interna.

        Returns:
            Tupla de personas.

        Eficiencia:
            O(p), porque copia p referencias.
        """
        return tuple(self.__personas)

    @property
    def pendiente(self) -> tuple[Persona, str] | None:
        """Devuelve la pregunta abierta (solo lectura).

        Returns:
            Tupla (persona, campo), o None.

        Eficiencia:
            O(1), acceso directo.
        """
        return self.__pendiente

    def registrar_relacion(self, relacion: str) -> Persona:
        """Devuelve la persona con esa relación y la crea si no existe.

        Args:
            relacion: Relación, por ejemplo "mi abuela" o "jefe".

        Returns:
            La persona registrada.

        Raises:
            ValueError: Si la relación queda vacía.

        Eficiencia:
            O(p), por la búsqueda lineal; agregar al final es O(1) amortizado.
        """
        persona = self.buscar(relacion)
        if persona is not None:
            return persona
        limpia = BaseConocimiento.__limpiar_relacion(relacion)
        if not limpia:
            raise ValueError("La relación no puede estar vacía.")
        persona = Persona(limpia)
        self.__personas.append(persona)
        return persona

    def buscar(self, relacion: str) -> Persona | None:
        """Busca una persona por relación, sin importar tildes ni determinante.

        Args:
            relacion: Relación buscada.

        Returns:
            La persona, o None si no existe.

        Eficiencia:
            O(p·c), con p personas y relaciones de c caracteres. Una lista
            basta porque p es pequeño.
        """
        clave = BaseConocimiento.__clave(relacion)
        for persona in self.__personas:
            if BaseConocimiento.__clave(persona.relacion) == clave:
                return persona
        return None

    def persona_incompleta(self) -> Persona | None:
        """Devuelve a quien le falte algún dato, empezando por el usuario.

        Returns:
            La primera persona incompleta, o None.

        Eficiencia:
            O(p), recorre la lista hasta la primera incompleta.
        """
        if not self.__usuario.esta_completa():
            return self.__usuario
        for persona in self.__personas:
            if not persona.esta_completa():
                return persona
        return None

    def preguntar(self, p: Persona, campo: str) -> None:
        """Recuerda qué dato se acaba de preguntar.

        Args:
            p: Persona sobre la que se pregunta.
            campo: "nombre" u "origen".

        Returns:
            None.

        Eficiencia:
            O(1). Guardar el pendiente evita buscar a quién responde el usuario.
        """
        self.__pendiente = (p, campo)

    def guardar_respuesta(self, texto: str) -> bool:
        """Interpreta la respuesta a la pregunta pendiente.

        Args:
            texto: Respuesta original del usuario.

        Returns:
            True si guardó el dato. Si no es válido, la pregunta sigue abierta.

        Eficiencia:
            O(R·n·m), con R frases de reconocimiento, n palabras y m por frase.
        """
        if self.__pendiente is None:
            return False
        persona, campo = self.__pendiente
        dato = self.__extraer_dato(persona, campo, texto)
        if dato is None or not BaseConocimiento.__es_dato_valido(dato):
            return False
        dato = BaseConocimiento.__capitalizar(dato)
        if campo == "nombre":
            persona.nombre = dato
        else:
            persona.origen = dato
        self.__pendiente = None
        return True

    def fusionar(self, personas: list[Persona]) -> None:
        """Agrega los datos cargados de un archivo.

        Si un dato está en ambos lados gana el de la conversación actual,
        porque es el más reciente; del archivo solo se rellenan campos vacíos.

        Args:
            personas: Personas leídas del archivo.

        Returns:
            None.

        Eficiencia:
            O(a·p), con a personas del archivo y p en memoria.
        """
        for cargada in personas:
            if isinstance(cargada, Usuario):
                actual = self.__usuario
            else:
                actual = self.buscar(cargada.relacion)
                if actual is None:
                    self.__personas.append(cargada)
                    continue
            if actual.nombre is None:
                actual.nombre = cargada.nombre
            if actual.origen is None:
                actual.origen = cargada.origen

    def __extraer_dato(self, persona: Persona, campo: str, texto: str) -> str | None:
        """Busca el dato con las frases de reconocimiento.

        Args:
            persona: Persona sobre la que se preguntó.
            campo: "nombre" u "origen".
            texto: Respuesta del usuario.

        Returns:
            Palabra capturada; si ninguna frase coincide, la primera palabra.

        Eficiencia:
            O(R·n·m); se detiene en la primera frase que captura un dato.
        """
        if campo == "nombre":
            # "Preguntar usuario" pasa a "Reconocer usuario" por polimorfismo.
            clave = persona.clave_pregunta().replace("Preguntar", "Reconocer")
            frases = self.__frases_nombre.get(clave, [])
        else:
            frases = (self.__frases_lugar.get("Reconocer lugar", [])
                      + self.__frases_lugar.get("Reconocer gentilicio", []))
        for frase in frases:
            palabra = frase.extraer_palabra(texto)
            if palabra is not None:
                return palabra
        palabras = FraseClave(texto).palabras
        return palabras[0] if palabras else None

    @staticmethod
    def __ordenar(grupos: dict[str, list[FraseClave]]) -> dict[str, list[FraseClave]]:
        """Ordena cada grupo de la frase más larga a la más corta.

        Así "es un *" se prueba antes que "es *" y no se captura "un".

        Args:
            grupos: Frases por grupo.

        Returns:
            Nuevo diccionario con las listas ordenadas.

        Eficiencia:
            O(F log F), una sola vez al crear la base.
        """
        return {
            nombre: sorted(frases, key=lambda frase: len(frase.patron), reverse=True)
            for nombre, frases in grupos.items()
        }

    @staticmethod
    def __limpiar_relacion(relacion: str) -> str:
        """Quita el determinante y unifica sinónimos de una relación.

        Args:
            relacion: Por ejemplo "mi abuela" o "mamá".

        Returns:
            Relación lista para mostrar, por ejemplo "abuela" o "madre".

        Eficiencia:
            O(c), con c caracteres; los sinónimos se consultan en O(1).
        """
        palabras = [palabra.lower() for palabra in FraseClave(relacion).palabras]
        while palabras and palabras[0] in {"mi", "la", "el", "tu", "su"}:
            palabras.pop(0)
        limpia = " ".join(palabras)
        sinonimos = {"mama": "madre", "papa": "padre"}
        return sinonimos.get(" ".join(FraseClave(limpia).patron), limpia)

    @staticmethod
    def __clave(relacion: str) -> str:
        """Calcula la forma comparable de una relación.

        Args:
            relacion: Relación original.

        Returns:
            Relación limpia, en minúsculas y sin tildes.

        Eficiencia:
            O(c), con c caracteres.
        """
        return " ".join(FraseClave(BaseConocimiento.__limpiar_relacion(relacion)).patron)

    @staticmethod
    def __es_dato_valido(dato: str) -> bool:
        """Indica si un nombre o lugar contiene solo letras.

        Args:
            dato: Palabra candidata.

        Returns:
            True si son letras, con guion o apóstrofo interno. Esto también
            impide nombres de archivo peligrosos.

        Eficiencia:
            O(c), con c caracteres.
        """
        return re.fullmatch(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", dato) is not None

    @staticmethod
    def __capitalizar(dato: str) -> str:
        """Corrige la capitalización sin dañar nombres como "McDonald".

        Args:
            dato: Palabra original.

        Returns:
            Palabra capitalizada si venía toda en minúsculas o mayúsculas.

        Eficiencia:
            O(c), con c caracteres.
        """
        return dato.title() if dato.islower() or dato.isupper() else dato

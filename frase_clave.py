# Autores: John Llanos y Daniel Chocron
# Propósito: representar una frase clave y compararla por palabras completas.

from __future__ import annotations

import re
import unicodedata


class FraseClave:
    """Frase que se busca en un texto, con comodín '*' opcional.

    Attributes:
        __texto: Frase tal como viene en el JSON.
        __tiene_comodin: True si la frase contiene '*'.
        __palabras: Palabras originales de la frase, sin el '*'.
        __patron: Las mismas palabras normalizadas, listas para comparar.

    Eficiencia:
        Guarda el patrón en una tupla: es inmutable, ocupa O(m) y permite
        comparar por rebanadas en O(m), con m palabras en la frase.
    """

    def __init__(self, texto: str) -> None:
        """Crea la frase y calcula su patrón una sola vez.

        Args:
            texto: Frase original, por ejemplo "es mi *".

        Returns:
            None.

        Eficiencia:
            O(c), con c caracteres. Precalcular evita normalizar la frase
            en cada mensaje del usuario.
        """
        self.__texto = texto
        self.__tiene_comodin = "*" in texto
        # El '*' no es una palabra para el tokenizador: no forma parte de la búsqueda.
        self.__palabras = FraseClave.__tokenizar(texto)
        self.__patron = tuple(
            FraseClave.__normalizar_palabra(palabra) for palabra in self.__palabras
        )

    @property
    def texto(self) -> str:
        """Devuelve la frase original (solo lectura).

        Returns:
            El texto de la frase.

        Eficiencia:
            O(1), acceso directo al atributo.
        """
        return self.__texto

    @property
    def tiene_comodin(self) -> bool:
        """Indica si la frase tiene comodín (solo lectura).

        Returns:
            True si contiene '*'.

        Eficiencia:
            O(1), el valor ya está calculado.
        """
        return self.__tiene_comodin

    @property
    def palabras(self) -> tuple[str, ...]:
        """Devuelve las palabras originales, sin signos ni '*'.

        Returns:
            Tupla de palabras con su capitalización original.

        Eficiencia:
            O(1); la tupla es inmutable y se puede compartir sin copiarla.
        """
        return self.__palabras

    @property
    def patron(self) -> tuple[str, ...]:
        """Devuelve las palabras normalizadas de la frase.

        Returns:
            Tupla de palabras en minúsculas y sin tildes.

        Eficiencia:
            O(1); la tupla se calculó al crear la frase.
        """
        return self.__patron

    def coincide(self, texto: str) -> bool:
        """Indica si la frase aparece en el texto como palabras completas.

        Args:
            texto: Texto del usuario.

        Returns:
            True si hay coincidencia. Con comodín exige una palabra siguiente.

        Eficiencia:
            O(n·m), con n palabras en el texto y m en la frase. Comparar
            listas de palabras evita que "no" coincida dentro de "noche".
        """
        return self.__buscar_posicion(texto)[0] != -1

    def extraer_palabra(self, texto: str) -> str | None:
        """Devuelve la palabra inmediatamente posterior a la frase.

        Args:
            texto: Texto del usuario.

        Returns:
            La palabra con su capitalización original, o None si la frase
            no tiene comodín o no coincide.

        Eficiencia:
            O(n·m) por la búsqueda; leer la palabra en la lista es O(1).
        """
        posicion, palabras = self.__buscar_posicion(texto)
        if posicion == -1 or not self.__tiene_comodin:
            return None
        return palabras[posicion]

    def __buscar_posicion(self, texto: str) -> tuple[int, tuple[str, ...]]:
        """Busca la frase y calcula el índice de la palabra que le sigue.

        Args:
            texto: Texto del usuario.

        Returns:
            Tupla (índice siguiente o -1, palabras originales del texto).

        Eficiencia:
            O(n·m): prueba cada inicio posible y compara hasta m palabras.
            Las frases son cortas, así que no hace falta un índice invertido.
        """
        originales = FraseClave.__tokenizar(texto)
        normalizadas = tuple(
            FraseClave.__normalizar_palabra(palabra) for palabra in originales
        )
        largo = len(self.__patron)
        if largo == 0:
            return -1, originales
        for inicio in range(len(normalizadas) - largo + 1):
            if normalizadas[inicio:inicio + largo] == self.__patron:
                siguiente = inicio + largo
                # Con comodín, si el texto termina aquí la frase NO coincide.
                if not self.__tiene_comodin or siguiente < len(normalizadas):
                    return siguiente, originales
        return -1, originales

    @staticmethod
    def __tokenizar(texto: str) -> tuple[str, ...]:
        """Separa un texto en palabras y descarta los signos de puntuación.

        Args:
            texto: Texto que se va a separar.

        Returns:
            Tupla de palabras; conserva guiones y apóstrofos internos.

        Eficiencia:
            O(c), con c caracteres; la expresión regular recorre el texto
            una vez.
        """
        compuesto = unicodedata.normalize("NFC", texto)
        return tuple(re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", compuesto))

    @staticmethod
    def __normalizar_palabra(palabra: str) -> str:
        """Pasa una palabra a minúsculas y le quita las tildes.

        Args:
            palabra: Palabra original.

        Returns:
            Palabra normalizada. Conserva la ñ, que es otra letra en español.

        Eficiencia:
            O(c), con c caracteres en la palabra.
        """
        separada = unicodedata.normalize("NFD", palabra.casefold())
        # U+0303 es la virgulilla: quitarla convertiría "año" en "ano".
        sin_tildes = "".join(
            caracter
            for caracter in separada
            if unicodedata.category(caracter) != "Mn" or caracter == "̃"
        )
        return unicodedata.normalize("NFC", sin_tildes)

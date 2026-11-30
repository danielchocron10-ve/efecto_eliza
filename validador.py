# Autores: John Llanos y Daniel Chocron
# Propósito: validar toda la entrada que escribe el usuario.


class Validador:
    """Utilidad con métodos estáticos para validar texto.

    Eficiencia:
        No guarda estado, así que ocupa O(1) y no necesita instancias.
    """

    @staticmethod
    def pedir_texto(mensaje: str) -> str:
        """Pide texto hasta recibir una entrada válida.

        Args:
            mensaje: Mensaje que se muestra al usuario.

        Returns:
            El texto válido, sin espacios en los extremos.

        Raises:
            EOFError: Si se acaba la entrada; lo maneja Eliza.
            KeyboardInterrupt: Si el usuario pulsa Ctrl+C; lo maneja Eliza.

        Eficiencia:
            O(i·c), con i intentos de c caracteres. Un ciclo es más seguro
            que la recursión porque los intentos no llenan la pila.
        """
        while True:
            try:
                texto = input(mensaje)
            except UnicodeDecodeError:
                print("No pude leer ese texto. Inténtalo de nuevo.")
                continue
            if Validador.es_valido(texto):
                return texto.strip()
            print("Necesito que escribas algo con letras o números. Inténtalo de nuevo.")

    @staticmethod
    def es_valido(texto: str) -> bool:
        """Indica si el texto tiene al menos una letra o un número.

        Args:
            texto: Texto que se revisa.

        Returns:
            True si es una cadena con contenido útil.

        Eficiencia:
            O(c) en el peor caso; any() se detiene en el primer carácter útil.
        """
        return isinstance(texto, str) and any(caracter.isalnum() for caracter in texto)

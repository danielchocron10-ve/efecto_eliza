# Autores: John Llanos y Daniel Chocron
# Propósito: representar a las personas mencionadas y al usuario.

from __future__ import annotations


class Persona:
    """Persona mencionada en la conversación.

    Attributes:
        _nombre: Nombre de la persona, o None.
        _origen: Lugar de origen o gentilicio, o None.
        _relacion: Relación con el usuario, por ejemplo "abuela".

    Eficiencia:
        Ocupa O(1) campos. Atributos con nombre son más claros que una tupla
        y permiten completar los datos durante la conversación.
    """

    def __init__(self, relacion: str, nombre: str | None = None,
                 origen: str | None = None) -> None:
        """Crea una persona.

        Args:
            relacion: Relación con el usuario.
            nombre: Nombre, si se conoce.
            origen: Lugar de origen, si se conoce.

        Returns:
            None.

        Eficiencia:
            O(1), solo asigna atributos.
        """
        self._nombre = nombre
        self._origen = origen
        self._relacion = relacion

    @property
    def nombre(self) -> str | None:
        """Devuelve el nombre.

        Returns:
            Nombre o None.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str | None) -> None:
        """Actualiza el nombre sin exponer el atributo protegido.

        Args:
            valor: Nuevo nombre.

        Returns:
            None.

        Eficiencia:
            O(1), una asignación.
        """
        self._nombre = valor

    @property
    def origen(self) -> str | None:
        """Devuelve el lugar de origen.

        Returns:
            Origen o None.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._origen

    @origen.setter
    def origen(self, valor: str | None) -> None:
        """Actualiza el origen sin exponer el atributo protegido.

        Args:
            valor: Nuevo origen.

        Returns:
            None.

        Eficiencia:
            O(1), una asignación.
        """
        self._origen = valor

    @property
    def relacion(self) -> str:
        """Devuelve la relación (solo lectura).

        Returns:
            Relación con el usuario.

        Eficiencia:
            O(1), acceso directo.
        """
        return self._relacion

    def esta_completa(self) -> bool:
        """Indica si ya se conocen el nombre y el origen.

        Returns:
            True si no falta ningún dato.

        Eficiencia:
            O(1), revisa dos campos.
        """
        return self.dato_faltante() is None

    def dato_faltante(self) -> str | None:
        """Indica el siguiente dato que hay que preguntar.

        Returns:
            "nombre", "origen" o None si está completa.

        Eficiencia:
            O(1), revisa dos campos en orden fijo.
        """
        if self._nombre is None:
            return "nombre"
        if self._origen is None:
            return "origen"
        return None

    def clave_pregunta(self) -> str:
        """Devuelve la clave del JSON para preguntar por esta persona.

        Returns:
            "Preguntar relación".

        Eficiencia:
            O(1). El polimorfismo evita preguntar por el tipo del objeto.
        """
        return "Preguntar relación"

    def a_linea(self) -> str:
        """Convierte la persona en una línea del archivo.

        Formato: TIPO<TAB>relacion<TAB>nombre<TAB>origen. Un dato vacío se
        escribe "-".

        Returns:
            Línea sin salto de línea final.

        Eficiencia:
            O(c), con c caracteres en total. El tabulador es seguro porque
            los datos son palabras y nunca contienen espacios en blanco.
        """
        tipo = "USUARIO" if isinstance(self, Usuario) else "RELACION"
        campos = [tipo, self._relacion, self._nombre, self._origen]
        return "\t".join("-" if campo is None else " ".join(campo.split()) for campo in campos)

    @staticmethod
    def desde_linea(linea: str) -> Persona:
        """Reconstruye una Persona o un Usuario desde una línea del archivo.

        Args:
            linea: Línea con el formato de a_linea().

        Returns:
            Un Usuario si el tipo es USUARIO; si no, una Persona.

        Raises:
            ValueError: Si la línea está mal formada.

        Eficiencia:
            O(c), con c caracteres; separa la línea una sola vez.
        """
        campos = [campo.strip() for campo in linea.rstrip("\r\n").split("\t")]
        if len(campos) != 4:
            raise ValueError("La línea debe tener 4 campos.")
        tipo, relacion, nombre, origen = campos
        if not relacion or relacion == "-" or not nombre or not origen:
            raise ValueError("La línea tiene campos vacíos.")
        nombre_final = None if nombre == "-" else nombre
        origen_final = None if origen == "-" else origen
        if tipo == "USUARIO" and relacion == "usuario":
            return Usuario(nombre_final, origen_final)
        if tipo == "RELACION":
            return Persona(relacion, nombre_final, origen_final)
        raise ValueError("Tipo de persona desconocido.")


class Usuario(Persona):
    """Persona que conversa con ELIZA.

    Eficiencia:
        Reutiliza por herencia los campos y métodos de Persona, O(1) en memoria.
    """

    def __init__(self, nombre: str | None = None, origen: str | None = None) -> None:
        """Crea al usuario con la relación fija "usuario".

        Args:
            nombre: Nombre, si se conoce.
            origen: Lugar de origen, si se conoce.

        Returns:
            None.

        Eficiencia:
            O(1), delega en Persona.
        """
        super().__init__("usuario", nombre, origen)

    def clave_pregunta(self) -> str:
        """Devuelve la clave del JSON para preguntar al usuario.

        Returns:
            "Preguntar usuario".

        Eficiencia:
            O(1). Sobrescribe el método de Persona (polimorfismo).
        """
        return "Preguntar usuario"

    def nombre_archivo(self) -> str:
        """Devuelve el nombre del archivo de este usuario.

        Returns:
            "<Nombre>.txt", o "usuario.txt" si no dio su nombre.

        Eficiencia:
            O(c), con c caracteres del nombre; el conjunto de nombres
            reservados se consulta en O(1).
        """
        if self._nombre is None:
            return "usuario.txt"
        # Windows no permite estos nombres de archivo, aunque lleven extensión.
        if self._nombre.upper() in {"CON", "PRN", "AUX", "NUL"}:
            return f"{self._nombre}_.txt"
        return f"{self._nombre}.txt"

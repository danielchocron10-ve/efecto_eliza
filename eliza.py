# Autores: John Llanos y Daniel Chocron
# Propósito: coordinar los módulos y llevar el ciclo de la conversación.

from __future__ import annotations

from analizador_entrada import AnalizadorEntrada
from base_conocimiento import BaseConocimiento
from cliente_api import ClienteAPI
from coincidencia import Coincidencia
from constructor_salida import ConstructorSalida
from gestor_archivos import GestorArchivos
from validador import Validador


class Eliza:
    """Chatbot psicoterapeuta basado en coincidencia de patrones.

    Attributes:
        __api: Cliente de datos (asociación).
        __analizador: Analizador de entrada (composición).
        __base: Base de conocimiento (composición).
        __constructor: Constructor de salida (composición).
        __archivos: Gestor de archivos (asociación).
        __activo: True mientras siga la conversación.

    Eficiencia:
        Guarda una referencia a cada módulo, O(1), y delega en ellos.
    """

    def __init__(self, api: ClienteAPI, archivos: GestorArchivos) -> None:
        """Recibe los colaboradores externos.

        Las partes de composición se crean en iniciar(), cuando ya están
        disponibles los datos de la API.

        Args:
            api: Cliente de la API.
            archivos: Gestor de archivos.

        Returns:
            None.

        Eficiencia:
            O(1), solo asigna referencias.
        """
        self.__api = api
        self.__analizador = None
        self.__base = None
        self.__constructor = None
        self.__archivos = archivos
        self.__activo = False

    @property
    def base(self) -> BaseConocimiento | None:
        """Devuelve la base de conocimiento (solo lectura).

        Returns:
            La base, o None antes de iniciar.

        Eficiencia:
            O(1), acceso directo.
        """
        return self.__base

    @property
    def activo(self) -> bool:
        """Indica si la conversación sigue activa (solo lectura).

        Returns:
            True si sigue activa.

        Eficiencia:
            O(1), acceso directo.
        """
        return self.__activo

    def iniciar(self) -> None:
        """Descarga los datos y comienza la conversación.

        Returns:
            None.

        Eficiencia:
            O(B + F·c) al preparar, con B bytes y F frases; después depende
            de la longitud de la conversación.
        """
        try:
            if self.__preparar():
                self.conversar()
        except KeyboardInterrupt:
            print("\nPrograma interrumpido.")

    def conversar(self) -> None:
        """Lee mensajes y responde hasta una despedida o interrupción.

        Returns:
            None.

        Eficiencia:
            O(t·A), con t turnos y A el costo de procesar cada mensaje.
        """
        self.__activo = True
        print("ELIZA: Hola, soy ELIZA. ¿Qué te trae por aquí?")
        try:
            while self.__activo:
                texto = Validador.pedir_texto("Tú: ")
                print(f"ELIZA: {self.procesar(texto)}")
        except (KeyboardInterrupt, EOFError):
            print("\nELIZA: Terminemos por hoy.")
        # Único punto de salida: despedida, Ctrl+C y fin de entrada guardan igual.
        self.__despedirse()

    def procesar(self, texto: str) -> str:
        """Decide la respuesta para un mensaje del usuario.

        Args:
            texto: Mensaje validado.

        Returns:
            Respuesta de ELIZA.

        Eficiencia:
            O(F·n·m + p·r), por analizar frases y consultar personas.
        """
        coincidencias = self.__analizador.analizar(texto)
        # La despedida va antes del pendiente: "adiós" nunca se guarda como nombre.
        if any(c.grupo.es_despedida() for c in coincidencias):
            self.__activo = False
            return self.__constructor.responder(coincidencias, self.__base)
        self.__registrar_personas(coincidencias)
        if self.__base.pendiente is not None:
            return self.__atender_pendiente(texto)
        return self.__constructor.responder(coincidencias, self.__base)

    def __despedirse(self) -> None:
        """Guarda los datos y termina la conversación.

        Returns:
            None.

        Eficiencia:
            O(p·c), por escribir p personas.
        """
        self.__activo = False
        try:
            self.__archivos.guardar(self.__base)
            print(f"(Datos guardados en {self.__base.usuario.nombre_archivo()})")
        except OSError:
            print("No se pudieron guardar los datos de esta sesión.")

    def __preparar(self) -> bool:
        """Descarga los JSON y crea las partes de Eliza.

        Returns:
            True si todo quedó listo.

        Eficiencia:
            O(B + F·c), con B bytes descargados y F frases creadas una vez.
        """
        try:
            entrada = self.__api.cargar_entrada()
            salida = self.__api.cargar_salida()
            nombres = self.__api.cargar_reconocedores("personas")
            lugares = self.__api.cargar_reconocedores("lugares")
        except (ConnectionError, ValueError):
            print("No se pudieron cargar los datos de ELIZA. "
                  "Revisa tu conexión a internet e inténtalo de nuevo.")
            return False
        self.__analizador = AnalizadorEntrada(entrada)
        self.__constructor = ConstructorSalida(
            salida, nombres["preguntas"], lugares["preguntas"]
        )
        self.__base = BaseConocimiento(nombres["frases"], lugares["frases"])
        return True

    def __registrar_personas(self, coincidencias: list[Coincidencia]) -> None:
        """Registra a la persona indicada por una coincidencia freudiana.

        Args:
            coincidencias: Coincidencias del mensaje.

        Returns:
            None.

        Eficiencia:
            O(k·p·r), con k coincidencias (máximo 2) y p personas.
        """
        for c in coincidencias:
            if c.grupo.accion != "actualizar relaciones":
                continue
            # Con comodín la relación es la palabra capturada; si no, la frase.
            if c.palabra is None:
                self.__base.registrar_relacion(c.frase.texto)
            elif c.palabra.isalpha():
                try:
                    self.__base.registrar_relacion(c.palabra)
                except ValueError:
                    # "es mi la": la palabra capturada no nombra ninguna relación.
                    continue

    def __atender_pendiente(self, texto: str) -> str:
        """Guarda la respuesta a la pregunta abierta.

        Args:
            texto: Respuesta del usuario.

        Returns:
            Confirmación, o la pregunta repetida si el dato no es válido.

        Eficiencia:
            O(R·n·m), más O(a·p) si hay que cargar un archivo.
        """
        persona, campo = self.__base.pendiente
        if not self.__base.guardar_respuesta(texto):
            return f"No entendí ese dato. {self.__constructor.responder([], self.__base)}"
        confirmacion = self.__constructor.confirmar()
        if persona is self.__base.usuario and campo == "nombre":
            return confirmacion + self.__cargar_usuario()
        return confirmacion

    def __cargar_usuario(self) -> str:
        """Carga el archivo del usuario si ya existe.

        Returns:
            Texto de bienvenida si se cargaron datos; si no, cadena vacía.

        Eficiencia:
            O(L·c + a·p), por leer el archivo y fusionar personas.
        """
        nombre_archivo = self.__base.usuario.nombre_archivo()
        if not self.__archivos.existe(nombre_archivo):
            return ""
        personas = self.__archivos.cargar(nombre_archivo)
        if not personas:
            return ""
        self.__base.fusionar(personas)
        return f" Qué bueno verte de nuevo, {self.__base.usuario.nombre}."

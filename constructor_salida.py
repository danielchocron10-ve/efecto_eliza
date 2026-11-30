# Autores: John Llanos y Daniel Chocron
# Propósito: construir la respuesta que ELIZA muestra al usuario.

from __future__ import annotations

import random

from grupos import GrupoSalida
from persona import Persona


class ConstructorSalida:
    """Elige o arma el mensaje de respuesta.

    Attributes:
        __grupos: Los 13 grupos de salida por nombre (agregación).
        __preguntas_nombre: Preguntas de nombre por tipo de persona.
        __preguntas_lugar: Preguntas de lugar por tipo de persona.

    Eficiencia:
        Los diccionarios ubican un grupo o tipo de pregunta en O(1) promedio.
    """

    def __init__(self, grupos: dict[str, GrupoSalida],
                 preguntas_nombre: dict[str, list[str]],
                 preguntas_lugar: dict[str, list[str]]) -> None:
        """Crea el constructor con datos que vienen de la API.

        Args:
            grupos: Grupos de salida por nombre.
            preguntas_nombre: Preguntas de personas.json.
            preguntas_lugar: Preguntas de lugares.json.

        Returns:
            None.

        Eficiencia:
            O(1), guarda referencias sin copiar los mensajes.
        """
        self.__grupos = grupos
        self.__preguntas_nombre = preguntas_nombre
        self.__preguntas_lugar = preguntas_lugar

    def responder(self, c: list[Coincidencia], b: BaseConocimiento) -> str:
        """Construye la respuesta para las coincidencias del mensaje.

        Args:
            c: Coincidencias, con la de mayor prioridad primero.
            b: Base de conocimiento.

        Returns:
            Mensaje para el usuario.

        Eficiencia:
            O(p·r) en el peor caso, por buscar a la persona; elegir el
            mensaje es O(1).
        """
        if c:
            principal = c[0]
            # Si la respuesta es freudiana y ya se conoce el nombre, se personaliza.
            if principal.grupo.accion == "actualizar relaciones":
                persona = b.buscar(principal.palabra or principal.frase.texto)
                if persona is not None and persona.nombre is not None:
                    return self.__mensaje_familiar(persona)
            grupo = self.__grupos.get(principal.grupo.nombre, self.__grupos["Conversacional"])
            return grupo.elegir_mensaje()
        # Una pregunta abierta se repite antes de abrir otra.
        if b.pendiente is not None:
            return self.__mensaje_pregunta(*b.pendiente)
        persona = b.persona_incompleta()
        if persona is None:
            return self.__grupos["Conversacional"].elegir_mensaje()
        campo = persona.dato_faltante()
        b.preguntar(persona, campo)
        return self.__mensaje_pregunta(persona, campo)

    def confirmar(self) -> str:
        """Devuelve un mensaje que confirma que el dato se guardó.

        Returns:
            Variante de "Gracias, continúa.".

        Eficiencia:
            O(1), elige de una tupla pequeña.
        """
        return random.choice(("Gracias, continúa.", "Gracias, sigue contándome.",
                              "Anotado, gracias. Continúa."))

    def __mensaje_familiar(self, p: Persona) -> str:
        """Crea la respuesta personalizada para alguien conocido.

        Args:
            p: Persona que ya tiene nombre.

        Returns:
            Por ejemplo "¿Tu abuela llamada Alicia?".

        Eficiencia:
            O(c), con c caracteres del mensaje.
        """
        # "madre" es femenino aunque no termine en "a".
        femenino = p.relacion.endswith("a") or p.relacion == "madre"
        participio = "llamada" if femenino else "llamado"
        return f"¿Tu {p.relacion} {participio} {p.nombre}?"

    def __mensaje_pregunta(self, p: Persona, campo: str) -> str:
        """Arma la pregunta por un dato faltante.

        Args:
            p: Persona sobre la que se pregunta.
            campo: "nombre" u "origen".

        Returns:
            Pregunta del JSON; para terceros, menciona su relación.

        Eficiencia:
            O(c); ubica la lista en O(1) promedio y elige en O(1).
        """
        preguntas = self.__preguntas_nombre if campo == "nombre" else self.__preguntas_lugar
        clave = p.clave_pregunta()
        pregunta = random.choice(preguntas[clave])
        if clave == "Preguntar usuario":
            return pregunta
        if pregunta.startswith("¿") and len(pregunta) > 1:
            return f"Háblame de tu {p.relacion}, ¿{pregunta[1].lower()}{pregunta[2:]}"
        return f"Háblame de tu {p.relacion}. {pregunta}"

# Autores: John Llanos y Daniel Chocron
# Propósito: probar el programa sin internet, con copias locales de los JSON.

import contextlib
import io
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from analizador_entrada import AnalizadorEntrada
from base_conocimiento import BaseConocimiento
from cliente_api import ClienteAPI
from eliza import Eliza
from frase_clave import FraseClave
from gestor_archivos import GestorArchivos
from persona import Persona, Usuario
from validador import Validador


class BaseDePrueba(unittest.TestCase):
    """Prepara una API local y una carpeta temporal para cada prueba.

    Eficiencia:
        O(F) por prueba al crear las frases; aislar cada caso evita que una
        prueba dependa de los archivos de otra.
    """

    def setUp(self):
        """Crea la carpeta temporal, la API local y una Eliza lista.

        Returns:
            None.

        Eficiencia:
            O(B + F), por leer B bytes de JSON y crear F frases.
        """
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = temporal.name
        datos = pathlib.Path(__file__).parent / "datos"
        self.api = ClienteAPI(datos.resolve().as_uri())
        self.archivos = GestorArchivos(self.carpeta)
        self.eliza = self.crear_eliza()

    def crear_eliza(self):
        """Crea una Eliza preparada, sin iniciar el ciclo de consola.

        Returns:
            Instancia de Eliza con sus módulos creados.

        Eficiencia:
            O(B + F), igual que la preparación real.
        """
        eliza = Eliza(self.api, self.archivos)
        self.assertTrue(eliza._Eliza__preparar())
        return eliza

    def decir(self, *mensajes):
        """Envía varios mensajes a Eliza.

        Args:
            *mensajes: Mensajes en orden.

        Returns:
            Última respuesta de Eliza.

        Eficiencia:
            O(t·A), con t mensajes y A el costo de procesar cada uno.
        """
        respuesta = ""
        for mensaje in mensajes:
            respuesta = self.eliza.procesar(mensaje)
        return respuesta

    def completar_usuario(self):
        """Lleva la conversación hasta completar los datos del usuario.

        Returns:
            None.

        Eficiencia:
            O(A), cuatro mensajes.
        """
        self.decir("ajá", "me llamo John", "ajá", "soy de Caracas")


class PruebasFraseClave(unittest.TestCase):
    """Prueba la comparación y el comodín.

    Eficiencia:
        Cada caso es O(n·m) sobre textos cortos.
    """

    def test_palabras_completas(self):
        """Verifica que "no" no coincide dentro de otra palabra.

        Returns:
            None.

        Eficiencia:
            O(n·m), una comparación por caso.
        """
        frase = FraseClave("no")
        self.assertFalse(frase.coincide("esta noche"))
        self.assertFalse(frase.coincide("mi nombre"))
        self.assertTrue(frase.coincide("hoy no, gracias"))

    def test_normaliza_tildes_y_signos(self):
        """Verifica la comparación sin tildes, mayúsculas ni signos.

        Returns:
            None.

        Eficiencia:
            O(n·m), una comparación.
        """
        self.assertTrue(FraseClave("adiós").coincide("¡¡ADIOS!!"))

    def test_conserva_enie(self):
        """Verifica que la ñ no se confunde con la n.

        Returns:
            None.

        Eficiencia:
            O(n·m), una comparación.
        """
        self.assertFalse(FraseClave("año").coincide("ano"))

    def test_comodin_con_palabra(self):
        """Verifica que el comodín captura la palabra siguiente.

        Returns:
            None.

        Eficiencia:
            O(n·m), una búsqueda.
        """
        self.assertEqual(FraseClave("es mi *").extraer_palabra("Él es mi Jefe."), "Jefe")

    def test_comodin_sin_palabra(self):
        """Verifica que sin palabra siguiente no hay coincidencia.

        Returns:
            None.

        Eficiencia:
            O(n·m), una búsqueda.
        """
        frase = FraseClave("es mi *")
        self.assertFalse(frase.coincide("eso es mi"))
        self.assertIsNone(frase.extraer_palabra("eso es mi"))


class PruebasAnalizador(BaseDePrueba):
    """Prueba prioridades y la excepción freudiana.

    Eficiencia:
        O(F·n·m) por análisis.
    """

    def nombres(self, texto):
        """Devuelve los grupos encontrados en un texto.

        Args:
            texto: Texto que se analiza.

        Returns:
            Lista de nombres de grupo.

        Eficiencia:
            O(F·n·m), un análisis completo.
        """
        analizador = self.eliza._Eliza__analizador
        return [c.grupo.nombre for c in analizador.analizar(texto)]

    def test_orden_de_prioridades(self):
        """Verifica que gana la prioridad más alta y no se revisa el resto.

        Returns:
            None.

        Eficiencia:
            O(F·n·m), un análisis.
        """
        self.assertEqual(self.nombres("adiós, estoy triste"), ["Despedida"])
        self.assertEqual(self.nombres("no estoy triste"), ["Exploración de sentimientos"])

    def test_excepcion_prioridad_tres(self):
        """Verifica que el Freudiano se detecta además de la prioridad 2.

        Returns:
            None.

        Eficiencia:
            O(F·n·m), un análisis.
        """
        self.assertEqual(self.nombres("murió mi abuela"), ["Pésame", "Freudiano"])

    def test_sin_coincidencias(self):
        """Verifica un texto que no contiene frases clave.

        Returns:
            None.

        Eficiencia:
            O(F·n·m), revisa todos los grupos.
        """
        self.assertEqual(self.nombres("ajá"), [])

    def test_normalizar(self):
        """Verifica la normalización pública del analizador.

        Returns:
            None.

        Eficiencia:
            O(c), con c caracteres.
        """
        analizador = AnalizadorEntrada([])
        self.assertEqual(analizador.normalizar("¿Cómo ESTÁS, Ñandú?"), "como estas ñandu")


class PruebasConversacion(BaseDePrueba):
    """Prueba la recopilación de datos y las respuestas.

    Eficiencia:
        O(t·A), con pocos turnos por caso.
    """

    def test_registra_familiar_con_pesame(self):
        """Verifica que el pésame también registra a la abuela.

        Returns:
            None.

        Eficiencia:
            O(A), un mensaje.
        """
        self.decir("murió mi abuela")
        self.assertIsNotNone(self.eliza.base.buscar("abuela"))

    def test_comodin_registra_relacion(self):
        """Verifica que "es mi *" usa la palabra capturada como relación.

        Returns:
            None.

        Eficiencia:
            O(A), un mensaje.
        """
        self.decir("él es mi jefe")
        self.assertEqual(self.eliza.base.personas[0].relacion, "jefe")

    def test_comodin_con_determinante(self):
        """Verifica que "es mi la" no registra a nadie ni provoca un error.

        Returns:
            None.

        Eficiencia:
            O(A), un mensaje.
        """
        self.decir("es mi la")
        self.assertEqual(self.eliza.base.personas, ())

    def test_sinonimos_son_la_misma_persona(self):
        """Verifica que madre y mamá no crean dos personas.

        Returns:
            None.

        Eficiencia:
            O(A), dos mensajes.
        """
        self.decir("mi madre", "mi mamá")
        self.assertEqual(len(self.eliza.base.personas), 1)

    def test_nombre_primera_palabra(self):
        """Verifica que sin frase de reconocimiento se usa la primera palabra.

        Returns:
            None.

        Eficiencia:
            O(A), dos mensajes.
        """
        self.decir("ajá", "john llanos")
        self.assertEqual(self.eliza.base.usuario.nombre, "John")

    def test_reconoce_nombre_con_comodin(self):
        """Verifica la frase "me llamo *".

        Returns:
            None.

        Eficiencia:
            O(A), dos mensajes.
        """
        self.decir("ajá", "me llamo Daniel")
        self.assertEqual(self.eliza.base.usuario.nombre, "Daniel")

    def test_gentilicio_no_captura_articulo(self):
        """Verifica que "es un *" gana sobre "es *".

        Returns:
            None.

        Eficiencia:
            O(A), cuatro mensajes.
        """
        self.decir("ajá", "John", "ajá", "es un venezolano")
        self.assertEqual(self.eliza.base.usuario.origen, "Venezolano")

    def test_dato_invalido_repite_pregunta(self):
        """Verifica que un número no se guarda como nombre.

        Returns:
            None.

        Eficiencia:
            O(A), dos mensajes.
        """
        self.decir("ajá")
        respuesta = self.decir("12345")
        self.assertIn("No entendí", respuesta)
        self.assertIsNone(self.eliza.base.usuario.nombre)
        self.assertIsNotNone(self.eliza.base.pendiente)

    def test_pregunta_por_tercero(self):
        """Verifica que la pregunta menciona a la persona.

        Returns:
            None.

        Eficiencia:
            O(A), seis mensajes.
        """
        self.completar_usuario()
        self.decir("murió mi abuela")
        self.assertIn("Háblame de tu abuela", self.decir("ajá"))

    def test_respuesta_personalizada(self):
        """Verifica "¿Tu abuela llamada Alicia?".

        Returns:
            None.

        Eficiencia:
            O(A), ocho mensajes.
        """
        self.completar_usuario()
        self.decir("murió mi abuela", "ajá", "Alicia")
        self.assertEqual(self.decir("mi abuela cocinaba"), "¿Tu abuela llamada Alicia?")

    def test_conversacional_con_todo_completo(self):
        """Verifica el grupo de prioridad 0 cuando no falta ningún dato.

        Returns:
            None.

        Eficiencia:
            O(A), cinco mensajes.
        """
        self.completar_usuario()
        self.assertIsNone(self.eliza.base.persona_incompleta())
        self.assertTrue(self.decir("ajá"))
        self.assertIsNone(self.eliza.base.pendiente)

    def test_despedida_con_pendiente(self):
        """Verifica que "adiós" termina y no se guarda como nombre.

        Returns:
            None.

        Eficiencia:
            O(A), dos mensajes.
        """
        self.decir("ajá", "adiós")
        self.assertFalse(self.eliza.activo)
        self.assertIsNone(self.eliza.base.usuario.nombre)


class PruebasPersistencia(BaseDePrueba):
    """Prueba el formato, los archivos y la fusión.

    Eficiencia:
        O(p) por archivo, con pocas personas.
    """

    def test_linea_ida_y_vuelta(self):
        """Verifica a_linea y desde_linea para ambos tipos.

        Returns:
            None.

        Eficiencia:
            O(c) por línea.
        """
        for original in (Persona("abuela", "Alicia", None), Usuario("John", "Caracas")):
            copia = Persona.desde_linea(original.a_linea())
            self.assertIs(type(copia), type(original))
            self.assertEqual((copia.relacion, copia.nombre, copia.origen),
                             (original.relacion, original.nombre, original.origen))

    def test_linea_mal_formada(self):
        """Verifica que una línea inválida produce ValueError.

        Returns:
            None.

        Eficiencia:
            O(c) por línea.
        """
        for linea in ("basura", "OTRO\tabuela\tAna\t-", "RELACION\t-\tAna\t-"):
            with self.assertRaises(ValueError):
                Persona.desde_linea(linea)

    def test_guardar_y_cargar(self):
        """Verifica que los datos sobreviven al archivo.

        Returns:
            None.

        Eficiencia:
            O(p), una escritura y una lectura.
        """
        self.completar_usuario()
        self.decir("murió mi abuela", "ajá", "Alicia")
        self.archivos.guardar(self.eliza.base)
        self.assertTrue(self.archivos.existe("John.txt"))
        cargadas = self.archivos.cargar("John.txt")
        self.assertEqual([p.nombre for p in cargadas], ["John", "Alicia"])

    def test_archivo_sin_nombre(self):
        """Verifica el nombre usuario.txt.

        Returns:
            None.

        Eficiencia:
            O(1).
        """
        self.assertEqual(Usuario().nombre_archivo(), "usuario.txt")

    def test_carga_al_dar_nombre(self):
        """Verifica que una segunda sesión recupera los datos.

        Returns:
            None.

        Eficiencia:
            O(p), una escritura, una lectura y una fusión.
        """
        self.completar_usuario()
        self.decir("murió mi abuela", "ajá", "Alicia")
        self.archivos.guardar(self.eliza.base)
        self.eliza = self.crear_eliza()
        self.assertIn("de nuevo", self.decir("ajá", "soy John"))
        self.assertEqual(self.eliza.base.usuario.origen, "Caracas")
        self.assertEqual(self.decir("mi abuela"), "¿Tu abuela llamada Alicia?")

    def test_fusion_dato_mas_reciente(self):
        """Verifica que gana la conversación y el archivo rellena vacíos.

        Returns:
            None.

        Eficiencia:
            O(a·p), una fusión.
        """
        base = self.eliza.base
        actual = base.registrar_relacion("mi abuela")
        actual.nombre = "Alicia"
        base.fusionar([Persona("abuela", "Vieja", "Mérida"), Persona("primo", "Luis", None)])
        self.assertEqual((actual.nombre, actual.origen), ("Alicia", "Mérida"))
        self.assertEqual(len(base.personas), 2)

    def test_archivo_corrupto(self):
        """Verifica que las líneas dañadas se saltan sin caerse.

        Returns:
            None.

        Eficiencia:
            O(L), una lectura.
        """
        ruta = os.path.join(self.carpeta, "Ana.txt")
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write("USUARIO\tusuario\tAna\tCaracas\nbasura\n")
        with contextlib.redirect_stdout(io.StringIO()):
            personas = self.archivos.cargar("Ana.txt")
        self.assertEqual(len(personas), 1)

    def test_archivo_binario(self):
        """Verifica que un archivo que no es UTF-8 no tumba el programa.

        Returns:
            None.

        Eficiencia:
            O(L), una lectura.
        """
        with open(os.path.join(self.carpeta, "Ana.txt"), "wb") as archivo:
            archivo.write(b"\xff\xfe\x00basura")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.archivos.cargar("Ana.txt"), [])

    def test_error_al_guardar(self):
        """Verifica que un error de permisos no tumba la despedida.

        Returns:
            None.

        Eficiencia:
            O(1), la escritura falla de inmediato.
        """
        salida = io.StringIO()
        with mock.patch.object(self.archivos, "guardar", side_effect=PermissionError):
            with contextlib.redirect_stdout(salida):
                self.eliza._Eliza__despedirse()
        self.assertIn("No se pudieron guardar", salida.getvalue())


class PruebasEntradaYApi(BaseDePrueba):
    """Prueba la validación, la consola y las fallas de la API.

    Eficiencia:
        O(t) con pocas entradas simuladas.
    """

    def test_es_valido(self):
        """Verifica textos válidos e inválidos.

        Returns:
            None.

        Eficiencia:
            O(c) por texto.
        """
        self.assertTrue(Validador.es_valido("hola"))
        for texto in ("", "    ", "¿?!"):
            self.assertFalse(Validador.es_valido(texto))

    def test_entrada_vacia_se_repite(self):
        """Verifica que una entrada vacía se reporta y se vuelve a pedir.

        Returns:
            None.

        Eficiencia:
            O(i), tres intentos.
        """
        salida = io.StringIO()
        with mock.patch("builtins.input", side_effect=["", "   ", " hola "]):
            with contextlib.redirect_stdout(salida):
                self.assertEqual(Validador.pedir_texto("> "), "hola")
        self.assertEqual(salida.getvalue().count("Inténtalo"), 2)

    def test_eof_guarda(self):
        """Verifica que el fin de la entrada guarda y cierra.

        Returns:
            None.

        Eficiencia:
            O(p), una escritura.
        """
        with mock.patch("builtins.input", side_effect=EOFError):
            with contextlib.redirect_stdout(io.StringIO()):
                Eliza(self.api, self.archivos).iniciar()
        self.assertTrue(self.archivos.existe("usuario.txt"))

    def test_ctrl_c_guarda(self):
        """Verifica que Ctrl+C guarda y cierra.

        Returns:
            None.

        Eficiencia:
            O(p), una escritura.
        """
        with mock.patch("builtins.input", side_effect=KeyboardInterrupt):
            with contextlib.redirect_stdout(io.StringIO()):
                Eliza(self.api, self.archivos).iniciar()
        self.assertTrue(self.archivos.existe("usuario.txt"))

    def test_carga_los_grupos(self):
        """Verifica los 12 grupos de entrada y los 13 de salida.

        Returns:
            None.

        Eficiencia:
            O(B + F), una carga.
        """
        entrada = self.api.cargar_entrada()
        self.assertEqual([g.prioridad for g in entrada], list(range(1, 13)))
        self.assertEqual(len(self.api.cargar_salida()), 13)

    def test_falla_de_api(self):
        """Verifica un mensaje claro y un cierre limpio si falla la API.

        Returns:
            None.

        Eficiencia:
            O(1), la primera descarga falla.
        """
        api = ClienteAPI(pathlib.Path(self.carpeta, "no_existe").resolve().as_uri())
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            Eliza(api, self.archivos).iniciar()
        self.assertIn("No se pudieron cargar", salida.getvalue())


if __name__ == "__main__":
    unittest.main()

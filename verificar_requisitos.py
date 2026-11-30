# Autores: John Llanos y Daniel Chocron
# Propósito: comprobar autores, docstrings, sintaxis 3.10 y fidelidad al diagrama.

import ast
import os
import sys


class VerificadorRequisitos:
    """Revisa el código fuente con su árbol sintáctico, sin ejecutarlo.

    Attributes:
        __raiz: Carpeta del proyecto.
        __errores: Problemas encontrados.
        __clases: Nodos de clase del programa por nombre.

    Eficiencia:
        O(N), con N nodos del árbol. El diccionario de clases ubica cada
        clase del diagrama en O(1) promedio.
    """

    def __init__(self, raiz):
        """Crea el verificador.

        Args:
            raiz: Carpeta del proyecto.

        Returns:
            None.

        Eficiencia:
            O(1).
        """
        self.__raiz = raiz
        self.__errores = []
        self.__clases = {}

    def ejecutar(self):
        """Revisa todos los archivos y compara el código con el diagrama.

        Returns:
            True si no hay errores.

        Eficiencia:
            O(N + D), con N nodos y D elementos del diagrama.
        """
        archivos = self.__listar()
        funciones = 0
        for ruta in archivos:
            funciones += self.__revisar_archivo(ruta)
        self.__revisar_diagrama()
        print(f"Archivos: {len(archivos)} | Clases y funciones: {funciones}")
        for error in self.__errores:
            print(f"ERROR: {error}")
        print("RESULTADO:", "TODO CORRECTO" if not self.__errores else "HAY ERRORES")
        return not self.__errores

    def __listar(self):
        """Lista los archivos Python del proyecto.

        Returns:
            Rutas de los archivos .py.

        Eficiencia:
            O(A), con A archivos.
        """
        rutas = []
        for carpeta, subcarpetas, nombres in os.walk(self.__raiz):
            subcarpetas[:] = [s for s in subcarpetas if s != "__pycache__"]
            rutas += [os.path.join(carpeta, n) for n in nombres if n.endswith(".py")]
        return sorted(rutas)

    def __revisar_archivo(self, ruta):
        """Revisa encabezado, sintaxis, importaciones y docstrings.

        Args:
            ruta: Archivo que se revisa.

        Returns:
            Cantidad de clases y funciones revisadas.

        Eficiencia:
            O(n), con n nodos del archivo.
        """
        relativa = os.path.relpath(ruta, self.__raiz)
        with open(ruta, encoding="utf-8") as archivo:
            fuente = archivo.read()
        lineas = fuente.splitlines()
        if len(lineas) < 2 or lineas[0] != "# Autores: John Llanos y Daniel Chocron" \
                or not lineas[1].startswith("# Propósito:"):
            self.__errores.append(f"{relativa}: encabezado incorrecto")
        arbol = ast.parse(fuente, feature_version=(3, 10))
        es_programa = not relativa.startswith("tests")
        if es_programa:
            self.__revisar_importaciones(relativa, arbol)
        total = 0
        for nodo in ast.walk(arbol):
            if isinstance(nodo, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                total += 1
                self.__revisar_docstring(relativa, nodo)
                if es_programa and isinstance(nodo, ast.ClassDef):
                    self.__clases[nodo.name] = nodo
        return total

    def __revisar_importaciones(self, relativa, arbol):
        """Comprueba que el programa solo use los módulos permitidos.

        Args:
            relativa: Ruta relativa del archivo.
            arbol: Árbol sintáctico.

        Returns:
            None.

        Eficiencia:
            O(n); los conjuntos responden en O(1) promedio.
        """
        permitidos = {"urllib", "json", "random", "os", "unicodedata", "re", "__future__"}
        propios = {os.path.splitext(n)[0] for n in os.listdir(self.__raiz)}
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                modulos = [alias.name for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom):
                modulos = [nodo.module or ""]
            else:
                continue
            for modulo in modulos:
                raiz = modulo.split(".")[0]
                if raiz not in permitidos and raiz not in propios:
                    self.__errores.append(f"{relativa}: importación no permitida {modulo}")

    def __revisar_docstring(self, relativa, nodo):
        """Comprueba las secciones obligatorias del docstring.

        Args:
            relativa: Ruta relativa del archivo.
            nodo: Clase o función.

        Returns:
            None.

        Eficiencia:
            O(d), con d caracteres del docstring.
        """
        doc = ast.get_docstring(nodo) or ""
        secciones = ["Eficiencia:"]
        if not isinstance(nodo, ast.ClassDef):
            secciones.append("Returns:")
            parametros = [a.arg for a in nodo.args.posonlyargs + nodo.args.args + nodo.args.kwonlyargs]
            if nodo.args.vararg:
                parametros.append(nodo.args.vararg.arg)
            if [p for p in parametros if p not in ("self", "cls")]:
                secciones.append("Args:")
        for seccion in secciones:
            if seccion not in doc:
                self.__errores.append(f"{relativa}:{nodo.lineno} {nodo.name}: falta {seccion}")

    def __revisar_diagrama(self):
        """Compara clases, herencia, atributos y métodos con el diagrama.

        Returns:
            None.

        Eficiencia:
            O(D·k), con D elementos y k miembros por clase.
        """
        diagrama = {
            "Eliza": (None, "__api __analizador __base __constructor __archivos __activo",
                      "iniciar conversar procesar __despedirse"),
            "ClienteAPI": (None, "__url_base",
                           "obtener_json cargar_entrada cargar_salida cargar_reconocedores"),
            "GestorArchivos": (None, "__carpeta", "existe guardar cargar"),
            "Validador": (None, "", "pedir_texto es_valido"),
            "GrupoFrases": (None, "_nombre _prioridad _accion", "es_despedida"),
            "GrupoEntrada": ("GrupoFrases", "__frases", "buscar"),
            "GrupoSalida": ("GrupoFrases", "__mensajes", "elegir_mensaje"),
            "FraseClave": (None, "__texto __tiene_comodin", "coincide extraer_palabra"),
            "Coincidencia": (None, "grupo frase palabra", ""),
            "AnalizadorEntrada": (None, "__grupos", "normalizar analizar __buscar_freudiano"),
            "ConstructorSalida": (None, "__grupos __preguntas_nombre __preguntas_lugar",
                                  "responder __mensaje_familiar __mensaje_pregunta confirmar"),
            "BaseConocimiento": (None, "__usuario __personas __frases_nombre __frases_lugar __pendiente",
                                 "registrar_relacion buscar persona_incompleta preguntar "
                                 "guardar_respuesta fusionar"),
            "Persona": (None, "_nombre _origen _relacion",
                        "esta_completa dato_faltante clave_pregunta a_linea desde_linea"),
            "Usuario": ("Persona", "", "clave_pregunta nombre_archivo"),
        }
        sobrantes = set(self.__clases) - set(diagrama)
        if sobrantes:
            self.__errores.append(f"Clases fuera del diagrama: {sorted(sobrantes)}")
        for nombre, (padre, atributos, metodos) in diagrama.items():
            nodo = self.__clases.get(nombre)
            if nodo is None:
                self.__errores.append(f"Falta la clase {nombre}")
                continue
            bases = [b.id for b in nodo.bases if isinstance(b, ast.Name)]
            if bases != ([padre] if padre else []):
                self.__errores.append(f"{nombre}: herencia incorrecta {bases}")
            self.__revisar_miembros(nombre, nodo, set(atributos.split()), set(metodos.split()))

    def __revisar_miembros(self, nombre, nodo, atributos, metodos):
        """Comprueba miembros faltantes y métodos públicos sobrantes.

        Args:
            nombre: Nombre de la clase.
            nodo: Nodo de la clase.
            atributos: Atributos esperados.
            metodos: Métodos esperados.

        Returns:
            None.

        Eficiencia:
            O(n), con n nodos de la clase; usa conjuntos para comparar.
        """
        encontrados = set()
        for sub in ast.walk(nodo):
            if isinstance(sub, ast.Attribute) and isinstance(sub.ctx, ast.Store) \
                    and isinstance(sub.value, ast.Name) and sub.value.id == "self":
                encontrados.add(sub.attr)
        funciones = [n for n in nodo.body if isinstance(n, ast.FunctionDef)]
        propiedades = {f.name for f in funciones if any(
            (isinstance(d, ast.Name) and d.id == "property")
            or (isinstance(d, ast.Attribute) and d.attr == "setter") for d in f.decorator_list)}
        definidos = {f.name for f in funciones}
        for faltante in sorted((atributos - encontrados) | (metodos - definidos)):
            self.__errores.append(f"{nombre}: falta {faltante}")
        publicos = {m for m in definidos - propiedades if not m.startswith("_")}
        for sobrante in sorted(publicos - metodos):
            self.__errores.append(f"{nombre}: método público fuera del diagrama {sobrante}")
        for sobrante in sorted(a for a in encontrados - atributos if not a.startswith("_")):
            self.__errores.append(f"{nombre}: atributo público fuera del diagrama {sobrante}")


def main():
    """Ejecuta la verificación desde la raíz del proyecto.

    Returns:
        Código de salida: 0 si todo está correcto, 1 si no.

    Eficiencia:
        O(N), con N nodos del código.
    """
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return 0 if VerificadorRequisitos(raiz).ejecutar() else 1


if __name__ == "__main__":
    sys.exit(main())

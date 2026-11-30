# El Efecto ELIZA

Chatbot psicoterapeuta por consola, basado en coincidencia de patrones.
Proyecto de Algoritmos y Programación (BPTSP05), Universidad Metropolitana, trimestre 2627-1.

**Autores:** John Llanos y Daniel Chocron.

## Requisitos

- Python 3.10 o superior.
- Conexión a internet al iniciar, para descargar los JSON del repositorio de la materia.
- No hay que instalar nada: solo usa la biblioteca estándar.

## Cómo ejecutar

Desde esta carpeta:

```powershell
python main.py
```

Para terminar, escribe una despedida como `adiós` o `chao`. Ctrl+C también guarda y cierra.

## Cómo probar

Las pruebas no necesitan internet:

```powershell
python -m unittest
```

Para revisar autores, docstrings y fidelidad al diagrama:

```powershell
python tests/verificar_requisitos.py
```

## Estructura

| Archivo | Contenido |
|---|---|
| `main.py` | Punto de entrada |
| `eliza.py` | `Eliza`, el coordinador |
| `cliente_api.py` | `ClienteAPI`, descarga de JSON |
| `gestor_archivos.py` | `GestorArchivos`, persistencia |
| `validador.py` | `Validador`, validación de entrada |
| `grupos.py` | `GrupoFrases`, `GrupoEntrada`, `GrupoSalida` |
| `frase_clave.py` | `FraseClave`, comparación y comodín |
| `coincidencia.py` | `Coincidencia` |
| `analizador_entrada.py` | `AnalizadorEntrada`, prioridades |
| `constructor_salida.py` | `ConstructorSalida`, respuestas |
| `base_conocimiento.py` | `BaseConocimiento`, datos recopilados |
| `persona.py` | `Persona`, `Usuario` |
| `tests/` | Pruebas, verificador y copia local de los JSON |

## Formato del archivo de persistencia

Los datos se guardan en `conversaciones/<Nombre>.txt`, o en `conversaciones/usuario.txt` si el usuario no dio su nombre. El archivo es UTF-8 y tiene **una línea por persona**, con cuatro campos separados por un tabulador:

```text
TIPO	relacion	nombre	origen
```

- `TIPO` es `USUARIO` o `RELACION`.
- Un dato desconocido se escribe `-`.
- El tabulador es seguro porque cada dato se guarda como una palabra, sin espacios en blanco.
- Una línea dañada se ignora al cargar y las demás se conservan.

Ejemplo:

```text
USUARIO	usuario	John	Caracas
RELACION	abuela	Alicia	Mérida
```

## Ejemplo de conversación

Las respuestas varían porque se eligen al azar.

```text
ELIZA: Hola, soy ELIZA. ¿Qué te trae por aquí?
Tú: Eso pasó cuando murió mi abuela
ELIZA: Perdón, no tenía idea.
Tú: Ajá
ELIZA: ¿Cómo te llamas?
Tú: Me llamo John
ELIZA: Gracias, sigue contándome.
Tú: Ajá
ELIZA: ¿De dónde eres?
Tú: Soy de Caracas
ELIZA: Gracias, sigue contándome.
Tú: Ajá
ELIZA: Háblame de tu abuela, ¿esta persona tiene nombre?
Tú: Alicia
ELIZA: Gracias, continúa.
Tú: Mi abuela cocinaba rico
ELIZA: ¿Tu abuela llamada Alicia?
Tú: Ajá
ELIZA: Háblame de tu abuela. No me haz dicho de dónde viene.
Tú: Es de Mérida
ELIZA: Gracias, continúa.
Tú: Adiós
ELIZA: ¡Vuelve pronto!
(Datos guardados en John.txt)
```

En una segunda ejecución:

```text
ELIZA: Hola, soy ELIZA. ¿Qué te trae por aquí?
Tú: Ajá
ELIZA: ¿Me darías tu nombre para el registro?
Tú: Soy John
ELIZA: Gracias, sigue contándome. Qué bueno verte de nuevo, John.
Tú: Mi abuela me hacía reír
ELIZA: ¿Tu abuela llamada Alicia?
```

## Documentos

- [Diagrama de clases](diagrama_clases.md)
- [Supuestos](SUPUESTOS.md)
- [Guion de defensa](DEFENSA.md)
- [Cumplimiento de la rúbrica](RUBRICA.md)

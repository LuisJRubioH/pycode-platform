"""ortografia de titulos y puzzles

Revision ID: 0025
Revises: 0024
Create Date: 2026-12-31

Corrige tildes en titulos de lecciones y ejercicios. Tiene que correr antes del
seed, que empareja por titulo: sin ella crearia lecciones nuevas con el progreso
en las viejas, y borraria ejercicios con sus envios. Tambien corrige textos de
puzzles, que el seed inserta pero nunca actualiza. No toca ids ni progreso. En
una base vacia no hace nada.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0025"
down_revision: Union[str, None] = "0024"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# fmt: off
# (track, titulo actual, titulo nuevo)
LECCIONES = (
    ("track-1", "Condicionales y Logica", "Condicionales y Lógica"),
    ("track-1", "Funciones y Parametros", "Funciones y Parámetros"),
    ("track-1", "Modulos, Paquetes y Entornos", "Módulos, Paquetes y Entornos"),
    ("track-2", "Visualizacion 1: matplotlib esencial", "Visualización 1: matplotlib esencial"),
    ("track-2", "Visualizacion 2: subplots, estilos y anotaciones", "Visualización 2: subplots, estilos y anotaciones"),  # noqa: E501
    ("track-2", "EDA: exploracion sistematica de un dataset", "EDA: exploración sistemática de un dataset"),  # noqa: E501
    ("track-2", "EDA 2: feature engineering basico", "EDA 2: feature engineering básico"),
    ("track-2", "Estadistica descriptiva: resumir un dataset", "Estadística descriptiva: resumir un dataset"),  # noqa: E501
    ("track-2", "Correlacion, probabilidad y bootstrap", "Correlación, probabilidad y bootstrap"),
    ("track-3", "ML 2 · Metricas mas alla de accuracy", "ML 2 · Métricas más allá de accuracy"),
    ("track-3", "ML 4 · Regresion: LinearRegression, MSE, RMSE y R2", "ML 4 · Regresión: LinearRegression, MSE, RMSE y R2"),  # noqa: E501
    ("track-3", "ML 5 · Arboles y Random Forest", "ML 5 · Árboles y Random Forest"),
    ("track-3", "ML 7 · Clustering con KMeans y metodo del codo", "ML 7 · Clustering con KMeans y método del codo"),  # noqa: E501
    ("track-3", "ML 11 · Curva ROC, AUC y umbral de decision", "ML 11 · Curva ROC, AUC y umbral de decisión"),  # noqa: E501
    ("track-4", "DL 2 · Funciones de perdida y gradiente numerico", "DL 2 · Funciones de pérdida y gradiente numérico"),  # noqa: E501
    ("track-5", "AI 1 · Embeddings y busqueda semantica desde cero", "AI 1 · Embeddings y búsqueda semántica desde cero"),  # noqa: E501
    ("track-5", "AI 2 · Chunking e indexacion de documentos", "AI 2 · Chunking e indexación de documentos"),  # noqa: E501
    ("track-6", "MLOps 3 · Servir un modelo: contrato de entrada y validacion", "MLOps 3 · Servir un modelo: contrato de entrada y validación"),  # noqa: E501
    ("track-6", "MLOps 5 · CI/CD de modelos: de candidato a produccion", "MLOps 5 · CI/CD de modelos: de candidato a producción"),  # noqa: E501
)

# (track, titulo actual de la leccion, titulo actual del ejercicio, titulo nuevo)
EJERCICIOS = (
    ("track-0", "Fundamentos · Qué es un algoritmo", "Que escribe este algoritmo", "Qué escribe este algoritmo"),  # noqa: E501
    ("track-0", "Fundamentos · Traza de ejecución", "Que rama toma", "Qué rama toma"),
    ("track-0", "Fundamentos · Traza de ejecución", "Cuantas vueltas da", "Cuántas vueltas da"),
    ("track-0", "Fundamentos · Condicionales", "Que rama se ejecuta", "Qué rama se ejecuta"),
    ("track-0", "Fundamentos · Bucles", "Cuantas vueltas da este Mientras", "Cuántas vueltas da este Mientras"),  # noqa: E501
    ("track-0", "Fundamentos · Bucles", "Bucle con decision dentro", "Bucle con decisión dentro"),
    ("track-0", "Fundamentos · Diagramas de flujo", "El simbolo de la decision", "El símbolo de la decisión"),  # noqa: E501
    ("track-0", "Fundamentos · Diagramas de flujo", "La condicion del bucle", "La condición del bucle"),  # noqa: E501
    ("track-0", "Fundamentos · Descomposición", "Llamar a una funcion", "Llamar a una función"),
    ("track-0", "Fundamentos · Descomposición", "La funcion que no devuelve nada", "La función que no devuelve nada"),  # noqa: E501
    ("track-0", "Fundamentos · Descomposición", "La variable que no sale de la funcion", "La variable que no sale de la función"),  # noqa: E501
    ("track-0", "Fundamentos · Descomposición", "El parametro es una copia", "El parámetro es una copia"),  # noqa: E501
    ("track-0", "Fundamentos · Descomposición", "Retornar corta la funcion", "Retornar corta la función"),  # noqa: E501
    ("track-0", "Fundamentos · Arreglos y recorridos", "La posicion que no existe", "La posición que no existe"),  # noqa: E501
    ("track-0", "Fundamentos · Arreglos y recorridos", "Busqueda lineal, encuentre o no", "Búsqueda lineal, encuentre o no"),  # noqa: E501
    ("track-0", "Fundamentos · Arreglos y recorridos", "El maximo, paso a paso", "El máximo, paso a paso"),  # noqa: E501
    ("track-0", "Fundamentos · Algoritmos clásicos", "Para que sirve la tercera caja", "Para qué sirve la tercera caja"),  # noqa: E501
    ("track-0", "Fundamentos · Algoritmos clásicos", "Ordenar por seleccion", "Ordenar por selección"),  # noqa: E501
    ("track-0", "Fundamentos · Cuánto cuesta un algoritmo", "Cuantas veces se ejecuta", "Cuántas veces se ejecuta"),  # noqa: E501
    ("track-1", "Python desde Cero", "Tarjeta de presentacion", "Tarjeta de presentación"),
    ("track-1", "Variables y Tipos", "De dias a horas", "De días a horas"),
    ("track-1", "Condicionales y Logica", "Matricula del curso", "Matrícula del curso"),
    ("track-1", "Bucles for y while", "Cuenta atras con while", "Cuenta atrás con while"),
    ("track-1", "Bucles for y while", "Buscar el primer multiplo comun", "Buscar el primer múltiplo común"),  # noqa: E501
    ("track-1", "Funciones y Parametros", "Area de rectangulo", "Área de rectángulo"),
    ("track-1", "Listas, Tuplas y Diccionarios", "Agenda minima", "Agenda mínima"),
    ("track-1", "Listas, Tuplas y Diccionarios", "Boletin de la clase", "Boletín de la clase"),
    ("track-1", "Comprensiones y Manejo de Errores", "Division segura", "División segura"),
    ("track-1", "POO en Python", "Metodo area", "Método área"),
    ("track-1", "Modulos, Paquetes y Entornos", "Importar de la libreria estandar", "Importar de la librería estándar"),  # noqa: E501
    ("track-1", "Modulos, Paquetes y Entornos", "Tu primer modulo", "Tu primer módulo"),
    ("track-1", "Modulos, Paquetes y Entornos", "Traer solo una funcion", "Traer solo una función"),
    ("track-1", "Modulos, Paquetes y Entornos", "Refactor a modulo", "Refactor a módulo"),
    ("track-2", "Pandas: groupby, agregaciones y pivot", "Multiples metricas por sucursal", "Múltiples métricas por sucursal"),  # noqa: E501
    ("track-2", "Visualizacion 1: matplotlib esencial", "Scatter coloreado por categoria", "Scatter coloreado por categoría"),  # noqa: E501
    ("track-2", "EDA: exploracion sistematica de un dataset", "Resumen estadistico de columnas numericas", "Resumen estadístico de columnas numéricas"),  # noqa: E501
    ("track-2", "EDA: exploracion sistematica de un dataset", "Par mas correlacionado", "Par más correlacionado"),  # noqa: E501
    ("track-2", "EDA 2: feature engineering basico", "One-hot encoding de pais", "One-hot encoding de país"),  # noqa: E501
    ("track-2", "Estadistica descriptiva: resumir un dataset", "Detectar distribucion sesgada", "Detectar distribución sesgada"),  # noqa: E501
    ("track-2", "Estadistica descriptiva: resumir un dataset", "Comparar dos grupos numericamente", "Comparar dos grupos numéricamente"),  # noqa: E501
    ("track-3", "ML 2 · Metricas mas alla de accuracy", "Precision, recall y f1 de un clasificador", "Precisión, recall y f1 de un clasificador"),  # noqa: E501
    ("track-3", "ML 3 · Features escaladas y Pipelines", "ColumnTransformer con numericas + categoricas", "ColumnTransformer con numéricas + categóricas"),  # noqa: E501
    ("track-3", "ML 6 · Cross-validation y GridSearchCV", "Elegir el mejor k para KNN via CV", "Elegir el mejor k para KNN vía CV"),  # noqa: E501
    ("track-3", "ML 7 · Clustering con KMeans y metodo del codo", "Metodo del codo: inertias para varios K", "Método del codo: inertias para varios K"),  # noqa: E501
    ("track-3", "ML 11 · Curva ROC, AUC y umbral de decision", "Metricas segun el umbral", "Métricas según el umbral"),  # noqa: E501
    ("track-4", "DL 1 · La neurona: forward pass y activaciones", "Funcion sigmoid", "Función sigmoid"),  # noqa: E501
    ("track-4", "DL 1 · La neurona: forward pass y activaciones", "Funcion ReLU", "Función ReLU"),
    ("track-4", "DL 2 · Funciones de perdida y gradiente numerico", "Error cuadratico medio (MSE)", "Error cuadrático medio (MSE)"),  # noqa: E501
    ("track-4", "DL 2 · Funciones de perdida y gradiente numerico", "Gradiente numerico", "Gradiente numérico"),  # noqa: E501
    ("track-4", "DL 4 · Training loop: entrenar con descenso de gradiente", "Entrenar regresion lineal", "Entrenar regresión lineal"),  # noqa: E501
    ("track-4", "DL 4 · Training loop: entrenar con descenso de gradiente", "Entrenar regresion logistica", "Entrenar regresión logística"),  # noqa: E501
    ("track-5", "AI 1 · Embeddings y busqueda semantica desde cero", "Busqueda semantica end-to-end", "Búsqueda semántica end-to-end"),  # noqa: E501
    ("track-5", "AI 2 · Chunking e indexacion de documentos", "Construir el indice de embeddings", "Construir el índice de embeddings"),  # noqa: E501
    ("track-5", "AI 4 · RAG de punta a punta", "Construir el indice una vez", "Construir el índice una vez"),  # noqa: E501
    ("track-5", "AI 5 · Agentes que usan herramientas", "Leer la accion del modelo", "Leer la acción del modelo"),  # noqa: E501
    ("track-5", "AI 6 · Evaluar sistemas con LLM", "Precision y recall de fuentes", "Precisión y recall de fuentes"),  # noqa: E501
    ("track-5", "AI 6 · Evaluar sistemas con LLM", "Correr la evaluacion completa", "Correr la evaluación completa"),  # noqa: E501
    ("track-6", "MLOps 1 · Reproducibilidad: semillas, huellas y manifiestos", "Huella de una configuracion", "Huella de una configuración"),  # noqa: E501
    ("track-6", "MLOps 1 · Reproducibilidad: semillas, huellas y manifiestos", "Explicar por que cambio un resultado", "Explicar por qué cambió un resultado"),  # noqa: E501
    ("track-6", "MLOps 2 · Seguimiento de experimentos y registro de modelos", "Anotar una metrica", "Anotar una métrica"),  # noqa: E501
    ("track-6", "MLOps 3 · Servir un modelo: contrato de entrada y validacion", "Que falta y que sobra en la peticion", "Qué falta y qué sobra en la petición"),  # noqa: E501
    ("track-6", "MLOps 3 · Servir un modelo: contrato de entrada y validacion", "Validar la peticion entera", "Validar la petición entera"),  # noqa: E501
    ("track-6", "MLOps 3 · Servir un modelo: contrato de entrada y validacion", "El vector de caracteristicas", "El vector de características"),  # noqa: E501
    ("track-6", "MLOps 4 · Monitoreo y drift: cuando el modelo deja de servir", "Drift de una variable categorica", "Drift de una variable categórica"),  # noqa: E501
    ("track-6", "MLOps 4 · Monitoreo y drift: cuando el modelo deja de servir", "Monitorear el log del dia", "Monitorear el log del día"),  # noqa: E501
    ("track-6", "MLOps 5 · CI/CD de modelos: de candidato a produccion", "Repartir el trafico", "Repartir el tráfico"),  # noqa: E501
    ("track-6", "MLOps 5 · CI/CD de modelos: de candidato a produccion", "Seguir, parar o volver atras", "Seguir, parar o volver atrás"),  # noqa: E501
    ("track-6", "MLOps 5 · CI/CD de modelos: de candidato a produccion", "La tuberia de despliegue", "La tubería de despliegue"),  # noqa: E501
)

# (slug, columna, texto actual, texto nuevo)
PUZZLES = (
    ("variables-float-division", "hint", "Que tipo devuelve / en Python 3: int o float?", "¿Qué tipo devuelve / en Python 3: int o float?"),  # noqa: E501
    ("integer-division", "explanation", "// devuelve la division entera y % devuelve el residuo.", "// devuelve la división entera y % devuelve el residuo."),  # noqa: E501
    ("integer-division", "hint", "Cuantas veces cabe 4 en 13 y cuanto sobra?", "¿Cuántas veces cabe 4 en 13 y cuánto sobra?"),  # noqa: E501
    ("list-indexing", "explanation", "Los indices empiezan en 0 y -1 es el ultimo elemento.", "Los índices empiezan en 0 y -1 es el último elemento."),  # noqa: E501
    ("list-indexing", "hint", "Python indexa desde 0. Que representa -1?", "Python indexa desde 0. ¿Qué representa -1?"),  # noqa: E501
    ("default-arguments", "explanation", "Si no se pasa msg, la funcion usa el valor por defecto Hello.", "Si no se pasa msg, la función usa el valor por defecto Hello."),  # noqa: E501
    ("default-arguments", "hint", "Que parametro recibe un valor por defecto?", "¿Qué parámetro recibe un valor por defecto?"),  # noqa: E501
    ("lambda-function", "explanation", "square devuelve el cuadrado del numero; 3**2 + 4**2 es 25.", "square devuelve el cuadrado del número; 3**2 + 4**2 es 25."),  # noqa: E501
    ("numpy-boolean-indexing", "explanation", "La expresion a > 25 crea una mascara booleana que filtra el array.", "La expresión a > 25 crea una máscara booleana que filtra el array."),  # noqa: E501
    ("numpy-boolean-indexing", "hint", "Que elementos del array cumplen la condicion > 25?", "¿Qué elementos del array cumplen la condición > 25?"),  # noqa: E501
    ("interview-two-sum-candidate", "explanation", "El complemento de 7 es 2, que ya estaba en el diccionario con indice 0.", "El complemento de 7 es 2, que ya estaba en el diccionario con índice 0."),  # noqa: E501
    ("interview-valid-parentheses", "explanation", "Cada cierre coincide con el ultimo simbolo abierto.", "Cada cierre coincide con el último símbolo abierto."),  # noqa: E501
    ("interview-binary-search-mid-value", "explanation", "El valor 9 esta en el indice 4.", "El valor 9 está en el índice 4."),  # noqa: E501
    ("interview-binary-search-mid-value", "hint", "Busca el indice, no el valor.", "Busca el índice, no el valor."),  # noqa: E501
    ("pycode-curated-open-numpy-zeros-shape", "hint", "Util para inicializar matrices vacías.", "Útil para inicializar matrices vacías."),  # noqa: E501
    ("pycode-curated-open-interview-reverse-linked-iterative", "hint", "Modulo y división entera son la herramienta clásica.", "Módulo y división entera son la herramienta clásica."),  # noqa: E501
)
# fmt: on

_LECCION = sa.text(
    "UPDATE lessons SET title = :nuevo WHERE track = :track AND title = :actual"
)
_EJERCICIO = sa.text(
    "UPDATE exercises SET title = :nuevo WHERE title = :actual AND lesson_id IN "
    "(SELECT id FROM lessons WHERE track = :track AND title = :leccion)"
)
# La columna sale de PUZZLES, nunca de fuera.
_PUZZLE = {
    "hint": sa.text(
        "UPDATE puzzles SET hint = :nuevo WHERE slug = :slug AND hint = :actual"
    ),
    "explanation": sa.text(
        "UPDATE puzzles SET explanation = :nuevo WHERE slug = :slug AND explanation = :actual"
    ),
}


def upgrade() -> None:
    bind = op.get_bind()
    for track, leccion, viejo, nuevo in EJERCICIOS:
        bind.execute(
            _EJERCICIO,
            {"track": track, "leccion": leccion, "actual": viejo, "nuevo": nuevo},
        )
    for track, viejo, nuevo in LECCIONES:
        bind.execute(_LECCION, {"track": track, "actual": viejo, "nuevo": nuevo})
    for slug, columna, viejo, nuevo in PUZZLES:
        bind.execute(_PUZZLE[columna], {"slug": slug, "actual": viejo, "nuevo": nuevo})


def downgrade() -> None:
    bind = op.get_bind()
    for slug, columna, viejo, nuevo in PUZZLES:
        bind.execute(_PUZZLE[columna], {"slug": slug, "actual": nuevo, "nuevo": viejo})
    for track, viejo, nuevo in LECCIONES:
        bind.execute(_LECCION, {"track": track, "actual": nuevo, "nuevo": viejo})
    for track, leccion, viejo, nuevo in EJERCICIOS:
        bind.execute(
            _EJERCICIO,
            {"track": track, "leccion": leccion, "actual": nuevo, "nuevo": viejo},
        )

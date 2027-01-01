// Contenido fijo del portada. Los ejemplos y sus salidas salen de
// verificacion_ejemplos.py (material de la tarea L1).

export interface Uso {
  id: string
  nombre: string
  ruta: string
  codigo: string
  salida: string
  grafica?: boolean
}

export const USOS: Uso[] = [
  {
    id: 'basico',
    nombre: 'Básico',
    ruta: 'Python',
    codigo: `notas = {"Ana": 4.5, "Luis": 3.8, "Eva": 4.1}
mejor = max(notas, key=notas.get)
print(f"Mejor nota: {mejor} con {notas[mejor]}")`,
    salida: 'Mejor nota: Ana con 4.5',
  },
  {
    id: 'datos',
    nombre: 'Datos y gráficas',
    ruta: 'Python para ciencia de datos',
    grafica: true,
    codigo: `import pandas as pd

ventas = pd.DataFrame({
    "mes": ["ene", "feb", "mar", "abr"],
    "unidades": [120, 135, 98, 160],
})
print(ventas["unidades"].mean())
ventas.plot.bar(x="mes", y="unidades",
                legend=False)`,
    salida: '128.25',
  },
  {
    id: 'ml',
    nombre: 'Machine Learning',
    ruta: 'Data Science',
    codigo: `from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.3, random_state=0)
modelo = KNeighborsClassifier(n_neighbors=5)
modelo.fit(X_tr, y_tr)
exactitud = modelo.score(X_te, y_te)
print(f"Exactitud: {exactitud:.2f}")`,
    salida: 'Exactitud: 0.98',
  },
]

export interface FilaRuta {
  slug: string
  titulo: string
  descripcion: string
  requiere: string | null
}

// Copia de backend/app/core/rutas.py para quien no ha iniciado sesion:
// GET /routes exige usuario. Con sesion se usa la respuesta del servidor.
export const RUTAS_PUBLICAS: FilaRuta[] = [
  {
    slug: 'logica-algoritmos',
    titulo: 'Lógica de programación y algoritmos',
    descripcion:
      'Pseudocódigo, diagramas de flujo, estructuras de datos y algoritmos clásicos, sin lenguaje de programación.',
    requiere: null,
  },
  {
    slug: 'python',
    titulo: 'Python',
    descripcion: 'Para quien empieza a programar: el lenguaje Python desde cero.',
    requiere: null,
  },
  {
    slug: 'analisis-datos',
    titulo: 'Python para ciencia de datos',
    descripcion:
      'NumPy, pandas, matplotlib, análisis exploratorio (EDA) y estadística descriptiva: las herramientas de Python para trabajar con datos antes de los modelos.',
    requiere: 'python',
  },
  {
    slug: 'estadistica',
    titulo: 'Estadística con Python',
    descripcion:
      'Describir, resumir y graficar datos con Python, y entender qué mide cada número. Estadística descriptiva, probabilidad, inferencia y estadística bayesiana.',
    requiere: 'analisis-datos',
  },
  {
    slug: 'data-science',
    titulo: 'Data Science',
    descripcion: 'Modelos de Machine Learning y Deep Learning sobre datos.',
    requiere: 'analisis-datos',
  },
  {
    slug: 'ingenieria-ia',
    titulo: 'Ingeniería de IA',
    descripcion: 'Sistemas con LLM y cómo llevarlos a producción (MLOps).',
    requiere: 'data-science',
  },
]

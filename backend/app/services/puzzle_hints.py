"""Pistas de los puzzles ELO, por slug: (general, concreta).

Se muestran tras un fallo, primero la general y después la concreta.
Ninguna debe revelar la salida correcta. El texto se pinta plano, sin Markdown.
"""

# flake8: noqa: E501 -- contenido curado

PUZZLE_HINTS: dict[str, tuple[str, str]] = {
    # --- Básicos ---
    "hello-world": (
        "Distingue entre el texto y los símbolos que usa Python para delimitarlo.",
        "print() muestra el contenido de la cadena, no sus comillas. Respeta mayúsculas, espacios y signos.",
    ),
    "variables-float-division": (
        "Fíjate en el operador: / y // no devuelven el mismo tipo de número.",
        "Haz la división y piensa en el tipo del resultado. Con /, Python 3 devuelve un float aunque la división sea exacta. ¿Cómo se escribe un float?",
    ),
    "integer-division": (
        "Hay dos operadores distintos: uno da el cociente entero y el otro, el residuo.",
        "Busca el mayor múltiplo de 4 que no pasa de 13. La primera línea dice cuántas veces cabe el 4; la segunda, cuánto falta para llegar a 13.",
    ),
    "list-indexing": (
        "Recuerda desde qué número empieza a contar Python las posiciones de una lista.",
        "Escribe el índice debajo de cada elemento, empezando por cero. Los índices negativos cuentan desde el final de la lista.",
    ),
    "for-loop": (
        "Piensa qué valores produce range(3): dónde empieza y si incluye el número que le pasas.",
        "Haz una tabla con el valor de i en cada vuelta y multiplícalo por dos. Cada print() escribe en su propia línea.",
    ),
    "default-arguments": (
        "Uno de los parámetros tiene un valor por defecto. Mira en qué llamada se usa.",
        "Compara cuántos argumentos recibe cada llamada. Después fíjate en el orden dentro de print(): msg va antes que name.",
    ),
    "lambda-function": (
        "Una lambda es una función corta: recibe x y devuelve lo que hay tras los dos puntos.",
        "El operador ** es potencia, no multiplicación por dos. En la segunda línea, resuelve cada llamada por separado y suma al final.",
    ),
    "numpy-boolean-indexing": (
        "La comparación a > 25 no da un solo valor: se evalúa en cada elemento del array.",
        "Marca qué elementos cumplen la condición y quédate solo con ellos. Ojo con el formato: print() muestra un array de NumPy sin comas entre los elementos.",
    ),
    # --- Entrevista (primer bloque) ---
    "interview-two-sum-candidate": (
        "El diccionario seen recuerda los números ya vistos y su posición. Mira qué se guarda como clave y qué como valor.",
        "En cada vuelta calcula target - n y comprueba si ya está en seen. Se imprimen posiciones, no números: primero la guardada y luego la actual.",
    ),
    "interview-valid-parentheses": (
        "La pila guarda los símbolos abiertos. El último que entra es el primero que sale.",
        "Escribe cómo queda stack después de cada carácter. El else final pertenece al for: solo se ejecuta si el bucle termina sin pasar por break.",
    ),
    "interview-merge-intervals-count": (
        "Dos intervalos se fusionan cuando el siguiente empieza antes de que acabe el anterior, o justo al acabar.",
        "Recorre los intervalos en orden y compara cada start con el final del último guardado en merged. Se imprime cuántos quedan, no los intervalos.",
    ),
    "interview-sliding-window-max-sum": (
        "Una ventana de tres números seguidos recorre la lista. Se busca la suma más alta.",
        "Empieza con la suma de los tres primeros. En cada paso suma el número que entra y resta el que sale, y anota el mayor total visto.",
    ),
    "interview-binary-search-mid-value": (
        "Fíjate en qué se imprime: ¿el valor encontrado o la posición donde está?",
        "Anota left, right y mid en cada vuelta. Si arr[mid] se queda corto, left pasa a mid + 1; si se pasa, right baja a mid - 1.",
    ),
    "interview-pandas-groupby-mean": (
        "groupby separa las filas por equipo. Después, mean() calcula un promedio en cada grupo.",
        "Reúne los puntajes de cada equipo y divide la suma entre la cantidad de filas. La media sale como float, así que escribe la parte decimal aunque sea exacta.",
    ),
    "interview-numpy-broadcast-sum": (
        "Los arrays tienen formas distintas. NumPy los estira para poder sumarlos: eso es el broadcasting.",
        "Compara las formas (3, 1) y (3,) desde la derecha. A la que le falta un eje se le añade uno de tamaño 1 a la izquierda, y todo eje de tamaño 1 se estira hasta igualar al otro.",
    ),
    # --- Python ---
    "pycode-curated-open-python-slicing-strings": (
        "Un slice tiene tres partes: inicio, fin y paso. Mira cuál es la única que aparece aquí.",
        "Con paso negativo la cadena se recorre desde el final. Escribe letra a letra y conserva las mayúsculas y minúsculas de cada una.",
    ),
    "pycode-curated-open-python-list-comprehension": (
        "La comprehension hace dos cosas: filtra con el if y transforma lo que queda.",
        "Primero tacha los números que no cumplen n % 2 == 0. Después aplica n*n a los que quedan, sin cambiar el orden.",
    ),
    "pycode-curated-open-python-dict-get-default": (
        "El segundo argumento de get() solo se usa en un caso. ¿Cuál?",
        "Comprueba si cada clave está en el diccionario. Si está, get() devuelve su valor; si falta, devuelve el valor por defecto sin lanzar un error.",
    ),
    "pycode-curated-open-python-enumerate-zip": (
        "zip empareja las dos listas y enumerate numera esas parejas.",
        "Escribe las parejas que forma zip y ponles un contador que empieza en cero. Luego copia el formato del f-string, con sus dos puntos y su guion.",
    ),
    "pycode-curated-open-python-set-operations": (
        "Los operadores & y | hacen cosas distintas con los conjuntos: intersección y unión.",
        "La primera línea lleva solo lo que está en ambos conjuntos. La segunda, todo lo que aparece en alguno, sin repetir. sorted() devuelve una lista, así que piensa qué símbolos la rodean.",
    ),
    "pycode-curated-open-python-dict-comprehension": (
        "zip une cada clave con el valor de su misma posición.",
        "Recorre las parejas y fíjate en v*2: el valor cambia antes de guardarse. Al imprimir un diccionario, las claves de texto salen entre comillas simples.",
    ),
    "pycode-curated-open-python-sorted-key-lambda": (
        "La función key decide el criterio de orden. Aquí no es el alfabético.",
        "Anota la longitud de cada palabra y ordena de menor a mayor. Si dos empatan, conservan el orden que tenían en la lista original.",
    ),
    "pycode-curated-open-python-generator-sum": (
        "Mira qué números genera range(1, 5): el final no se incluye.",
        "Escribe cada x, calcula x*x y suma esos cuadrados. No sumes primero para elevar después.",
    ),
    "pycode-curated-open-python-try-except-default": (
        "Pregúntate si int() puede convertir cada uno de los dos textos.",
        "Si int() lanza ValueError, la función no se detiene: salta al except y devuelve lo que indica ese return.",
    ),
    "pycode-curated-open-python-args-kwargs": (
        "*args recoge los argumentos sin nombre y **kwargs, los que llevan nombre.",
        "Separa la llamada en dos grupos: lo que va sin nombre se suma y lo que lleva nombre va al diccionario. Comprueba si la clave k existe antes de usar el valor por defecto.",
    ),
    "pycode-curated-open-python-ternary-expression": (
        "La expresión elige entre dos textos según se cumpla o no la condición del centro.",
        "Calcula el residuo de dividir x entre 2 y compáralo con cero. Si la condición se cumple, toma el texto de la izquierda; si no, el que sigue a else.",
    ),
    "pycode-curated-open-python-fstring-format": (
        "Lo que va tras los dos puntos, dentro de las llaves, define el formato: ancho, alineación o decimales.",
        "El nombre ocupa cinco posiciones y > lo pega a la derecha, así que cuenta los espacios de relleno y mira en qué lado quedan. El número se redondea a dos decimales.",
    ),
    "pycode-curated-open-python-starred-unpacking": (
        "Las variables sin asterisco toman un solo elemento. La que lleva asterisco recoge el resto.",
        "Reparte primero los dos extremos de la lista. Lo que sobra en el centro va a middle, y siempre queda como lista.",
    ),
    "pycode-curated-open-python-recursion-factorial": (
        "La función se llama a sí misma con un número menor hasta llegar al caso base.",
        "Desarrolla las llamadas: fact(5) es 5 * fact(4), y así hasta que n <= 1. Luego multiplica de vuelta, desde el caso base hacia arriba.",
    ),
    "pycode-curated-open-python-defaultdict-list": (
        "defaultdict(list) crea una lista vacía la primera vez que usas una clave.",
        "Procesa las tres parejas en orden y añade cada número a la lista de su letra. Una clave repetida no reemplaza lo anterior: lo amplía.",
    ),
    "pycode-curated-open-python-chained-comparison": (
        "Python permite encadenar comparaciones. Cada argumento de print() es una pregunta de sí o no.",
        "Lee 0 < x <= 100 como dos comparaciones unidas con and. Después sustituye x en 100 < x y evalúala por separado.",
    ),
    "pycode-curated-open-python-strip-split-join": (
        "Son tres pasos seguidos: limpiar los extremos, partir el texto y volver a unirlo.",
        "El separador de split es la coma con su espacio, así que ninguno de los dos queda en las palabras. join coloca la barra solo entre ellas, no al principio ni al final.",
    ),
    "pycode-curated-open-python-any-all-generators": (
        "all y any hacen preguntas distintas: una exige que se cumpla siempre y la otra, al menos una vez.",
        "Revisa los números uno a uno. Para all, busca alguno que no sea par; para any, busca alguno que supere el 5.",
    ),
    "pycode-curated-open-python-property-decorator": (
        "Con @property, un método se lee como si fuera un atributo, sin paréntesis.",
        "Al leer b.area se ejecuta el método. Mira qué valor guardó __init__ en _side y aplícale la operación del return.",
    ),
    "pycode-curated-open-python-context-manager-class": (
        "Un bloque with llama a un método al entrar y a otro al salir. Mira cuál de los dos imprime.",
        "El contador n empieza en cero en __enter__. Aplica las dos sumas del bloque y después escribe lo que imprime __exit__: un texto y el valor final.",
    ),
    "pycode-curated-open-python-enumerate-with-start": (
        "enumerate acompaña cada elemento con un número. Fíjate en desde dónde empieza a contar.",
        "El argumento start cambia el primer número, no el primer elemento: se recorren todos. Cada línea lleva número, espacio y letra.",
    ),
    "pycode-curated-open-python-max-key-len": (
        "El argumento key cambia lo que se compara: aquí no es el orden alfabético.",
        "Anota cuántas letras tiene cada palabra. max() devuelve la palabra ganadora, no su longitud.",
    ),
    "pycode-curated-open-python-divmod-builtin": (
        "divmod hace dos operaciones a la vez y devuelve los dos resultados en una tupla.",
        "La variable q recibe el cociente entero de 17 entre 5 y r recibe el residuo. print() los separa con un espacio, sin paréntesis.",
    ),
    "pycode-curated-open-python-counter-most-common": (
        "Counter cuenta letras y most_common devuelve las más repetidas. Piensa qué estructura tiene ese resultado.",
        "Cuenta cada letra de la palabra. El resultado es una lista de tuplas (letra, conteo) y, si hay empate, va antes la letra que apareció primero.",
    ),
    "pycode-curated-open-python-nested-list-comprehension": (
        "Hay dos bucles: el de fuera crea las filas y el de dentro rellena cada una.",
        "Fija i y recorre los tres valores de j multiplicando. Repite con cada i y recuerda que range(3) empieza en cero.",
    ),
    "pycode-curated-open-python-dict-merge-operator": (
        "Entre diccionarios, el operador | los une. La duda es qué pasa con la clave repetida.",
        "Empieza con las claves de a, en su orden, y aplica encima las de b. Si una clave ya estaba, conserva su posición pero toma el valor del diccionario de la derecha.",
    ),
    "pycode-curated-open-python-slice-assignment": (
        "Asignar a un slice reemplaza todo ese tramo, y el tamaño de la lista puede cambiar.",
        "Marca los elementos con índice 1, 2 y 3: el 4 queda fuera. Quita ese tramo entero y pon en su lugar el contenido de la lista nueva.",
    ),
    "pycode-curated-open-python-zip-star-transpose": (
        "El asterisco pasa cada fila a zip como un argumento separado.",
        "zip toma el primer elemento de cada fila y forma un grupo; luego hace lo mismo con el segundo y el tercero. Cada grupo se convierte en lista.",
    ),
    "pycode-curated-open-python-walrus-while": (
        "El operador := asigna un valor y a la vez lo usa en la condición.",
        "En cada vuelta, n toma la longitud de data antes de que pop() quite un elemento. Anota n vuelta a vuelta hasta que la condición deje de cumplirse.",
    ),
    # --- NumPy ---
    "pycode-curated-open-numpy-arange-vs-linspace": (
        "El tercer argumento no significa lo mismo: en arange es el paso y en linspace, la cantidad de puntos.",
        "arange avanza de tres en tres y se detiene antes del final. linspace reparte tres puntos a la misma distancia, incluye los dos extremos y devuelve floats.",
    ),
    "pycode-curated-open-numpy-boolean-mask": (
        "La condición entre corchetes actúa como un filtro sobre el array.",
        "Compara cada elemento con 3, sin aceptar la igualdad. Conserva los que pasan, en su orden original y con el formato de una lista.",
    ),
    "pycode-curated-open-numpy-reshape-axis-sum": (
        "El argumento axis indica qué eje desaparece al sumar.",
        "Dibuja la matriz de dos filas con los números del 0 al 5. Con axis=0 sumas hacia abajo, columna por columna; con axis=1 sumas a lo largo de cada fila.",
    ),
    "pycode-curated-open-numpy-broadcasting-vector": (
        "El vector tiene tantos elementos como columnas la matriz. NumPy lo reutiliza en cada fila.",
        "Suma v a la primera fila, posición por posición. Después súmalo completo otra vez a la segunda. La forma de la matriz no cambia.",
    ),
    "pycode-curated-open-numpy-where-conditional": (
        "np.where elige, en cada posición, entre dos opciones según una condición.",
        "Donde el número es negativo se toma el segundo argumento; en el resto se toma el valor original. No se elimina ninguna posición.",
    ),
    "pycode-curated-open-numpy-argmax-axis": (
        "argmax no devuelve el máximo, sino dónde está.",
        "Con axis=1 se trabaja fila por fila. Localiza el mayor de cada fila y anota su posición contando desde cero.",
    ),
    "pycode-curated-open-numpy-dot-product": (
        "Con dos vectores de una dimensión, @ calcula el producto punto: el resultado es un solo número.",
        "Multiplica los elementos que ocupan la misma posición y después suma los tres productos.",
    ),
    "pycode-curated-open-numpy-unique-counts": (
        "np.unique devuelve los valores distintos ordenados y, si se lo pides, cuántas veces aparece cada uno.",
        "Escribe las letras distintas en orden alfabético y cuenta sus apariciones. Los conteos van en ese mismo orden, en la segunda línea.",
    ),
    "pycode-curated-open-numpy-slicing-2d": (
        "En m[filas, columnas], los dos puntos significan todo lo que hay en ese eje.",
        "Dibuja la matriz de 3 filas y 4 columnas con los números del 0 al 11. La primera línea pide una columna y la segunda, una fila. Los índices empiezan en cero.",
    ),
    "pycode-curated-open-numpy-cumsum": (
        "Una suma acumulada no da solo el total: guarda también los resultados intermedios.",
        "Recorre el array y, en cada posición, suma ese elemento al resultado anterior. La salida tiene tantos números como la entrada.",
    ),
    "pycode-curated-open-numpy-concatenate-1d": (
        "concatenate une arrays, uno a continuación del otro. No suma sus elementos.",
        "Escribe los elementos de a y sigue con los de b. El resultado tiene una sola dimensión, así que lleva un único par de corchetes.",
    ),
    "pycode-curated-open-numpy-transpose-shape": (
        "Transponer convierte las filas en columnas. Aquí se pide la forma, no los datos.",
        "Cuenta las filas y las columnas de m, y después intercambia los dos números. shape se imprime como una tupla, entre paréntesis.",
    ),
    "pycode-curated-open-numpy-clip-bounds": (
        "clip no elimina valores: lleva al límite más cercano los que se salen del rango.",
        "Revisa cada número. Si queda por debajo del mínimo, cámbialo por el mínimo; si pasa del máximo, por el máximo. Los demás no cambian.",
    ),
    "pycode-curated-open-numpy-mean-axis": (
        "axis=0 recorre la matriz hacia abajo, así que obtienes un promedio por columna.",
        "Toma los dos números de cada columna, súmalos y divide entre dos. No promedies los de una misma fila.",
    ),
    "pycode-curated-open-numpy-astype-int-truncates": (
        "Convertir a entero no es lo mismo que redondear.",
        "astype(int) descarta la parte decimal, por grande que sea. Fíjate bien en 1.7 y en 3.9.",
    ),
    "pycode-curated-open-numpy-sort-axis-rows": (
        "El argumento axis decide si se ordena dentro de las filas o dentro de las columnas.",
        "Con axis=1, cada fila se ordena por su cuenta, de menor a mayor. Las filas no cambian de lugar entre sí.",
    ),
    "pycode-curated-open-numpy-maximum-elementwise": (
        "np.maximum compara dos arrays y no es lo mismo que np.max, que resume uno solo.",
        "Pon a encima de b y quédate con el mayor de cada pareja. El resultado tiene la misma longitud que los originales.",
    ),
    "pycode-curated-open-numpy-stack-new-axis": (
        "stack no pega los arrays uno tras otro: los apila en una dimensión nueva.",
        "Imagina cada array como una fila de una tabla. shape indica primero cuántas filas hay y luego cuántos elementos tiene cada una.",
    ),
    "pycode-curated-open-numpy-zeros-shape": (
        "La tupla indica la forma de la matriz: primero las filas y después las columnas.",
        "Escribe una lista por fila, todas dentro de otra lista. Con dtype=int los números se muestran sin punto decimal.",
    ),
    "pycode-curated-open-numpy-eye-identity": (
        "np.eye crea la matriz identidad. Recuerda qué tiene de especial su diagonal.",
        "Dibuja una cuadrícula de 3 por 3 y marca las casillas donde coinciden fila y columna. Piensa qué valor va ahí y cuál en el resto para que, al multiplicar por ella, otra matriz no cambie.",
    ),
    "pycode-curated-open-numpy-matrix-multiply": (
        "Con matrices, @ no multiplica posición por posición: combina filas con columnas.",
        "Para cada casilla, toma una fila de A y una columna de B, multiplica los elementos en orden y suma los productos. La primera casilla sale de 1*5 + 2*7.",
    ),
    "pycode-curated-open-numpy-median-array": (
        "La mediana es el valor central de los datos ordenados.",
        "El array ya está ordenado y tiene una cantidad impar de elementos: busca el que deja tantos a un lado como al otro. np.median devuelve un float, así que cuida cómo lo escribes.",
    ),
    "pycode-curated-open-numpy-boolean-sum-count": (
        "Al sumar una máscara booleana, cada posición que cumple la condición cuenta como uno.",
        "Marca los elementos mayores que 3; la igualdad no vale. Se imprime cuántos hay, no cuánto suman.",
    ),
    "pycode-curated-open-numpy-linspace-num": (
        "linspace reparte puntos a la misma distancia, y el último valor sí está incluido.",
        "Entre cinco puntos hay cuatro huecos. Divide el tramo entre los huecos para hallar el paso y ve sumándolo. Todos los valores son floats, también los extremos.",
    ),
    "pycode-curated-open-numpy-reshape-infer": (
        "El -1 no es un tamaño real: le pide a NumPy que calcule esa dimensión.",
        "La cantidad de elementos no cambia. Busca el número de columnas que, multiplicado por las filas indicadas, da todos los elementos de arange(12).",
    ),
    "pycode-curated-open-numpy-np-diff": (
        "np.diff mira parejas de elementos vecinos y calcula cuánto cambian.",
        "A cada elemento réstale el anterior. El primero no tiene anterior, así que el resultado es más corto que el array.",
    ),
    "pycode-curated-open-numpy-fancy-index-rows": (
        "Dentro de los corchetes hay una lista de índices: eliges filas completas.",
        "Dibuja la matriz de 3 por 3 con los números del 1 al 9. Quédate con las filas de índice 0 y 2, contando desde cero.",
    ),
    "pycode-curated-open-numpy-round-half-even": (
        "Todos los valores están justo a mitad de camino entre dos enteros. NumPy no siempre los sube.",
        "En un empate exacto, NumPy elige el entero par más cercano. Escribe los dos enteros vecinos de cada valor y quédate con el par. El resultado sigue siendo float.",
    ),
    # --- pandas ---
    "pycode-curated-open-pandas-dataframe-creation": (
        "En este diccionario, cada clave es una columna y cada lista contiene sus valores.",
        "shape da una tupla: primero las filas y luego las columnas. Cuenta los valores de una lista y después las claves.",
    ),
    "pycode-curated-open-pandas-filter-rows-mask": (
        "La condición entre corchetes decide qué filas se conservan.",
        "Compara cada valor de x con 2. El signo es estricto, así que la igualdad no pasa. Escribe el resultado como lista.",
    ),
    "pycode-curated-open-pandas-value-counts": (
        "value_counts cuenta repeticiones. Piensa también en qué orden las devuelve.",
        "Cuenta cada letra y colócalas de la más frecuente a la menos frecuente. Con to_dict(), la letra es la clave y el conteo, el valor.",
    ),
    "pycode-curated-open-pandas-sort-values-descending": (
        "Se ordena por una columna, pero se muestra otra.",
        "Ordena las filas por score de mayor a menor, moviendo cada nombre junto con su puntaje. Al final, lee solo los nombres.",
    ),
    "pycode-curated-open-pandas-groupby-mean": (
        "Cada equipo se calcula por separado: primero se agrupa y después se promedia.",
        "Suma los puntos de cada equipo y divide entre su número de filas. mean() devuelve floats, así que no olvides el punto decimal.",
    ),
    "pycode-curated-open-pandas-apply-row-derived": (
        "apply pasa cada valor de la columna por la función, uno a uno.",
        "Para cada v, calcula primero v * v y después suma 1. La multiplicación va antes que la suma.",
    ),
    "pycode-curated-open-pandas-dropna": (
        "Por defecto, dropna elimina filas completas, no celdas sueltas.",
        "Escribe la tabla fila por fila, con a y b juntas. Tacha toda fila que tenga algún NaN y cuenta las que sobreviven.",
    ),
    "pycode-curated-open-pandas-merge-on-key": (
        "Si no indicas how, merge hace un inner join: solo conserva las claves que están en ambas tablas.",
        "Compara los id de las dos tablas y quédate con los comunes. Se imprime cuántas filas quedan y, después, sus valores de w como lista.",
    ),
    "pycode-curated-open-pandas-pivot-table": (
        "pivot_table reorganiza los datos: los valores de d pasan a ser filas y los de t, columnas.",
        "Busca el valor v de cada cruce que se pide. Por defecto se calcula la media de cada celda, así que el resultado es un float aunque haya un solo dato.",
    ),
    "pycode-curated-open-pandas-cumsum-by-group": (
        "La suma acumulada se calcula por separado dentro de cada grupo.",
        "Recorre las filas en orden y ve sumando. Cuando cambia la letra de g, la cuenta vuelve a empezar. El resultado tiene un valor por fila.",
    ),
    "pycode-curated-open-pandas-loc-vs-iloc": (
        "loc busca por etiqueta; iloc, por posición numérica.",
        "Para loc, busca la fila cuya etiqueta es la letra indicada. Para iloc, cuenta filas y columnas desde cero, sin mirar las etiquetas.",
    ),
    "pycode-curated-open-pandas-fillna-default": (
        "fillna sustituye los valores que faltan. No borra ninguna posición.",
        "Cambia cada NaN por el valor que recibe fillna y deja igual el resto. La serie es de tipo float: tenlo en cuenta al escribir todos los números.",
    ),
    "pycode-curated-open-pandas-nlargest-by-column": (
        "nlargest elige filas según una columna, pero aquí se muestra otra distinta.",
        "Busca los dos puntajes más altos y ordénalos de mayor a menor. Escribe los nombres de esas filas, no los puntajes.",
    ),
    "pycode-curated-open-pandas-assign-derived-column": (
        "assign devuelve un DataFrame con una columna nueva, calculada a partir de otra.",
        "La multiplicación se aplica a cada valor de x. Se imprime la columna y, no la original.",
    ),
    "pycode-curated-open-pandas-isin-multi-filter": (
        "isin pregunta, fila por fila, si el valor está en la lista que le das.",
        "Marca las filas cuyo name aparece en la lista. Después lee la columna v de esas filas, no la columna name.",
    ),
    "pycode-curated-open-pandas-str-contains-accessor": (
        "contains busca un fragmento dentro de cada texto, en cualquier posición.",
        "Revisa cada palabra y busca la p seguida justo de la y. Puede estar al principio, en medio o al final. Que tenga las dos letras separadas no basta.",
    ),
    "pycode-curated-open-pandas-rename-columns": (
        "En el diccionario de rename, la clave es el nombre viejo y el valor, el nuevo.",
        "Aplica el cambio solo a la columna que aparece en el diccionario. Las demás conservan su nombre, y el orden de las columnas no cambia.",
    ),
    "pycode-curated-open-pandas-groupby-agg-multi": (
        "agg calcula varias medidas por grupo. En la tabla que sale, cada grupo es una fila y cada medida, una columna.",
        "La primera consulta pide la suma del grupo a; la segunda, la media del grupo b. La suma de enteros sigue siendo entera, pero la media es float.",
    ),
    "pycode-curated-open-pandas-drop-duplicates-default": (
        "drop_duplicates quita filas repetidas. Piensa cuál de las copias conserva.",
        "Recorre la columna de arriba abajo y anota cada valor solo la primera vez que aparece.",
    ),
    "pycode-curated-open-pandas-concat-rows": (
        "Por defecto, concat coloca una tabla debajo de la otra.",
        "len() de un DataFrame cuenta filas. Mira cuántas aporta cada tabla y piensa si se pierde alguna al unirlas.",
    ),
    "pycode-curated-open-pandas-nunique-count": (
        "nunique no cuenta todos los elementos, sino los valores distintos.",
        "Haz una lista de los valores de la serie sin repetir ninguno y cuenta cuántos hay. Se imprime esa cantidad, no la lista.",
    ),
    "pycode-curated-open-pandas-groupby-size": (
        "size() cuenta filas en cada grupo. No suma los valores de v.",
        "Mira solo la columna g y cuenta cuántas veces sale cada letra. Escríbelo como diccionario, con la letra como clave.",
    ),
    "pycode-curated-open-pandas-query-filter": (
        "query recibe una condición escrita como texto y conserva las filas que la cumplen.",
        "Calcula el residuo de dividir cada x entre 2. Pasan las filas donde ese residuo es cero. Escribe sus valores como lista.",
    ),
    "pycode-curated-open-pandas-idxmax-label": (
        "idxmax no devuelve el valor más alto, sino dónde está.",
        "Empareja cada número con su etiqueta del index. Localiza el mayor y responde con su etiqueta, no con una posición numérica.",
    ),
    "pycode-curated-open-pandas-cut-bins": (
        "pd.cut reparte los valores en intervalos y cambia cada uno por el nombre del suyo.",
        "Escribe los cuatro intervalos con su etiqueta. Cada uno incluye su límite derecho, pero no el izquierdo: tenlo en cuenta con la edad que coincide con un límite.",
    ),
    "pycode-curated-open-pandas-melt-wide-long": (
        "melt pasa la tabla de ancha a larga: las columnas se convierten en filas.",
        "La columna id se mantiene como identificador. Cada una de las otras aporta una fila, en orden, y su dato queda en la columna v.",
    ),
    # --- Entrevista (segundo bloque) ---
    "pycode-curated-open-interview-two-sum-hashmap": (
        "Para cada número, el código se pregunta si ya vio el que le falta para llegar a target.",
        "Escribe el contenido de seen al final de cada vuelta. Cuando el complemento aparezca ahí, fíjate en que se imprimen dos índices y en qué orden.",
    ),
    "pycode-curated-open-interview-reverse-linked-iterative": (
        "El bucle separa las cifras de n una a una, empezando por la última.",
        "El residuo te da la última cifra y la división entera la quita de n. Anota total en cada vuelta hasta que n llegue a cero.",
    ),
    "pycode-curated-open-interview-binary-search": (
        "La búsqueda descarta la mitad de la lista en cada vuelta. Mira qué guarda idx: ¿el valor o su posición?",
        "Anota lo, hi y mid en cada vuelta, y compara arr[mid] con target para saber qué límite se mueve. La división // descarta los decimales.",
    ),
    "pycode-curated-open-interview-fibonacci-memo": (
        "Cada término es la suma de los dos anteriores. El diccionario solo evita repetir cálculos.",
        "Construye la sucesión desde fib(0) = 0 y fib(1) = 1, sumando siempre los dos últimos. Numera los términos desde cero para no parar antes o después de tiempo.",
    ),
    "pycode-curated-open-interview-anagrams-counter": (
        "Counter cuenta las letras de cada palabra. La comparación mira esos conteos, no el orden.",
        "Haz una tabla con las letras de cada palabra y cuántas veces aparecen. Compara las dos tablas letra por letra y responde a la pregunta que hace ==.",
    ),
    "pycode-curated-open-interview-reverse-two-pointers": (
        "Dos índices avanzan desde los extremos hacia el centro e intercambian letras.",
        "Escribe la lista después de cada intercambio y mueve l y r un paso. El bucle termina cuando l ya no es menor que r.",
    ),
    "pycode-curated-open-interview-climbing-stairs-dp": (
        "En cada vuelta, a y b avanzan un paso en una sucesión donde cada término suma los dos anteriores.",
        "Haz una tabla con a y b durante las cinco vueltas. La parte derecha se calcula con los valores viejos de ambas. Al final se imprime a, no b.",
    ),
    "pycode-curated-open-interview-kadane-max-subarray": (
        "Se busca el tramo seguido con la suma más alta. En cada número se decide si continuar el tramo o empezar otro.",
        "Haz una tabla con n, cur y best. cur es el mayor entre n solo y cur + n; best guarda el mayor cur visto, aunque después cur baje.",
    ),
    "pycode-curated-open-interview-contains-duplicate-set": (
        "Un set no guarda elementos repetidos. Piensa cómo afecta eso a su tamaño.",
        "Cuenta los elementos de nums y los de set(nums). Después fíjate en el operador: pregunta si los tamaños son diferentes, no si son iguales.",
    ),
    "pycode-curated-open-interview-merge-two-sorted": (
        "Las dos listas ya están ordenadas. En cada paso se comparan solo los primeros elementos sin usar.",
        "Añade a out el menor entre a[i] y b[j] y avanza solo ese índice. Cuando una lista se agote, agrega lo que quede de la otra.",
    ),
    "pycode-curated-open-interview-valid-palindrome-alnum": (
        "Antes de comparar, el texto se limpia: solo quedan letras y números, en minúscula.",
        "Escribe las letras seguidas, sin espacios ni signos. Compara la primera con la última, la segunda con la penúltima, y así hasta el centro.",
    ),
    "pycode-curated-open-interview-first-non-repeating-char": (
        "Primero se cuentan las letras y después se recorre la palabra en su orden original.",
        "Anota cuántas veces sale cada letra. Luego lee la palabra de izquierda a derecha y detente en la primera cuyo conteo sea uno: break impide seguir.",
    ),
    "pycode-curated-open-interview-rotate-array-slice": (
        "La lista se corta en dos trozos y se vuelven a unir en otro orden.",
        "nums[-k:] toma los últimos k elementos y nums[:-k], todos los demás. Escribe cada trozo sin alterar su orden interno y únelos como indica el +.",
    ),
    "pycode-curated-open-interview-product-except-self": (
        "En cada posición queda el producto de todos los números menos el que está ahí.",
        "En la primera pasada, out guarda el producto de lo que hay a la izquierda. En la segunda, multiplícalo por el producto de lo que hay a la derecha.",
    ),
    "pycode-curated-open-interview-gcd-euclid": (
        "El algoritmo de Euclides sustituye los números por otros más pequeños hasta que uno llega a cero.",
        "Haz una tabla con a y b. En cada vuelta, a toma el valor de b, y b toma el residuo de dividir la a anterior entre la b anterior. Cuando b sea cero, mira a.",
    ),
    "pycode-curated-open-interview-valid-parentheses-stack": (
        "Cada símbolo de cierre debe corresponder al último que se abrió y sigue abierto.",
        "Dibuja pila después de cada carácter y comprueba si algún cierre no encaja. Si el bucle termina, el resultado depende de si pila quedó vacía: fíjate en el not.",
    ),
    "pycode-curated-open-interview-single-number-xor": (
        "El operador ^ es XOR, no potencia. Tiene una propiedad útil cuando un número se repite.",
        "Un número combinado con él mismo mediante ^ da 0, y combinado con 0 no cambia. Como el orden no importa, junta los iguales y mira qué se cancela.",
    ),
}

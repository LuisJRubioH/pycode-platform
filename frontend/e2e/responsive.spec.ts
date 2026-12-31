import { readFileSync } from 'node:fs'
import { test, expect, type Page } from '@playwright/test'

/**
 * Guard rail de responsive: ninguna pagina debe ser mas ancha que la ventana.
 *
 * Existe porque este fallo se encontro usando la plataforma en varios
 * monitores, no revisando codigo, y porque la mitad no se ve abriendo la
 * pagina ya estrecha: aparece al ENCOGER una ventana que estaba ancha. Monaco
 * mide su ancho al montarse y un hijo flex tiene `min-width: auto`, asi que
 * la columna del editor no bajaba de lo que Monaco ya media y empujaba el
 * panel de Salida fuera de la pantalla.
 *
 * No necesita backend: `/api` va stubeado y el token se inyecta a mano, asi
 * que mide layout y nada mas.
 */

// Anchos reales de uso, del movil al escritorio. 768 y 1024 son los saltos
// de breakpoint, que es donde se rompen las cosas.
const ANCHOS = [360, 390, 768, 1024, 1280, 1920]

const RUTAS = [
  '/editor',
  '/lessons',
  '/dashboard',
  '/elige-ruta',
  '/referencia/diccionarios/setdefault',
  '/referencia/diccionarios/ejercicio-agrupar',
  '/cuadernos/prueba',
  '/register',
  '/forgot-password',
  '/reset-password?token=prueba',
]

const USUARIO = {
  id: 1,
  username: 'e2e',
  email: 'e2e@example.com',
  is_active: true,
  created_at: '2026-01-01T00:00:00Z',
  last_login: null,
}

// Titulos largos a proposito: son los que pueden desbordar en movil.
const RUTA = {
  slug: 'analisis-datos',
  titulo: 'Python para ciencia de datos',
  descripcion: 'NumPy, pandas, visualización, EDA y estadística descriptiva con Python.',
  requiere: 'python',
  tracks: [{ track: 'track-2', titulo: 'Track 2 · Python para ciencia de datos', opcional: false }],
  lecciones_total: 1,
  lecciones_completadas: 0,
}
const LECCION = {
  id: 1,
  title: 'Comprensiones y Manejo de Errores',
  description: 'Descripcion de una leccion de prueba para medir el ancho de la pagina.',
  difficulty: 'intermediate',
  category: 'data-science',
  track: 'track-2',
  order: 1,
  estimated_duration: 20,
  progress: 50,
  status: 'in_progress',
}

// Con un capstone de titulo largo: es lo que desbordaba la tarjeta en movil.
const TRACK = {
  track: 'track-2',
  title: 'Track 2 · Python para ciencia de datos',
  lessons_total: 11,
  lessons_completed: 1,
  exercises_total: 33,
  exercises_completed: 3,
  capstone_slug: 'track-2-eda-cafecito',
  capstone_title: 'EDA del cafecito: ventas, sucursales y productos de toda la cadena',
  capstone_status: null,
  capstone_tests_passed: null,
  capstone_tests_total: null,
  certificate_unlocked: false,
}

// Referencia con firma y salida largas, que es lo que puede desbordar.
const ENTRADA = {
  slug: 'setdefault',
  titulo: 'setdefault()',
  tipo: 'metodo',
  firma: 'diccionario.setdefault(clave_con_un_nombre_bastante_largo, valor_por_defecto=None)',
  resumen: 'Devuelve `d[clave]` y, si no existe, la **crea** con el valor por defecto.',
  parametros: [{ nombre: 'clave', explicacion: 'La clave que se busca.' }],
  devuelve: 'El valor de la clave.',
  desde: '',
  costo: 'O(1) en promedio',
  ejemplos: [
    {
      titulo: 'Agrupar',
      codigo: 'grupos = {}\nfor palabra in ["uno", "dos", "tres", "cuatro", "cinco", "seis"]:\n    grupos.setdefault(len(palabra), []).append(palabra)\n',
      salida: "{3: ['uno', 'dos'], 4: ['tres', 'seis'], 6: ['cuatro'], 5: ['cinco'], 7: ['ninguna']}\n",
    },
  ],
  notas: [],
  ver_tambien: [],
  usado_en: [{ tipo: 'proyecto', slug: 'p', titulo: TRACK.capstone_title }],
}
const EJERCICIO = {
  ...ENTRADA,
  slug: 'ejercicio-agrupar',
  titulo: 'Ejercicio: agrupar',
  tipo: 'ejercicio',
  ejemplos: [],
  ejercicio: { inicial: ENTRADA.ejemplos[0].codigo, tests: 'assert True' },
}
const TEMA = {
  tema: { slug: 'diccionarios', titulo: 'Diccionarios (dict)', resumen: 'Pares clave valor.' },
  entradas: [ENTRADA, EJERCICIO],
}
const INDICE = [
  {
    tema: 'diccionarios',
    titulo: 'Diccionarios (dict)',
    bloque: 'Python para ciencia de datos',
    grupos: [{ titulo: 'Métodos', entradas: [ENTRADA, EJERCICIO] }],
  },
]

// Una formula, un codigo y una celda editable mas anchos que un celular.
const LARGA = 'resultado = una_funcion_con_nombre_largo(primer_argumento, segundo_argumento, tercero)'
const CUADERNO = {
  slug: 'prueba',
  titulo: 'Optimizadores: cómo aprende más rápido una red',
  resumen: 'Resumen de prueba.',
  celdas: [
    { id: 'a', tipo: 'texto', modo: 'fija', fuente: '$$\nm = a + b + c + d + e + f + g + h + i + j + k + l + m + n + o + p + q + r + s + t\n$$' },
    { id: 'b', tipo: 'codigo', modo: 'fija', fuente: LARGA },
    { id: 'c', tipo: 'codigo', modo: 'completar', fuente: LARGA },
  ],
}

async function prepararPagina(page: Page) {
  await page.route('**/api/v1/**', (route) => {
    const url = route.request().url()
    let body: unknown = {}
    if (url.includes('/users/me/route')) body = { route: RUTA.slug }
    else if (url.includes('/users/me')) body = USUARIO
    else if (url.includes('/referencia/diccionarios')) body = TEMA
    else if (url.includes('/referencia')) body = INDICE
    else if (url.includes('/cuadernos/')) body = CUADERNO
    else if (url.includes('/routes')) body = { rutas: [RUTA], sugerida: RUTA.slug }
    else if (url.includes('/lessons?route='))
      body = { route: RUTA.slug, lessons: [LECCION], antes_de_empezar: [LECCION] }
    else if (url.includes('/lessons')) body = []
    else if (url.includes('/progress/track-status')) body = [TRACK]
    else if (url.includes('/progress/recent-activity')) body = []
    else if (url.includes('/progress/code-quality')) body = { points: [], summary: { count: 0 } }
    else if (url.includes('/elo/ratings')) body = { tracks: [], domains: [] }
    else if (url.includes('/progress')) body = {}
    return route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(body),
    })
  })

  await page.addInitScript(() => {
    localStorage.setItem('pycode_access_token', 'e2e.fake.token')
    localStorage.setItem('pycode_refresh_token', 'e2e.fake.refresh')
  })
}

/** Elementos que sobresalen del ancho de la ventana, para que el fallo diga cual. */
async function desbordes(page: Page) {
  return page.evaluate(() => {
    const raiz = document.documentElement
    const limite = raiz.clientWidth + 1
    const culpables: string[] = []
    for (const nodo of Array.from(document.querySelectorAll('body *'))) {
      const caja = nodo.getBoundingClientRect()
      // Monaco pinta sus capas internas con anchos enormes dentro de un
      // contenedor con overflow oculto: no desbordan la pagina.
      if (nodo.closest('.monaco-editor')) continue
      if (caja.width > 0 && caja.right > limite) {
        culpables.push(
          `<${nodo.tagName.toLowerCase()} class="${String(nodo.className).slice(0, 80)}"> llega a ${Math.round(caja.right)}px`
        )
      }
    }
    return {
      scrollWidth: raiz.scrollWidth,
      clientWidth: raiz.clientWidth,
      culpables: culpables.slice(0, 4),
    }
  })
}

for (const ruta of RUTAS) {
  for (const ancho of ANCHOS) {
    test(`${ruta} no desborda a ${ancho}px`, async ({ page }) => {
      await prepararPagina(page)
      await page.setViewportSize({ width: ancho, height: 900 })
      await page.goto(ruta, { waitUntil: 'networkidle' })
      // Monaco se carga del CDN; medir antes de que monte da un falso verde.
      await page.waitForTimeout(2500)
      // Sin esto se mediria una pagina rota o sin las tarjetas de track.
      if (ruta === '/dashboard') {
        await expect(page.getByText(TRACK.capstone_title)).toBeVisible()
      }

      if (ruta.startsWith('/referencia')) {
        const { titulo } = ruta.endsWith(EJERCICIO.slug) ? EJERCICIO : ENTRADA
        await expect(page.getByRole('heading', { level: 1, name: titulo })).toBeVisible()
      }

      const medida = await desbordes(page)
      expect(
        medida.scrollWidth,
        `desborda ${medida.scrollWidth - medida.clientWidth}px: ${medida.culpables.join(' | ')}`
      ).toBeLessThanOrEqual(medida.clientWidth + 1)
    })
  }
}

// Que el editor y la Salida tengan ALTO para trabajar, no solo que quepan a lo
// ancho (incidente 2026-11-03). El enunciado y las barras se restaban sin
// limite del alto: en un portatil el editor se quedaba en ~200px (y en 5px al
// ejecutar los tests), y en movil y tablet medía 5px porque `flex-1` anulaba
// su alto en la vista apilada. Ninguna prueba lo veia porque solo median el
// ancho. Se mide en ventanas reales, incluida una de portatil bajo.
const VENTANAS = [
  { width: 360, height: 740 },
  { width: 390, height: 844 },
  { width: 768, height: 1024 },
  { width: 1024, height: 768 },
  { width: 1366, height: 650 },
  { width: 1920, height: 930 },
]
for (const v of VENTANAS) {
  test(`/editor a ${v.width}x${v.height} deja alto util al codigo y a la Salida`, async ({
    page,
  }) => {
    await prepararPagina(page)
    await page.setViewportSize(v)
    await page.goto('/editor', { waitUntil: 'networkidle' })
    await page.waitForTimeout(2500)

    const alto = await page.evaluate(() => {
      const editor = document.querySelector('.monaco-editor')?.getBoundingClientRect()
      const limpiar = Array.from(document.querySelectorAll('button')).find((b) =>
        b.textContent?.includes('Limpiar salida')
      )
      const salida = limpiar?.closest('[data-panel="salida"]')?.getBoundingClientRect()
      return { editor: editor?.height ?? 0, salida: salida?.height ?? 0 }
    })
    expect(alto.editor, `el editor mide ${Math.round(alto.editor)}px de alto`).toBeGreaterThanOrEqual(280)
    expect(alto.salida, `la Salida mide ${Math.round(alto.salida)}px de alto`).toBeGreaterThanOrEqual(200)
  })
}

// El caso que no se ve abriendo la pagina ya estrecha.
for (const ancho of [1280, 1024, 900, 390]) {
  test(`/editor abierto a 1920px y encogido a ${ancho}px no corta la Salida`, async ({
    page,
  }) => {
    await prepararPagina(page)
    await page.setViewportSize({ width: 1920, height: 1080 })
    await page.goto('/editor', { waitUntil: 'networkidle' })
    await page.waitForTimeout(2500)

    await page.setViewportSize({ width: ancho, height: 900 })
    await page.waitForTimeout(2500)

    const medida = await desbordes(page)
    expect(
      medida.scrollWidth,
      `tras encoger desborda ${medida.scrollWidth - medida.clientWidth}px: ${medida.culpables.join(' | ')}`
    ).toBeLessThanOrEqual(medida.clientWidth + 1)
  })
}

// El diagrama mas ancho de lo que cabe se desplaza en su recuadro: ni ensancha
// la pagina ni se encoge hasta que la letra no se lea.
const DIAGRAMA = readFileSync('src/components/track0/fixtures/recorrido_en_anchura.json', 'utf-8')
for (const ancho of [360, 768, 1366, 1920]) {
  test(`leccion con diagrama no desborda a ${ancho}px`, async ({ page }) => {
    await prepararPagina(page)
    await page.route('**/api/v1/lessons/7', (route) =>
      route.fulfill({
        json: {
          ...LECCION,
          id: 7,
          content: `## Un diagrama\n\n\`\`\`diagrama\n${DIAGRAMA}\`\`\`\n`,
          exercises: [],
        },
      })
    )
    await page.setViewportSize({ width: ancho, height: 900 })
    await page.goto('/lessons/7', { waitUntil: 'networkidle' })
    const { ancho: natural, titulo } = JSON.parse(DIAGRAMA)
    const svg = page.getByRole('img', { name: titulo })
    await expect(svg).toBeVisible()
    const escala = (await svg.boundingBox())!.width / natural
    expect(escala).toBeGreaterThan(0.84)
    const { scrollWidth, clientWidth } = await desbordes(page)
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth)
  })
}

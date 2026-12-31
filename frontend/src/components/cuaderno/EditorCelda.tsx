import React, { useState } from 'react'
import Editor from '@monaco-editor/react'
import { PYTHON_ID } from '../../editor/python'
import { buscarTema, prepararMonaco, temaElegido, temaPorModo } from '../../editor/temas'
import { useTemaStore } from '../../stores/temaStore'

const ALTO_MINIMO = 76
// El tipo de Monaco no declara esta clave con punto, que es la que funciona.
const SIN_COLORES_POR_NIVEL = { 'bracketPairColorization.enabled': false }

interface Props {
  valor: string
  etiqueta: string
  onCambio: (valor: string) => void
}

/** Monaco con el alto de su contenido: quien se desplaza es la pagina. */
const EditorCelda: React.FC<Props> = ({ valor, etiqueta, onCambio }) => {
  const modo = useTemaStore((s) => s.modo)
  const tema = temaElegido() ?? temaPorModo(modo)
  const { paleta } = buscarTema(tema)
  const [alto, setAlto] = useState(ALTO_MINIMO)

  return (
    <div className="min-w-0" style={{ height: alto, backgroundColor: paleta.fondo }}>
      <Editor
        height="100%"
        defaultLanguage={PYTHON_ID}
        value={valor}
        onChange={(v) => onCambio(v ?? '')}
        theme={tema}
        beforeMount={prepararMonaco}
        onMount={(editor) => {
          const ajustar = () => setAlto(Math.max(ALTO_MINIMO, editor.getContentHeight()))
          editor.onDidContentSizeChange(ajustar)
          ajustar()
        }}
        loading={<span style={{ color: paleta.texto }}>Cargando editor...</span>}
        options={{
          ariaLabel: etiqueta,
          ...SIN_COLORES_POR_NIVEL,
          minimap: { enabled: false },
          fontSize: 14,
          fontFamily: 'IBM Plex Mono, monospace',
          lineNumbers: 'on',
          lineNumbersMinChars: 3,
          folding: false,
          scrollBeyondLastLine: false,
          automaticLayout: true,
          overviewRulerLanes: 0,
          renderLineHighlight: 'none',
          padding: { top: 12, bottom: 12 },
          // La rueda y el dedo mueven la pagina, no la celda.
          scrollbar: { vertical: 'hidden', alwaysConsumeMouseWheel: false },
        }}
      />
    </div>
  )
}

export default EditorCelda

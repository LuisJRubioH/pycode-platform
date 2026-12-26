import Markdown from '../Markdown'

/** Texto de la referencia: trae `código` y **negrita**. */
export default function Texto({ children }: { children: string }) {
  return (
    <Markdown className="prose prose-slate max-w-none prose-p:my-0">{children}</Markdown>
  )
}

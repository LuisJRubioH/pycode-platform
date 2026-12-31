import TextoConCodigo from './TextoConCodigo'

const ListaPistas: React.FC<{ pistas?: string[] }> = ({ pistas = [] }) => (
  <>
    {pistas.map((pista, i) => (
      <p key={pista} className="rounded-lg bg-aviso-fondo p-3 text-sm text-aviso">
        <strong>Pista {i + 1}:</strong> <TextoConCodigo>{pista}</TextoConCodigo>
      </p>
    ))}
  </>
)

export default ListaPistas

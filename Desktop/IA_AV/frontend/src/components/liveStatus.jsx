export default function LiveStatus({ latest }) {
  if (!latest) return <p>Cargando...</p>;

  const r = latest.data?.result;

  return (
    <div>
      <p>👷 Personas: {r?.persons}</p>
      <p>🪖 Casco: {r?.helmet_status}</p>
      <p>📷 Imagen: {latest.data?.processed}</p>
    </div>
  );
}
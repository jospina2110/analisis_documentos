export default function LiveFeed({ latest }) {
  if (!latest) return <p>No data</p>;

  const result = latest?.data?.result;

  return (
    <div>
      <p><b>🕒 Timestamp:</b> {latest.timestamp}</p>
      <p><b>👷 Personas:</b> {result?.persons}</p>
      <p><b>🪖 Casco:</b> {result?.helmet_status}</p>

      {result?.processed_image && (
        <img
          src={`http://127.0.0.1:8000/${result.processed_image}`}
          alt="processed"
          style={{
            width: "100%",
            marginTop: 10,
            borderRadius: 10,
            border: "1px solid #475569"
          }}
        />
      )}
    </div>
  );
}
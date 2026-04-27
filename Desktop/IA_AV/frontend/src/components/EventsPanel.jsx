export default function EventsPanel({ events }) {
  return (
    <div style={styles.container}>
      {events.slice().reverse().map((e, i) => (
        <div key={i} style={styles.card}>

          <p style={styles.time}>
            🕒 {e.timestamp}
          </p>

          {e.data?.alerts?.length > 0 ? (
            e.data.alerts.map((a, idx) => (
              <div key={idx} style={styles.alert}>
                ⚠️ {a}
              </div>
            ))
          ) : (
            <p style={styles.ok}>Sin alertas</p>
          )}

        </div>
      ))}
    </div>
  );
}

const styles = {
  container: {
    maxHeight: "500px",
    overflowY: "auto",
    paddingRight: 5,
  },

  card: {
    background: "rgba(15, 23, 42, 0.8)",
    border: "1px solid #334155",
    padding: 10,
    marginBottom: 10,
    borderRadius: 12,
  },

  time: {
    fontSize: 12,
    color: "#94a3b8",
    marginBottom: 5,
  },

  alert: {
    background: "#7f1d1d",
    padding: 8,
    marginTop: 5,
    borderRadius: 8,
    fontSize: 12,
  },

  ok: {
    color: "#22c55e",
    fontSize: 12,
  }
};
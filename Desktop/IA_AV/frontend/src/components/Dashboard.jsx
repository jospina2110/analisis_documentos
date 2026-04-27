import { useEffect, useState } from "react";
import api from "../api/axios";
import EventsPanel from "./EventsPanel";
import LiveStatus from "./LiveStatus";

export default function Dashboard() {
  const [events, setEvents] = useState([]);
  const [latest, setLatest] = useState(null);

  const loadData = async () => {
    try {
      const res = await api.get("/events");
      setEvents(res.data.events);

      const last = await api.get("/events/latest");
      setLatest(last.data.event);
    } catch (err) {
      console.log("Error API:", err.message);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 3000);
    return () => clearInterval(interval);
  }, []);

  const data = latest?.data?.result;

  return (
    <div style={styles.container}>

      {/* HEADER */}
      <div style={styles.header}>
        <h1>🚧 SmartSite AI Dashboard</h1>
        <p>Monitoreo en tiempo real de obra</p>
      </div>

      {/* KPI */}
      <div style={styles.kpiRow}>
        <div style={styles.kpi}>
          👷 Personas: {data?.persons ?? 0}
        </div>

        <div style={styles.kpi}>
          🪖 Casco: {data?.helmet_status ?? "N/A"}
        </div>

        <div style={styles.kpi}>
          🚨 Eventos: {events.length}
        </div>
      </div>

      {/* MAIN GRID */}
      <div style={styles.grid}>

        <div style={styles.card}>
          <h3>📡 Estado en Vivo</h3>
          <LiveStatus latest={latest} />
        </div>

        <div style={styles.card}>
          <h3>🚨 Eventos</h3>
          <EventsPanel events={events} />
        </div>

      </div>

    </div>
  );
}

const styles = {
  container: {
    padding: 20,
    minHeight: "100vh",
    background: "#0f172a",
    color: "white",
    fontFamily: "Arial",
  },

  header: {
    marginBottom: 20,
    textAlign: "center",
  },

  kpiRow: {
    display: "grid",
    gridTemplateColumns: "repeat(3, 1fr)",
    gap: 10,
    marginBottom: 20,
  },

  kpi: {
    background: "#1e293b",
    padding: 15,
    borderRadius: 10,
    textAlign: "center",
  },

  grid: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: 20,
  },

  card: {
    background: "#1e293b",
    padding: 15,
    borderRadius: 10,
  },
};
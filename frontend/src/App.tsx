import { useState, useEffect } from "react";
import {
  ShieldCheck,
  ShieldAlert,
  Cpu,
  Activity,
  Server,
  Zap,
  Terminal,
} from "lucide-react";
import "./App.css";

interface LogWindow {
  id: string;
  timestamp: string;
  target: string;
  apis: string[];
  cpu: number;
  status: "Normal" | "Attack Detected";
}

export default function App() {
  const [logs, setLogs] = useState<LogWindow[]>([]);
  const [systemStatus, setSystemStatus] = useState<
    "Monitoring" | "Remediating"
  >("Monitoring");
  const [threatsBlocked, setThreatsBlocked] = useState(0);

  // Fetching live data from your Python FastAPI backend
  useEffect(() => {
    const fetchLiveLog = async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/api/next-log");
        const liveLog = await response.json();

        // Add the new log to the top of the list, keeping only the latest 10 logs
        setLogs((prev) => [liveLog, ...prev].slice(0, 10));

        if (liveLog.status === "Attack Detected") {
          setSystemStatus("Remediating");
          setThreatsBlocked((prev) => prev + 1);
          // Reset system status after 4 seconds to simulate the remediation finishing
          setTimeout(() => setSystemStatus("Monitoring"), 4000);
        }
      } catch (error) {
        console.error("Failed to fetch log from Python backend:", error);
      }
    };

    // Poll the backend every 3 seconds for a new log
    const intervalId = setInterval(fetchLiveLog, 3000);

    // Cleanup interval if the component unmounts
    return () => clearInterval(intervalId);
  }, []);

  return (
    <div className="dashboard-container">
      {/* Header / Hero Section */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "40px",
        }}
      >
        <div>
          <h1
            style={{
              fontSize: "42px",
              margin: "0 0 10px 0",
              letterSpacing: "-1px",
            }}
          >
            SERVERLESS{" "}
            <span
              style={{
                color: "var(--neon-blue)",
                textShadow: "var(--neon-blue-glow)",
              }}
            >
              SECURITY.
            </span>
          </h1>
          <p
            style={{ color: "var(--text-muted)", margin: 0, fontSize: "18px" }}
          >
            Automated Cryptojacking Detection & Response
          </p>
        </div>

        {/* Main Status Badge */}
        <div
          className={`glass-card ${systemStatus === "Remediating" ? "status-remediating" : ""}`}
          style={{
            display: "flex",
            alignItems: "center",
            gap: "12px",
            padding: "15px 25px",
            backgroundColor:
              systemStatus === "Monitoring"
                ? "rgba(16, 185, 129, 0.1)"
                : "rgba(220, 53, 69, 0.1)",
          }}
        >
          {systemStatus === "Monitoring" ? (
            <ShieldCheck size={28} color="#10b981" />
          ) : (
            <ShieldAlert size={28} color="#dc3545" />
          )}
          <div>
            <div
              style={{
                fontSize: "12px",
                color: "var(--text-muted)",
                textTransform: "uppercase",
              }}
            >
              System Status
            </div>
            <div
              style={{
                fontSize: "18px",
                fontWeight: "bold",
                color: systemStatus === "Monitoring" ? "#10b981" : "#dc3545",
              }}
            >
              {systemStatus === "Monitoring"
                ? "ACTIVE MONITORING"
                : "THREAT ISOLATED (CONCURRENCY 0)"}
            </div>
          </div>
        </div>
      </div>

      {/* Top Analytics Widgets */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(3, 1fr)",
          gap: "20px",
          marginBottom: "40px",
        }}
      >
        <div
          className="glass-card"
          style={{ display: "flex", alignItems: "center", gap: "15px" }}
        >
          <div
            style={{
              padding: "15px",
              backgroundColor: "rgba(0, 82, 255, 0.1)",
              borderRadius: "10px",
            }}
          >
            <Server color="var(--neon-blue)" />
          </div>
          <div>
            <h3 style={{ margin: 0, fontSize: "24px" }}>AWS Lambda</h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>
              Target Environment
            </p>
          </div>
        </div>

        <div
          className="glass-card"
          style={{ display: "flex", alignItems: "center", gap: "15px" }}
        >
          <div
            style={{
              padding: "15px",
              backgroundColor: "rgba(16, 185, 129, 0.1)",
              borderRadius: "10px",
            }}
          >
            <Zap color="#10b981" />
          </div>
          <div>
            <h3 style={{ margin: 0, fontSize: "24px" }}>{threatsBlocked}</h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>
              Threats Auto-Blocked
            </p>
          </div>
        </div>

        <div
          className="glass-card"
          style={{ display: "flex", alignItems: "center", gap: "15px" }}
        >
          <div
            style={{
              padding: "15px",
              backgroundColor: "rgba(245, 158, 11, 0.1)",
              borderRadius: "10px",
            }}
          >
            <Activity color="#f59e0b" />
          </div>
          <div>
            <h3 style={{ margin: 0, fontSize: "24px" }}>30s</h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>
              Trajectory Windows
            </p>
          </div>
        </div>
      </div>

      {/* Logs Table Section */}
      <div className="glass-card">
        <h2
          style={{
            margin: "0 0 20px 0",
            display: "flex",
            alignItems: "center",
            gap: "10px",
          }}
        >
          <Terminal size={24} color="var(--neon-blue)" /> Live Trajectory
          Analysis
        </h2>

        <table className="dark-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>API Sequence (TF-IDF Vectorized)</th>
              <th>
                <div
                  style={{ display: "flex", alignItems: "center", gap: "5px" }}
                >
                  <Cpu size={16} /> Avg CPU
                </div>
              </th>
              <th>ML Classification</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td style={{ color: "var(--text-muted)" }}>{log.timestamp}</td>
                <td style={{ fontFamily: "monospace", color: "#60a5fa" }}>
                  {log.apis.join(" → ")}
                </td>
                <td
                  style={{
                    fontWeight: "bold",
                    color: log.cpu > 80 ? "#dc3545" : "#10b981",
                  }}
                >
                  {log.cpu}%
                </td>
                <td>
                  <span
                    style={{
                      backgroundColor:
                        log.status === "Attack Detected"
                          ? "rgba(220, 53, 69, 0.15)"
                          : "rgba(16, 185, 129, 0.15)",
                      color:
                        log.status === "Attack Detected"
                          ? "#ff6b6b"
                          : "#34d399",
                      border: `1px solid ${log.status === "Attack Detected" ? "#dc3545" : "#10b981"}`,
                      padding: "6px 12px",
                      borderRadius: "20px",
                      fontSize: "12px",
                      fontWeight: "bold",
                      textTransform: "uppercase",
                      whiteSpace:
                        "nowrap" /* This forces the text to stay on one line */,
                    }}
                  >
                    {log.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import { useEffect, useState } from "react";
import "./Dashboard.css";

export default function Dashboard() {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    const interval = setInterval(() => {
      fetch("/logs")
        .then((res) => res.json())
        .then((data) => setLogs(data.reverse()));
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="dashboard">
      {/* Logs Panel */}
      <div className="panel logs-panel">
        <div className="panel-header">📋 Detections Log</div>
        <div className="panel-body">
          {logs.length === 0 ? (
            <div className="empty">No logs yet...</div>
          ) : (
            logs.map((log, idx) => (
              <div key={idx} className="log-entry">
                <span className="time">{log.time}</span> — {log.event}
              </div>
            ))
          )}
        </div>
      </div>

      {/* Video Panel */}
      <div className="panel video-panel">
        <div className="panel-header">🎥 Live Camera Feed</div>
        <div className="panel-body video-body">
          <img src="/video" alt="Live Detection" />
        </div>
      </div>
    </div>
  );
}

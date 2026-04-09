export default function HealthBanner({ alerts }) {
  if (!alerts || alerts.length === 0) return null

  return (
    <div className="health-banner" id="health-banner">
      <div className="health-banner-title">
        🚨 System Alerts ({alerts.length})
      </div>
      {alerts.map((alert, i) => (
        <div key={i} className="health-banner-alert">
          • {alert}
        </div>
      ))}
    </div>
  )
}

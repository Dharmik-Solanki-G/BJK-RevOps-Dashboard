export default function KPICards({ kpis }) {
  if (!kpis) return null

  const cards = [
    {
      icon: '📥',
      value: kpis.opted_in_today ?? 0,
      label: 'Opt-ins Today',
      format: 'number',
    },
    {
      icon: '📞',
      value: kpis.booked_this_week ?? 0,
      label: 'Calls Booked This Week',
      format: 'number',
    },
    {
      icon: '✅',
      value: kpis.show_up_rate_this_week ?? 0,
      label: 'Show-Up Rate',
      format: 'percent',
    },
    {
      icon: '💰',
      value: kpis.cash_collected_this_week ?? 0,
      label: 'Cash Collected This Week',
      format: 'money',
    },
  ]

  const formatValue = (value, format) => {
    switch (format) {
      case 'money':
        return `$${value.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`
      case 'percent':
        return `${value.toFixed(1)}%`
      default:
        return value.toLocaleString()
    }
  }

  return (
    <div className="kpi-grid" id="kpi-cards">
      {cards.map((card, i) => (
        <div className="kpi-card" key={i} id={`kpi-card-${i}`}>
          <div className="kpi-icon">{card.icon}</div>
          <div className="kpi-value">{formatValue(card.value, card.format)}</div>
          <div className="kpi-label">{card.label}</div>
        </div>
      ))}
    </div>
  )
}

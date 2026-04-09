export default function WebinarTable({ stats }) {
  if (!stats || stats.length === 0) return null

  const fmtMoney = (n) => `$${(n || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`
  const fmtPct = (n) => `${((n || 0) * 100).toFixed(1)}%`
  const fmtRoas = (n) => `${(n || 0).toFixed(2)}x`

  const roasClass = (val) => {
    if (val >= 1.0) return 'roas-good'
    if (val >= 0.5) return 'roas-mid'
    return 'roas-bad'
  }

  // Totals
  const totals = stats.reduce((acc, w) => ({
    ad_spend: acc.ad_spend + (w.ad_spend || 0),
    paid_regs: acc.paid_regs + (w.paid_regs || 0),
    organic_regs: acc.organic_regs + (w.organic_regs || 0),
    total_regs: acc.total_regs + (w.total_regs || 0),
    live_attendees_5min: acc.live_attendees_5min + (w.live_attendees_5min || 0),
    booked_calls: acc.booked_calls + (w.booked_calls || 0),
    sales: acc.sales + (w.sales || 0),
    cash_collected: acc.cash_collected + (w.cash_collected || 0),
    contract_value: acc.contract_value + (w.contract_value || 0),
  }), {
    ad_spend: 0, paid_regs: 0, organic_regs: 0, total_regs: 0,
    live_attendees_5min: 0, booked_calls: 0, sales: 0,
    cash_collected: 0, contract_value: 0,
  })

  const totalRoas = totals.ad_spend > 0 ? totals.cash_collected / totals.ad_spend : 0

  return (
    <div className="table-section" id="webinar-table">
      <div className="section-title">
        <span className="icon">📡</span>
        Webinar Performance
      </div>
      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Date</th>
              <th className="number">Ad Spend</th>
              <th className="number">Paid Regs</th>
              <th className="number">Organic</th>
              <th className="number">Total</th>
              <th className="number">Attendees</th>
              <th className="number">Show%</th>
              <th className="number">Booked</th>
              <th className="number">Book%</th>
              <th className="number">Sales</th>
              <th className="number">Cash</th>
              <th className="number">Contract</th>
              <th className="number">ROAS</th>
            </tr>
          </thead>
          <tbody>
            {stats.map((w) => (
              <tr key={w.webinar_number}>
                <td style={{ fontWeight: 700, color: 'var(--accent-indigo)' }}>{w.webinar_number}</td>
                <td>{w.webinar_date || '—'}</td>
                <td className="number money">{fmtMoney(w.ad_spend)}</td>
                <td className="number">{(w.paid_regs || 0).toLocaleString()}</td>
                <td className="number">{(w.organic_regs || 0).toLocaleString()}</td>
                <td className="number" style={{ fontWeight: 600 }}>{(w.total_regs || 0).toLocaleString()}</td>
                <td className="number">{(w.live_attendees_5min || 0).toLocaleString()}</td>
                <td className="number pct">{fmtPct(w.show_up_rate)}</td>
                <td className="number">{(w.booked_calls || 0).toLocaleString()}</td>
                <td className="number pct">{fmtPct(w.booking_rate)}</td>
                <td className="number" style={{ fontWeight: 700 }}>{w.sales || 0}</td>
                <td className="number money">{fmtMoney(w.cash_collected)}</td>
                <td className="number money">{fmtMoney(w.contract_value)}</td>
                <td className={`number ${roasClass(w.roas_cash)}`}>{fmtRoas(w.roas_cash)}</td>
              </tr>
            ))}
            <tr className="total-row">
              <td colSpan={2} style={{ fontWeight: 700 }}>TOTAL</td>
              <td className="number">{fmtMoney(totals.ad_spend)}</td>
              <td className="number">{totals.paid_regs.toLocaleString()}</td>
              <td className="number">{totals.organic_regs.toLocaleString()}</td>
              <td className="number">{totals.total_regs.toLocaleString()}</td>
              <td className="number">{totals.live_attendees_5min.toLocaleString()}</td>
              <td className="number">—</td>
              <td className="number">{totals.booked_calls.toLocaleString()}</td>
              <td className="number">—</td>
              <td className="number">{totals.sales}</td>
              <td className="number">{fmtMoney(totals.cash_collected)}</td>
              <td className="number">{fmtMoney(totals.contract_value)}</td>
              <td className={`number ${roasClass(totalRoas)}`}>{fmtRoas(totalRoas)}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}

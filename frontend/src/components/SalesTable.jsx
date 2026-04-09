export default function SalesTable({ sales, totals }) {
  if (!sales || sales.length === 0) return null

  const fmtMoney = (n) => `$${(n || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`

  const totalCash = sales.reduce((sum, s) => sum + (s.cash_collected || 0), 0)
  const totalContract = sales.reduce((sum, s) => sum + (s.contract_value || 0), 0)
  const totalOutstanding = sales.reduce((sum, s) => sum + (s.outstanding || 0), 0)

  return (
    <div className="table-section" id="sales-table">
      <div className="section-title">
        <span className="icon">🏆</span>
        Sales Detail
      </div>
      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th className="number">Cash Collected</th>
              <th className="number">Contract Value</th>
              <th className="number">Outstanding</th>
              <th>Payment Plan</th>
              <th className="number">Webinar</th>
              <th>Source</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {sales.map((s, i) => (
              <tr key={i}>
                <td style={{ fontWeight: 600 }}>{s.student_name || '—'}</td>
                <td style={{ color: 'var(--text-secondary)', fontSize: '12px' }}>{s.email}</td>
                <td className="number money">{fmtMoney(s.cash_collected)}</td>
                <td className="number money">{fmtMoney(s.contract_value)}</td>
                <td className="number" style={{ color: s.outstanding > 0 ? 'var(--accent-orange)' : 'var(--text-muted)' }}>
                  {fmtMoney(s.outstanding)}
                </td>
                <td style={{ color: 'var(--text-secondary)', fontSize: '12px', maxWidth: '180px' }}>
                  {s.payment_plan || '—'}
                </td>
                <td className="number" style={{ fontWeight: 600, color: 'var(--accent-indigo)' }}>
                  #{s.webinar_number}
                </td>
                <td>
                  <span className={`source-badge ${s.source || 'manual'}`}>
                    {s.source === 'paid_fb' ? 'Paid FB' : s.source === 'organic_ig' ? 'Organic IG' : s.source || 'Manual'}
                  </span>
                </td>
                <td style={{ color: 'var(--text-secondary)', whiteSpace: 'nowrap' }}>{s.sale_date || '—'}</td>
              </tr>
            ))}
            <tr className="total-row">
              <td colSpan={2} style={{ fontWeight: 700 }}>TOTAL ({sales.length} sales)</td>
              <td className="number">{fmtMoney(totalCash)}</td>
              <td className="number">{fmtMoney(totalContract)}</td>
              <td className="number">{fmtMoney(totalOutstanding)}</td>
              <td colSpan={4}></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}

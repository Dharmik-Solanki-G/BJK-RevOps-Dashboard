import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'

const STAGES = ['opted_in', 'qualified', 'booked', 'showed', 'closed_won']
const STAGE_LABELS = {
  opted_in: 'Opted In',
  qualified: 'Qualified',
  booked: 'Booked',
  showed: 'Showed',
  closed_won: 'Closed Won',
}

const PAID_COLOR = '#3b82f6'
const ORGANIC_COLOR = '#f59e0b'

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background: 'rgba(15, 15, 40, 0.95)',
      border: '1px solid rgba(99, 102, 241, 0.3)',
      borderRadius: '8px',
      padding: '12px 16px',
      fontSize: '13px',
      boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
    }}>
      <div style={{ fontWeight: 700, marginBottom: 6, color: '#f1f5f9' }}>{label}</div>
      {payload.map((p, i) => (
        <div key={i} style={{ color: p.color, marginBottom: 2, fontWeight: 500 }}>
          {p.name}: {p.value?.toLocaleString()}
        </div>
      ))}
    </div>
  )
}

export default function FunnelComparison({ funnel }) {
  if (!funnel) return null

  const paid = funnel.paid_fb || {}
  const organic = funnel.organic_ig || {}

  const chartData = STAGES.map((stage) => ({
    stage: STAGE_LABELS[stage],
    'Paid FB': paid[stage] || 0,
    'Organic IG': organic[stage] || 0,
  }))

  // Compute conversion rates
  const getRate = (current, prev) => {
    if (!prev || prev === 0) return ''
    return `${((current / prev) * 100).toFixed(1)}%`
  }

  return (
    <div className="funnel-section" id="funnel-comparison">
      <div className="section-title">
        <span className="icon">📊</span>
        Full Funnel Comparison
      </div>
      <div className="funnel-chart-container">
        <div className="funnel-legend">
          <div className="legend-item">
            <span className="legend-dot paid" />
            Paid FB ({(paid.opted_in || 0).toLocaleString()} leads)
          </div>
          <div className="legend-item">
            <span className="legend-dot organic" />
            Organic IG ({(organic.opted_in || 0).toLocaleString()} leads)
          </div>
        </div>

        <ResponsiveContainer width="100%" height={360}>
          <BarChart data={chartData} barGap={4} barCategoryGap="20%">
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
            <XAxis
              dataKey="stage"
              tick={{ fill: '#94a3b8', fontSize: 12, fontWeight: 500 }}
              axisLine={{ stroke: 'rgba(99,102,241,0.15)' }}
              tickLine={false}
            />
            <YAxis
              tick={{ fill: '#64748b', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              width={60}
            />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="Paid FB" fill={PAID_COLOR} radius={[6, 6, 0, 0]} maxBarSize={60} />
            <Bar dataKey="Organic IG" fill={ORGANIC_COLOR} radius={[6, 6, 0, 0]} maxBarSize={60} />
          </BarChart>
        </ResponsiveContainer>

        {/* Conversion rates strip */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-around',
          padding: '16px 40px 0',
          borderTop: '1px solid rgba(99,102,241,0.08)',
          marginTop: '8px',
        }}>
          {STAGES.map((stage, i) => {
            if (i === 0) return <div key={stage} style={{ flex: 1, textAlign: 'center' }} />
            const prevStage = STAGES[i - 1]
            const paidRate = getRate(paid[stage], paid[prevStage])
            const orgRate = getRate(organic[stage], organic[prevStage])
            return (
              <div key={stage} style={{ flex: 1, textAlign: 'center' }}>
                <div style={{ fontSize: 11, color: PAID_COLOR, fontWeight: 600 }}>{paidRate || '—'}</div>
                <div style={{ fontSize: 11, color: ORGANIC_COLOR, fontWeight: 600 }}>{orgRate || '—'}</div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

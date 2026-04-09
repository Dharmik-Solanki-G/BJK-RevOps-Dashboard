import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts'

const COLORS = {
  paid_fb: '#3b82f6',
  organic_ig: '#f59e0b',
  other: '#64748b',
}

const LABELS = {
  paid_fb: 'Paid FB',
  organic_ig: 'Organic IG',
  other: 'Other',
}

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null
  const d = payload[0]
  return (
    <div style={{
      background: 'rgba(15, 15, 40, 0.95)',
      border: '1px solid rgba(99, 102, 241, 0.3)',
      borderRadius: '8px',
      padding: '10px 14px',
      fontSize: '13px',
      boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
    }}>
      <div style={{ color: d.payload.fill, fontWeight: 700 }}>{d.name}</div>
      <div style={{ color: '#f1f5f9', marginTop: 2 }}>{d.value?.toLocaleString()} leads</div>
    </div>
  )
}

const renderCustomLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent, name }) => {
  if (percent < 0.05) return null
  const RADIAN = Math.PI / 180
  const radius = innerRadius + (outerRadius - innerRadius) * 0.5
  const x = cx + radius * Math.cos(-midAngle * RADIAN)
  const y = cy + radius * Math.sin(-midAngle * RADIAN)
  return (
    <text x={x} y={y} fill="white" textAnchor="middle" dominantBaseline="central"
      style={{ fontSize: '12px', fontWeight: 700 }}>
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  )
}

export default function SourcePie({ funnel }) {
  if (!funnel) return null

  const paid = funnel.paid_fb || {}
  const organic = funnel.organic_ig || {}

  // All leads pie
  const allLeadsData = [
    { name: 'Paid FB', value: paid.opted_in || 0, fill: COLORS.paid_fb },
    { name: 'Organic IG', value: organic.opted_in || 0, fill: COLORS.organic_ig },
  ].filter(d => d.value > 0)

  // Closed deals pie
  const closedData = [
    { name: 'Paid FB', value: paid.closed_won || 0, fill: COLORS.paid_fb },
    { name: 'Organic IG', value: organic.closed_won || 0, fill: COLORS.organic_ig },
  ].filter(d => d.value > 0)

  return (
    <div className="pie-section" id="source-pies">
      <div className="section-title">
        <span className="icon">🎯</span>
        Lead Source Breakdown
      </div>
      <div className="pie-grid">
        <div className="pie-card">
          <div className="pie-card-title">All Leads by Source</div>
          {allLeadsData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={allLeadsData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={110}
                  paddingAngle={3}
                  dataKey="value"
                  label={renderCustomLabel}
                  labelLine={false}
                  stroke="none"
                >
                  {allLeadsData.map((entry, i) => (
                    <Cell key={i} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ color: 'var(--text-muted)', padding: '60px 0' }}>No data</div>
          )}
          <div style={{ display: 'flex', gap: 20, marginTop: 8 }}>
            {allLeadsData.map(d => (
              <div key={d.name} className="legend-item">
                <span className="legend-dot" style={{ background: d.fill }} />
                {d.name}: {d.value.toLocaleString()}
              </div>
            ))}
          </div>
        </div>

        <div className="pie-card">
          <div className="pie-card-title">Closed Deals by Source</div>
          {closedData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={closedData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={110}
                  paddingAngle={3}
                  dataKey="value"
                  label={renderCustomLabel}
                  labelLine={false}
                  stroke="none"
                >
                  {closedData.map((entry, i) => (
                    <Cell key={i} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ color: 'var(--text-muted)', padding: '60px 0' }}>No closed deals yet</div>
          )}
          <div style={{ display: 'flex', gap: 20, marginTop: 8 }}>
            {closedData.map(d => (
              <div key={d.name} className="legend-item">
                <span className="legend-dot" style={{ background: d.fill }} />
                {d.name}: {d.value.toLocaleString()}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

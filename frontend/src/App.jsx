import { useState, useEffect, useCallback } from 'react'
import KPICards from './components/KPICards'
import FunnelComparison from './components/FunnelComparison'
import WebinarTable from './components/WebinarTable'
import SalesTable from './components/SalesTable'
import SourcePie from './components/SourcePie'
import HealthBanner from './components/HealthBanner'

const API_BASE = import.meta.env.VITE_API_URL || ''

export default function App() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [lastRefresh, setLastRefresh] = useState(null)
  const [error, setError] = useState(null)

  const fetchData = useCallback(async () => {
    try {
      const resp = await fetch(`${API_BASE}/api/dashboard`)
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
      const json = await resp.json()
      setData(json)
      setLastRefresh(new Date())
      setError(null)
    } catch (e) {
      console.error('Dashboard fetch failed:', e)
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [fetchData])

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner" />
        <div className="loading-text">Loading BJK RevOps Dashboard...</div>
      </div>
    )
  }

  if (error && !data) {
    return (
      <div className="loading-screen">
        <div style={{ fontSize: '48px' }}>⚠️</div>
        <div className="loading-text">Failed to connect to API: {error}</div>
        <button className="refresh-btn" onClick={fetchData} style={{ marginTop: '12px' }}>
          Retry
        </button>
      </div>
    )
  }

  const fmt = (n) => n?.toLocaleString() ?? '0'
  const fmtMoney = (n) => `$${(n || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`

  return (
    <div className="dashboard">
      {/* Header */}
      <header className="dashboard-header" id="dashboard-header">
        <div className="header-left">
          <div className="header-logo">BJK</div>
          <div>
            <h1 className="header-title">Revenue Pipeline</h1>
            <div className="header-subtitle">BJK University — Live Operations Dashboard</div>
          </div>
        </div>
        <div className="header-right">
          <button className="refresh-btn" onClick={fetchData} id="refresh-button">
            ↻ Refresh
          </button>
          <span className="last-updated">
            Updated: {lastRefresh?.toLocaleTimeString()}
          </span>
        </div>
      </header>

      {/* Health Alerts */}
      {data?.system_health?.alerts?.length > 0 && (
        <HealthBanner alerts={data.system_health.alerts} />
      )}

      {/* Totals Bar */}
      <div className="totals-bar" id="totals-bar">
        <div className="total-item">
          <div className="total-item-value">{fmt(data?.totals?.total_leads)}</div>
          <div className="total-item-label">Total Leads</div>
        </div>
        <div className="total-item">
          <div className="total-item-value">{fmt(data?.totals?.total_paid_fb)}</div>
          <div className="total-item-label">Paid FB</div>
        </div>
        <div className="total-item">
          <div className="total-item-value">{fmt(data?.totals?.total_organic_ig)}</div>
          <div className="total-item-label">Organic IG</div>
        </div>
        <div className="total-item">
          <div className="total-item-value" style={{ color: 'var(--accent-emerald)' }}>
            {fmtMoney(data?.totals?.total_cash_collected)}
          </div>
          <div className="total-item-label">Cash Collected</div>
        </div>
        <div className="total-item">
          <div className="total-item-value" style={{ color: 'var(--accent-cyan)' }}>
            {fmtMoney(data?.totals?.total_contract_value)}
          </div>
          <div className="total-item-label">Contract Value</div>
        </div>
      </div>

      {/* KPI Cards */}
      <KPICards kpis={data?.kpis} />

      {/* Funnel Comparison */}
      <FunnelComparison funnel={data?.funnel} />

      {/* Webinar Performance */}
      <WebinarTable stats={data?.webinar_stats} />

      {/* Sales Detail */}
      <SalesTable sales={data?.sales_detail} totals={data?.totals} />

      {/* Source Breakdown Pies */}
      <SourcePie funnel={data?.funnel} />
    </div>
  )
}

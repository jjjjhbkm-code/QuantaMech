import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getHistory } from '../services/api'

export default function History() {
  const navigate = useNavigate()
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getHistory()
      .then(res => setHistory(res.data.history || []))
      .catch(() => setHistory([]))
      .finally(() => setLoading(false))
  }, [])

  const getRiskColor = risk => {
    if (!risk) return '#555'
    if (risk.includes('CRITICAL')) return '#ff4444'
    if (risk.includes('HIGH'))     return '#ffaa00'
    if (risk.includes('MEDIUM'))   return '#ff8800'
    return '#00ff88'
  }

  return (
    <div style={{ paddingTop: '80px', minHeight: '100vh', background: '#0a0a0f', padding: '100px 6rem 4rem' }}>

      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '4px', marginBottom: '0.5rem' }}>
          — ANALYSIS HISTORY —
        </div>
        <h1 style={{ fontSize: '2.5rem', fontWeight: 900, color: '#fff' }}>
          Past <span style={{ color: '#00e5ff' }}>Analyses</span>
        </h1>
      </div>

      {/* Table */}
      {loading ? (
        <div style={{ fontFamily: 'monospace', color: '#555', textAlign: 'center', padding: '4rem' }}>
          Loading history...
        </div>
      ) : history.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '4rem' }}>
          <div style={{ fontFamily: 'monospace', color: '#555', fontSize: '1rem', marginBottom: '1.5rem' }}>
            No analyses yet
          </div>
          <button
            onClick={() => navigate('/analyze')}
            style={{ fontFamily: 'monospace', padding: '0.8rem 2rem', background: '#00e5ff', color: '#000', border: 'none', cursor: 'pointer', fontWeight: 'bold' }}
          >
            Run First Analysis →
          </button>
        </div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ background: '#111118' }}>
              {['Component', 'File', 'Risk', 'RPN', 'Safety Factor', 'Grade', 'Date', 'Status'].map(h => (
                <th key={h} style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#888', padding: '1rem', textAlign: 'left', letterSpacing: '1px', borderBottom: '1px solid #2a2a3a' }}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {history.map((item, i) => (
              <tr
                key={item.id}
                style={{ borderBottom: '1px solid #1a1a24', cursor: 'pointer', transition: 'background 0.2s' }}
                onMouseEnter={e => e.currentTarget.style.background = '#111118'}
                onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
              >
                <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#e8e8f0', padding: '1rem', fontWeight: 'bold' }}>
                  {item.component_name}
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#666', padding: '1rem' }}>
                  {item.filename}
                </td>
                <td style={{ padding: '1rem' }}>
                  <span style={{
                    fontFamily: 'monospace', fontSize: '0.7rem',
                    padding: '2px 8px',
                    border: `1px solid ${getRiskColor(item.overall_risk)}`,
                    background: getRiskColor(item.overall_risk) + '22',
                    color: getRiskColor(item.overall_risk)
                  }}>
                    {item.overall_risk || 'N/A'}
                  </span>
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#ffd700', padding: '1rem', fontWeight: 'bold' }}>
                  {item.highest_rpn ?? 'N/A'}
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#00ff88', padding: '1rem' }}>
                  {item.safety_factor?.toFixed(2) ?? 'N/A'}
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '1rem', color: item.quality_grade === 'A' ? '#00ff88' : '#ffd700', padding: '1rem', fontWeight: 'bold' }}>
                  {item.quality_grade ?? 'N/A'}
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#555', padding: '1rem' }}>
                  {new Date(item.created_at).toLocaleDateString()}
                </td>
                <td style={{ padding: '1rem' }}>
                  <span style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00ff88' }}>
                    {item.status === 'success' ? '✅' : '❌'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
import { useLocation, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import toast from 'react-hot-toast'
import { motion, AnimatePresence } from 'framer-motion'
import PDFButton from '../components/PDFButton'
import { Spinner } from '../components/Loader'
import { ErrorMessage } from '../components/ErrorBoundary'

// ── Risk Badge ─────────────────────────────────────────────────
const RiskBadge = ({ risk }) => {
  const color = risk?.includes('CRITICAL') ? '#ff4444' :
                risk?.includes('HIGH')     ? '#ffaa00' :
                risk?.includes('MEDIUM')   ? '#ff8800' : '#00ff88'
  return (
    <span style={{
      fontFamily:  'monospace',
      fontSize:    '0.75rem',
      padding:     '3px 10px',
      border:      `1px solid ${color}`,
      background:  color + '22',
      color,
      letterSpacing: '1px'
    }}>
      {risk || 'N/A'}
    </span>
  )
}

// ── Metric Card ────────────────────────────────────────────────
const MetricCard = ({ label, value, unit, color, icon }) => {
  const [displayed, setDisplayed] = useState(0)
  const numVal = parseFloat(value)

  useEffect(() => {
    if (isNaN(numVal)) return
    let start    = 0
    const step   = numVal / 40
    const timer  = setInterval(() => {
      start += step
      if (start >= numVal) { setDisplayed(numVal); clearInterval(timer) }
      else setDisplayed(parseFloat(start.toFixed(2)))
    }, 30)
    return () => clearInterval(timer)
  }, [value])

  return (
    <motion.div
      initial    = {{ opacity: 0, y: 20 }}
      animate    = {{ opacity: 1, y: 0  }}
      whileHover = {{ y: -4, transition: { duration: 0.2 } }}
      style={{
        padding:    '1.5rem',
        border:     `1px solid ${color}33`,
        background: color + '08',
        clipPath:   'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 0 100%)',
        cursor:     'default'
      }}
    >
      <div style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>{icon}</div>
      <div style={{
        fontFamily:    'monospace',
        fontSize:      '0.65rem',
        color:         '#666',
        letterSpacing: '2px',
        marginBottom:  '0.3rem'
      }}>
        {label}
      </div>
      <div style={{
        fontSize:   '1.8rem',
        fontWeight: 900,
        color,
        fontFamily: 'monospace'
      }}>
        {isNaN(numVal) ? (value ?? 'N/A') : displayed}
      </div>
      {unit && (
        <div style={{
          fontFamily: 'monospace',
          fontSize:   '0.7rem',
          color:      '#555',
          marginTop:  '0.2rem'
        }}>
          {unit}
        </div>
      )}
    </motion.div>
  )
}

// ── Tab Button ─────────────────────────────────────────────────
const TabBtn = ({ active, onClick, children }) => (
  <button
    onClick={onClick}
    style={{
      fontFamily:   'monospace',
      fontSize:     '0.75rem',
      padding:      '0.6rem 1.2rem',
      background:   active ? '#111118' : 'transparent',
      color:        active ? '#00e5ff' : '#555',
      border:       'none',
      borderBottom: active ? '2px solid #00e5ff' : '2px solid transparent',
      cursor:       'pointer',
      letterSpacing:'1px',
      transition:   'all 0.2s',
      whiteSpace:   'nowrap'
    }}
  >
    {children}
  </button>
)

// ── Data Row ───────────────────────────────────────────────────
const DataRow = ({ label, value, color }) => (
  <div style={{
    display:        'flex',
    justifyContent: 'space-between',
    alignItems:     'center',
    padding:        '0.6rem 0',
    borderBottom:   '1px solid #1a1a24'
  }}>
    <span style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#666' }}>
      {label}
    </span>
    <span style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: color || '#e8e8f0' }}>
      {String(value ?? 'N/A')}
    </span>
  </div>
)

// ── Main Dashboard ─────────────────────────────────────────────
export default function Dashboard() {
  const location  = useLocation()
  const navigate  = useNavigate()
  const [activeTab, setActiveTab] = useState('overview')
  const [error,     setError]     = useState(null)

  const result = location.state?.result

  // ── No result ───────────────────────────────────────────────
  if (!result) {
    return (
      <div style={{
        paddingTop:     '80px',
        minHeight:      '100vh',
        display:        'flex',
        alignItems:     'center',
        justifyContent: 'center',
        flexDirection:  'column',
        gap:            '2rem',
        background:     '#0a0a0f'
      }}>
        <motion.div
          initial  = {{ scale: 0 }}
          animate  = {{ scale: 1 }}
          style    = {{ fontSize: '4rem' }}
        >
          📭
        </motion.div>
        <div style={{ fontFamily: 'monospace', color: '#666', fontSize: '1rem' }}>
          No analysis results found
        </div>
        <button
          onClick={() => navigate('/analyze')}
          style={{
            fontFamily:  'monospace',
            padding:     '0.8rem 2rem',
            background:  '#00e5ff',
            color:       '#000',
            border:      'none',
            cursor:      'pointer',
            fontWeight:  'bold',
            letterSpacing: '2px',
            clipPath:    'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))'
          }}
        >
          ← RUN ANALYSIS
        </button>
      </div>
    )
  }

  // ── Extract data ─────────────────────────────────────────────
  const cad     = result.results?.cad        || {}
  const surr    = result.results?.surrogate  || {}
  const pinn    = result.results?.pinn       || {}
  const fmea    = result.results?.fmea       || {}
  const summary = result.pipeline_summary    || {}
  const preds   = surr.predictions           || {}
  const fmeaSum = fmea.summary               || {}
  const bbox    = cad.bounding_box           || {}
  const massP   = cad.mass_properties        || {}
  const quality = cad.design_quality         || {}
  const feats   = cad.detected_features      || {}
  const steps   = result.steps               || []
  const machining = cad.machining_recommendation || {}

  const tabs = [
    { id: 'overview',   label: '📊 Overview'    },
    { id: 'cad',        label: '🔍 CAD'          },
    { id: 'structural', label: '⚡ Structural'   },
    { id: 'thermal',    label: '🌊 Thermal'      },
    { id: 'fmea',       label: '⚠️ FMEA'         },
    { id: 'pipeline',   label: '🔄 Pipeline'     },
  ]

  return (
    <motion.div
      initial    = {{ opacity: 0 }}
      animate    = {{ opacity: 1 }}
      style={{
        paddingTop: '80px',
        minHeight:  '100vh',
        background: '#0a0a0f',
        padding:    '100px 4rem 4rem'
      }}
    >

      {/* ── Header ── */}
      <div style={{
        display:        'flex',
        justifyContent: 'space-between',
        alignItems:     'flex-start',
        marginBottom:   '2rem',
        flexWrap:       'wrap',
        gap:            '1rem'
      }}>
        <motion.div
          initial    = {{ opacity: 0, x: -20 }}
          animate    = {{ opacity: 1, x: 0   }}
          transition = {{ delay: 0.1 }}
        >
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         '#00e5ff',
            letterSpacing: '4px',
            marginBottom:  '0.5rem'
          }}>
            ANALYSIS RESULTS
          </div>
          <h1 style={{
            fontSize:     '2.5rem',
            fontWeight:   900,
            color:        '#fff',
            marginBottom: '0.5rem'
          }}>
            {result.component_name}
          </h1>
          <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
            <span style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#555' }}>
              📁 {result.filename}
            </span>
            <RiskBadge risk={fmeaSum.overall_risk} />
            <span style={{
              fontFamily: 'monospace',
              fontSize:   '0.75rem',
              color:      summary.steps_completed === 5 ? '#00ff88' : '#ffaa00'
            }}>
              {summary.steps_completed}/5 modules ✅
            </span>
            {summary.total_time_sec && (
              <span style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#555' }}>
                ⏱ {summary.total_time_sec}s
              </span>
            )}
          </div>
        </motion.div>

        <motion.div
          initial    = {{ opacity: 0, x: 20 }}
          animate    = {{ opacity: 1, x: 0  }}
          transition = {{ delay: 0.2 }}
          style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}
        >
          <button
            onClick={() => navigate('/analyze')}
            style={{
              fontFamily:    'monospace',
              padding:       '0.8rem 1.5rem',
              background:    'transparent',
              color:         '#888',
              border:        '1px solid #2a2a3a',
              cursor:        'pointer',
              fontSize:      '0.8rem',
              letterSpacing: '1px',
              transition:    'all 0.2s'
            }}
            onMouseEnter={e => {
              e.target.style.borderColor = '#00e5ff'
              e.target.style.color = '#00e5ff'
            }}
            onMouseLeave={e => {
              e.target.style.borderColor = '#2a2a3a'
              e.target.style.color = '#888'
            }}
          >
            ← NEW ANALYSIS
          </button>

          <PDFButton
            pdfBase64     = {result.pdf_report_base64}
            componentName = {result.component_name}
          />
        </motion.div>
      </div>

      {/* ── Quick Metrics ── */}
      <div style={{
        display:             'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
        gap:                 '1rem',
        marginBottom:        '2rem'
      }}>
        <MetricCard
          label = "MAX STRESS"
          value = {preds.max_stress?.toFixed(1)}
          unit  = "MPa"
          color = "#ff6b35"
          icon  = "⚡"
        />
        <MetricCard
          label = "SAFETY FACTOR"
          value = {preds.safety_factor?.toFixed(2)}
          unit  = "dimensionless"
          color = "#00ff88"
          icon  = "🛡️"
        />
        <MetricCard
          label = "DEFORMATION"
          value = {preds.deformation?.toFixed(3)}
          unit  = "mm"
          color = "#00e5ff"
          icon  = "📐"
        />
        <MetricCard
          label = "HIGHEST RPN"
          value = {fmeaSum.highest_rpn}
          unit  = "risk score"
          color = "#ffd700"
          icon  = "⚠️"
        />
      </div>

      {/* ── Tabs ── */}
      <div style={{
        display:      'flex',
        gap:          '0',
        borderBottom: '1px solid #2a2a3a',
        marginBottom: '0',
        overflowX:    'auto'
      }}>
        {tabs.map(tab => (
          <TabBtn
            key     = {tab.id}
            active  = {activeTab === tab.id}
            onClick = {() => setActiveTab(tab.id)}
          >
            {tab.label}
          </TabBtn>
        ))}
      </div>

      {/* ── Tab Content ── */}
      <AnimatePresence mode="wait">
        <motion.div
          key        = {activeTab}
          initial    = {{ opacity: 0, y: 10 }}
          animate    = {{ opacity: 1, y: 0  }}
          exit       = {{ opacity: 0, y: -10 }}
          transition = {{ duration: 0.2 }}
          style={{
            background: '#111118',
            border:     '1px solid #2a2a3a',
            borderTop:  'none',
            padding:    '2rem'
          }}
        >

          {/* ── OVERVIEW TAB ── */}
          {activeTab === 'overview' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#00e5ff',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                EXECUTIVE SUMMARY
              </h2>

              {/* Assessment banner */}
              {fmea.overall_assessment && (
                <motion.div
                  initial = {{ opacity: 0, x: -20 }}
                  animate = {{ opacity: 1, x: 0   }}
                  style={{
                    padding:      '1rem 1.5rem',
                    border:       `1px solid ${fmeaSum.overall_risk?.includes('CRITICAL') ? '#ff444444' : fmeaSum.overall_risk?.includes('HIGH') ? '#ffaa0044' : '#00ff8844'}`,
                    background:   fmeaSum.overall_risk?.includes('CRITICAL') ? '#ff44440a' : '#00ff880a',
                    marginBottom: '1.5rem',
                    fontFamily:   'monospace',
                    fontSize:     '0.85rem',
                    color:        '#e8e8f0',
                    lineHeight:   1.7,
                    borderLeft:   `4px solid ${fmeaSum.overall_risk?.includes('CRITICAL') ? '#ff4444' : '#00ff88'}`
                  }}
                >
                  {fmea.overall_assessment}
                </motion.div>
              )}

              {/* Summary grid */}
              <div style={{
                display:             'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
                gap:                 '1rem',
                marginBottom:        '1.5rem'
              }}>
                {[
                  { label: 'Component Name',  value: result.component_name,                          color: '#00e5ff' },
                  { label: 'Shape Type',      value: cad.shape_classification,                       color: '#ff6b35' },
                  { label: 'Quality Grade',   value: `${quality.grade} (${quality.score}/100)`,      color: '#00ff88' },
                  { label: 'Mass',            value: `${massP.mass_kg?.toFixed(3)} kg`,              color: '#ffd700' },
                  { label: 'Overall Risk',    value: fmeaSum.overall_risk,                           color: '#ff4444' },
                  { label: 'Failure Modes',   value: fmeaSum.total_failure_modes,                    color: '#aa88ff' },
                  { label: 'Analysis Status', value: summary.overall_status,                         color: '#00ff88' },
                  { label: 'Time Taken',      value: `${summary.total_time_sec}s`,                   color: '#888'    },
                ].map((item, i) => (
                  <motion.div
                    key        = {item.label}
                    initial    = {{ opacity: 0, y: 10 }}
                    animate    = {{ opacity: 1, y: 0  }}
                    transition = {{ delay: i * 0.05   }}
                    style={{
                      padding:    '1rem',
                      border:     '1px solid #2a2a3a',
                      background: '#0a0a0f'
                    }}
                  >
                    <div style={{
                      fontFamily:    'monospace',
                      fontSize:      '0.65rem',
                      color:         '#555',
                      letterSpacing: '2px',
                      marginBottom:  '0.5rem'
                    }}>
                      {item.label}
                    </div>
                    <div style={{
                      fontFamily: 'monospace',
                      color:      item.color,
                      fontSize:   '0.9rem',
                      fontWeight: 'bold'
                    }}>
                      {item.value ?? 'N/A'}
                    </div>
                  </motion.div>
                ))}
              </div>

              {/* Quality issues */}
              {quality.issues?.length > 0 && (
                <div>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    ⚠️ DESIGN ISSUES DETECTED
                  </div>
                  {quality.issues.map((issue, i) => (
                    <div key={i} style={{
                      display:      'flex',
                      gap:          '0.8rem',
                      padding:      '0.7rem',
                      border:       '1px solid #ffaa0033',
                      background:   '#ffaa000a',
                      marginBottom: '0.5rem'
                    }}>
                      <span style={{ color: '#ffaa00' }}>⚠</span>
                      <span style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#888' }}>
                        {issue}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* Tips */}
              {quality.tips?.length > 0 && (
                <div style={{ marginTop: '1rem' }}>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    💡 IMPROVEMENT TIPS
                  </div>
                  {quality.tips.map((tip, i) => (
                    <div key={i} style={{
                      display:      'flex',
                      gap:          '0.8rem',
                      padding:      '0.7rem',
                      border:       '1px solid #00e5ff22',
                      background:   '#00e5ff05',
                      marginBottom: '0.5rem'
                    }}>
                      <span style={{ color: '#00e5ff' }}>{i + 1}.</span>
                      <span style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#888' }}>
                        {tip}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* ── CAD TAB ── */}
          {activeTab === 'cad' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#00e5ff',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                CAD FEATURE ANALYSIS
              </h2>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>

                {/* Dimensions */}
                <div>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    DIMENSIONS & MASS
                  </div>
                  <DataRow label="Length"       value={`${bbox.length} mm`}                       />
                  <DataRow label="Width"        value={`${bbox.width} mm`}                        />
                  <DataRow label="Height"       value={`${bbox.height} mm`}                       />
                  <DataRow label="Volume"       value={`${massP.volume_mm3?.toFixed(0)} mm³`}     />
                  <DataRow label="Mass"         value={`${massP.mass_kg?.toFixed(4)} kg`}         />
                  <DataRow label="Surface Area" value={`${massP.surface_area_mm2?.toFixed(0)} mm²`} />
                  <DataRow label="Density"      value={`${massP.density_kg_m3} kg/m³`}           />

                  {/* Mesh stats */}
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem',
                    marginTop:     '1.5rem'
                  }}>
                    MESH STATISTICS
                  </div>
                  <DataRow label="Vertices"   value={cad.mesh_stats?.vertex_count} />
                  <DataRow label="Faces"      value={cad.mesh_stats?.face_count}   />
                  <DataRow label="Edges"      value={cad.mesh_stats?.edge_count}   />
                  <DataRow label="Watertight" value={cad.mesh_stats?.is_watertight ? '✅ Yes' : '❌ No'} color={cad.mesh_stats?.is_watertight ? '#00ff88' : '#ff4444'} />
                  <DataRow label="Convex"     value={cad.mesh_stats?.is_convex ? '✅ Yes' : '❌ No'} />
                </div>

                {/* Features + Machining */}
                <div>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    DETECTED FEATURES
                  </div>
                  <DataRow label="Shape Type"       value={cad.shape_classification}                                       color="#ff6b35" />
                  <DataRow label="Holes Detected"   value={feats.holes_detected}                                                           />
                  <DataRow label="Thin Walls"       value={feats.thin_walls_detected   ? '⚠️ Yes' : '✅ No'}               color={feats.thin_walls_detected   ? '#ffaa00' : '#00ff88'} />
                  <DataRow label="Sharp Edges"      value={feats.sharp_edges_detected  ? '⚠️ Yes' : '✅ No'}               color={feats.sharp_edges_detected  ? '#ffaa00' : '#00ff88'} />
                  <DataRow label="Symmetry"         value={feats.symmetry_likely        ? '✅ Yes' : '❌ No'}               color={feats.symmetry_likely        ? '#00ff88' : '#ff4444'} />
                  <DataRow label="Fillet Likelihood" value={feats.fillet_likelihood}                                                       />
                  <DataRow label="Surface Complexity" value={feats.surface_complexity}                                                     />
                  <DataRow label="Undercuts"        value={feats.undercuts_detected     ? '⚠️ Yes' : '✅ No'}               color={feats.undercuts_detected     ? '#ffaa00' : '#00ff88'} />

                  {/* Quality score bar */}
                  <div style={{
                    marginTop:  '1.5rem',
                    padding:    '1rem',
                    border:     '1px solid #2a2a3a',
                    background: '#0a0a0f'
                  }}>
                    <div style={{
                      fontFamily:    'monospace',
                      fontSize:      '0.7rem',
                      color:         '#888',
                      letterSpacing: '2px',
                      marginBottom:  '0.8rem'
                    }}>
                      QUALITY SCORE
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                      <div style={{
                        fontSize:   '2.5rem',
                        fontWeight: 900,
                        color:      quality.grade === 'A' ? '#00ff88' :
                                    quality.grade === 'B' ? '#ffd700' : '#ff6b35',
                        fontFamily: 'monospace'
                      }}>
                        {quality.grade}
                      </div>
                      <div style={{ flex: 1 }}>
                        <div style={{
                          height:       '8px',
                          background:   '#1a1a24',
                          borderRadius: '4px',
                          overflow:     'hidden'
                        }}>
                          <motion.div
                            initial = {{ width: 0 }}
                            animate = {{ width: `${quality.score}%` }}
                            transition = {{ duration: 1, delay: 0.3 }}
                            style={{
                              height:     '100%',
                              background: quality.grade === 'A' ? '#00ff88' :
                                          quality.grade === 'B' ? '#ffd700' : '#ff6b35'
                            }}
                          />
                        </div>
                        <div style={{
                          fontFamily: 'monospace',
                          fontSize:   '0.7rem',
                          color:      '#666',
                          marginTop:  '0.3rem'
                        }}>
                          {quality.score}/100 — {quality.manufacturing_ready ? '✅ Manufacturing Ready' : '⚠️ Needs Review'}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Machining recommendation */}
                  {machining.recommended_processes?.length > 0 && (
                    <div style={{
                      marginTop:  '1rem',
                      padding:    '1rem',
                      border:     '1px solid #2a2a3a',
                      background: '#0a0a0f'
                    }}>
                      <div style={{
                        fontFamily:    'monospace',
                        fontSize:      '0.7rem',
                        color:         '#888',
                        letterSpacing: '2px',
                        marginBottom:  '0.8rem'
                      }}>
                        MACHINING RECOMMENDATION
                      </div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.8rem' }}>
                        {machining.recommended_processes.map((p, i) => (
                          <span key={i} style={{
                            fontFamily:  'monospace',
                            fontSize:    '0.7rem',
                            padding:     '3px 8px',
                            border:      '1px solid #00e5ff44',
                            background:  '#00e5ff11',
                            color:       '#00e5ff'
                          }}>
                            {p}
                          </span>
                        ))}
                      </div>
                      <DataRow label="Difficulty"    value={machining.difficulty}      color={machining.difficulty === 'hard' ? '#ff4444' : '#00ff88'} />
                      <DataRow label="Setups"        value={machining.estimated_setups} />
                      <DataRow label="Raw Material"  value={machining.raw_material_suggestion} />
                    </div>
                  )}
                </div>
              </div>

              {/* Tolerances */}
              {cad.tolerance_suggestions && (
                <div style={{ marginTop: '1.5rem' }}>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    TOLERANCE SUGGESTIONS
                  </div>
                  <div style={{
                    display:             'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                    gap:                 '0.8rem'
                  }}>
                    {Object.entries(cad.tolerance_suggestions).map(([key, val]) => (
                      <div key={key} style={{
                        padding:    '0.8rem',
                        border:     '1px solid #2a2a3a',
                        background: '#0a0a0f'
                      }}>
                        <div style={{
                          fontFamily:    'monospace',
                          fontSize:      '0.65rem',
                          color:         '#555',
                          letterSpacing: '1px',
                          marginBottom:  '0.3rem'
                        }}>
                          {key.replace(/_/g, ' ').toUpperCase()}
                        </div>
                        <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#ffd700' }}>
                          {val}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ── STRUCTURAL TAB ── */}
          {activeTab === 'structural' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#ff6b35',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                STRUCTURAL ANALYSIS (SURROGATE MODEL)
              </h2>

              <div style={{
                display:             'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
                gap:                 '1.5rem',
                marginBottom:        '2rem'
              }}>
                {[
                  { label: 'Max Stress',        value: preds.max_stress?.toFixed(2),    unit: 'MPa',           assess: preds.stress_assessment,  color: '#ff6b35' },
                  { label: 'Safety Factor',     value: preds.safety_factor?.toFixed(3), unit: 'dimensionless', assess: preds.safety_assessment,  color: preds.safety_factor >= 2 ? '#00ff88' : preds.safety_factor >= 1.2 ? '#ffd700' : '#ff4444' },
                  { label: 'Max Deformation',   value: preds.deformation?.toFixed(4),   unit: 'mm',            assess: null,                      color: '#00e5ff' },
                  { label: 'Natural Frequency', value: preds.nat_frequency?.toFixed(1), unit: 'Hz',            assess: null,                      color: '#ffd700' },
                ].map((item, i) => (
                  <motion.div
                    key        = {item.label}
                    initial    = {{ opacity: 0, scale: 0.9 }}
                    animate    = {{ opacity: 1, scale: 1   }}
                    transition = {{ delay: i * 0.1 }}
                    style={{
                      padding:    '1.5rem',
                      border:     `1px solid ${item.color}33`,
                      background: item.color + '08'
                    }}
                  >
                    <div style={{
                      fontFamily:    'monospace',
                      fontSize:      '0.7rem',
                      color:         '#666',
                      letterSpacing: '2px',
                      marginBottom:  '0.5rem'
                    }}>
                      {item.label}
                    </div>
                    <div style={{
                      fontSize:     '2.5rem',
                      fontWeight:   900,
                      color:        item.color,
                      fontFamily:   'monospace',
                      marginBottom: '0.3rem'
                    }}>
                      {item.value ?? 'N/A'}
                    </div>
                    <div style={{
                      fontFamily: 'monospace',
                      fontSize:   '0.7rem',
                      color:      '#555',
                      marginBottom: item.assess ? '0.5rem' : '0'
                    }}>
                      {item.unit}
                    </div>
                    {item.assess && (
                      <div style={{
                        fontFamily: 'monospace',
                        fontSize:   '0.75rem',
                        color:      item.color,
                        marginTop:  '0.5rem',
                        padding:    '0.3rem 0.6rem',
                        border:     `1px solid ${item.color}33`,
                        background: item.color + '11'
                      }}>
                        {item.assess}
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>

              {/* Input parameters */}
              {surr.input_parameters && (
                <div style={{
                  padding:    '1.5rem',
                  border:     '1px solid #2a2a3a',
                  background: '#0a0a0f'
                }}>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    INPUT PARAMETERS
                  </div>
                  <div style={{
                    display:             'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
                    gap:                 '0.8rem'
                  }}>
                    {Object.entries(surr.input_parameters).map(([key, val]) => (
                      <div key={key}>
                        <div style={{
                          fontFamily:    'monospace',
                          fontSize:      '0.65rem',
                          color:         '#555',
                          letterSpacing: '1px',
                          marginBottom:  '0.2rem'
                        }}>
                          {key.replace(/_/g, ' ').toUpperCase()}
                        </div>
                        <div style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#e8e8f0' }}>
                          {typeof val === 'number' ? val.toFixed(2) : String(val)}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ── THERMAL TAB ── */}
          {activeTab === 'thermal' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#00ff88',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                THERMAL ANALYSIS (PINN SOLVER)
              </h2>

              {pinn.results ? (
                <div>
                  {/* Temperature metrics */}
                  <div style={{
                    display:             'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
                    gap:                 '1rem',
                    marginBottom:        '2rem'
                  }}>
                    {[
                      { label: 'T MAX',    value: pinn.results.T_max_celsius?.toFixed(1),    color: '#ff4444' },
                      { label: 'T MIN',    value: pinn.results.T_min_celsius?.toFixed(1),    color: '#00e5ff' },
                      { label: 'T MEAN',   value: pinn.results.T_mean_celsius?.toFixed(1),   color: '#ffd700' },
                      { label: 'T CENTER', value: pinn.results.T_center_celsius?.toFixed(1), color: '#00ff88' },
                    ].map((item, i) => (
                      <motion.div
                        key        = {item.label}
                        initial    = {{ opacity: 0, y: 20 }}
                        animate    = {{ opacity: 1, y: 0  }}
                        transition = {{ delay: i * 0.1 }}
                        style={{
                          padding:    '1.5rem',
                          border:     `1px solid ${item.color}33`,
                          background: item.color + '08',
                          textAlign:  'center'
                        }}
                      >
                        <div style={{
                          fontFamily:    'monospace',
                          fontSize:      '0.65rem',
                          color:         '#555',
                          letterSpacing: '2px',
                          marginBottom:  '0.5rem'
                        }}>
                          {item.label}
                        </div>
                        <div style={{
                          fontSize:   '2rem',
                          fontWeight: 900,
                          color:      item.color,
                          fontFamily: 'monospace'
                        }}>
                          {item.value}°C
                        </div>
                      </motion.div>
                    ))}
                  </div>

                  {/* Thermal gradient */}
                  {pinn.results.thermal_gradient && (
                    <div style={{
                      padding:      '1rem',
                      border:       '1px solid #2a2a3a',
                      background:   '#0a0a0f',
                      marginBottom: '1.5rem'
                    }}>
                      <div style={{
                        fontFamily:    'monospace',
                        fontSize:      '0.7rem',
                        color:         '#888',
                        letterSpacing: '2px',
                        marginBottom:  '0.8rem'
                      }}>
                        THERMAL GRADIENT
                      </div>
                      <DataRow label="X Direction" value={`${pinn.results.thermal_gradient.x_direction?.toFixed(4)} ${pinn.results.thermal_gradient.unit}`} color="#ff6b35" />
                      <DataRow label="Y Direction" value={`${pinn.results.thermal_gradient.y_direction?.toFixed(4)} ${pinn.results.thermal_gradient.unit}`} color="#00e5ff" />
                    </div>
                  )}

                  {/* Heatmap */}
                  {pinn.heatmap_base64 && (
                    <div>
                      <div style={{
                        fontFamily:    'monospace',
                        fontSize:      '0.7rem',
                        color:         '#888',
                        letterSpacing: '2px',
                        marginBottom:  '1rem'
                      }}>
                        TEMPERATURE FIELD HEATMAP
                      </div>
                      <motion.img
                        initial    = {{ opacity: 0, scale: 0.95 }}
                        animate    = {{ opacity: 1, scale: 1    }}
                        transition = {{ delay: 0.3 }}
                        src        = {`data:image/png;base64,${pinn.heatmap_base64}`}
                        alt        = "Temperature heatmap"
                        style={{
                          width:     '100%',
                          maxWidth:  '700px',
                          border:    '1px solid #2a2a3a',
                          display:   'block'
                        }}
                      />
                    </div>
                  )}

                  {/* Solver info */}
                  <div style={{
                    marginTop:  '1.5rem',
                    padding:    '1rem',
                    border:     '1px solid #2a2a3a',
                    background: '#0a0a0f',
                    display:    'flex',
                    gap:        '2rem',
                    flexWrap:   'wrap'
                  }}>
                    <div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.65rem', color: '#555', marginBottom: '0.3rem' }}>SOLVER</div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#00e5ff' }}>{pinn.solver}</div>
                    </div>
                    <div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.65rem', color: '#555', marginBottom: '0.3rem' }}>BACKEND</div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#00e5ff' }}>{pinn.backend}</div>
                    </div>
                    <div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.65rem', color: '#555', marginBottom: '0.3rem' }}>EPOCHS</div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#00e5ff' }}>{pinn.training_epochs}</div>
                    </div>
                    <div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.65rem', color: '#555', marginBottom: '0.3rem' }}>CACHED</div>
                      <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: pinn.cached ? '#00ff88' : '#ffd700' }}>
                        {pinn.cached ? '✅ Yes (instant)' : '❌ No (trained fresh)'}
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div style={{
                  padding:    '3rem',
                  textAlign:  'center',
                  fontFamily: 'monospace',
                  color:      '#555'
                }}>
                  No thermal data available for this analysis
                </div>
              )}
            </div>
          )}

          {/* ── FMEA TAB ── */}
          {activeTab === 'fmea' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#ffd700',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                FMEA ANALYSIS TABLE
              </h2>

              {/* Summary cards */}
              <div style={{
                display:             'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
                gap:                 '1rem',
                marginBottom:        '1.5rem'
              }}>
                {[
                  { label: 'Overall Risk',   value: fmeaSum.overall_risk,         color: '#ff4444' },
                  { label: 'Highest RPN',    value: fmeaSum.highest_rpn,          color: '#ffd700' },
                  { label: 'Critical Items', value: fmeaSum.critical_items,       color: '#ff6b35' },
                  { label: 'Total Modes',    value: fmeaSum.total_failure_modes,  color: '#aa88ff' },
                ].map((item, i) => (
                  <motion.div
                    key        = {item.label}
                    initial    = {{ opacity: 0, scale: 0.9 }}
                    animate    = {{ opacity: 1, scale: 1   }}
                    transition = {{ delay: i * 0.05 }}
                    style={{
                      padding:    '1rem',
                      border:     `1px solid ${item.color}33`,
                      background: item.color + '08',
                      textAlign:  'center'
                    }}
                  >
                    <div style={{
                      fontFamily:    'monospace',
                      fontSize:      '0.65rem',
                      color:         '#555',
                      letterSpacing: '1px',
                      marginBottom:  '0.5rem'
                    }}>
                      {item.label}
                    </div>
                    <div style={{
                      fontFamily: 'monospace',
                      fontSize:   '1.2rem',
                      color:      item.color,
                      fontWeight: 'bold'
                    }}>
                      {item.value ?? 'N/A'}
                    </div>
                  </motion.div>
                ))}
              </div>

              {/* FMEA Table */}
              <div style={{ overflowX: 'auto', marginBottom: '2rem' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', minWidth: '700px' }}>
                  <thead>
                    <tr style={{ background: '#1a1a24' }}>
                      {['#', 'Failure Mode', 'Cause', 'Effect', 'S', 'O', 'D', 'RPN', 'Risk'].map(h => (
                        <th key={h} style={{
                          fontFamily:    'monospace',
                          fontSize:      '0.7rem',
                          color:         '#888',
                          padding:       '0.8rem',
                          textAlign:     'left',
                          letterSpacing: '1px',
                          borderBottom:  '1px solid #2a2a3a',
                          whiteSpace:    'nowrap'
                        }}>
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {(fmea.fmea_table || []).map((row, i) => {
                      const rpnColor = row.rpn >= 200 ? '#ff4444' :
                                       row.rpn >= 120 ? '#ffaa00' :
                                       row.rpn >= 60  ? '#ff8800' : '#00ff88'
                      return (
                        <motion.tr
                          key        = {i}
                          initial    = {{ opacity: 0, x: -10 }}
                          animate    = {{ opacity: 1, x: 0   }}
                          transition = {{ delay: i * 0.1 }}
                          style={{ borderBottom: '1px solid #1a1a24' }}
                        >
                          <td style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#555', padding: '0.8rem' }}>
                            {i + 1}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#e8e8f0', padding: '0.8rem', fontWeight: 'bold' }}>
                            {row.failure_mode}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#666', padding: '0.8rem', maxWidth: '150px' }}>
                            {row.cause}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#666', padding: '0.8rem', maxWidth: '150px' }}>
                            {row.effect}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#ff6b35', padding: '0.8rem', textAlign: 'center', fontWeight: 'bold' }}>
                            {row.severity}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#ffd700', padding: '0.8rem', textAlign: 'center', fontWeight: 'bold' }}>
                            {row.occurrence}
                          </td>
                          <td style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#00e5ff', padding: '0.8rem', textAlign: 'center', fontWeight: 'bold' }}>
                            {row.detection}
                          </td>
                          <td style={{
                            fontFamily: 'monospace',
                            fontSize:   '1rem',
                            color:      rpnColor,
                            padding:    '0.8rem',
                            textAlign:  'center',
                            fontWeight: 'bold'
                          }}>
                            {row.rpn}
                          </td>
                          <td style={{ padding: '0.8rem' }}>
                            <RiskBadge risk={row.risk_level} />
                          </td>
                        </motion.tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* RPN Legend */}
              <div style={{
                display:    'flex',
                gap:        '1rem',
                flexWrap:   'wrap',
                marginBottom: '2rem'
              }}>
                {[
                  { label: '🟢 LOW < 60',        color: '#00ff88' },
                  { label: '🟡 MEDIUM 60-119',   color: '#ffd700' },
                  { label: '🟠 HIGH 120-199',     color: '#ffaa00' },
                  { label: '🔴 CRITICAL ≥ 200',  color: '#ff4444' },
                ].map(item => (
                  <div key={item.label} style={{
                    fontFamily: 'monospace',
                    fontSize:   '0.7rem',
                    padding:    '0.4rem 0.8rem',
                    border:     `1px solid ${item.color}44`,
                    background: item.color + '11',
                    color:      item.color
                  }}>
                    {item.label}
                  </div>
                ))}
              </div>

              {/* Recommendations */}
              {fmea.fmea_table?.length > 0 && (
                <div>
                  <div style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.7rem',
                    color:         '#888',
                    letterSpacing: '2px',
                    marginBottom:  '1rem'
                  }}>
                    TOP RECOMMENDATIONS
                  </div>
                  {fmea.fmea_table
                    .slice(0, 2)
                    .flatMap(f => f.recommendations?.slice(0, 2) || [])
                    .map((rec, i) => (
                      <motion.div
                        key        = {i}
                        initial    = {{ opacity: 0, x: -10 }}
                        animate    = {{ opacity: 1, x: 0   }}
                        transition = {{ delay: i * 0.1 }}
                        style={{
                          display:      'flex',
                          gap:          '1rem',
                          padding:      '0.8rem 1rem',
                          border:       '1px solid #00e5ff22',
                          background:   '#00e5ff05',
                          marginBottom: '0.5rem'
                        }}
                      >
                        <span style={{ fontFamily: 'monospace', color: '#00e5ff', fontSize: '0.8rem', flexShrink: 0 }}>
                          {i + 1}.
                        </span>
                        <span style={{ fontFamily: 'monospace', color: '#888', fontSize: '0.8rem' }}>
                          {rec}
                        </span>
                      </motion.div>
                    ))
                  }
                </div>
              )}
            </div>
          )}

          {/* ── PIPELINE TAB ── */}
          {activeTab === 'pipeline' && (
            <div>
              <h2 style={{
                fontFamily:    'monospace',
                color:         '#aa88ff',
                marginBottom:  '1.5rem',
                fontSize:      '1rem',
                letterSpacing: '2px'
              }}>
                PIPELINE EXECUTION LOG
              </h2>

              {/* Steps */}
              <div style={{
                display:       'flex',
                flexDirection: 'column',
                gap:           '0.8rem',
                marginBottom:  '2rem'
              }}>
                {steps.map((step, i) => {
                  const success = step.status?.includes('✅')
                  return (
                    <motion.div
                      key        = {i}
                      initial    = {{ opacity: 0, x: -20 }}
                      animate    = {{ opacity: 1, x: 0   }}
                      transition = {{ delay: i * 0.1 }}
                      style={{
                        display:    'flex',
                        alignItems: 'center',
                        gap:        '1rem',
                        padding:    '1rem 1.5rem',
                        border:     `1px solid ${success ? '#00ff8833' : '#ff444433'}`,
                        background: success ? '#00ff880a' : '#ff44440a'
                      }}
                    >
                      <div style={{
                        fontFamily: 'monospace',
                        fontSize:   '1.2rem',
                        flexShrink: 0
                      }}>
                        {success ? '✅' : '❌'}
                      </div>
                      <div style={{ flex: 1 }}>
                        <div style={{
                          fontFamily: 'monospace',
                          fontSize:   '0.85rem',
                          color:      '#e8e8f0',
                          marginBottom: '0.2rem'
                        }}>
                          Step {step.step}: {step.module}
                        </div>
                        {step.message && (
                          <div style={{
                            fontFamily: 'monospace',
                            fontSize:   '0.7rem',
                            color:      '#666'
                          }}>
                            {step.message}
                          </div>
                        )}
                      </div>
                      <div style={{
                        fontFamily:  'monospace',
                        fontSize:    '0.75rem',
                        color:       success ? '#00ff88' : '#ff4444',
                        flexShrink:  0
                      }}>
                        {step.duration}
                      </div>
                    </motion.div>
                  )
                })}
              </div>

              {/* Pipeline summary */}
              <div style={{
                display:             'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                gap:                 '1rem'
              }}>
                {[
                  { label: 'Steps Completed', value: `${summary.steps_completed}/5`,  color: '#00ff88' },
                  { label: 'Steps Failed',    value: summary.steps_failed,             color: summary.steps_failed > 0 ? '#ff4444' : '#00ff88' },
                  { label: 'Total Time',      value: `${summary.total_time_sec}s`,     color: '#00e5ff' },
                  { label: 'Overall Status',  value: summary.overall_status,           color: '#ffd700' },
                ].map(item => (
                  <div key={item.label} style={{
                    padding:    '1rem',
                    border:     '1px solid #2a2a3a',
                    background: '#0a0a0f',
                    textAlign:  'center'
                  }}>
                    <div style={{
                      fontFamily:    'monospace',
                      fontSize:      '0.65rem',
                      color:         '#555',
                      letterSpacing: '2px',
                      marginBottom:  '0.5rem'
                    }}>
                      {item.label}
                    </div>
                    <div style={{
                      fontFamily: 'monospace',
                      fontSize:   '1rem',
                      color:      item.color,
                      fontWeight: 'bold'
                    }}>
                      {item.value ?? 'N/A'}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

        </motion.div>
      </AnimatePresence>
    </motion.div>
  )
}
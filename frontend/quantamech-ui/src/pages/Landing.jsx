import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'

const features = [
  { icon: '🔍', title: 'CAD Feature Recognition', desc: 'Upload STL/OBJ files. AI extracts geometry, mass, holes, fillets and manufacturing tolerances instantly.', color: '#00e5ff' },
  { icon: '⚡', title: 'Instant FEA Prediction',  desc: 'XGBoost surrogate model predicts stress, deformation and safety factor in milliseconds.', color: '#ff6b35' },
  { icon: '🌊', title: 'PINN Physics Solver',     desc: 'Neural networks solve heat conduction and fluid flow — replacing expensive CFD software.', color: '#00ff88' },
  { icon: '🔬', title: 'Generative Design',       desc: 'SIMP topology optimization + VAE generates multiple lightweight design variants.', color: '#ffd700' },
  { icon: '⚠️', title: 'AI FMEA Engine',          desc: 'Automatically predicts failure modes, calculates RPN scores and recommendations.', color: '#ff4444' },
  { icon: '📄', title: 'PDF Report',              desc: 'One-click export of complete analysis as a professional client-ready PDF report.', color: '#aa88ff' },
]

const stats = [
  { value: '5',      label: 'AI Modules'          },
  { value: '0.001s', label: 'FEA Prediction Time'  },
  { value: '95%',    label: 'Model Accuracy'       },
  { value: 'FREE',   label: 'No License Needed'    },
]

export default function Landing() {
  const [angle, setAngle] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => setAngle(a => a + 0.5), 50)
    return () => clearInterval(timer)
  }, [])

  return (
    <div style={{ paddingTop: '80px', background: '#0a0a0f', minHeight: '100vh' }}>

      {/* ── HERO ── */}
      <section style={{
        minHeight:      '90vh',
        display:        'flex',
        alignItems:     'center',
        padding:        '4rem 6rem',
        backgroundImage:'linear-gradient(rgba(0,229,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,229,255,0.03) 1px, transparent 1px)',
        backgroundSize: '50px 50px',
        position:       'relative',
        overflow:       'hidden'
      }}>

        {/* Glow effects */}
        <div style={{
          position:   'absolute', top: '20%', right: '20%',
          width:      '400px', height: '400px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(0,229,255,0.08) 0%, transparent 70%)',
          pointerEvents: 'none'
        }} />

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4rem', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>

          {/* Left content */}
          <div>
            <div style={{
              display:        'inline-block',
              fontFamily:     'monospace',
              fontSize:       '0.7rem',
              color:          '#00e5ff',
              border:         '1px solid rgba(0,229,255,0.4)',
              padding:        '0.4rem 1rem',
              letterSpacing:  '3px',
              marginBottom:   '1.5rem'
            }}>
              ⚡ AI × MECHANICAL ENGINEERING
            </div>

            <h1 style={{ fontSize: '4rem', fontWeight: 900, lineHeight: 1.1, marginBottom: '1.5rem', fontFamily: 'Barlow, sans-serif' }}>
              <span style={{ color: '#fff' }}>The Future of</span><br />
              <span style={{ color: '#00e5ff', textShadow: '0 0 30px rgba(0,229,255,0.5)' }}>Engineering</span><br />
              <span style={{ color: '#fff' }}>Analysis.</span>
            </h1>

            <p style={{ color: '#888', fontSize: '1.1rem', lineHeight: 1.8, marginBottom: '2rem', maxWidth: '500px' }}>
              Upload a CAD file. Get instant stress analysis, physics simulation,
              failure prediction and a professional PDF report — powered entirely by AI.
              No ANSYS. No SolidWorks. No expensive licenses.
            </p>

            <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
              <Link to="/analyze" style={{
                fontFamily:     'monospace',
                padding:        '1rem 2rem',
                background:     '#00e5ff',
                color:          '#000',
                fontWeight:     'bold',
                textDecoration: 'none',
                fontSize:       '0.85rem',
                letterSpacing:  '2px',
                clipPath:       'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
                boxShadow:      '0 0 30px rgba(0,229,255,0.4)'
              }}>
                ⚡ START FREE ANALYSIS
              </Link>
              <a href="http://127.0.0.1:8000/docs" target="_blank" style={{
                fontFamily:     'monospace',
                padding:        '1rem 2rem',
                border:         '1px solid #2a2a3a',
                color:          '#888',
                textDecoration: 'none',
                fontSize:       '0.85rem',
                letterSpacing:  '2px',
                clipPath:       'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
              }}>
                API DOCS →
              </a>
            </div>

            {/* Founder badge */}
            <div style={{
              display:     'inline-flex',
              alignItems:  'center',
              gap:         '10px',
              padding:     '0.6rem 1rem',
              border:      '1px solid #2a2a3a',
              background:  '#111118',
              fontFamily:  'monospace',
              fontSize:    '0.7rem',
              color:       '#666',
              letterSpacing: '1px'
            }}>
              <div style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#00e5ff' }} />
              FOUNDED BY <span style={{ color: '#00e5ff', marginLeft: '4px' }}>NEEL MONDAL</span>
              <span style={{ marginLeft: '4px' }}>— JADAVPUR UNIVERSITY</span>
            </div>
          </div>

          {/* Right - Animated visual */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
            <div style={{ position: 'relative', width: '350px', height: '350px' }}>

              {/* Rotating rings */}
              {[0, 1, 2].map(i => (
                <div key={i} style={{
                  position:     'absolute',
                  inset:        `${i * 30}px`,
                  borderRadius: '50%',
                  border:       `1px solid rgba(0,229,255,${0.15 - i * 0.04})`,
                  transform:    `rotate(${angle * (i % 2 === 0 ? 1 : -1) * (i + 1) * 0.5}deg)`
                }} />
              ))}

              {/* Center */}
              <div style={{
                position:       'absolute',
                inset:          0,
                display:        'flex',
                alignItems:     'center',
                justifyContent: 'center',
                fontSize:       '6rem',
                opacity:        0.15,
                transform:      `rotate(${angle}deg)`
              }}>⚙</div>

              {/* Module badges */}
              {[
                { label: 'CAD',  top: '5%',   left: '42%',  color: '#00e5ff' },
                { label: 'FEA',  top: '25%',  left: '82%',  color: '#ff6b35' },
                { label: 'PINN', top: '70%',  left: '82%',  color: '#00ff88' },
                { label: 'FMEA', top: '85%',  left: '35%',  color: '#ffd700' },
                { label: 'GEN',  top: '25%',  left: '-5%',  color: '#aa88ff' },
              ].map((badge, i) => (
                <div key={badge.label} style={{
                  position:   'absolute',
                  top:        badge.top,
                  left:       badge.left,
                  fontFamily: 'monospace',
                  fontSize:   '0.7rem',
                  padding:    '4px 10px',
                  border:     `1px solid ${badge.color}44`,
                  background: `${badge.color}11`,
                  color:      badge.color,
                  transform:  `translateY(${Math.sin((angle + i * 72) * Math.PI / 180) * 8}px)`
                }}>
                  {badge.label}
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ── STATS ── */}
      <section style={{
        padding:    '3rem 6rem',
        borderTop:  '1px solid #2a2a3a',
        borderBottom: '1px solid #2a2a3a',
        background: '#111118',
        display:    'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gap:        '2rem',
        maxWidth:   '1200px',
        margin:     '0 auto'
      }}>
        {stats.map(stat => (
          <div key={stat.label} style={{ textAlign: 'center' }}>
            <div style={{
              fontFamily: 'monospace',
              fontSize:   '2.5rem',
              fontWeight: 'bold',
              color:      '#00e5ff',
              textShadow: '0 0 20px rgba(0,229,255,0.5)'
            }}>
              {stat.value}
            </div>
            <div style={{ color: '#666', fontSize: '0.8rem', marginTop: '0.5rem', letterSpacing: '1px' }}>
              {stat.label}
            </div>
          </div>
        ))}
      </section>

      {/* ── FEATURES ── */}
      <section style={{ padding: '5rem 6rem', maxWidth: '1200px', margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '4px', marginBottom: '1rem' }}>
            — CAPABILITIES —
          </div>
          <h2 style={{ fontSize: '3rem', fontWeight: 900, color: '#fff', lineHeight: 1.2 }}>
            5 AI Modules.<br />
            <span style={{ color: '#00e5ff' }}>One Platform.</span>
          </h2>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.5rem' }}>
          {features.map((f, i) => (
            <div key={f.title} style={{
              background: '#111118',
              border:     '1px solid #2a2a3a',
              padding:    '2rem',
              clipPath:   'polygon(0 0, calc(100% - 16px) 0, 100% 16px, 100% 100%, 16px 100%, 0 calc(100% - 16px))',
              transition: 'border-color 0.3s, transform 0.3s',
              cursor:     'pointer'
            }}
            onMouseEnter={e => {
              e.currentTarget.style.borderColor = f.color + '66'
              e.currentTarget.style.transform = 'translateY(-8px)'
            }}
            onMouseLeave={e => {
              e.currentTarget.style.borderColor = '#2a2a3a'
              e.currentTarget.style.transform = 'translateY(0)'
            }}>
              <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>{f.icon}</div>
              <h3 style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: f.color, marginBottom: '0.8rem', letterSpacing: '1px' }}>
                {f.title}
              </h3>
              <p style={{ color: '#666', fontSize: '0.85rem', lineHeight: 1.7 }}>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── HOW IT WORKS ── */}
      <section style={{ padding: '5rem 6rem', background: '#111118', borderTop: '1px solid #2a2a3a', borderBottom: '1px solid #2a2a3a' }}>
        <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
            <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '4px', marginBottom: '1rem' }}>
              — HOW IT WORKS —
            </div>
            <h2 style={{ fontSize: '3rem', fontWeight: 900, color: '#fff' }}>
              CAD to Report in <span style={{ color: '#00e5ff' }}>Seconds</span>
            </h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem', position: 'relative' }}>
            <div style={{
              position:   'absolute',
              top:        '32px',
              left:       '10%',
              right:      '10%',
              height:     '1px',
              background: 'linear-gradient(90deg, transparent, rgba(0,229,255,0.3), transparent)'
            }} />

            {[
              { step: '01', label: 'Upload CAD',     icon: '📂', color: '#00e5ff' },
              { step: '02', label: 'Parse Features', icon: '🔍', color: '#ff6b35' },
              { step: '03', label: 'Run AI Models',  icon: '🤖', color: '#00ff88' },
              { step: '04', label: 'FMEA Analysis',  icon: '⚠️', color: '#ffd700' },
              { step: '05', label: 'Get Report',     icon: '📄', color: '#aa88ff' },
            ].map(item => (
              <div key={item.step} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
                <div style={{
                  width:          '64px',
                  height:         '64px',
                  display:        'flex',
                  alignItems:     'center',
                  justifyContent: 'center',
                  fontSize:       '1.5rem',
                  border:         `1px solid ${item.color}44`,
                  background:     `${item.color}11`,
                  marginBottom:   '1rem',
                  clipPath:       'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))'
                }}>
                  {item.icon}
                </div>
                <div style={{ fontFamily: 'monospace', fontSize: '0.65rem', color: item.color, marginBottom: '0.3rem' }}>
                  STEP {item.step}
                </div>
                <div style={{ color: '#fff', fontSize: '0.75rem', fontWeight: 'bold' }}>{item.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section style={{ padding: '5rem 6rem', textAlign: 'center' }}>
        <div style={{
          maxWidth:   '700px',
          margin:     '0 auto',
          padding:    '4rem',
          border:     '1px solid rgba(0,229,255,0.3)',
          background: '#111118',
          clipPath:   'polygon(0 0, calc(100% - 24px) 0, 100% 24px, 100% 100%, 24px 100%, 0 calc(100% - 24px))',
          position:   'relative',
          overflow:   'hidden'
        }}>
          <div style={{
            position:   'absolute',
            inset:      0,
            background: 'radial-gradient(circle at top right, rgba(0,229,255,0.05) 0%, transparent 60%)',
            pointerEvents: 'none'
          }} />
          <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '4px', marginBottom: '1rem' }}>
            — GET STARTED —
          </div>
          <h2 style={{ fontSize: '2.5rem', fontWeight: 900, color: '#fff', marginBottom: '1rem' }}>
            Ready to Analyze Your<br />
            <span style={{ color: '#00e5ff' }}>First Component?</span>
          </h2>
          <p style={{ color: '#666', marginBottom: '2rem', lineHeight: 1.7 }}>
            Upload any STL or OBJ file and get a complete engineering
            analysis with PDF report in under 30 seconds.
          </p>
          <Link to="/analyze" style={{
            display:        'inline-block',
            fontFamily:     'monospace',
            padding:        '1rem 3rem',
            background:     '#00e5ff',
            color:          '#000',
            fontWeight:     'bold',
            textDecoration: 'none',
            fontSize:       '0.85rem',
            letterSpacing:  '2px',
            clipPath:       'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
            boxShadow:      '0 0 30px rgba(0,229,255,0.4)'
          }}>
            ⚡ START FREE ANALYSIS NOW
          </Link>
        </div>
      </section>

      {/* ── FOOTER ── */}
      <footer style={{
        borderTop:  '1px solid #2a2a3a',
        padding:    '2rem',
        textAlign:  'center',
        fontFamily: 'monospace',
        fontSize:   '0.75rem',
        color:      '#444',
        letterSpacing: '2px'
      }}>
        ⚙ QUANTAMECH v1.0 — AI-POWERED MECHANICAL ENGINEERING PLATFORM<br />
        <span style={{ color: '#00e5ff' }}>NEEL MONDAL</span> — JADAVPUR UNIVERSITY
      </footer>
    </div>
  )
}
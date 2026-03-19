import { Link } from 'react-router-dom'
import { useTheme } from '../context/ThemeContext'

export default function Footer() {
  const t = useTheme()

  return (
    <footer style={{
      background:  t.surface,
      borderTop:   `1px solid ${t.border}`,
      padding:     '4rem 4rem 2rem',
      marginTop:   'auto'
    }}>

      {/* Main grid */}
      <div style={{
        maxWidth:            '1200px',
        margin:              '0 auto',
        display:             'grid',
        gridTemplateColumns: '2fr 1fr 1fr 1fr',
        gap:                 '3rem',
        marginBottom:        '3rem'
      }}>

        {/* Brand */}
        <div>
          <div style={{
            display:      'flex',
            alignItems:   'center',
            gap:          '10px',
            marginBottom: '1rem'
          }}>
            <span style={{ fontSize: '1.5rem' }}>⚙</span>
            <span style={{
              fontFamily:    'monospace',
              fontSize:      '1.2rem',
              color:         t.primary,
              letterSpacing: '3px'
            }}>
              QuantaMech
            </span>
          </div>
          <p style={{
            color:        t.textMuted,
            fontSize:     '0.85rem',
            lineHeight:   1.7,
            maxWidth:     '280px',
            marginBottom: '1rem'
          }}>
            AI-powered mechanical engineering platform.
            Replace expensive software with intelligent automation.
          </p>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.75rem',
            color:         t.primary,
            letterSpacing: '1px'
          }}>
            Founded by NEEL MONDAL
            <br />
            <span style={{ color: t.textMuted }}>Jadavpur University</span>
          </div>
        </div>

        {/* Product links */}
        <div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '3px',
            marginBottom:  '1rem'
          }}>
            PRODUCT
          </div>
          <Link to="/"        style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Features</Link>
          <Link to="/pricing" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Pricing</Link>
          <a href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>API Docs</a>
        </div>

        {/* Company links */}
        <div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '3px',
            marginBottom:  '1rem'
          }}>
            COMPANY
          </div>
          <Link to="/about"   style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>About Us</Link>
          <Link to="/contact" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Contact</Link>
          <Link to="/history" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>History</Link>
        </div>

        {/* Modules links */}
        <div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '3px',
            marginBottom:  '1rem'
          }}>
            MODULES
          </div>
          <Link to="/analyze" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>CAD Analysis</Link>
          <Link to="/analyze" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Cost Estimator</Link>
          <Link to="/analyze" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Fatigue Life</Link>
          <Link to="/analyze" style={{ display:'block', color:t.textMuted, textDecoration:'none', fontSize:'0.85rem', marginBottom:'0.6rem', fontFamily:'monospace' }}>Weld Analysis</Link>
        </div>

      </div>

      {/* Bottom bar */}
      <div style={{
        borderTop:      `1px solid ${t.border}`,
        paddingTop:     '1.5rem',
        display:        'flex',
        justifyContent: 'space-between',
        alignItems:     'center',
        flexWrap:       'wrap',
        gap:            '1rem'
      }}>
        <div style={{
          fontFamily: 'monospace',
          fontSize:   '0.75rem',
          color:      t.textMuted
        }}>
          © 2026 QuantaMech. All rights reserved. Built with ❤️ in India 🇮🇳
        </div>
        <div style={{
          display:    'flex',
          gap:        '1.5rem',
          fontFamily: 'monospace',
          fontSize:   '0.75rem',
          color:      t.textMuted
        }}>
          <span>Privacy Policy</span>
          <span>Terms of Service</span>
          <span style={{ color: t.primary }}>v2.0.0</span>
        </div>
      </div>

    </footer>
  )
}
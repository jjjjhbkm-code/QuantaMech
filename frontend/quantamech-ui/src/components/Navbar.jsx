import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { useTheme } from '../context/ThemeContext'

export default function Navbar() {
  const loc       = useLocation()
  const navigate  = useNavigate()
  const t         = useTheme()
  const [user,    setUser]    = useState(null)
  const [scrolled,setScrolled]= useState(false)
  const [menuOpen,setMenuOpen]= useState(false)

  useEffect(() => {
    const username = localStorage.getItem('username')
    if (username) setUser(username)

    const handleScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [loc])

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    setUser(null)
    navigate('/')
  }

  const links = [
    { to: '/',        label: 'Home'     },
    { to: '/analyze', label: 'Analyze'  },
    { to: '/pricing', label: 'Pricing'  },
    { to: '/about',   label: 'About'    },
    { to: '/contact', label: 'Contact'  },
  ]

  return (
    <nav style={{
      position:       'fixed',
      top:            0,
      left:           0,
      right:          0,
      zIndex:         100,
      display:        'flex',
      alignItems:     'center',
      justifyContent: 'space-between',
      padding:        '0.8rem 4rem',
      background:     scrolled
        ? t.isDark ? 'rgba(10,10,15,0.98)' : 'rgba(248,250,252,0.98)'
        : 'transparent',
      backdropFilter: scrolled ? 'blur(20px)' : 'none',
      borderBottom:   scrolled ? `1px solid ${t.border}` : 'none',
      transition:     'all 0.3s ease'
    }}>

      {/* Logo */}
      <Link to="/" style={{
        display:        'flex',
        alignItems:     'center',
        gap:            '10px',
        textDecoration: 'none'
      }}>
        <span style={{
          fontSize:  '1.8rem',
          animation: 'spin 20s linear infinite'
        }}>⚙</span>
        <div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '1.2rem',
            color:         t.primary,
            letterSpacing: '3px',
            fontWeight:    'bold'
          }}>
            QuantaMech
          </div>
          <div style={{
            fontSize:      '0.6rem',
            color:         t.textMuted,
            letterSpacing: '2px',
            fontFamily:    'monospace'
          }}>
            AI ENGINEERING PLATFORM
          </div>
        </div>
      </Link>

      {/* Desktop Links */}
      <div style={{
        display:    'flex',
        alignItems: 'center',
        gap:        '2rem'
      }}>
        {links.map(link => (
          <Link
            key   = {link.to}
            to    = {link.to}
            style={{
              fontFamily:     'monospace',
              fontSize:       '0.8rem',
              letterSpacing:  '1px',
              textDecoration: 'none',
              color:          loc.pathname === link.to ? t.primary : t.textMuted,
              borderBottom:   loc.pathname === link.to ? `2px solid ${t.primary}` : '2px solid transparent',
              paddingBottom:  '2px',
              transition:     'all 0.2s'
            }}
            onMouseEnter = {e => e.currentTarget.style.color = t.primary}
            onMouseLeave = {e => e.currentTarget.style.color = loc.pathname === link.to ? t.primary : t.textMuted}
          >
            {link.label}
          </Link>
        ))}

        {/* Theme Toggle */}
        <button
          onClick = {t.toggleTheme}
          style={{
            background:   t.surface2,
            border:       `1px solid ${t.border}`,
            borderRadius: '20px',
            padding:      '0.3rem 0.8rem',
            cursor:       'pointer',
            fontSize:     '0.9rem',
            transition:   'all 0.2s',
            color:        t.text
          }}
          title="Toggle theme"
        >
          {t.isDark ? '☀️' : '🌙'}
        </button>

        {/* Auth */}
        {user ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{
              fontFamily: 'monospace',
              fontSize:   '0.75rem',
              color:      t.success
            }}>
              👤 {user}
            </span>
            <button
              onClick = {handleLogout}
              style={{
                fontFamily:  'monospace',
                fontSize:    '0.75rem',
                padding:     '0.4rem 1rem',
                background:  'transparent',
                color:       t.danger,
                border:      `1px solid ${t.danger}44`,
                cursor:      'pointer',
                transition:  'all 0.2s'
              }}
            >
              LOGOUT
            </button>
          </div>
        ) : (
          <div style={{ display: 'flex', gap: '0.8rem' }}>
            <Link
              to    = "/login"
              style={{
                fontFamily:     'monospace',
                fontSize:       '0.8rem',
                padding:        '0.5rem 1.2rem',
                background:     'transparent',
                color:          t.textMuted,
                border:         `1px solid ${t.border}`,
                textDecoration: 'none',
                transition:     'all 0.2s'
              }}
              onMouseEnter = {e => {
                e.currentTarget.style.borderColor = t.primary
                e.currentTarget.style.color = t.primary
              }}
              onMouseLeave = {e => {
                e.currentTarget.style.borderColor = t.border
                e.currentTarget.style.color = t.textMuted
              }}
            >
              LOGIN
            </Link>
            <Link
              to    = "/register"
              style={{
                fontFamily:     'monospace',
                fontSize:       '0.8rem',
                padding:        '0.5rem 1.2rem',
                background:     t.primary,
                color:          '#000',
                border:         'none',
                textDecoration: 'none',
                fontWeight:     'bold',
                clipPath:       'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))',
                transition:     'all 0.2s'
              }}
            >
              GET STARTED FREE
            </Link>
          </div>
        )}
      </div>

      <style>{`
        @keyframes spin { to { transform: rotate(360deg) } }
      `}</style>
    </nav>
  )
}
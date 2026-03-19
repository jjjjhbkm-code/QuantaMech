import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'

export default function Login() {
  const navigate = useNavigate()
  const [form,    setForm]    = useState({ username: '', password: '' })
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  const handleLogin = async () => {
    if (!form.username || !form.password) {
      toast.error('Please fill in all fields!')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const res = await fetch('http://127.0.0.1:8000/api/v1/auth/login', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(form)
      })

      const data = await res.json()

      if (!res.ok) {
        throw new Error(data.detail || 'Login failed')
      }

      // Save token
      localStorage.setItem('token',    data.access_token)
      localStorage.setItem('username', form.username)

      toast.success(`✅ Welcome back, ${form.username}!`)
      navigate('/analyze')

    } catch (err) {
      setError(err.message)
      toast.error('❌ ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight:      '100vh',
      background:     '#0a0a0f',
      display:        'flex',
      alignItems:     'center',
      justifyContent: 'center',
      padding:        '2rem',
      backgroundImage: 'linear-gradient(rgba(0,229,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,229,255,0.03) 1px, transparent 1px)',
      backgroundSize: '50px 50px'
    }}>
      <motion.div
        initial    = {{ opacity: 0, y: 30 }}
        animate    = {{ opacity: 1, y: 0  }}
        style={{
          width:      '100%',
          maxWidth:   '420px',
          padding:    '3rem',
          background: '#111118',
          border:     '1px solid #2a2a3a',
          clipPath:   'polygon(0 0, calc(100% - 24px) 0, 100% 24px, 100% 100%, 24px 100%, 0 calc(100% - 24px))'
        }}
      >
        {/* Logo */}
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>⚙</div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '1.5rem',
            color:         '#00e5ff',
            letterSpacing: '4px',
            marginBottom:  '0.3rem'
          }}>
            QuantaMech
          </div>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         '#555',
            letterSpacing: '3px'
          }}>
            SIGN IN TO YOUR ACCOUNT
          </div>
        </div>

        {/* Error message */}
        {error && (
          <motion.div
            initial = {{ opacity: 0, x: -10 }}
            animate = {{ opacity: 1, x: 0   }}
            style={{
              padding:      '0.8rem 1rem',
              border:       '1px solid #ff444444',
              background:   '#ff44440a',
              marginBottom: '1.5rem',
              fontFamily:   'monospace',
              fontSize:     '0.8rem',
              color:        '#ff4444',
              display:      'flex',
              gap:          '0.5rem',
              alignItems:   'center'
            }}
          >
            ❌ {error}
          </motion.div>
        )}

        {/* Form */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>

          {/* Username */}
          <div>
            <label style={{
              fontFamily:    'monospace',
              fontSize:      '0.7rem',
              color:         '#00e5ff',
              letterSpacing: '2px',
              display:       'block',
              marginBottom:  '0.5rem'
            }}>
              USERNAME
            </label>
            <input
              type        = "text"
              value       = {form.username}
              onChange    = {e => setForm(f => ({ ...f, username: e.target.value }))}
              placeholder = "Enter username"
              onKeyDown   = {e => e.key === 'Enter' && handleLogin()}
              style={{
                width:      '100%',
                padding:    '0.8rem 1rem',
                background: '#0a0a0f',
                border:     '1px solid #2a2a3a',
                color:      '#e8e8f0',
                fontFamily: 'monospace',
                fontSize:   '0.85rem',
                outline:    'none',
                boxSizing:  'border-box',
                transition: 'border-color 0.2s'
              }}
              onFocus = {e => e.target.style.borderColor = '#00e5ff'}
              onBlur  = {e => e.target.style.borderColor = '#2a2a3a'}
            />
          </div>

          {/* Password */}
          <div>
            <label style={{
              fontFamily:    'monospace',
              fontSize:      '0.7rem',
              color:         '#00e5ff',
              letterSpacing: '2px',
              display:       'block',
              marginBottom:  '0.5rem'
            }}>
              PASSWORD
            </label>
            <input
              type        = "password"
              value       = {form.password}
              onChange    = {e => setForm(f => ({ ...f, password: e.target.value }))}
              placeholder = "Enter password"
              onKeyDown   = {e => e.key === 'Enter' && handleLogin()}
              style={{
                width:      '100%',
                padding:    '0.8rem 1rem',
                background: '#0a0a0f',
                border:     '1px solid #2a2a3a',
                color:      '#e8e8f0',
                fontFamily: 'monospace',
                fontSize:   '0.85rem',
                outline:    'none',
                boxSizing:  'border-box',
                transition: 'border-color 0.2s'
              }}
              onFocus = {e => e.target.style.borderColor = '#00e5ff'}
              onBlur  = {e => e.target.style.borderColor = '#2a2a3a'}
            />
          </div>

          {/* Login Button */}
          <button
            onClick   = {handleLogin}
            disabled  = {loading}
            style={{
              width:         '100%',
              padding:       '1rem',
              background:    loading ? '#333' : '#00e5ff',
              color:         loading ? '#666' : '#000',
              fontFamily:    'monospace',
              fontSize:      '0.9rem',
              fontWeight:    'bold',
              letterSpacing: '3px',
              border:        'none',
              cursor:        loading ? 'not-allowed' : 'pointer',
              clipPath:      'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
              transition:    'all 0.3s',
              boxShadow:     loading ? 'none' : '0 0 30px rgba(0,229,255,0.3)',
              marginTop:     '0.5rem'
            }}
          >
            {loading ? '⏳ SIGNING IN...' : '⚡ SIGN IN'}
          </button>

          {/* Register link */}
          <div style={{ textAlign: 'center', marginTop: '0.5rem' }}>
            <span style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#555' }}>
              Don't have an account?{' '}
            </span>
            <Link
              to    = "/register"
              style={{
                fontFamily: 'monospace',
                fontSize:   '0.75rem',
                color:      '#00e5ff',
                textDecoration: 'none'
              }}
            >
              REGISTER →
            </Link>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
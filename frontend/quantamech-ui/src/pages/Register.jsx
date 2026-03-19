import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'

export default function Register() {
  const navigate = useNavigate()
  const [form,    setForm]    = useState({ username: '', email: '', password: '', confirm: '' })
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  const handleRegister = async () => {
    if (!form.username || !form.email || !form.password) {
      toast.error('Please fill in all fields!')
      return
    }
    if (form.password !== form.confirm) {
      toast.error('Passwords do not match!')
      return
    }
    if (form.password.length < 6) {
      toast.error('Password must be at least 6 characters!')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const res = await fetch('http://127.0.0.1:8000/api/v1/auth/register', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          username: form.username,
          email:    form.email,
          password: form.password
        })
      })

      const data = await res.json()

      if (!res.ok) {
        throw new Error(data.detail || 'Registration failed')
      }

      toast.success('✅ Account created! Please login.')
      navigate('/login')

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
            CREATE YOUR ACCOUNT
          </div>
        </div>

        {/* Error */}
        {error && (
          <motion.div
            initial = {{ opacity: 0 }}
            animate = {{ opacity: 1 }}
            style={{
              padding:      '0.8rem 1rem',
              border:       '1px solid #ff444444',
              background:   '#ff44440a',
              marginBottom: '1.5rem',
              fontFamily:   'monospace',
              fontSize:     '0.8rem',
              color:        '#ff4444'
            }}
          >
            ❌ {error}
          </motion.div>
        )}

        {/* Form */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {[
            { key: 'username', label: 'USERNAME',         type: 'text',     color: '#00e5ff', placeholder: 'Choose a username'    },
            { key: 'email',    label: 'EMAIL',             type: 'email',    color: '#ff6b35', placeholder: 'your@email.com'       },
            { key: 'password', label: 'PASSWORD',          type: 'password', color: '#00ff88', placeholder: 'Min 6 characters'    },
            { key: 'confirm',  label: 'CONFIRM PASSWORD',  type: 'password', color: '#ffd700', placeholder: 'Repeat password'     },
          ].map(field => (
            <div key={field.key}>
              <label style={{
                fontFamily:    'monospace',
                fontSize:      '0.7rem',
                color:         field.color,
                letterSpacing: '2px',
                display:       'block',
                marginBottom:  '0.5rem'
              }}>
                {field.label}
              </label>
              <input
                type        = {field.type}
                value       = {form[field.key]}
                onChange    = {e => setForm(f => ({ ...f, [field.key]: e.target.value }))}
                placeholder = {field.placeholder}
                style={{
                  width:      '100%',
                  padding:    '0.8rem 1rem',
                  background: '#0a0a0f',
                  border:     '1px solid #2a2a3a',
                  color:      '#e8e8f0',
                  fontFamily: 'monospace',
                  fontSize:   '0.85rem',
                  outline:    'none',
                  boxSizing:  'border-box'
                }}
                onFocus = {e => e.target.style.borderColor = field.color}
                onBlur  = {e => e.target.style.borderColor = '#2a2a3a'}
              />
            </div>
          ))}

          <button
            onClick  = {handleRegister}
            disabled = {loading}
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
            {loading ? '⏳ CREATING...' : '✅ CREATE ACCOUNT'}
          </button>

          <div style={{ textAlign: 'center' }}>
            <span style={{ fontFamily: 'monospace', fontSize: '0.75rem', color: '#555' }}>
              Already have an account?{' '}
            </span>
            <Link
              to    = "/login"
              style={{
                fontFamily:     'monospace',
                fontSize:       '0.75rem',
                color:          '#00e5ff',
                textDecoration: 'none'
              }}
            >
              SIGN IN →
            </Link>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
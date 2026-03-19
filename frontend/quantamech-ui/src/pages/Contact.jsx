import { useState } from 'react'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import { useTheme } from '../context/ThemeContext'

export default function Contact() {
  const t = useTheme()
  const [form, setForm] = useState({
    name: '', email: '', company: '', message: '', subject: 'general'
  })
  const [sending, setSending] = useState(false)
  const [sent,    setSent]    = useState(false)

  const handleSubmit = async () => {
    if (!form.name || !form.email || !form.message) {
      toast.error('Please fill in all required fields!')
      return
    }

    setSending(true)
    // Simulate sending
    await new Promise(r => setTimeout(r, 1500))
    setSending(false)
    setSent(true)
    toast.success('✅ Message sent! We will reply within 24 hours.')
  }

  const contactInfo = [
    { icon: '📧', label: 'Email',     value: 'neel1976mondal@gmail.com'      },
    { icon: '🎓', label: 'University',value: 'Jadavpur University'      },
    { icon: '📍', label: 'Location',  value: 'Kolkata, West Bengal, India'},
    { icon: '⏰', label: 'Response',  value: 'Within 24 hours'          },
  ]

  const subjects = [
    { value: 'general',    label: 'General Inquiry'     },
    { value: 'demo',       label: 'Request a Demo'      },
    { value: 'enterprise', label: 'Enterprise Solution' },
    { value: 'bug',        label: 'Bug Report'          },
    { value: 'feature',    label: 'Feature Request'     },
    { value: 'partnership',label: 'Partnership'         },
  ]

  return (
    <div style={{
      paddingTop: '80px',
      minHeight:  '100vh',
      background: t.bg
    }}>

      {/* Header */}
      <section style={{ padding: '5rem 4rem 3rem', textAlign: 'center' }}>
        <motion.div
          initial = {{ opacity: 0, y: 30 }}
          animate = {{ opacity: 1, y: 0  }}
        >
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '4px',
            marginBottom:  '1rem'
          }}>
            — GET IN TOUCH —
          </div>
          <h1 style={{
            fontSize:     '3rem',
            fontWeight:   900,
            color:        t.text,
            marginBottom: '1rem'
          }}>
            Contact <span style={{ color: t.primary }}>Us</span>
          </h1>
          <p style={{
            color:    t.textMuted,
            fontSize: '1rem',
            maxWidth: '500px',
            margin:   '0 auto'
          }}>
            Have questions? Want a demo? Looking for enterprise solutions?
            We'd love to hear from you!
          </p>
        </motion.div>
      </section>

      {/* Content */}
      <section style={{
        padding:  '2rem 4rem 5rem',
        maxWidth: '1000px',
        margin:   '0 auto',
        display:  'grid',
        gridTemplateColumns: '1fr 1.5fr',
        gap:      '4rem'
      }}>

        {/* Contact info */}
        <motion.div
          initial    = {{ opacity: 0, x: -30 }}
          animate    = {{ opacity: 1, x: 0   }}
        >
          <h2 style={{
            fontSize:     '1.5rem',
            fontWeight:   900,
            color:        t.text,
            marginBottom: '2rem'
          }}>
            Let's Talk
          </h2>

          {contactInfo.map(info => (
            <div key={info.label} style={{
              display:      'flex',
              gap:          '1rem',
              padding:      '1rem',
              border:       `1px solid ${t.border}`,
              background:   t.surface,
              marginBottom: '0.8rem'
            }}>
              <span style={{ fontSize: '1.3rem' }}>{info.icon}</span>
              <div>
                <div style={{
                  fontFamily:   'monospace',
                  fontSize:     '0.65rem',
                  color:        t.textMuted,
                  letterSpacing:'2px',
                  marginBottom: '0.2rem'
                }}>
                  {info.label.toUpperCase()}
                </div>
                <div style={{
                  fontFamily: 'monospace',
                  fontSize:   '0.85rem',
                  color:      t.text
                }}>
                  {info.value}
                </div>
              </div>
            </div>
          ))}

          {/* Social links */}
          <div style={{ marginTop: '2rem' }}>
            <div style={{
              fontFamily:    'monospace',
              fontSize:      '0.7rem',
              color:         t.textMuted,
              letterSpacing: '2px',
              marginBottom:  '1rem'
            }}>
              FOLLOW US
            </div>
            <div style={{ display: 'flex', gap: '1rem' }}>
              {[
                { icon: '💼', label: 'LinkedIn' },
                { icon: '🐙', label: 'GitHub'   },
                { icon: '🐦', label: 'Twitter'  },
              ].map(s => (
                <button key={s.label} style={{
                  fontFamily:  'monospace',
                  fontSize:    '0.75rem',
                  padding:     '0.5rem 1rem',
                  background:  t.surface2,
                  border:      `1px solid ${t.border}`,
                  color:       t.textMuted,
                  cursor:      'pointer',
                  display:     'flex',
                  gap:         '0.5rem',
                  alignItems:  'center',
                  transition:  'all 0.2s'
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
                  {s.icon} {s.label}
                </button>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Contact form */}
        <motion.div
          initial = {{ opacity: 0, x: 30 }}
          animate = {{ opacity: 1, x: 0  }}
        >
          {sent ? (
            <div style={{
              textAlign:  'center',
              padding:    '3rem',
              background: t.surface,
              border:     `1px solid ${t.success}44`
            }}>
              <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>✅</div>
              <h3 style={{
                fontFamily:   'monospace',
                color:        t.success,
                marginBottom: '0.5rem'
              }}>
                Message Sent!
              </h3>
              <p style={{ color: t.textMuted }}>
                We'll get back to you within 24 hours.
              </p>
            </div>
          ) : (
            <div style={{
              background: t.surface,
              border:     `1px solid ${t.border}`,
              padding:    '2rem'
            }}>
              <h2 style={{
                fontSize:     '1.5rem',
                fontWeight:   900,
                color:        t.text,
                marginBottom: '1.5rem'
              }}>
                Send a Message
              </h2>

              <div style={{
                display: 'flex',
                flexDirection: 'column',
                gap: '1rem'
              }}>
                {/* Name + Email */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  {[
                    { key: 'name',  label: 'YOUR NAME *',  placeholder: 'Neel Mondal', type: 'text'  },
                    { key: 'email', label: 'EMAIL *',       placeholder: 'you@email.com',type: 'email' },
                  ].map(field => (
                    <div key={field.key}>
                      <label style={{
                        fontFamily:    'monospace',
                        fontSize:      '0.65rem',
                        color:         t.primary,
                        letterSpacing: '2px',
                        display:       'block',
                        marginBottom:  '0.4rem'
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
                          padding:    '0.7rem',
                          background: t.bg,
                          border:     `1px solid ${t.border}`,
                          color:      t.text,
                          fontFamily: 'monospace',
                          fontSize:   '0.85rem',
                          outline:    'none',
                          boxSizing:  'border-box'
                        }}
                        onFocus = {e => e.target.style.borderColor = t.primary}
                        onBlur  = {e => e.target.style.borderColor = t.border}
                      />
                    </div>
                  ))}
                </div>

                {/* Company */}
                <div>
                  <label style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.65rem',
                    color:         t.textMuted,
                    letterSpacing: '2px',
                    display:       'block',
                    marginBottom:  '0.4rem'
                  }}>
                    COMPANY (OPTIONAL)
                  </label>
                  <input
                    type        = "text"
                    value       = {form.company}
                    onChange    = {e => setForm(f => ({ ...f, company: e.target.value }))}
                    placeholder = "Your company name"
                    style={{
                      width:      '100%',
                      padding:    '0.7rem',
                      background: t.bg,
                      border:     `1px solid ${t.border}`,
                      color:      t.text,
                      fontFamily: 'monospace',
                      fontSize:   '0.85rem',
                      outline:    'none',
                      boxSizing:  'border-box'
                    }}
                    onFocus = {e => e.target.style.borderColor = t.primary}
                    onBlur  = {e => e.target.style.borderColor = t.border}
                  />
                </div>

                {/* Subject */}
                <div>
                  <label style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.65rem',
                    color:         t.primary,
                    letterSpacing: '2px',
                    display:       'block',
                    marginBottom:  '0.4rem'
                  }}>
                    SUBJECT *
                  </label>
                  <select
                    value    = {form.subject}
                    onChange = {e => setForm(f => ({ ...f, subject: e.target.value }))}
                    style={{
                      width:      '100%',
                      padding:    '0.7rem',
                      background: t.bg,
                      border:     `1px solid ${t.border}`,
                      color:      t.text,
                      fontFamily: 'monospace',
                      fontSize:   '0.85rem',
                      outline:    'none'
                    }}
                  >
                    {subjects.map(s => (
                      <option key={s.value} value={s.value}>
                        {s.label}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Message */}
                <div>
                  <label style={{
                    fontFamily:    'monospace',
                    fontSize:      '0.65rem',
                    color:         t.primary,
                    letterSpacing: '2px',
                    display:       'block',
                    marginBottom:  '0.4rem'
                  }}>
                    MESSAGE *
                  </label>
                  <textarea
                    value       = {form.message}
                    onChange    = {e => setForm(f => ({ ...f, message: e.target.value }))}
                    placeholder = "Tell us how we can help you..."
                    rows        = {5}
                    style={{
                      width:      '100%',
                      padding:    '0.7rem',
                      background: t.bg,
                      border:     `1px solid ${t.border}`,
                      color:      t.text,
                      fontFamily: 'monospace',
                      fontSize:   '0.85rem',
                      outline:    'none',
                      resize:     'vertical',
                      boxSizing:  'border-box'
                    }}
                    onFocus = {e => e.target.style.borderColor = t.primary}
                    onBlur  = {e => e.target.style.borderColor = t.border}
                  />
                </div>

                {/* Submit */}
                <button
                  onClick  = {handleSubmit}
                  disabled = {sending}
                  style={{
                    padding:       '1rem',
                    background:    sending ? t.border : t.primary,
                    color:         sending ? t.textMuted : '#000',
                    fontFamily:    'monospace',
                    fontSize:      '0.9rem',
                    fontWeight:    'bold',
                    letterSpacing: '2px',
                    border:        'none',
                    cursor:        sending ? 'not-allowed' : 'pointer',
                    clipPath:      'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
                    transition:    'all 0.3s'
                  }}
                >
                  {sending ? '⏳ SENDING...' : '📧 SEND MESSAGE'}
                </button>
              </div>
            </div>
          )}
        </motion.div>
      </section>
    </div>
  )
}
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useTheme } from '../context/ThemeContext'

const plans = [
  {
    name:       "Starter",
    price:      "FREE",
    period:     "Forever",
    color:      "#00ff88",
    popular:    false,
    description:"Perfect for students and individual engineers",
    features: [
      "✅ 5 analyses per day",
      "✅ CAD Parser (STL/OBJ)",
      "✅ Basic FEA Prediction",
      "✅ FMEA Analysis",
      "✅ PDF Report Export",
      "✅ Email support",
      "❌ Advanced modules",
      "❌ API access",
      "❌ Priority support",
    ],
    cta:   "Start Free",
    ctaTo: "/register"
  },
  {
    name:       "Professional",
    price:      "FREE",
    period:     "During Beta",
    color:      "#00e5ff",
    popular:    true,
    description:"For professional engineers and small teams",
    features: [
      "✅ Unlimited analyses",
      "✅ All 14 AI modules",
      "✅ Cost Estimator",
      "✅ Fatigue Life Prediction",
      "✅ Vibration Analysis",
      "✅ Weld Joint Analysis",
      "✅ Manufacturing Time",
      "✅ API access",
      "✅ Priority support",
    ],
    cta:   "Get Pro Free",
    ctaTo: "/register"
  },
  {
    name:       "Enterprise",
    price:      "FREE",
    period:     "During Beta",
    color:      "#ffd700",
    popular:    false,
    description:"For manufacturing companies and large teams",
    features: [
      "✅ Everything in Pro",
      "✅ Custom AI training",
      "✅ Your cost data",
      "✅ Unlimited team members",
      "✅ Dedicated support",
      "✅ Custom integrations",
      "✅ On-premise option",
      "✅ SLA guarantee",
      "✅ White labeling",
    ],
    cta:   "Contact Us",
    ctaTo: "/contact"
  }
]

export default function Pricing() {
  const t = useTheme()

  return (
    <div style={{
      paddingTop: '80px',
      minHeight:  '100vh',
      background: t.bg
    }}>

      {/* Header */}
      <section style={{
        padding:   '5rem 4rem 3rem',
        textAlign: 'center'
      }}>
        <motion.div
          initial    = {{ opacity: 0, y: 30 }}
          animate    = {{ opacity: 1, y: 0  }}
        >
          <div style={{
            display:        'inline-block',
            fontFamily:     'monospace',
            fontSize:       '0.7rem',
            color:          t.primary,
            border:         `1px solid ${t.primary}44`,
            padding:        '0.3rem 1rem',
            letterSpacing:  '3px',
            marginBottom:   '1.5rem'
          }}>
            🎉 FREE LAUNCH — LIMITED TIME
          </div>

          <h1 style={{
            fontSize:     '3.5rem',
            fontWeight:   900,
            color:        t.text,
            marginBottom: '1rem',
            lineHeight:   1.2
          }}>
            Everything Free
            <br />
            <span style={{ color: t.primary }}>During Beta Launch</span>
          </h1>

          <p style={{
            color:     t.textMuted,
            fontSize:  '1.1rem',
            maxWidth:  '500px',
            margin:    '0 auto 1rem'
          }}>
            We are launching QuantaMech for FREE to get your feedback
            and improve the platform. No credit card required.
          </p>

          <div style={{
            display:        'inline-flex',
            alignItems:     'center',
            gap:            '8px',
            fontFamily:     'monospace',
            fontSize:       '0.8rem',
            color:          t.success,
            background:     t.success + '11',
            border:         `1px solid ${t.success}33`,
            padding:        '0.5rem 1rem',
          }}>
            <div style={{
              width:        '8px',
              height:       '8px',
              borderRadius: '50%',
              background:   t.success,
              animation:    'pulse 2s infinite'
            }} />
            Beta access is open — Register now!
          </div>
        </motion.div>
      </section>

      {/* Plans */}
      <section style={{
        padding: '2rem 4rem 5rem',
        maxWidth:'1200px',
        margin:  '0 auto'
      }}>
        <div style={{
          display:             'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap:                 '2rem'
        }}>
          {plans.map((plan, i) => (
            <motion.div
              key        = {plan.name}
              initial    = {{ opacity: 0, y: 30 }}
              animate    = {{ opacity: 1, y: 0  }}
              transition = {{ delay: i * 0.1    }}
              style={{
                background: t.surface,
                border:     `2px solid ${plan.popular ? plan.color : t.border}`,
                padding:    '2.5rem',
                position:   'relative',
                clipPath:   'polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px))',
                transition: 'transform 0.3s'
              }}
              whileHover = {{ y: -8 }}
            >
              {/* Popular badge */}
              {plan.popular && (
                <div style={{
                  position:    'absolute',
                  top:         '1rem',
                  right:       '1.5rem',
                  fontFamily:  'monospace',
                  fontSize:    '0.65rem',
                  color:       '#000',
                  background:  plan.color,
                  padding:     '0.2rem 0.8rem',
                  letterSpacing:'2px'
                }}>
                  MOST POPULAR
                </div>
              )}

              {/* Plan name */}
              <div style={{
                fontFamily:    'monospace',
                fontSize:      '0.75rem',
                color:         plan.color,
                letterSpacing: '3px',
                marginBottom:  '0.5rem'
              }}>
                {plan.name.toUpperCase()}
              </div>

              {/* Price */}
              <div style={{
                fontSize:     '3rem',
                fontWeight:   900,
                color:        t.text,
                fontFamily:   'monospace',
                marginBottom: '0.3rem'
              }}>
                {plan.price}
              </div>
              <div style={{
                fontFamily:   'monospace',
                fontSize:     '0.75rem',
                color:        plan.color,
                marginBottom: '0.8rem'
              }}>
                {plan.period}
              </div>

              {/* Description */}
              <p style={{
                color:        t.textMuted,
                fontSize:     '0.85rem',
                marginBottom: '1.5rem',
                lineHeight:   1.6
              }}>
                {plan.description}
              </p>

              {/* Divider */}
              <div style={{
                height:       '1px',
                background:   t.border,
                marginBottom: '1.5rem'
              }} />

              {/* Features */}
              <div style={{
                display:       'flex',
                flexDirection: 'column',
                gap:           '0.6rem',
                marginBottom:  '2rem'
              }}>
                {plan.features.map(f => (
                  <div key={f} style={{
                    fontFamily: 'monospace',
                    fontSize:   '0.8rem',
                    color:      f.startsWith('✅') ? t.text : t.textMuted
                  }}>
                    {f}
                  </div>
                ))}
              </div>

              {/* CTA */}
              <Link
                to    = {plan.ctaTo}
                style={{
                  display:        'block',
                  textAlign:      'center',
                  fontFamily:     'monospace',
                  padding:        '0.9rem',
                  background:     plan.popular ? plan.color : 'transparent',
                  color:          plan.popular ? '#000' : plan.color,
                  border:         `1px solid ${plan.color}`,
                  textDecoration: 'none',
                  fontWeight:     'bold',
                  letterSpacing:  '2px',
                  fontSize:       '0.85rem',
                  transition:     'all 0.2s',
                  clipPath:       'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))'
                }}
              >
                {plan.cta} →
              </Link>
            </motion.div>
          ))}
        </div>

        {/* FAQ section */}
        <motion.div
          initial    = {{ opacity: 0 }}
          whileInView= {{ opacity: 1 }}
          style={{
            marginTop:  '5rem',
            textAlign:  'center'
          }}
        >
          <h2 style={{
            fontSize:     '2rem',
            fontWeight:   900,
            color:        t.text,
            marginBottom: '3rem'
          }}>
            Frequently Asked Questions
          </h2>

          <div style={{
            display:             'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap:                 '1.5rem',
            textAlign:           'left'
          }}>
            {[
              {
                q: "Is it really free?",
                a: "Yes! During our beta launch everything is completely free. No credit card needed."
              },
              {
                q: "How accurate are the predictions?",
                a: "Our AI models achieve 90-95% accuracy compared to traditional FEA software."
              },
              {
                q: "What file formats are supported?",
                a: "Currently STL and OBJ. STEP and IGES support coming soon."
              },
              {
                q: "Can I use my own cost data?",
                a: "Yes! Upload your CSV cost data and our AI trains on your actual costs."
              },
            ].map((faq, i) => (
              <div
                key   = {i}
                style={{
                  padding:    '1.5rem',
                  background: t.surface,
                  border:     `1px solid ${t.border}`,
                }}
              >
                <div style={{
                  fontFamily:   'monospace',
                  fontSize:     '0.85rem',
                  color:        t.primary,
                  marginBottom: '0.5rem',
                  fontWeight:   'bold'
                }}>
                  {faq.q}
                </div>
                <div style={{
                  color:      t.textMuted,
                  fontSize:   '0.85rem',
                  lineHeight: 1.7
                }}>
                  {faq.a}
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </section>

      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
      `}</style>
    </div>
  )
}
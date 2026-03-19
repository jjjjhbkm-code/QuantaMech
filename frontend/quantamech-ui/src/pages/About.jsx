import { motion } from 'framer-motion'
import { useTheme } from '../context/ThemeContext'

const team = [
  {
    name:     "Neel Mondal",
    role:     "Founder",
    university:"Jadavpur University",
    dept:     "Physics",
    skills:   ["AI/ML", "FastAPI", "React", "PyTorch", "CAD"],
    bio:      "Physics student passionate about combining AI with traditional engineering. Built QuantaMech to democratize access to advanced simulation tools.",
    emoji:    "👨‍💻",
  },
]

const milestones = [
  { year: "2026", event: "QuantaMech founded", icon: "🚀" },
  { year: "2026", event: "5 core AI modules built", icon: "🤖" },
  { year: "2026", event: "9 advanced modules added", icon: "⚡" },
  { year: "2026", event: "Beta launch — free access", icon: "🎉" },
  { year: "2026", event: "First enterprise client", icon: "💰" },
]

const stats = [
  { value: "14",    label: "AI Modules"           },
  { value: "95%",   label: "Prediction Accuracy"  },
  { value: "0.001s",label: "FEA Speed"             },
  { value: "FREE",  label: "Beta Access"           },
]

export default function About() {
  const t = useTheme()

  return (
    <div style={{
      paddingTop: '80px',
      minHeight:  '100vh',
      background: t.bg
    }}>

      {/* Hero */}
      <section style={{
        padding:   '5rem 4rem',
        textAlign: 'center',
        background: t.isDark
          ? 'radial-gradient(ellipse at center, rgba(0,229,255,0.05) 0%, transparent 70%)'
          : 'radial-gradient(ellipse at center, rgba(0,229,255,0.08) 0%, transparent 70%)'
      }}>
        <motion.div
          initial    = {{ opacity: 0, y: 30 }}
          animate    = {{ opacity: 1, y: 0  }}
        >
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '4px',
            marginBottom:  '1rem'
          }}>
            — OUR STORY —
          </div>
          <h1 style={{
            fontSize:     '3.5rem',
            fontWeight:   900,
            color:        t.text,
            marginBottom: '1.5rem',
            lineHeight:   1.2
          }}>
            Built by Engineers
            <br />
            <span style={{ color: t.primary }}>For Engineers</span>
          </h1>
          <p style={{
            color:     t.textMuted,
            fontSize:  '1.1rem',
            maxWidth:  '600px',
            margin:    '0 auto',
            lineHeight: 1.8
          }}>
            QuantaMech was born from a simple frustration — engineering simulation
            software costs lakhs of rupees per year. We built an AI-powered
            alternative that gives the same results for free.
          </p>
        </motion.div>
      </section>

      {/* Stats */}
      <section style={{
        padding:    '3rem 4rem',
        background: t.surface,
        borderTop:  `1px solid ${t.border}`,
        borderBottom:`1px solid ${t.border}`
      }}>
        <div style={{
          maxWidth:            '900px',
          margin:              '0 auto',
          display:             'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap:                 '2rem'
        }}>
          {stats.map((stat, i) => (
            <motion.div
              key        = {stat.label}
              initial    = {{ opacity: 0, y: 20 }}
              whileInView= {{ opacity: 1, y: 0  }}
              transition = {{ delay: i * 0.1 }}
              style={{ textAlign: 'center' }}
            >
              <div style={{
                fontFamily: 'monospace',
                fontSize:   '2.5rem',
                fontWeight: 900,
                color:      t.primary,
                marginBottom:'0.3rem'
              }}>
                {stat.value}
              </div>
              <div style={{
                fontFamily: 'monospace',
                fontSize:   '0.7rem',
                color:      t.textMuted,
                letterSpacing:'2px'
              }}>
                {stat.label}
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Mission */}
      <section style={{ padding: '5rem 4rem', maxWidth: '1000px', margin: '0 auto' }}>
        <div style={{
          display:   'grid',
          gridTemplateColumns: '1fr 1fr',
          gap:       '4rem',
          alignItems:'center'
        }}>
          <motion.div
            initial    = {{ opacity: 0, x: -30 }}
            whileInView= {{ opacity: 1, x: 0   }}
          >
            <div style={{
              fontFamily:    'monospace',
              fontSize:      '0.7rem',
              color:         t.primary,
              letterSpacing: '4px',
              marginBottom:  '1rem'
            }}>
              — OUR MISSION —
            </div>
            <h2 style={{
              fontSize:     '2.5rem',
              fontWeight:   900,
              color:        t.text,
              marginBottom: '1.5rem',
              lineHeight:   1.3
            }}>
              Democratize
              <br />
              Engineering AI
            </h2>
            <p style={{
              color:      t.textMuted,
              lineHeight: 1.8,
              marginBottom:'1rem'
            }}>
              ANSYS costs ₹50 lakhs/year. SolidWorks costs ₹10 lakhs/year.
              Most engineers in India can't afford these tools.
            </p>
            <p style={{
              color:      t.textMuted,
              lineHeight: 1.8
            }}>
              QuantaMech uses AI to deliver the same results at zero cost —
              making advanced engineering simulation accessible to every
              engineer, student and startup in the world.
            </p>
          </motion.div>

          <motion.div
            initial    = {{ opacity: 0, x: 30 }}
            whileInView= {{ opacity: 1, x: 0  }}
          >
            {[
              { icon: '🎯', title: 'Accuracy',     desc: '95% accuracy vs ANSYS results'      },
              { icon: '⚡', title: 'Speed',         desc: '1000x faster than traditional FEA'  },
              { icon: '💰', title: 'Cost',          desc: 'Free vs ₹50 lakhs/year for ANSYS'   },
              { icon: '🌍', title: 'Accessibility', desc: 'Works in any browser, any device'   },
            ].map((item, i) => (
              <div key={item.title} style={{
                display:      'flex',
                gap:          '1rem',
                padding:      '1rem',
                border:       `1px solid ${t.border}`,
                background:   t.surface,
                marginBottom: '0.8rem'
              }}>
                <span style={{ fontSize: '1.5rem' }}>{item.icon}</span>
                <div>
                  <div style={{
                    fontFamily:   'monospace',
                    fontSize:     '0.85rem',
                    color:        t.primary,
                    marginBottom: '0.2rem'
                  }}>
                    {item.title}
                  </div>
                  <div style={{ color: t.textMuted, fontSize: '0.8rem' }}>
                    {item.desc}
                  </div>
                </div>
              </div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Team */}
      <section style={{
        padding:    '5rem 4rem',
        background: t.surface,
        borderTop:  `1px solid ${t.border}`
      }}>
        <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
            <div style={{
              fontFamily:    'monospace',
              fontSize:      '0.7rem',
              color:         t.primary,
              letterSpacing: '4px',
              marginBottom:  '1rem'
            }}>
              — THE TEAM —
            </div>
            <h2 style={{
              fontSize:   '2.5rem',
              fontWeight: 900,
              color:      t.text
            }}>
              Meet the Builder
            </h2>
          </div>

          <div style={{
            display:        'flex',
            justifyContent: 'center'
          }}>
            {team.map((member, i) => (
              <motion.div
                key        = {member.name}
                initial    = {{ opacity: 0, y: 30 }}
                whileInView= {{ opacity: 1, y: 0  }}
                style={{
                  background: t.bg,
                  border:     `1px solid ${t.border}`,
                  padding:    '3rem',
                  maxWidth:   '500px',
                  textAlign:  'center',
                  clipPath:   'polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px))'
                }}
              >
                <div style={{ fontSize: '5rem', marginBottom: '1rem' }}>
                  {member.emoji}
                </div>
                <h3 style={{
                  fontSize:     '1.5rem',
                  fontWeight:   900,
                  color:        t.text,
                  marginBottom: '0.3rem'
                }}>
                  {member.name}
                </h3>
                <div style={{
                  fontFamily:   'monospace',
                  fontSize:     '0.8rem',
                  color:        t.primary,
                  marginBottom: '0.3rem'
                }}>
                  {member.role}
                </div>
                <div style={{
                  fontFamily:   'monospace',
                  fontSize:     '0.75rem',
                  color:        t.textMuted,
                  marginBottom: '1.5rem'
                }}>
                  {member.dept} | {member.university}
                </div>
                <p style={{
                  color:        t.textMuted,
                  fontSize:     '0.85rem',
                  lineHeight:   1.7,
                  marginBottom: '1.5rem'
                }}>
                  {member.bio}
                </p>
                <div style={{
                  display:        'flex',
                  flexWrap:       'wrap',
                  gap:            '0.5rem',
                  justifyContent: 'center'
                }}>
                  {member.skills.map(skill => (
                    <span key={skill} style={{
                      fontFamily:  'monospace',
                      fontSize:    '0.7rem',
                      padding:     '0.2rem 0.8rem',
                      border:      `1px solid ${t.primary}44`,
                      background:  t.primary + '11',
                      color:       t.primary
                    }}>
                      {skill}
                    </span>
                  ))}
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Timeline */}
      <section style={{ padding: '5rem 4rem', maxWidth: '800px', margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <div style={{
            fontFamily:    'monospace',
            fontSize:      '0.7rem',
            color:         t.primary,
            letterSpacing: '4px',
            marginBottom:  '1rem'
          }}>
            — JOURNEY —
          </div>
          <h2 style={{
            fontSize:   '2.5rem',
            fontWeight: 900,
            color:      t.text
          }}>
            Our Milestones
          </h2>
        </div>

        <div style={{ position: 'relative' }}>
          <div style={{
            position:   'absolute',
            left:       '50%',
            top:        0,
            bottom:     0,
            width:      '2px',
            background: t.border,
            transform:  'translateX(-50%)'
          }} />

          {milestones.map((m, i) => (
            <motion.div
              key        = {i}
              initial    = {{ opacity: 0, x: i % 2 === 0 ? -30 : 30 }}
              whileInView= {{ opacity: 1, x: 0 }}
              transition = {{ delay: i * 0.1 }}
              style={{
                display:      'flex',
                justifyContent: i % 2 === 0 ? 'flex-start' : 'flex-end',
                marginBottom: '2rem',
                position:     'relative'
              }}
            >
              <div style={{
                width:      '45%',
                padding:    '1rem 1.5rem',
                background: t.surface,
                border:     `1px solid ${t.border}`,
                [i % 2 === 0 ? 'marginRight' : 'marginLeft']: '5%'
              }}>
                <div style={{ fontSize: '1.5rem', marginBottom: '0.3rem' }}>
                  {m.icon}
                </div>
                <div style={{
                  fontFamily:   'monospace',
                  fontSize:     '0.7rem',
                  color:        t.primary,
                  marginBottom: '0.3rem'
                }}>
                  {m.year}
                </div>
                <div style={{
                  color:    t.text,
                  fontSize: '0.85rem',
                  fontWeight:'bold'
                }}>
                  {m.event}
                </div>
              </div>

              {/* Center dot */}
              <div style={{
                position:     'absolute',
                left:         '50%',
                top:          '50%',
                transform:    'translate(-50%, -50%)',
                width:        '12px',
                height:       '12px',
                borderRadius: '50%',
                background:   t.primary,
                border:       `3px solid ${t.bg}`
              }} />
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  )
}
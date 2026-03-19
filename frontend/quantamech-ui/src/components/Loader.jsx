export const Spinner = ({ size = 40, color = '#00e5ff' }) => (
  <div style={{
    width:        size,
    height:       size,
    border:       `3px solid ${color}22`,
    borderTop:    `3px solid ${color}`,
    borderRadius: '50%',
    animation:    'spin 1s linear infinite'
  }}>
    <style>{`@keyframes spin { to { transform: rotate(360deg) } }`}</style>
  </div>
)

export const PipelineLoader = ({ steps = [], currentStep = 0 }) => (
  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
    {steps.map((step, i) => {
      const isDone    = i < currentStep
      const isRunning = i === currentStep
      return (
        <div key={step} style={{
          display:    'flex',
          alignItems: 'center',
          gap:        '1rem',
          padding:    '0.8rem 1rem',
          border:     `1px solid ${isDone ? '#00ff8844' : isRunning ? '#00e5ff44' : '#2a2a3a'}`,
          background: isDone ? '#00ff880a' : isRunning ? '#00e5ff0a' : '#111118',
          transition: 'all 0.5s'
        }}>
          {isDone ? (
            <div style={{ color: '#00ff88', fontSize: '1.2rem' }}>✅</div>
          ) : isRunning ? (
            <Spinner size={20} color="#00e5ff" />
          ) : (
            <div style={{
              width:          20,
              height:         20,
              borderRadius:   '50%',
              border:         '1px solid #333',
              display:        'flex',
              alignItems:     'center',
              justifyContent: 'center',
              fontFamily:     'monospace',
              fontSize:       '0.7rem',
              color:          '#555'
            }}>
              {i + 1}
            </div>
          )}
          <span style={{
            fontFamily: 'monospace',
            fontSize:   '0.8rem',
            color:      isDone ? '#00ff88' : isRunning ? '#00e5ff' : '#555'
          }}>
            {step}
          </span>
          {isRunning && (
            <span style={{
              fontFamily: 'monospace',
              fontSize:   '0.7rem',
              color:      '#00e5ff',
              marginLeft: 'auto',
              animation:  'pulse 1s infinite'
            }}>
              RUNNING...
            </span>
          )}
          {isDone && (
            <span style={{
              fontFamily: 'monospace',
              fontSize:   '0.7rem',
              color:      '#00ff88',
              marginLeft: 'auto'
            }}>
              DONE ✓
            </span>
          )}
        </div>
      )
    })}
    <style>{`
      @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.3; }
      }
    `}</style>
  </div>
)

export const PageLoader = () => (
  <div style={{
    position:       'fixed',
    inset:          0,
    background:     '#0a0a0f',
    display:        'flex',
    flexDirection:  'column',
    alignItems:     'center',
    justifyContent: 'center',
    gap:            '2rem',
    zIndex:         1000
  }}>
    <div style={{
      fontSize:   '4rem',
      animation:  'spin 3s linear infinite',
      opacity:    0.5
    }}>
      ⚙
    </div>
    <div style={{
      fontFamily:    'monospace',
      color:         '#00e5ff',
      fontSize:      '0.9rem',
      letterSpacing: '4px',
      animation:     'pulse 1.5s infinite'
    }}>
      LOADING...
    </div>
    <style>{`
      @keyframes spin { to { transform: rotate(360deg) } }
      @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }
    `}</style>
  </div>
)
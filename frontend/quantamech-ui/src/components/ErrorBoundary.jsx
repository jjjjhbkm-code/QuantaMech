import { Component } from 'react'

export class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight:      '100vh',
          background:     '#0a0a0f',
          display:        'flex',
          alignItems:     'center',
          justifyContent: 'center',
          flexDirection:  'column',
          gap:            '2rem',
          padding:        '2rem'
        }}>
          <div style={{ fontSize: '4rem' }}>⚠️</div>
          <div style={{
            fontFamily:  'monospace',
            color:       '#ff4444',
            fontSize:    '1.2rem',
            letterSpacing: '2px'
          }}>
            SOMETHING WENT WRONG
          </div>
          <div style={{
            fontFamily:  'monospace',
            color:       '#555',
            fontSize:    '0.8rem',
            maxWidth:    '500px',
            textAlign:   'center',
            lineHeight:  1.7
          }}>
            {this.state.error?.message || 'An unexpected error occurred'}
          </div>
          <button
            onClick={() => window.location.reload()}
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
            RELOAD PAGE
          </button>
        </div>
      )
    }
    return this.props.children
  }
}

export const ErrorMessage = ({ message, onRetry }) => (
  <div style={{
    padding:    '1.5rem',
    border:     '1px solid #ff444444',
    background: '#ff44440a',
    display:    'flex',
    alignItems: 'center',
    gap:        '1rem'
  }}>
    <span style={{ fontSize: '1.5rem' }}>❌</span>
    <div style={{ flex: 1 }}>
      <div style={{ fontFamily: 'monospace', color: '#ff4444', fontSize: '0.85rem', marginBottom: '0.3rem' }}>
        ERROR
      </div>
      <div style={{ fontFamily: 'monospace', color: '#888', fontSize: '0.8rem' }}>
        {message}
      </div>
    </div>
    {onRetry && (
      <button
        onClick={onRetry}
        style={{
          fontFamily:  'monospace',
          padding:     '0.5rem 1rem',
          background:  'transparent',
          color:       '#00e5ff',
          border:      '1px solid #00e5ff44',
          cursor:      'pointer',
          fontSize:    '0.75rem',
          letterSpacing: '1px'
        }}
      >
        RETRY
      </button>
    )}
  </div>
)
import { createContext, useContext, useState, useEffect } from 'react'

const ThemeContext = createContext()

export function ThemeProvider({ children }) {
  const [isDark, setIsDark] = useState(true)

  useEffect(() => {
    const saved = localStorage.getItem('theme')
    if (saved) setIsDark(saved === 'dark')
  }, [])

  const toggleTheme = () => {
    setIsDark(prev => {
      localStorage.setItem('theme', !prev ? 'dark' : 'light')
      return !prev
    })
  }

  const theme = {
    isDark,
    toggleTheme,
    bg:        isDark ? '#0a0a0f' : '#f8fafc',
    surface:   isDark ? '#111118' : '#ffffff',
    surface2:  isDark ? '#1a1a24' : '#f1f5f9',
    border:    isDark ? '#2a2a3a' : '#e2e8f0',
    text:      isDark ? '#e8e8f0' : '#1e293b',
    textMuted: isDark ? '#888899' : '#64748b',
    primary:   '#00e5ff',
    accent:    '#ff6b35',
    success:   '#00ff88',
    danger:    '#ff4444',
    warning:   '#ffaa00',
  }

  return (
    <ThemeContext.Provider value={theme}>
      <div style={{
        background: theme.bg,
        color:      theme.text,
        minHeight:  '100vh',
        transition: 'all 0.3s ease'
      }}>
        {children}
      </div>
    </ThemeContext.Provider>
  )
}

export const useTheme = () => useContext(ThemeContext)
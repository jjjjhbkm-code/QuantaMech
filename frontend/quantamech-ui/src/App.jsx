import { Routes, Route, useLocation } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AnimatePresence, motion } from 'framer-motion'
import { ThemeProvider } from './context/ThemeContext'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import Landing from './pages/Landing'
import Analyze from './pages/Analyze'
import History from './pages/History'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import Register from './pages/Register'
import Pricing from './pages/Pricing'
import About from './pages/About'
import Contact from './pages/Contact'
import { ErrorBoundary } from './components/ErrorBoundary'

const wrap = (Component) => (
  <motion.div
    initial    = {{ opacity: 0, y: 20  }}
    animate    = {{ opacity: 1, y: 0   }}
    exit       = {{ opacity: 0, y: -20 }}
    transition = {{ duration: 0.3 }}
  >
    <Component />
  </motion.div>
)

function NotFound() {
  return (
    <div style={{
      minHeight:      '100vh',
      display:        'flex',
      flexDirection:  'column',
      alignItems:     'center',
      justifyContent: 'center',
      gap:            '2rem'
    }}>
      <div style={{ fontFamily: 'monospace', fontSize: '5rem', color: '#00e5ff', fontWeight: 900 }}>
        404
      </div>
      <div style={{ fontFamily: 'monospace', color: '#888', fontSize: '1rem', letterSpacing: '4px' }}>
        PAGE NOT FOUND
      </div>
      <a href="/" style={{
        fontFamily:     'monospace',
        padding:        '0.8rem 2rem',
        background:     '#00e5ff',
        color:          '#000',
        textDecoration: 'none',
        fontWeight:     'bold',
        letterSpacing:  '2px'
      }}>
        GO HOME
      </a>
    </div>
  )
}

export default function App() {
  const location   = useLocation()
  const hideNavbar = ['/login', '/register'].includes(location.pathname)
  const hideFooter = ['/login', '/register', '/analyze', '/dashboard'].some(
    p => location.pathname.startsWith(p)
  )

  return (
    <ThemeProvider>
      <ErrorBoundary>
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background:   '#111118',
              color:        '#e8e8f0',
              border:       '1px solid #2a2a3a',
              fontFamily:   'monospace',
              fontSize:     '0.85rem',
              borderRadius: '0'
            }
          }}
        />

        {!hideNavbar && <Navbar />}

        <AnimatePresence mode="wait">
          <Routes location={location} key={location.pathname}>
            <Route path="/"              element={wrap(Landing)}   />
            <Route path="/analyze"       element={wrap(Analyze)}   />
            <Route path="/history"       element={wrap(History)}   />
            <Route path="/dashboard/:id" element={wrap(Dashboard)} />
            <Route path="/login"         element={wrap(Login)}     />
            <Route path="/register"      element={wrap(Register)}  />
            <Route path="/pricing"       element={wrap(Pricing)}   />
            <Route path="/about"         element={wrap(About)}     />
            <Route path="/contact"       element={wrap(Contact)}   />
            <Route path="*"              element={wrap(NotFound)}  />
          </Routes>
        </AnimatePresence>

        {!hideFooter && <Footer />}

      </ErrorBoundary>
    </ThemeProvider>
  )
}
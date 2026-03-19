

import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { analyzeCAD } from '../services/api'

const steps = [
  { id: 1, label: 'CAD Feature Recognition', icon: '🔍', color: '#00e5ff' },
  { id: 2, label: 'Surrogate Model (FEA)',    icon: '⚡', color: '#ff6b35' },
  { id: 3, label: 'PINN Physics Solver',      icon: '🌊', color: '#00ff88' },
  { id: 4, label: 'FMEA Engine',              icon: '⚠️', color: '#ffd700' },
  { id: 5, label: 'PDF Report Generation',    icon: '📄', color: '#aa88ff' },
]

export default function Analyze() {
  const navigate  = useNavigate()
  const [file,    setFile]    = useState(null)
  const [params,  setParams]  = useState({ name: '', load: 1000, temperature: 25 })
  const [loading, setLoading] = useState(false)
  const [progress,setProgress]= useState([])
  const [currentStep, setCurrentStep] = useState(0)

  // ── Drag & Drop ───────────────────────────────────────────
  const onDrop = useCallback(files => {
    const f = files[0]
    if (!f) return
    if (!f.name.match(/\.(stl|obj)$/i)) {
      toast.error('Only .stl or .obj files supported!')
      return
    }
    setFile(f)
    if (!params.name) setParams(p => ({ ...p, name: f.name.replace(/\.[^.]+$/, '') }))
    toast.success(`✅ ${f.name} ready!`)
  }, [params.name])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'model/stl': ['.stl'], 'model/obj': ['.obj'] },
    maxFiles: 1
  })

  // ── Run Analysis ──────────────────────────────────────────
  const runAnalysis = async () => {
    if (!file) { toast.error('Please upload a CAD file first!'); return }
    if (!params.name) { toast.error('Please enter a component name!'); return }

    setLoading(true)
    setProgress([])
    setCurrentStep(0)

    // Simulate step progress
    const stepTimer = setInterval(() => {
      setCurrentStep(s => {
        if (s >= 5) { clearInterval(stepTimer); return s }
        setProgress(p => [...p, s])
        return s + 1
      })
    }, 3000)

    try {
      toast.loading('🚀 Running full analysis...', { id: 'analysis' })
      const res = await analyzeCAD(file, params)
      clearInterval(stepTimer)
      setCurrentStep(5)
      setProgress([1,2,3,4,5])
      toast.success('✅ Analysis complete!', { id: 'analysis' })

      // Navigate to dashboard with results
      navigate('/dashboard/result', { state: { result: res.data } })
    } catch (err) {
      clearInterval(stepTimer)
      toast.error('❌ Analysis failed: ' + (err.response?.data?.detail || err.message), { id: 'analysis' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ paddingTop: '80px', minHeight: '100vh', background: '#0a0a0f', padding: '100px 6rem 4rem' }}>

      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '4px', marginBottom: '1rem' }}>
          — UPLOAD & ANALYZE —
        </div>
        <h1 style={{ fontSize: '3rem', fontWeight: 900, color: '#fff', marginBottom: '0.5rem' }}>
          Start Your <span style={{ color: '#00e5ff' }}>Analysis</span>
        </h1>
        <p style={{ color: '#666', fontSize: '1rem' }}>
          Upload a CAD file and get complete AI-powered engineering analysis
        </p>
      </div>

      <div style={{ maxWidth: '900px', margin: '0 auto', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>

        {/* ── LEFT: Upload + Params ── */}
        <div>
          {/* Drop Zone */}
          <div {...getRootProps()} style={{
            border:         `2px dashed ${isDragActive ? '#00e5ff' : file ? '#00ff88' : '#2a2a3a'}`,
            borderRadius:   '4px',
            padding:        '3rem',
            textAlign:      'center',
            cursor:         'pointer',
            background:     isDragActive ? 'rgba(0,229,255,0.05)' : file ? 'rgba(0,255,136,0.03)' : '#111118',
            transition:     'all 0.3s',
            marginBottom:   '1.5rem'
          }}>
            <input {...getInputProps()} />
            <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>
              {file ? '✅' : isDragActive ? '📂' : '⬆️'}
            </div>
            {file ? (
              <div>
                <div style={{ color: '#00ff88', fontFamily: 'monospace', fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                  {file.name}
                </div>
                <div style={{ color: '#666', fontSize: '0.75rem' }}>
                  {(file.size / 1024).toFixed(1)} KB — Click to change
                </div>
              </div>
            ) : (
              <div>
                <div style={{ color: '#888', marginBottom: '0.5rem' }}>
                  {isDragActive ? 'Drop it here!' : 'Drag & drop your CAD file'}
                </div>
                <div style={{ color: '#555', fontSize: '0.8rem' }}>or click to browse</div>
                <div style={{ color: '#444', fontSize: '0.7rem', marginTop: '0.5rem', fontFamily: 'monospace' }}>
                  Supports: .STL .OBJ
                </div>
              </div>
            )}
          </div>

          {/* Parameters */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>

            {/* Component Name */}
            <div>
              <label style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00e5ff', letterSpacing: '2px', display: 'block', marginBottom: '0.5rem' }}>
                COMPONENT NAME
              </label>
              <input
                value={params.name}
                onChange={e => setParams(p => ({ ...p, name: e.target.value }))}
                placeholder="e.g. Steel Bracket"
                style={{
                  width:       '100%',
                  padding:     '0.75rem 1rem',
                  background:  '#111118',
                  border:      '1px solid #2a2a3a',
                  color:       '#e8e8f0',
                  fontFamily:  'monospace',
                  fontSize:    '0.85rem',
                  outline:     'none',
                }}
                onFocus={e => e.target.style.borderColor = '#00e5ff'}
                onBlur={e  => e.target.style.borderColor = '#2a2a3a'}
              />
            </div>

            {/* Applied Load */}
            <div>
              <label style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#ff6b35', letterSpacing: '2px', display: 'block', marginBottom: '0.5rem' }}>
                APPLIED LOAD (N)
              </label>
              <input
                type="number"
                value={params.load}
                onChange={e => setParams(p => ({ ...p, load: parseFloat(e.target.value) }))}
                style={{
                  width:      '100%',
                  padding:    '0.75rem 1rem',
                  background: '#111118',
                  border:     '1px solid #2a2a3a',
                  color:      '#e8e8f0',
                  fontFamily: 'monospace',
                  fontSize:   '0.85rem',
                  outline:    'none',
                }}
                onFocus={e => e.target.style.borderColor = '#ff6b35'}
                onBlur={e  => e.target.style.borderColor = '#2a2a3a'}
              />
            </div>

            {/* Temperature */}
            <div>
              <label style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#00ff88', letterSpacing: '2px', display: 'block', marginBottom: '0.5rem' }}>
                TEMPERATURE (°C)
              </label>
              <input
                type="number"
                value={params.temperature}
                onChange={e => setParams(p => ({ ...p, temperature: parseFloat(e.target.value) }))}
                style={{
                  width:      '100%',
                  padding:    '0.75rem 1rem',
                  background: '#111118',
                  border:     '1px solid #2a2a3a',
                  color:      '#e8e8f0',
                  fontFamily: 'monospace',
                  fontSize:   '0.85rem',
                  outline:    'none',
                }}
                onFocus={e => e.target.style.borderColor = '#00ff88'}
                onBlur={e  => e.target.style.borderColor = '#2a2a3a'}
              />
            </div>
          </div>

          {/* Analyze Button */}
          <button
            onClick={runAnalysis}
            disabled={loading || !file}
            style={{
              width:          '100%',
              padding:        '1rem',
              background:     loading ? '#333' : !file ? '#1a1a24' : '#00e5ff',
              color:          loading ? '#666' : !file ? '#444' : '#000',
              fontFamily:     'monospace',
              fontSize:       '0.9rem',
              fontWeight:     'bold',
              letterSpacing:  '2px',
              border:         'none',
              cursor:         loading || !file ? 'not-allowed' : 'pointer',
              clipPath:       'polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px))',
              transition:     'all 0.3s',
              boxShadow:      !loading && file ? '0 0 30px rgba(0,229,255,0.4)' : 'none'
            }}
          >
            {loading ? '⏳ ANALYZING...' : !file ? 'UPLOAD FILE FIRST' : '⚡ RUN FULL ANALYSIS'}
          </button>
        </div>

        {/* ── RIGHT: Pipeline Steps ── */}
        <div>
          <div style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#888', letterSpacing: '3px', marginBottom: '1.5rem' }}>
            PIPELINE STEPS
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {steps.map((step, i) => {
              const isDone    = progress.includes(step.id)
              const isRunning = loading && currentStep === step.id
              const isPending = !isDone && !isRunning

              return (
                <div key={step.id} style={{
                  display:    'flex',
                  alignItems: 'center',
                  gap:        '1rem',
                  padding:    '1rem',
                  border:     `1px solid ${isDone ? step.color + '44' : isRunning ? step.color + '66' : '#2a2a3a'}`,
                  background: isDone ? step.color + '08' : isRunning ? step.color + '11' : '#111118',
                  transition: 'all 0.5s'
                }}>
                  {/* Step number/status */}
                  <div style={{
                    width:          '36px',
                    height:         '36px',
                    borderRadius:   '50%',
                    display:        'flex',
                    alignItems:     'center',
                    justifyContent: 'center',
                    background:     isDone ? step.color : isRunning ? step.color + '33' : '#1a1a24',
                    color:          isDone ? '#000' : step.color,
                    fontFamily:     'monospace',
                    fontSize:       isDone ? '1rem' : '0.8rem',
                    fontWeight:     'bold',
                    flexShrink:     0,
                    border:         isRunning ? `2px solid ${step.color}` : 'none',
                    animation:      isRunning ? 'pulse 1s infinite' : 'none'
                  }}>
                    {isDone ? '✓' : step.id}
                  </div>

                  {/* Icon + Label */}
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span>{step.icon}</span>
                      <span style={{
                        fontFamily: 'monospace',
                        fontSize:   '0.8rem',
                        color:      isDone ? step.color : isRunning ? '#fff' : '#555',
                        fontWeight: isRunning ? 'bold' : 'normal'
                      }}>
                        {step.label}
                      </span>
                    </div>
                  </div>

                  {/* Status */}
                  <div style={{
                    fontFamily: 'monospace',
                    fontSize:   '0.65rem',
                    color:      isDone ? step.color : isRunning ? '#fff' : '#333'
                  }}>
                    {isDone ? 'DONE' : isRunning ? 'RUNNING...' : 'WAITING'}
                  </div>
                </div>
              )
            })}
          </div>

          {/* Info box */}
          <div style={{
            marginTop:  '1.5rem',
            padding:    '1rem',
            border:     '1px solid #2a2a3a',
            background: '#111118',
            fontFamily: 'monospace',
            fontSize:   '0.7rem',
            color:      '#555',
            lineHeight: 1.8
          }}>
            ℹ️ First run takes 2-3 mins (PINN trains)<br />
            ⚡ Subsequent runs are instant (cached)<br />
            📄 PDF report auto-generated<br />
            💾 Results saved to database
          </div>
        </div>
      </div>
    </div>
  )
}


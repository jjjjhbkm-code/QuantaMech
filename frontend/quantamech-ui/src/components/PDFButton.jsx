import { useState } from 'react'
import toast from 'react-hot-toast'

export default function PDFButton({ pdfBase64, componentName }) {
  const [downloading, setDownloading] = useState(false)
  const [downloaded,  setDownloaded]  = useState(false)

  const handleDownload = async () => {
    if (!pdfBase64) {
      toast.error('PDF not available!')
      return
    }

    setDownloading(true)
    try {
      // Convert base64 to blob
      const bytes  = atob(pdfBase64)
      const arr    = new Uint8Array(bytes.length)
      for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i)
      const blob   = new Blob([arr], { type: 'application/pdf' })
      const url    = URL.createObjectURL(blob)

      // Create download link
      const a      = document.createElement('a')
      a.href       = url
      a.download   = `QuantaMech_${componentName}_Report.pdf`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)

      setDownloaded(true)
      toast.success('✅ PDF Downloaded Successfully!')

      // Reset after 3 seconds
      setTimeout(() => setDownloaded(false), 3000)

    } catch (err) {
      toast.error('Failed to download PDF: ' + err.message)
    } finally {
      setDownloading(false)
    }
  }

  return (
    <button
      onClick={handleDownload}
      disabled={downloading || !pdfBase64}
      style={{
        display:        'flex',
        alignItems:     'center',
        gap:            '0.5rem',
        padding:        '0.8rem 1.5rem',
        background:     downloaded ? '#00ff88' :
                        downloading ? '#333' :
                        !pdfBase64 ? '#1a1a24' : '#00e5ff',
        color:          downloaded ? '#000' :
                        downloading ? '#666' :
                        !pdfBase64 ? '#444' : '#000',
        border:         'none',
        cursor:         downloading || !pdfBase64 ? 'not-allowed' : 'pointer',
        fontFamily:     'monospace',
        fontSize:       '0.8rem',
        fontWeight:     'bold',
        letterSpacing:  '1px',
        clipPath:       'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))',
        transition:     'all 0.3s',
        boxShadow:      !downloading && pdfBase64 && !downloaded
                        ? '0 0 20px rgba(0,229,255,0.3)' : 'none'
      }}
    >
      {downloading ? (
        <>
          <div style={{
            width:        16,
            height:       16,
            border:       '2px solid #66666666',
            borderTop:    '2px solid #666',
            borderRadius: '50%',
            animation:    'spin 1s linear infinite'
          }} />
          GENERATING...
        </>
      ) : downloaded ? (
        <>✅ DOWNLOADED!</>
      ) : (
        <>📄 DOWNLOAD PDF</>
      )}
      <style>{`@keyframes spin { to { transform: rotate(360deg) } }`}</style>
    </button>
  )
}
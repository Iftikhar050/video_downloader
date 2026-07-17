import { useState, useRef } from 'react'
import { Download, Clipboard, Loader2, AlertCircle } from 'lucide-react'
import { motion } from 'framer-motion'

export default function UrlInput({ onSubmit, isLoading }) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState('')
  const inputRef = useRef(null)

  const SUPPORTED_DOMAINS = [
    'youtube.com', 'youtu.be',
    'instagram.com',
    'facebook.com', 'fb.watch',
    'tiktok.com',
  ]

  function validateUrl(value) {
    if (!value.trim()) {
      return 'Please enter a video URL.'
    }
    try {
      const urlObj = new URL(value.trim())
      const isSupported = SUPPORTED_DOMAINS.some(
        (domain) => urlObj.hostname.includes(domain)
      )
      if (!isSupported) {
        return 'Please enter a valid YouTube, Instagram, Facebook, or TikTok URL.'
      }
      return ''
    } catch {
      return 'Please enter a valid URL.'
    }
  }

  async function handlePaste() {
    try {
      const text = await navigator.clipboard.readText()
      setUrl(text)
      setError('')
      inputRef.current?.focus()
    } catch {
      // Clipboard not available, do nothing
    }
  }

  function handleSubmit(e) {
    e?.preventDefault()
    const validationError = validateUrl(url)
    if (validationError) {
      setError(validationError)
      return
    }
    setError('')
    onSubmit(url.trim())
  }

  return (
    <motion.form
      onSubmit={handleSubmit}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2, duration: 0.5 }}
      className="w-full max-w-3xl mx-auto"
    >
      <div className="relative flex flex-col sm:flex-row gap-3">
        {/* Input */}
        <div className="flex-1 relative">
          <input
            ref={inputRef}
            type="url"
            value={url}
            onChange={(e) => {
              setUrl(e.target.value)
              if (error) setError('')
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleSubmit(e)
            }}
            placeholder="Paste YouTube, Instagram, Facebook or TikTok URL..."
            aria-label="Video URL input"
            aria-invalid={!!error}
            aria-describedby={error ? 'url-error' : undefined}
            className="input-field pr-12 text-base"
            disabled={isLoading}
            autoComplete="url"
          />
          <button
            type="button"
            onClick={handlePaste}
            disabled={isLoading}
            aria-label="Paste from clipboard"
            className="absolute right-3 top-1/2 -translate-y-1/2 p-2 rounded-lg text-gray-400 hover:text-primary-600 hover:bg-primary-50 dark:hover:bg-primary-900/30 dark:hover:text-primary-400 transition-colors disabled:opacity-50"
          >
            <Clipboard className="w-4 h-4" />
          </button>
        </div>

        {/* Submit button */}
        <button
          type="submit"
          disabled={isLoading || !url.trim()}
          aria-label="Download video"
          className="btn-gradient flex items-center justify-center gap-2 min-w-[140px] disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Fetching...</span>
            </>
          ) : (
            <>
              <Download className="w-4 h-4" />
              <span>Download</span>
            </>
          )}
        </button>
      </div>

      {/* Error message */}
      {error && (
        <motion.p
          id="url-error"
          initial={{ opacity: 0, y: -5 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-1.5 mt-2 text-sm text-red-500 dark:text-red-400"
          role="alert"
        >
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          {error}
        </motion.p>
      )}
    </motion.form>
  )
}

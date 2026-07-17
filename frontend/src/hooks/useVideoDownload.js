import { useState, useCallback, useRef } from 'react'
import { getVideoInfo } from '../services/api'
import toast from 'react-hot-toast'

/**
 * Hook that manages the complete video download workflow:
 * 1. Fetch video metadata
 * 2. Connect to SSE progress stream
 * 3. Trigger file download on completion
 *
 * States: idle | fetching | preview | downloading | complete | error
 */
export default function useVideoDownload() {
  const [state, setState] = useState('idle') // idle | fetching | preview | downloading | complete
  const [videoInfo, setVideoInfo] = useState(null)
  const [progress, setProgress] = useState(null)
  const [sourceUrl, setSourceUrl] = useState('')
  const abortRef = useRef(null)

  /**
   * Fetch video metadata for the given URL.
   */
  const fetchInfo = useCallback(async (url) => {
    setState('fetching')
    setVideoInfo(null)
    setProgress(null)
    setSourceUrl(url)

    try {
      const info = await getVideoInfo(url)
      setVideoInfo(info)
      setState('preview')
    } catch (err) {
      const message = err.response?.data?.detail || 'Failed to fetch video information.'
      toast.error(message)
      setState('idle')
    }
  }, [])

  /**
   * Start the download via SSE stream.
   * The backend POST /api/video/download returns a text/event-stream.
   * We use fetch() + ReadableStream to read SSE events in real time.
   */
  const startDownload = useCallback(async (quality) => {
    if (!sourceUrl) return
    setState('downloading')
    setProgress({ status: 'connecting', percent: 0, speed: '', eta: '' })

    const API_BASE = import.meta.env.VITE_API_URL || '/api'

    try {
      const response = await fetch(`${API_BASE}/video/download`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: sourceUrl, quality }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => null)
        throw new Error(errorData?.detail || `Server error: ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        let currentEvent = ''

        for (const line of lines) {
          if (line.startsWith('event: ')) {
            currentEvent = line.slice(7).trim()
          } else if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))

              if (currentEvent === 'progress') {
                setProgress(data)
              } else if (currentEvent === 'complete') {
                setProgress({ status: 'complete', percent: 100 })
                setState('complete')

                // Prompt user for download location and stream file directly
                if (data.download_url) {
                  const API_BASE = import.meta.env.VITE_API_URL || '/api'
                  let downloadUrl = data.download_url
                  if (downloadUrl.startsWith('/api') && API_BASE !== '/api') {
                    downloadUrl = API_BASE + downloadUrl.slice(4)
                  } else if (downloadUrl.startsWith('/') && !downloadUrl.startsWith('/api')) {
                    downloadUrl = API_BASE + downloadUrl
                  } else if (!downloadUrl.startsWith('http') && !downloadUrl.startsWith('/')) {
                    downloadUrl = `${API_BASE}/${downloadUrl}`
                  }

                  let savedSuccessfully = false

                  if ('showSaveFilePicker' in window) {
                    try {
                      const handle = await window.showSaveFilePicker({
                        suggestedName: data.filename || 'video.mp4',
                        types: [
                          {
                            description: 'Video/Audio File',
                            accept: {
                              'video/mp4': ['.mp4'],
                              'video/webm': ['.webm'],
                              'video/mkv': ['.mkv'],
                              'audio/mpeg': ['.mp3'],
                            },
                          },
                        ],
                      })

                      setProgress({ status: 'finalizing', percent: 100 })
                      const response = await fetch(downloadUrl)
                      if (!response.ok) throw new Error('Failed to retrieve file from server.')

                      const writable = await handle.createWritable()
                      if (response.body && typeof response.body.pipeTo === 'function') {
                        await response.body.pipeTo(writable)
                      } else {
                        const blob = await response.blob()
                        await writable.write(blob)
                        await writable.close()
                      }
                      savedSuccessfully = true
                      toast.success('Download saved successfully!')
                    } catch (err) {
                      if (err.name === 'AbortError') {
                        toast('Save cancelled', { icon: 'ℹ️' })
                        setState('complete')
                        return
                      }
                      console.warn('File System Access API failed, falling back to standard download:', err)
                    }
                  }

                  if (!savedSuccessfully) {
                    try {
                      const fileResponse = await fetch(downloadUrl)
                      const blob = await fileResponse.blob()
                      const blobUrl = URL.createObjectURL(blob)
                      const link = document.createElement('a')
                      link.href = blobUrl
                      link.download = data.filename || 'video.mp4'
                      document.body.appendChild(link)
                      link.click()
                      document.body.removeChild(link)
                      URL.revokeObjectURL(blobUrl)
                      toast.success('Download complete!')
                    } catch (dlErr) {
                      window.open(downloadUrl, '_blank')
                      toast.success('Download opened in browser!')
                    }
                  }
                }

                toast.success('Download complete!')
              } else if (currentEvent === 'error') {
                throw new Error(data.message || 'Download failed.')
              }
            } catch (parseErr) {
              // Re-throw if it's our error from the error event
              if (currentEvent === 'error' && parseErr.message !== 'Download failed.') {
                throw parseErr
              }
            }
          }
        }
      }
    } catch (err) {
      toast.error(err.message || 'Download failed. Please try again.')
      setState('preview')
      setProgress(null)
    }
  }, [sourceUrl])

  /**
   * Reset to idle state.
   */
  const reset = useCallback(() => {
    setState('idle')
    setVideoInfo(null)
    setProgress(null)
    setSourceUrl('')
    if (abortRef.current) {
      abortRef.current.abort()
      abortRef.current = null
    }
  }, [])

  return {
    state,
    videoInfo,
    progress,
    sourceUrl,
    fetchInfo,
    startDownload,
    reset,
    isFetching: state === 'fetching',
    isDownloading: state === 'downloading',
  }
}

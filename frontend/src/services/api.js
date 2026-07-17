import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || '/api'

const client = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
})

/**
 * Fetch video metadata (title, thumbnail, qualities, etc.)
 */
export async function getVideoInfo(url) {
  const { data } = await client.post('/video/info', { url })
  return data
}

/**
 * Start a video download and return the SSE EventSource URL.
 * The backend streams progress via SSE; the complete event contains a download_url.
 */
export async function startDownload(url, quality) {
  const { data } = await client.post('/video/download', { url, quality })
  return data
}

/**
 * Get the supported platforms list.
 */
export async function getSupportedPlatforms() {
  const { data } = await client.get('/supported-platforms')
  return data
}

export default client

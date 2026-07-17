import { useState } from 'react'
import { motion } from 'framer-motion'
import { Download, Clock, User, ExternalLink, Loader2 } from 'lucide-react'
import QualitySelector from './QualitySelector'

function formatDuration(seconds) {
  if (!seconds) return 'N/A'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  if (h > 0) return `${h}h ${m}m ${s}s`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

function getPlatformIcon(platform) {
  const icons = {
    youtube: '🎬',
    instagram: '📸',
    facebook: '👥',
    tiktok: '🎵',
  }
  return icons[platform] || '🎥'
}

export default function VideoPreview({ video, onDownload, isDownloading }) {
  const [selectedQuality, setSelectedQuality] = useState(() => {
    if (video?.qualities?.length > 0) {
      return video.qualities[0].value
    }
    return 'best'
  })

  if (!video) return null

  const { title, thumbnail, duration, uploader, platform, qualities } = video

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="w-full max-w-3xl mx-auto glass-card overflow-hidden"
    >
      {/* Thumbnail */}
      <div className="relative aspect-video bg-gray-100 dark:bg-slate-800 overflow-hidden">
        {thumbnail ? (
          <img
            src={thumbnail}
            alt={title}
            className="w-full h-full object-cover"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-6xl">
            {getPlatformIcon(platform)}
          </div>
        )}

        {/* Platform badge */}
        <div className="absolute top-3 left-3 px-3 py-1 rounded-lg bg-black/60 backdrop-blur text-white text-xs font-medium capitalize">
          {platform}
        </div>

        {/* Duration badge */}
        {duration && (
          <div className="absolute bottom-3 right-3 px-2 py-1 rounded-lg bg-black/70 backdrop-blur text-white text-xs font-medium flex items-center gap-1">
            <Clock className="w-3 h-3" />
            {formatDuration(duration)}
          </div>
        )}
      </div>

      {/* Info */}
      <div className="p-5 space-y-4">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white line-clamp-2 leading-snug">
            {title}
          </h3>
          {uploader && (
            <p className="flex items-center gap-1.5 mt-1.5 text-sm text-gray-500 dark:text-gray-400">
              <User className="w-3.5 h-3.5" />
              {uploader}
            </p>
          )}
        </div>

        {/* Quality selector */}
        <QualitySelector
          qualities={qualities}
          selected={selectedQuality}
          onChange={setSelectedQuality}
        />

        {/* Download button */}
        <button
          onClick={() => onDownload(selectedQuality)}
          disabled={isDownloading}
          aria-label="Start download"
          className="btn-gradient w-full flex items-center justify-center gap-2 py-4 disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {isDownloading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Downloading...</span>
            </>
          ) : (
            <>
              <Download className="w-4 h-4" />
              <span>Download Now</span>
            </>
          )}
        </button>
      </div>
    </motion.div>
  )
}

import { motion } from 'framer-motion'
import { Loader2, CheckCircle2, Wifi, Download, RefreshCw, Zap } from 'lucide-react'

const STATUS_CONFIG = {
  connecting: { label: 'Connecting...', icon: Wifi, color: 'text-blue-500' },
  extracting: { label: 'Extracting metadata...', icon: RefreshCw, color: 'text-purple-500' },
  downloading: { label: 'Downloading...', icon: Download, color: 'text-primary-500' },
  merging: { label: 'Merging audio & video...', icon: RefreshCw, color: 'text-orange-500' },
  finalizing: { label: 'Finalizing...', icon: Zap, color: 'text-green-500' },
  complete: { label: 'Download complete!', icon: CheckCircle2, color: 'text-green-500' },
}

export default function DownloadProgress({ progress }) {
  const {
    status = 'connecting',
    percent = 0,
    speed = '',
    eta = '',
  } = progress || {}

  const config = STATUS_CONFIG[status] || STATUS_CONFIG.connecting
  const Icon = config.icon
  const isComplete = status === 'complete'

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="w-full max-w-3xl mx-auto glass-card p-5 space-y-4"
      role="progressbar"
      aria-valuenow={percent}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label={`Download progress: ${percent}%`}
    >
      {/* Status row */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {isComplete ? (
            <Icon className={`w-5 h-5 ${config.color}`} />
          ) : (
            <Icon className={`w-5 h-5 ${config.color} animate-spin`} />
          )}
          <span className={`text-sm font-medium ${isComplete ? 'text-green-600 dark:text-green-400' : 'text-gray-700 dark:text-gray-300'}`}>
            {config.label}
          </span>
        </div>
        {!isComplete && (
          <span className="text-sm font-semibold text-primary-600 dark:text-primary-400">
            {percent.toFixed(1)}%
          </span>
        )}
      </div>

      {/* Progress bar */}
      <div className="w-full h-2.5 bg-gray-200 dark:bg-slate-700 rounded-full overflow-hidden">
        <motion.div
          className={`h-full rounded-full transition-colors duration-300 ${
            isComplete
              ? 'bg-green-500'
              : 'bg-gradient-to-r from-primary-500 to-purple-500'
          }`}
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 0.3 }}
        />
      </div>

      {/* Speed and ETA */}
      {!isComplete && (speed || eta) && (
        <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
          {speed && <span>Speed: {speed}</span>}
          {eta && <span>ETA: {eta}</span>}
        </div>
      )}

      {isComplete && (
        <p className="text-sm text-green-600 dark:text-green-400 text-center font-medium">
          Your file is ready!
        </p>
      )}
    </motion.div>
  )
}

import { motion } from 'framer-motion'
import { ArrowDown, Sparkles } from 'lucide-react'
import UrlInput from '../components/UrlInput'
import Loader from '../components/Loader'
import VideoPreview from '../components/VideoPreview'
import DownloadProgress from '../components/DownloadProgress'
import SupportedPlatforms from '../components/SupportedPlatforms'
import Features from '../components/Features'
import FAQ from '../components/FAQ'
import useVideoDownload from '../hooks/useVideoDownload'

export default function Home() {
  const {
    state,
    videoInfo,
    progress,
    fetchInfo,
    startDownload,
    reset,
    isFetching,
    isDownloading,
  } = useVideoDownload()

  return (
    <>
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        {/* Background gradient blobs */}
        <div className="absolute inset-0 -z-10">
          <div className="absolute top-0 left-1/4 w-96 h-96 bg-primary-400/20 dark:bg-primary-600/10 rounded-full blur-3xl animate-float" />
          <div className="absolute bottom-0 right-1/4 w-80 h-80 bg-purple-400/20 dark:bg-purple-600/10 rounded-full blur-3xl animate-float" style={{ animationDelay: '3s' }} />
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-pink-400/15 dark:bg-pink-600/10 rounded-full blur-3xl animate-float" style={{ animationDelay: '1.5s' }} />
        </div>

        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-12 text-center">
          {/* Badge */}
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="inline-flex items-center gap-1.5 px-4 py-1.5 mb-6 rounded-full bg-primary-100 dark:bg-primary-900/40 text-primary-700 dark:text-primary-300 text-sm font-medium"
          >
            <Sparkles className="w-3.5 h-3.5" />
            Free &bull; Fast &bull; No Sign-up Required
          </motion.div>

          {/* Heading */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-gray-900 dark:text-white leading-tight"
          >
            Download Videos from{' '}
            <span className="gradient-text">Anywhere</span>
          </motion.h1>

          {/* Subheading */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.15 }}
            className="mt-5 text-lg sm:text-xl text-gray-500 dark:text-gray-400 max-w-2xl mx-auto leading-relaxed"
          >
            Paste a link from YouTube, Instagram, Facebook, or TikTok and download
            in the quality you want. Lightning fast, completely free.
          </motion.p>

          {/* URL Input */}
          <div className="mt-10">
            <UrlInput onSubmit={fetchInfo} isLoading={isFetching} />
          </div>

          {/* Supported platforms row */}
          <SupportedPlatforms />

          {/* Results area */}
          <div className="mt-8 space-y-6">
            {isFetching && <Loader />}

            {state === 'preview' && videoInfo && (
              <VideoPreview
                video={videoInfo}
                onDownload={startDownload}
                isDownloading={isDownloading}
              />
            )}

            {(state === 'downloading' || state === 'complete') && progress && (
              <DownloadProgress progress={progress} />
            )}

            {state === 'complete' && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-center"
              >
                <button
                  onClick={reset}
                  className="btn-secondary inline-flex items-center gap-2"
                >
                  <ArrowDown className="w-4 h-4" />
                  Download Another Video
                </button>
              </motion.div>
            )}
          </div>
        </div>
      </section>

      {/* Features */}
      <Features />

      {/* FAQ */}
      <FAQ />
    </>
  )
}

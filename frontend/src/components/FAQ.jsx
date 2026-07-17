import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown } from 'lucide-react'

const FAQ_ITEMS = [
  {
    question: 'Which platforms are supported?',
    answer:
      'We currently support YouTube (videos and shorts), Instagram (reels, videos, and posts with video), Facebook (reels and videos), and TikTok. More platforms will be added in future updates.',
  },
  {
    question: 'Is there a limit on the number of downloads?',
    answer:
      'No, there is no limit. You can download as many videos as you want, completely free.',
  },
  {
    question: 'What quality options are available?',
    answer:
      'Quality depends on the source video. For YouTube, you can choose from resolutions up to 4K (2160p) down to 240p, plus an audio-only MP3 option. For Instagram, Facebook, and TikTok, the highest available quality is provided.',
  },
  {
    question: 'Do I need to create an account?',
    answer:
      'No account is required. Just paste the video URL and start downloading immediately.',
  },
  {
    question: 'Why is my download failing?',
    answer:
      'Downloads can fail if the video is private, deleted, region-restricted, or age-restricted. Make sure the URL is correct and the video is publicly accessible.',
  },
  {
    question: 'Is it safe to use?',
    answer:
      'Yes. We do not store any personal data or downloaded files. All processing happens on our servers and files are automatically cleaned up after you download them.',
  },
]

function FaqItem({ question, answer }) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <div className="glass-card overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        className="w-full flex items-center justify-between p-5 text-left hover:bg-gray-50/50 dark:hover:bg-slate-800/50 transition-colors"
      >
        <span className="text-sm md:text-base font-medium text-gray-900 dark:text-white pr-4">
          {question}
        </span>
        <ChevronDown
          className={`w-5 h-5 text-gray-400 flex-shrink-0 transition-transform duration-200 ${
            isOpen ? 'rotate-180' : ''
          }`}
        />
      </button>
      <AnimatePresence initial={false}>
        {isOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <p className="px-5 pb-5 text-sm text-gray-500 dark:text-gray-400 leading-relaxed">
              {answer}
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export default function FAQ() {
  return (
    <section id="faq" className="py-20 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-center mb-12"
        >
          <h2 className="section-heading">Frequently Asked Questions</h2>
          <p className="section-subheading">
            Everything you need to know about using VideoDown.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="space-y-3"
        >
          {FAQ_ITEMS.map((item) => (
            <FaqItem key={item.question} {...item} />
          ))}
        </motion.div>
      </div>
    </section>
  )
}

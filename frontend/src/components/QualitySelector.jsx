import { ChevronDown } from 'lucide-react'

export default function QualitySelector({ qualities, selected, onChange }) {
  if (!qualities || qualities.length === 0) return null

  return (
    <div className="relative">
      <label
        htmlFor="quality-select"
        className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-1.5"
      >
        Download Quality
      </label>
      <div className="relative">
        <select
          id="quality-select"
          value={selected}
          onChange={(e) => onChange(e.target.value)}
          aria-label="Select download quality"
          className="w-full appearance-none bg-white dark:bg-slate-800 border border-gray-200 dark:border-slate-700 rounded-xl px-4 py-3 pr-10 text-sm font-medium text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-primary-500/50 focus:border-primary-500 transition-all cursor-pointer"
        >
          {qualities.map((q) => (
            <option key={q.value} value={q.value}>
              {q.label}
            </option>
          ))}
        </select>
        <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
      </div>
    </div>
  )
}

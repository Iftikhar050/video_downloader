export default function Loader() {
  return (
    <div className="w-full max-w-3xl mx-auto glass-card p-6 space-y-4" role="status" aria-label="Loading video information">
      {/* Thumbnail skeleton */}
      <div className="skeleton w-full h-48 rounded-xl" />

      {/* Title skeleton */}
      <div className="space-y-2">
        <div className="skeleton h-5 w-3/4 rounded" />
        <div className="skeleton h-4 w-1/2 rounded" />
      </div>

      {/* Quality options skeleton */}
      <div className="flex gap-3 pt-2">
        <div className="skeleton h-10 w-24 rounded-xl" />
        <div className="skeleton h-10 w-24 rounded-xl" />
        <div className="skeleton h-10 w-24 rounded-xl" />
      </div>

      {/* Button skeleton */}
      <div className="skeleton h-12 w-full rounded-xl" />

      <p className="text-center text-sm text-gray-400 dark:text-gray-500">
        Extracting video information...
      </p>
    </div>
  )
}

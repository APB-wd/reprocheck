const ROWS = [0, 1, 2, 3, 4]

export default function ReportSkeleton() {
  return (
    <div aria-hidden="true" className="mt-4 space-y-4">
      <section className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-6">
        <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:gap-10">
          <div className="h-36 w-36 animate-pulse rounded-full bg-canvas" />
          <div className="flex-1 space-y-3">
            <div className="h-5 w-24 animate-pulse rounded-control bg-canvas" />
            <div className="grid grid-cols-2 gap-3">
              {ROWS.slice(0, 4).map((row) => (
                <div key={row} className="h-10 animate-pulse rounded-control bg-canvas" />
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="overflow-hidden rounded-card border border-line bg-surface shadow-soft">
        <div className="border-b border-line px-4 py-3">
          <div className="h-5 w-24 animate-pulse rounded-control bg-canvas" />
        </div>
        <div className="divide-y divide-line">
          {ROWS.map((row) => (
            <div key={row} className="flex items-center gap-3 px-4 py-3">
              <div className="h-4 flex-1 animate-pulse rounded-control bg-canvas" />
              <div className="h-5 w-16 animate-pulse rounded-full bg-canvas" />
              <div className="h-4 w-16 animate-pulse rounded-control bg-canvas" />
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

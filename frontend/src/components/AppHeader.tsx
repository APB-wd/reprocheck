import { Activity } from 'lucide-react'
import { NavLink } from 'react-router-dom'

const NAV_ITEMS = [
  { to: '/', label: '首页' },
  { to: '/new', label: '新建审计' },
  { to: '/report', label: '报告' },
  { to: '/history', label: '历史' },
] as const

export default function AppHeader() {
  return (
    <header className="sticky top-0 z-10 border-b border-line bg-surface">
      <div className="mx-auto flex max-w-page items-center justify-between gap-3 px-4 py-3 sm:gap-6 sm:px-6">
        <NavLink to="/" className="flex shrink-0 items-center gap-2">
          <span className="flex h-9 w-9 items-center justify-center rounded-control bg-primary-soft text-primary">
            <Activity size={18} />
          </span>
          <span className="text-body font-semibold text-ink sm:text-section">ReproCheck</span>
        </NavLink>

        <nav aria-label="主导航" className="min-w-0 overflow-x-auto">
          <ul className="flex items-center gap-1 whitespace-nowrap">
            {NAV_ITEMS.map((item) => (
              <li key={item.to}>
                <NavLink
                  to={item.to}
                  end={item.to === '/'}
                  className={({ isActive }) =>
                    `inline-flex h-11 items-center rounded-control px-2 text-caption transition sm:h-9 sm:px-3 sm:text-body ${
                      isActive
                        ? 'bg-primary-soft font-medium text-primary'
                        : 'text-ink-muted hover:text-ink'
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  )
}

import { useLocation } from 'react-router-dom'

const titles: Record<string, string> = {
  '/dashboard': 'Portfolio Dashboard',
  '/holdings': 'Analysis & Reporting',
  '/transactions': 'Transaction History',
  '/ownership': 'Ownership Explorer',
  '/imports': 'Data Import Center',
  '/audit': 'Audit Trail',
  '/integrations': 'Integrations',
  '/ai': 'AI Assistant',
}

export default function Header() {
  const { pathname } = useLocation()
  const title = titles[pathname] || 'Dashboard'

  return (
    <header className="h-12 bg-adp-header border-b border-adp-border flex items-center justify-between px-6">
      <div className="flex items-center gap-6">
        <h2 className="text-sm font-semibold text-adp-text m-0">{title}</h2>
      </div>
      <div className="flex items-center gap-4 text-xs text-adp-text-secondary">
        <span>As of: Mar 31, 2025</span>
        <div className="w-7 h-7 rounded-full bg-adp-accent text-white flex items-center justify-center text-[11px] font-semibold">
          JT
        </div>
      </div>
    </header>
  )
}

import { NavLink } from 'react-router-dom'
import { LayoutDashboard, PieChart, ArrowLeftRight, GitBranch, Upload, ClipboardList, Link2, Sparkles } from 'lucide-react'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/holdings', label: 'Analysis', icon: PieChart },
  { to: '/transactions', label: 'Transactions', icon: ArrowLeftRight },
  { to: '/ownership', label: 'Ownership', icon: GitBranch },
  { to: '/imports', label: 'Import Center', icon: Upload },
  { to: '/audit', label: 'Audit Trail', icon: ClipboardList },
  { to: '/integrations', label: 'Integrations', icon: Link2 },
  { to: '/ai', label: 'AI Assistant', icon: Sparkles },
]

export default function Sidebar() {
  return (
    <aside className="w-56 bg-adp-sidebar flex flex-col shrink-0">
      <div className="px-5 py-4 border-b border-white/10">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded bg-white/10 flex items-center justify-center">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
          </div>
          <span className="text-white font-semibold text-sm tracking-wide">WealthGraph</span>
        </div>
      </div>
      <nav className="flex-1 py-2 px-2">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2 text-[13px] rounded-md transition-colors mb-0.5 ${
                isActive
                  ? 'bg-adp-sidebar-active text-white'
                  : 'text-white/60 hover:text-white/90 hover:bg-adp-sidebar-hover'
              }`
            }
          >
            <Icon size={16} strokeWidth={1.8} />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-4 py-3 border-t border-white/10 text-[12px]">
        <p className="text-white/80">Jacob Taurel</p>
        <p className="text-white/40">Advisor</p>
      </div>
    </aside>
  )
}

import { CheckCircle, Clock, AlertCircle, RefreshCw } from 'lucide-react'

const integrations = [
  { name: 'Schwab Advisor Services', type: 'Custodian Feed', status: 'connected', lastSync: '2025-03-31 06:15 AM',
    protocol: 'SFTP / CSV', accounts: 4,
    description: 'Automated daily position and transaction feed via SFTP. Files parsed through the import pipeline with full validation.' },
  { name: 'Fidelity Institutional', type: 'Custodian Feed', status: 'connected', lastSync: '2025-03-31 06:20 AM',
    protocol: 'SFTP / CSV', accounts: 1, description: 'Daily holdings and transaction sync for IRA accounts.' },
  { name: 'Pershing / BNY Mellon', type: 'Custodian Feed', status: 'connected', lastSync: '2025-03-31 07:00 AM',
    protocol: 'API / JSON', accounts: 1,
    description: 'REST API integration with OAuth2 authentication. Pulls positions, transactions, and corporate actions.' },
  { name: 'Itau Private Bank', type: 'International Custodian', status: 'connected', lastSync: '2025-03-28 09:30 AM',
    protocol: 'Manual / CSV', accounts: 1,
    description: 'Weekly manual upload for Brazilian securities denominated in BRL. FX rates sourced from Bloomberg.' },
  { name: 'Wealthbox CRM', type: 'CRM Integration', status: 'connected', lastSync: '2025-03-31 08:00 AM',
    protocol: 'OAuth / REST API', accounts: null,
    description: 'Bi-directional sync of client contact data and relationship mapping. Uses OAuth-based data sharing.' },
  { name: 'eMoney Advisor', type: 'Planning Tool', status: 'pending', lastSync: null,
    protocol: 'OAuth / Query API', accounts: null,
    description: 'Financial planning integration. Will consume portfolio data via the Query API endpoint to power plan projections.' },
  { name: 'Bloomberg Market Data', type: 'Market Data', status: 'connected', lastSync: '2025-03-31 04:00 PM',
    protocol: 'API', accounts: null,
    description: 'Real-time and end-of-day pricing for public securities and FX rates. Powers the portfolio valuation engine.' },
  { name: 'Black Diamond Reporting', type: 'Reporting', status: 'disconnected', lastSync: '2025-02-15 10:00 AM',
    protocol: 'API', accounts: null,
    description: 'Performance reporting integration. Currently migrating to in-house TWR calculation engine.' },
]

const STATUS = {
  connected: { icon: CheckCircle, color: 'text-gain', bg: 'bg-green-50', border: 'border-green-200', label: 'Connected' },
  pending: { icon: Clock, color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200', label: 'Pending Setup' },
  disconnected: { icon: AlertCircle, color: 'text-gray-400', bg: 'bg-gray-50', border: 'border-gray-200', label: 'Disconnected' },
}

export default function Integrations() {
  const connected = integrations.filter(i => i.status === 'connected').length

  return (
    <div className="space-y-5 max-w-5xl">
      <p className="text-[13px] text-adp-text-secondary">
        {connected} of {integrations.length} integrations active &middot; Data flows managed via OAuth and SFTP
      </p>

      <div className="space-y-2.5">
        {integrations.map((integration) => {
          const s = STATUS[integration.status as keyof typeof STATUS]
          const Icon = s.icon
          return (
            <div key={integration.name} className="bg-adp-surface rounded-lg border border-adp-border p-4 hover:shadow-sm transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2.5 mb-1.5">
                    <h3 className="text-[13px] font-semibold text-adp-text m-0">{integration.name}</h3>
                    <span className={`flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded border font-medium ${s.bg} ${s.color} ${s.border}`}>
                      <Icon size={10} /> {s.label}
                    </span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-adp-bg text-adp-text-secondary border border-adp-border-light">
                      {integration.type}
                    </span>
                  </div>
                  <p className="text-[12px] text-adp-text-secondary leading-relaxed max-w-2xl">{integration.description}</p>
                </div>
                <div className="text-right ml-6 shrink-0">
                  <p className="text-[11px] text-adp-text-muted font-mono">{integration.protocol}</p>
                  {integration.lastSync && (
                    <p className="text-[11px] text-adp-text-muted mt-0.5 flex items-center gap-1 justify-end">
                      <RefreshCw size={9} /> {integration.lastSync}
                    </p>
                  )}
                  {integration.accounts && (
                    <p className="text-[11px] text-adp-text-muted mt-0.5">{integration.accounts} account{integration.accounts > 1 ? 's' : ''}</p>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>

      <div className="bg-adp-surface rounded-lg border border-adp-border p-4">
        <h3 className="text-[12px] font-semibold text-adp-text-secondary uppercase tracking-wider m-0 mb-2">Query API for Partners</h3>
        <p className="text-[12px] text-adp-text-secondary leading-relaxed">
          Third-party tools connect via our REST Query API using OAuth 2.0 authentication.
          Partners log in with their WealthGraph credentials and receive scoped read access to portfolio data — no API keys needed.
        </p>
        <div className="mt-2 flex gap-2">
          <code className="text-[11px] px-2 py-1 rounded bg-adp-bg text-adp-accent border border-adp-border-light">GET /api/v1/portfolio/summary/:id</code>
          <code className="text-[11px] px-2 py-1 rounded bg-adp-bg text-adp-accent border border-adp-border-light">GET /api/v1/holdings/by-entity/:id</code>
        </div>
      </div>
    </div>
  )
}

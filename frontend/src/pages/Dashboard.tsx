import { TrendingUp, TrendingDown } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, Tooltip, Legend, CartesianGrid } from 'recharts'
import { useHousehold, usePortfolioSummary, useTransactionsByEntity } from '../hooks/usePortfolio'
import AssetAllocationChart from '../components/charts/AssetAllocationChart'
import CurrencyExposureChart from '../components/charts/CurrencyExposureChart'
import CustodianBreakdownChart from '../components/charts/PerformanceChart'
import HoldingsTable from '../components/tables/HoldingsTable'
import TransactionsTable from '../components/tables/TransactionsTable'

function generatePerformanceData() {
  const months = ['Oct 24', 'Nov 24', 'Dec 24', 'Jan 25', 'Feb 25', 'Mar 25']
  const portfolioStart = 3200000
  return months.map((month, i) => {
    const progress = i / (months.length - 1)
    const portfolioValue = portfolioStart * (1 + 0.178 * progress + (Math.sin(i * 0.8) * 0.02))
    const sp500 = 100 * (1 + 0.12 * progress + (Math.sin(i * 0.6) * 0.015))
    const russell = 100 * (1 + 0.08 * progress + (Math.sin(i * 1.1) * 0.02))
    return {
      month,
      portfolio: Math.round(portfolioValue),
      'S&P 500 (indexed)': Math.round(sp500 * portfolioStart / 100),
      'Russell 2000 (indexed)': Math.round(russell * portfolioStart / 100),
    }
  })
}

const perfData = generatePerformanceData()

function getGreeting() {
  const hour = new Date().getHours()
  if (hour < 12) return 'Good morning'
  if (hour < 17) return 'Good afternoon'
  return 'Good evening'
}

export default function Dashboard() {
  const { data: household, isLoading: hLoading } = useHousehold()
  const entityId = household?.id
  const { data: portfolio, isLoading: pLoading } = usePortfolioSummary(entityId)
  const { data: txnData } = useTransactionsByEntity(entityId)

  if (hLoading || pLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-adp-text-muted">Loading portfolio data...</div>
      </div>
    )
  }

  if (!portfolio) return <div className="text-adp-text-secondary">No portfolio data available</div>

  const p = portfolio
  const gainPositive = p.total_unrealized_gain_loss >= 0
  const recentTxns = txnData?.data?.slice(0, 8) || []

  return (
    <div className="space-y-5 max-w-7xl">
      {/* Greeting + Hero Numbers — Addepar client portal style */}
      <div className="bg-adp-surface rounded-lg border border-adp-border p-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-adp-text-secondary text-sm">{getGreeting()}, Jacob.</p>
            <h2 className="text-xl font-semibold text-adp-text mt-0.5 mb-0">{p.entity_name}</h2>
          </div>
          <div className="text-right text-xs text-adp-text-muted">
            As of {p.as_of_date}
          </div>
        </div>

        <div className="grid grid-cols-4 gap-8 mt-5 pt-5 border-t border-adp-border-light">
          <div>
            <p className="text-[11px] text-adp-text-muted uppercase tracking-wider mb-1">Current Value</p>
            <p className="text-3xl font-bold text-adp-text tracking-tight">
              ${(p.total_market_value / 1_000_000).toFixed(2)}<span className="text-lg text-adp-text-secondary ml-0.5">M</span>
            </p>
          </div>
          <div>
            <p className="text-[11px] text-adp-text-muted uppercase tracking-wider mb-1">Rate of Return (TWR)</p>
            <p className={`text-3xl font-bold tracking-tight flex items-center gap-2 ${gainPositive ? 'text-gain' : 'text-loss'}`}>
              {gainPositive ? '+' : ''}{p.return_percentage}%
              {gainPositive ? <TrendingUp size={20} /> : <TrendingDown size={20} />}
            </p>
          </div>
          <div>
            <p className="text-[11px] text-adp-text-muted uppercase tracking-wider mb-1">Unrealized Gain/Loss</p>
            <p className={`text-xl font-semibold ${gainPositive ? 'text-gain' : 'text-loss'}`}>
              {gainPositive ? '+' : '-'}${(Math.abs(p.total_unrealized_gain_loss) / 1000).toFixed(0)}K
            </p>
          </div>
          <div>
            <p className="text-[11px] text-adp-text-muted uppercase tracking-wider mb-1">Positions</p>
            <p className="text-xl font-semibold text-adp-text">{p.all_holdings_count}</p>
            <p className="text-[11px] text-adp-text-muted mt-0.5">{p.currency_exposure.length} currencies &middot; {p.custodian_breakdown.length} custodians</p>
          </div>
        </div>
      </div>

      {/* Performance Chart */}
      <div className="bg-adp-surface rounded-lg border border-adp-border p-5">
        <div className="flex items-center justify-between mb-1">
          <h3 className="text-xs font-semibold text-adp-text-secondary uppercase tracking-wider m-0">Change in Value</h3>
          <span className="text-[11px] text-adp-text-muted">6 Month View</span>
        </div>
        <div className="h-60">
          <ResponsiveContainer>
            <LineChart data={perfData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eef0f4" vertical={false} />
              <XAxis dataKey="month" tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis
                tick={{ fill: '#9ca3af', fontSize: 11 }}
                axisLine={false}
                tickLine={false}
                tickFormatter={(v: number) => `$${(v / 1_000_000).toFixed(1)}M`}
                domain={['dataMin - 100000', 'dataMax + 100000']}
              />
              <Tooltip
                contentStyle={{ background: '#fff', border: '1px solid #e1e5eb', borderRadius: '6px', fontSize: '12px', color: '#2c3039', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }}
                formatter={(value: number, name: string) => [`$${value.toLocaleString()}`, name]}
              />
              <Legend wrapperStyle={{ fontSize: '11px', color: '#6b7280' }} iconType="line" />
              <Line type="monotone" dataKey="portfolio" stroke="#1a6bca" strokeWidth={2} dot={false} name="Adjusted TWR (Portfolio)" />
              <Line type="monotone" dataKey="S&P 500 (indexed)" stroke="#9ca3af" strokeWidth={1.5} dot={false} strokeDasharray="6 3" />
              <Line type="monotone" dataKey="Russell 2000 (indexed)" stroke="#d1d5db" strokeWidth={1.5} dot={false} strokeDasharray="3 3" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-3 gap-4">
        <AssetAllocationChart data={p.asset_allocation} />
        <CurrencyExposureChart data={p.currency_exposure} />
        <CustodianBreakdownChart data={p.custodian_breakdown} />
      </div>

      {/* Bottom section */}
      <div className="grid grid-cols-5 gap-4">
        <div className="col-span-3 bg-adp-surface rounded-lg border border-adp-border">
          <div className="px-5 py-3 border-b border-adp-border flex items-center justify-between">
            <h3 className="text-xs font-semibold text-adp-text-secondary uppercase tracking-wider m-0">Top Holdings</h3>
            <span className="text-[11px] text-adp-text-muted">{p.top_holdings.length} of {p.all_holdings_count}</span>
          </div>
          <HoldingsTable holdings={p.top_holdings} compact />
        </div>
        <div className="col-span-2 bg-adp-surface rounded-lg border border-adp-border">
          <div className="px-5 py-3 border-b border-adp-border">
            <h3 className="text-xs font-semibold text-adp-text-secondary uppercase tracking-wider m-0">Recent Transactions</h3>
          </div>
          <TransactionsTable transactions={recentTxns} compact />
        </div>
      </div>
    </div>
  )
}

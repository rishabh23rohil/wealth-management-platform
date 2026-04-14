interface Holding {
  ticker: string | null
  security_name: string
  asset_class: string
  units: number
  market_value: number
  cost_basis: number
  unrealized_gain_loss: number
  currency: string
  account_name?: string
  custodian?: string
  weight_in_account?: number
}

interface Props {
  holdings: Holding[]
  compact?: boolean
  totalPortfolioValue?: number
}

function fmt(n: number) {
  return '$' + Math.abs(n).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}

export default function HoldingsTable({ holdings, compact, totalPortfolioValue }: Props) {
  const total = totalPortfolioValue || holdings.reduce((s, h) => s + h.market_value, 0)

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-[13px]">
        <thead>
          <tr className="text-left text-[11px] text-adp-text-muted uppercase tracking-wider border-b border-adp-border">
            <th className="py-2 px-3 font-medium">Ticker</th>
            <th className="py-2 px-3 font-medium">Security</th>
            {!compact && <th className="py-2 px-3 font-medium">Account</th>}
            <th className="py-2 px-3 font-medium">Class</th>
            <th className="py-2 px-3 font-medium text-right">Shares</th>
            <th className="py-2 px-3 font-medium text-right">Market Value</th>
            <th className="py-2 px-3 font-medium text-right">% of Portfolio</th>
            {!compact && <th className="py-2 px-3 font-medium text-right">Cost Basis</th>}
            <th className="py-2 px-3 font-medium text-right">Gain/Loss</th>
            {!compact && <th className="py-2 px-3 font-medium text-right">TWR</th>}
          </tr>
        </thead>
        <tbody>
          {holdings.map((h, i) => {
            const weight = total > 0 ? (h.market_value / total) * 100 : 0
            const twr = h.cost_basis > 0 ? ((h.market_value - h.cost_basis) / h.cost_basis) * 100 : 0
            return (
              <tr key={i} className="border-b border-adp-border-light hover:bg-adp-bg/50 transition-colors">
                <td className="py-2 px-3 font-mono text-adp-accent font-medium text-[12px]">{h.ticker || '—'}</td>
                <td className="py-2 px-3 text-adp-text">{h.security_name}</td>
                {!compact && <td className="py-2 px-3 text-adp-text-secondary text-[12px]">{h.account_name || h.custodian}</td>}
                <td className="py-2 px-3">
                  <span className="text-[11px] px-1.5 py-0.5 rounded bg-adp-bg text-adp-text-secondary border border-adp-border-light">{h.asset_class}</span>
                </td>
                <td className="py-2 px-3 text-right text-adp-text-secondary tabular-nums">{h.units.toLocaleString()}</td>
                <td className="py-2 px-3 text-right text-adp-text font-medium tabular-nums">{fmt(h.market_value)}</td>
                <td className="py-2 px-3 text-right text-adp-text-secondary tabular-nums">{weight.toFixed(1)}%</td>
                {!compact && <td className="py-2 px-3 text-right text-adp-text-secondary tabular-nums">{fmt(h.cost_basis)}</td>}
                <td className={`py-2 px-3 text-right font-medium tabular-nums ${h.unrealized_gain_loss >= 0 ? 'text-gain' : 'text-loss'}`}>
                  {h.unrealized_gain_loss >= 0 ? '+' : '-'}{fmt(h.unrealized_gain_loss)}
                </td>
                {!compact && (
                  <td className={`py-2 px-3 text-right text-[12px] tabular-nums ${twr >= 0 ? 'text-gain' : 'text-loss'}`}>
                    {twr >= 0 ? '+' : ''}{twr.toFixed(1)}%
                  </td>
                )}
              </tr>
            )
          })}
        </tbody>
        {holdings.length > 0 && (
          <tfoot>
            <tr className="border-t-2 border-adp-border bg-adp-bg/30">
              <td className="py-2.5 px-3 font-semibold text-adp-text" colSpan={compact ? 2 : 3}>Total</td>
              <td className="py-2.5 px-3"></td>
              <td className="py-2.5 px-3 text-right text-adp-text-secondary tabular-nums">{holdings.reduce((s, h) => s + h.units, 0).toLocaleString()}</td>
              <td className="py-2.5 px-3 text-right text-adp-text font-bold tabular-nums">
                {fmt(holdings.reduce((s, h) => s + h.market_value, 0))}
              </td>
              <td className="py-2.5 px-3 text-right text-adp-text font-medium tabular-nums">100.0%</td>
              {!compact && (
                <td className="py-2.5 px-3 text-right text-adp-text-secondary tabular-nums">
                  {fmt(holdings.reduce((s, h) => s + h.cost_basis, 0))}
                </td>
              )}
              <td className={`py-2.5 px-3 text-right font-bold tabular-nums ${
                holdings.reduce((s, h) => s + h.unrealized_gain_loss, 0) >= 0 ? 'text-gain' : 'text-loss'
              }`}>
                {holdings.reduce((s, h) => s + h.unrealized_gain_loss, 0) >= 0 ? '+' : '-'}
                {fmt(holdings.reduce((s, h) => s + h.unrealized_gain_loss, 0))}
              </td>
              {!compact && <td className="py-2.5 px-3"></td>}
            </tr>
          </tfoot>
        )}
      </table>
    </div>
  )
}

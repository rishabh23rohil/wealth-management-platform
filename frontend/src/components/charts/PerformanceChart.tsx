const COLORS = ['#4f7cac', '#e8a838', '#5bb572', '#9b6ec5', '#e07b53', '#6cb4d8']

interface Props {
  data: { name: string; market_value: number; weight: number }[]
}

export default function CustodianBreakdownChart({ data }: Props) {
  const maxValue = Math.max(...data.map(d => d.market_value))

  return (
    <div className="bg-adp-surface rounded-lg border border-adp-border p-5">
      <h3 className="text-xs font-semibold text-adp-text-secondary uppercase tracking-wider mb-3 m-0">Custodian Breakdown</h3>
      <div className="space-y-3">
        {data.map((item, i) => {
          const barPct = maxValue > 0 ? (item.market_value / maxValue) * 100 : 0
          return (
            <div key={item.name}>
              <div className="flex items-center justify-between text-[11px] mb-1">
                <span className="text-adp-text font-medium">{item.name}</span>
                <span className="text-adp-text-secondary tabular-nums">{item.weight}%</span>
              </div>
              <div className="w-full h-4 bg-adp-bg rounded overflow-hidden border border-adp-border-light">
                <div
                  className="h-full rounded"
                  style={{ width: `${Math.max(barPct, 3)}%`, background: COLORS[i % COLORS.length] }}
                />
              </div>
              <div className="text-[10px] text-adp-text-muted mt-0.5 tabular-nums">
                ${item.market_value.toLocaleString(undefined, { maximumFractionDigits: 0 })}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

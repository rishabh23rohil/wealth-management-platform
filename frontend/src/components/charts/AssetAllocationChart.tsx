import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts'

const COLORS = ['#4f7cac', '#e8a838', '#5bb572', '#9b6ec5', '#e07b53', '#6cb4d8', '#d4726a']

const LABEL_MAP: Record<string, string> = {
  'REAL_ESTATE': 'Real Estate',
  'EQUITY': 'Equity',
  'PRIVATE_EQUITY': 'Private Eq.',
  'CASH': 'Cash',
  'FIXED_INCOME': 'Fixed Income',
  'ALTERNATIVE': 'Alternative',
  'OTHER': 'Other',
}

interface Props {
  data: { name: string; market_value: number; weight: number }[]
}

export default function AssetAllocationChart({ data }: Props) {
  const cleaned = data.map(d => ({ ...d, label: LABEL_MAP[d.name] || d.name }))

  return (
    <div className="bg-adp-surface rounded-lg border border-adp-border p-5">
      <h3 className="text-xs font-semibold text-adp-text-secondary uppercase tracking-wider mb-3 m-0">Asset Allocation</h3>
      <div className="flex items-center gap-4">
        <div className="w-32 h-32 shrink-0">
          <ResponsiveContainer>
            <PieChart>
              <Pie
                data={cleaned}
                dataKey="market_value"
                nameKey="label"
                cx="50%"
                cy="50%"
                innerRadius={30}
                outerRadius={55}
                strokeWidth={2}
                stroke="#ffffff"
                startAngle={90}
                endAngle={-270}
                paddingAngle={1}
              >
                {cleaned.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: '#fff', border: '1px solid #e1e5eb', borderRadius: '6px', fontSize: '11px', color: '#2c3039', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }}
                formatter={(value: number) => ['$' + value.toLocaleString(), '']}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="flex-1 min-w-0">
          {cleaned.map((item, i) => (
            <div key={item.name} className="flex items-center gap-1.5 py-[3px] text-[11px]">
              <div className="w-2 h-2 rounded-sm shrink-0" style={{ background: COLORS[i % COLORS.length] }} />
              <span className="text-adp-text truncate">{item.label}</span>
              <span className="text-adp-text-muted ml-auto shrink-0 tabular-nums">{item.weight}%</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

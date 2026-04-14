interface Transaction {
  id: string
  account_name: string | null
  investment_ticker: string | null
  transaction_type: string
  trade_date: string
  units: number | null
  amount: number
  currency: string
  description: string | null
}

interface Props {
  transactions: Transaction[]
  compact?: boolean
}

const TYPE_COLORS: Record<string, string> = {
  buy: 'bg-blue-50 text-blue-700 border-blue-200',
  sell: 'bg-orange-50 text-orange-700 border-orange-200',
  dividend: 'bg-green-50 text-green-700 border-green-200',
  contribution: 'bg-purple-50 text-purple-700 border-purple-200',
  distribution: 'bg-red-50 text-red-700 border-red-200',
  fee: 'bg-gray-50 text-gray-600 border-gray-200',
}

export default function TransactionsTable({ transactions, compact }: Props) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-[13px]">
        <thead>
          <tr className="text-left text-[11px] text-adp-text-muted uppercase tracking-wider border-b border-adp-border">
            <th className="py-2 px-3 font-medium">Date</th>
            {!compact && <th className="py-2 px-3 font-medium">Account</th>}
            <th className="py-2 px-3 font-medium">Type</th>
            <th className="py-2 px-3 font-medium">Ticker</th>
            {!compact && <th className="py-2 px-3 font-medium text-right">Shares</th>}
            <th className="py-2 px-3 font-medium text-right">Amount</th>
            {!compact && <th className="py-2 px-3 font-medium">Description</th>}
          </tr>
        </thead>
        <tbody>
          {transactions.map((t) => (
            <tr key={t.id} className="border-b border-adp-border-light hover:bg-adp-bg/50 transition-colors">
              <td className="py-2 px-3 text-adp-text-secondary tabular-nums text-[12px]">{t.trade_date}</td>
              {!compact && <td className="py-2 px-3 text-adp-text-secondary text-[12px]">{t.account_name}</td>}
              <td className="py-2 px-3">
                <span className={`text-[11px] px-1.5 py-0.5 rounded border capitalize ${TYPE_COLORS[t.transaction_type] || 'bg-gray-50 text-gray-600 border-gray-200'}`}>
                  {t.transaction_type}
                </span>
              </td>
              <td className="py-2 px-3 font-mono text-adp-accent text-[12px]">{t.investment_ticker || '—'}</td>
              {!compact && <td className="py-2 px-3 text-right text-adp-text-secondary tabular-nums">{t.units?.toLocaleString() || '—'}</td>}
              <td className="py-2 px-3 text-right text-adp-text font-medium tabular-nums">
                ${Math.abs(t.amount).toLocaleString(undefined, { minimumFractionDigits: 2 })}
              </td>
              {!compact && <td className="py-2 px-3 text-adp-text-muted text-[12px] truncate max-w-48">{t.description}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

import { useState } from 'react'
import { useHousehold, useTransactionsByEntity } from '../hooks/usePortfolio'
import TransactionsTable from '../components/tables/TransactionsTable'

export default function Transactions() {
  const { data: household } = useHousehold()
  const { data, isLoading } = useTransactionsByEntity(household?.id)
  const [typeFilter, setTypeFilter] = useState('')

  const transactions = data?.data || []
  const filtered = typeFilter ? transactions.filter((t: any) => t.transaction_type === typeFilter) : transactions
  const types = [...new Set(transactions.map((t: any) => t.transaction_type))].sort()

  return (
    <div className="space-y-4 max-w-7xl">
      <p className="text-[13px] text-adp-text-secondary">{filtered.length} transactions</p>

      <div className="flex gap-2">
        <select value={typeFilter} onChange={e => setTypeFilter(e.target.value)}
          className="bg-adp-surface border border-adp-border rounded px-2.5 py-1.5 text-[12px] text-adp-text">
          <option value="">All Types</option>
          {types.map(t => <option key={t as string} value={t as string}>{t as string}</option>)}
        </select>
        {typeFilter && (
          <button onClick={() => setTypeFilter('')} className="text-[12px] text-adp-accent hover:underline">Clear</button>
        )}
      </div>

      <div className="bg-adp-surface rounded-lg border border-adp-border">
        {isLoading ? (
          <div className="p-8 text-center text-adp-text-muted">Loading transactions...</div>
        ) : (
          <TransactionsTable transactions={filtered} />
        )}
      </div>
    </div>
  )
}

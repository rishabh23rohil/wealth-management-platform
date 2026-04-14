import { useState } from 'react'
import { useAuditTrail } from '../hooks/usePortfolio'

export default function AuditTrail() {
  const [filters, setFilters] = useState<Record<string, string>>({})
  const { data, isLoading } = useAuditTrail(filters)
  const entries = data?.data || []

  const ACTION_COLORS: Record<string, string> = {
    CREATE: 'bg-green-50 text-green-700 border-green-200',
    UPDATE: 'bg-blue-50 text-blue-700 border-blue-200',
    DELETE: 'bg-red-50 text-red-700 border-red-200',
  }
  const SOURCE_COLORS: Record<string, string> = {
    import: 'bg-purple-50 text-purple-700 border-purple-200',
    api: 'bg-blue-50 text-blue-700 border-blue-200',
    manual: 'bg-orange-50 text-orange-700 border-orange-200',
    system: 'bg-gray-50 text-gray-600 border-gray-200',
  }

  return (
    <div className="space-y-4 max-w-7xl">
      <p className="text-[13px] text-adp-text-secondary">Complete history of all data changes</p>

      <div className="flex gap-2">
        <select value={filters.action || ''} onChange={e => setFilters(f => e.target.value ? { ...f, action: e.target.value } : (({ action, ...rest }) => rest)(f))}
          className="bg-adp-surface border border-adp-border rounded px-2.5 py-1.5 text-[12px] text-adp-text">
          <option value="">All Actions</option>
          <option value="CREATE">Create</option><option value="UPDATE">Update</option><option value="DELETE">Delete</option>
        </select>
        <select value={filters.change_source || ''} onChange={e => setFilters(f => e.target.value ? { ...f, change_source: e.target.value } : (({ change_source, ...rest }) => rest)(f))}
          className="bg-adp-surface border border-adp-border rounded px-2.5 py-1.5 text-[12px] text-adp-text">
          <option value="">All Sources</option>
          <option value="import">Import</option><option value="api">API</option><option value="manual">Manual</option>
        </select>
      </div>

      <div className="bg-adp-surface rounded-lg border border-adp-border">
        {isLoading ? (
          <div className="p-8 text-center text-adp-text-muted">Loading audit trail...</div>
        ) : (
          <table className="w-full text-[13px]">
            <thead>
              <tr className="text-left text-[11px] text-adp-text-muted uppercase tracking-wider border-b border-adp-border">
                <th className="py-2 px-4 font-medium">Timestamp</th>
                <th className="py-2 px-4 font-medium">Entity Type</th>
                <th className="py-2 px-4 font-medium">Action</th>
                <th className="py-2 px-4 font-medium">Field</th>
                <th className="py-2 px-4 font-medium">Old Value</th>
                <th className="py-2 px-4 font-medium">New Value</th>
                <th className="py-2 px-4 font-medium">Source</th>
                <th className="py-2 px-4 font-medium">Changed By</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((a: any) => (
                <tr key={a.id} className="border-b border-adp-border-light hover:bg-adp-bg/50 transition-colors">
                  <td className="py-2 px-4 tabular-nums text-[12px] text-adp-text-secondary">{a.created_at?.slice(0, 19)}</td>
                  <td className="py-2 px-4 text-[12px] text-adp-text capitalize">{a.entity_type}</td>
                  <td className="py-2 px-4">
                    <span className={`text-[10px] px-1.5 py-0.5 rounded border font-medium ${ACTION_COLORS[a.action] || ''}`}>{a.action}</span>
                  </td>
                  <td className="py-2 px-4 font-mono text-[11px] text-adp-accent">{a.field_changed || '—'}</td>
                  <td className="py-2 px-4 text-[12px] text-adp-text-muted truncate max-w-28">{a.old_value || '—'}</td>
                  <td className="py-2 px-4 text-[12px] text-adp-text truncate max-w-28">{a.new_value || '—'}</td>
                  <td className="py-2 px-4">
                    <span className={`text-[10px] px-1.5 py-0.5 rounded border ${SOURCE_COLORS[a.change_source] || ''}`}>{a.change_source || '—'}</span>
                  </td>
                  <td className="py-2 px-4 text-[12px] text-adp-text-secondary">{a.changed_by || '—'}</td>
                </tr>
              ))}
              {entries.length === 0 && (
                <tr><td colSpan={8} className="py-8 text-center text-adp-text-muted text-[13px]">No audit entries found</td></tr>
              )}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

import { useHousehold, useHierarchy } from '../hooks/usePortfolio'
import { ChevronRight, ChevronDown, Building2, User, Landmark, Wallet, TrendingUp, Home, DollarSign } from 'lucide-react'
import { useState } from 'react'

const TYPE_ICONS: Record<string, any> = {
  HOUSEHOLD: Building2, PERSON_NODE: User, TRUST: Landmark, LLC: Building2,
  FINANCIAL_ACCOUNT: Wallet, INVESTMENT: TrendingUp, REAL_ESTATE: Home, PRIVATE_EQUITY: DollarSign,
}

const TYPE_COLORS: Record<string, string> = {
  HOUSEHOLD: 'text-amber-600', PERSON_NODE: 'text-blue-600', TRUST: 'text-purple-600',
  LLC: 'text-orange-600', FINANCIAL_ACCOUNT: 'text-green-600', INVESTMENT: 'text-gray-500',
  REAL_ESTATE: 'text-pink-600', PRIVATE_EQUITY: 'text-amber-500',
}

const TYPE_BG: Record<string, string> = {
  HOUSEHOLD: 'bg-amber-50 text-amber-700 border-amber-200',
  PERSON_NODE: 'bg-blue-50 text-blue-700 border-blue-200',
  TRUST: 'bg-purple-50 text-purple-700 border-purple-200',
  LLC: 'bg-orange-50 text-orange-700 border-orange-200',
  FINANCIAL_ACCOUNT: 'bg-green-50 text-green-700 border-green-200',
  INVESTMENT: 'bg-gray-50 text-gray-600 border-gray-200',
  REAL_ESTATE: 'bg-pink-50 text-pink-700 border-pink-200',
  PRIVATE_EQUITY: 'bg-amber-50 text-amber-700 border-amber-200',
}

interface TreeNode {
  id: string; name: string; model_type: string; custodian?: string; currency?: string;
  account_number?: string; asset_class?: string; ownership_percentage: number; children: TreeNode[]
}

function TreeItem({ node, depth = 0 }: { node: TreeNode; depth?: number }) {
  const [expanded, setExpanded] = useState(depth < 3)
  const hasChildren = node.children && node.children.length > 0
  const Icon = TYPE_ICONS[node.model_type] || TrendingUp
  const color = TYPE_COLORS[node.model_type] || 'text-gray-400'
  const badge = TYPE_BG[node.model_type] || 'bg-gray-50 text-gray-600 border-gray-200'

  return (
    <div>
      <div
        className="flex items-center gap-2 py-2 px-3 rounded hover:bg-adp-bg cursor-pointer transition-colors group"
        style={{ paddingLeft: `${depth * 24 + 12}px` }}
        onClick={() => setExpanded(!expanded)}
      >
        {hasChildren ? (
          expanded ? <ChevronDown size={14} className="text-adp-text-muted" /> : <ChevronRight size={14} className="text-adp-text-muted" />
        ) : (
          <div className="w-3.5" />
        )}
        <Icon size={15} className={color} />
        <span className={`text-[13px] ${depth === 0 ? 'font-semibold text-adp-text' : 'text-adp-text'}`}>{node.name}</span>
        <span className="ml-auto flex items-center gap-2">
          {node.ownership_percentage < 100 && (
            <span className="px-1.5 py-0.5 rounded text-[10px] font-medium bg-amber-50 text-amber-700 border border-amber-200">
              {node.ownership_percentage}%
            </span>
          )}
          {node.custodian && <span className="text-[11px] text-adp-text-muted">{node.custodian}</span>}
          {node.currency && node.currency !== 'USD' && (
            <span className="px-1.5 py-0.5 rounded text-[10px] bg-blue-50 text-blue-600 border border-blue-200">{node.currency}</span>
          )}
          <span className={`px-1.5 py-0.5 rounded text-[10px] border ${badge}`}>
            {node.model_type.replace('_', ' ')}
          </span>
        </span>
      </div>
      {expanded && hasChildren && (
        <div>{node.children.map(child => <TreeItem key={child.id} node={child} depth={depth + 1} />)}</div>
      )}
    </div>
  )
}

export default function OwnershipExplorer() {
  const { data: household } = useHousehold()
  const { data: hierarchy, isLoading } = useHierarchy(household?.id)

  return (
    <div className="space-y-4 max-w-5xl">
      <p className="text-[13px] text-adp-text-secondary">Entity hierarchy showing ownership relationships</p>

      <div className="flex flex-wrap gap-2">
        {Object.entries(TYPE_COLORS).map(([type, color]) => {
          const Icon = TYPE_ICONS[type]
          return (
            <span key={type} className="flex items-center gap-1 text-[11px] text-adp-text-muted">
              <Icon size={11} className={color} />
              {type.replace('_', ' ')}
            </span>
          )
        })}
      </div>

      <div className="bg-adp-surface rounded-lg border border-adp-border p-2">
        {isLoading ? (
          <div className="p-8 text-center text-adp-text-muted">Loading ownership tree...</div>
        ) : hierarchy?.data ? (
          <TreeItem node={hierarchy.data} />
        ) : (
          <div className="p-8 text-center text-adp-text-muted">No hierarchy data</div>
        )}
      </div>
    </div>
  )
}

import { useState, useMemo } from 'react'
import { useHousehold, useHoldingsByEntity } from '../hooks/usePortfolio'
import HoldingsTable from '../components/tables/HoldingsTable'
import { Download, ChevronDown, ChevronRight } from 'lucide-react'

type GroupMode = 'flat' | 'custodian' | 'asset_class' | 'custodian_asset'

interface HoldingItem {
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
  effective_market_value?: number
}

interface GroupNode {
  key: string
  label: string
  holdings: HoldingItem[]
  totalMV: number
  totalCB: number
  totalGL: number
  children?: GroupNode[]
}

function GroupRow({ node, depth, totalPortfolioValue, expanded, onToggle }: {
  node: GroupNode; depth: number; totalPortfolioValue: number; expanded: boolean; onToggle: () => void
}) {
  const weight = totalPortfolioValue > 0 ? (node.totalMV / totalPortfolioValue * 100) : 0
  const twr = node.totalCB > 0 ? ((node.totalMV - node.totalCB) / node.totalCB * 100) : 0

  return (
    <tr className="border-b border-adp-border-light cursor-pointer hover:bg-adp-bg/50 transition-colors" onClick={onToggle}>
      <td className="py-2.5 px-3" colSpan={3}>
        <div className="flex items-center gap-1.5" style={{ paddingLeft: `${depth * 20}px` }}>
          {expanded
            ? <ChevronDown size={14} className="text-adp-text-muted" />
            : <ChevronRight size={14} className="text-adp-text-muted" />
          }
          <span className="font-semibold text-adp-text text-[13px]">{node.label}</span>
          <span className="text-[11px] text-adp-text-muted ml-1">({node.holdings.length})</span>
        </div>
      </td>
      <td className="py-2.5 px-3 text-right text-adp-text font-semibold tabular-nums text-[13px]">
        ${node.totalMV.toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className="py-2.5 px-3 text-right text-adp-text-secondary tabular-nums text-[13px]">{weight.toFixed(1)}%</td>
      <td className="py-2.5 px-3 text-right text-adp-text-secondary tabular-nums text-[13px]">
        ${node.totalCB.toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className={`py-2.5 px-3 text-right font-medium tabular-nums text-[13px] ${node.totalGL >= 0 ? 'text-gain' : 'text-loss'}`}>
        {node.totalGL >= 0 ? '+' : '-'}${Math.abs(node.totalGL).toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className={`py-2.5 px-3 text-right text-[12px] tabular-nums ${twr >= 0 ? 'text-gain' : 'text-loss'}`}>
        {twr >= 0 ? '+' : ''}{twr.toFixed(1)}%
      </td>
    </tr>
  )
}

function HoldingRow({ h, depth, totalPortfolioValue }: { h: HoldingItem; depth: number; totalPortfolioValue: number }) {
  const weight = totalPortfolioValue > 0 ? (h.market_value / totalPortfolioValue * 100) : 0
  const twr = h.cost_basis > 0 ? ((h.market_value - h.cost_basis) / h.cost_basis * 100) : 0

  return (
    <tr className="border-b border-adp-border-light hover:bg-blue-50/30 transition-colors">
      <td className="py-2 px-3" style={{ paddingLeft: `${depth * 20 + 24}px` }}>
        <span className="font-mono text-adp-accent text-[12px]">{h.ticker || '—'}</span>
      </td>
      <td className="py-2 px-3 text-adp-text text-[13px]">{h.security_name}</td>
      <td className="py-2 px-3 text-right text-adp-text-secondary text-[13px] tabular-nums">{h.units.toLocaleString()}</td>
      <td className="py-2 px-3 text-right text-adp-text font-medium text-[13px] tabular-nums">
        ${h.market_value.toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className="py-2 px-3 text-right text-adp-text-secondary text-[12px] tabular-nums">{weight.toFixed(1)}%</td>
      <td className="py-2 px-3 text-right text-adp-text-secondary text-[13px] tabular-nums">
        ${h.cost_basis.toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className={`py-2 px-3 text-right font-medium text-[13px] tabular-nums ${h.unrealized_gain_loss >= 0 ? 'text-gain' : 'text-loss'}`}>
        {h.unrealized_gain_loss >= 0 ? '+' : '-'}${Math.abs(h.unrealized_gain_loss).toLocaleString(undefined, { maximumFractionDigits: 0 })}
      </td>
      <td className={`py-2 px-3 text-right text-[12px] tabular-nums ${twr >= 0 ? 'text-gain' : 'text-loss'}`}>
        {twr >= 0 ? '+' : ''}{twr.toFixed(1)}%
      </td>
    </tr>
  )
}

export default function Holdings() {
  const { data: household } = useHousehold()
  const { data, isLoading } = useHoldingsByEntity(household?.id)
  const [groupMode, setGroupMode] = useState<GroupMode>('custodian_asset')
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(new Set(['__all__']))

  const holdings: HoldingItem[] = data?.data || []
  const totalMV = holdings.reduce((s, h) => s + h.market_value, 0)
  const totalCB = holdings.reduce((s, h) => s + h.cost_basis, 0)
  const totalGL = holdings.reduce((s, h) => s + h.unrealized_gain_loss, 0)
  const twrTotal = totalCB > 0 ? ((totalMV - totalCB) / totalCB * 100) : 0

  const groups = useMemo(() => {
    if (groupMode === 'flat') return null
    const grouped: Record<string, Record<string, HoldingItem[]>> = {}
    for (const h of holdings) {
      const primary = groupMode === 'asset_class' ? (h.asset_class || 'Other') : (h.custodian || h.account_name || 'Unknown')
      const secondary = groupMode === 'custodian_asset' ? (h.asset_class || 'Other') : ''
      if (!grouped[primary]) grouped[primary] = {}
      const subKey = secondary || '__flat__'
      if (!grouped[primary][subKey]) grouped[primary][subKey] = []
      grouped[primary][subKey].push(h)
    }
    return Object.entries(grouped)
      .map(([key, subs]) => {
        const allHoldings = Object.values(subs).flat()
        const children = groupMode === 'custodian_asset'
          ? Object.entries(subs).map(([subKey, items]) => ({
              key: `${key}/${subKey}`, label: subKey, holdings: items,
              totalMV: items.reduce((s, h) => s + h.market_value, 0),
              totalCB: items.reduce((s, h) => s + h.cost_basis, 0),
              totalGL: items.reduce((s, h) => s + h.unrealized_gain_loss, 0),
            })).sort((a, b) => b.totalMV - a.totalMV)
          : undefined
        return {
          key, label: key, holdings: allHoldings, children,
          totalMV: allHoldings.reduce((s, h) => s + h.market_value, 0),
          totalCB: allHoldings.reduce((s, h) => s + h.cost_basis, 0),
          totalGL: allHoldings.reduce((s, h) => s + h.unrealized_gain_loss, 0),
        } as GroupNode
      }).sort((a, b) => b.totalMV - a.totalMV)
  }, [holdings, groupMode])

  const toggleGroup = (key: string) => {
    setExpandedGroups(prev => { const n = new Set(prev); if (n.has(key)) n.delete(key); else n.add(key); return n })
  }

  const expandAll = () => {
    if (!groups) return
    const all = new Set<string>()
    for (const g of groups) { all.add(g.key); if (g.children) for (const c of g.children) all.add(c.key) }
    setExpandedGroups(all)
  }

  function exportCSV() {
    const header = 'Ticker,Security,Account,Asset Class,Shares,Market Value,Cost Basis,Gain/Loss,Currency\n'
    const rows = holdings.map((h) =>
      `${h.ticker},${h.security_name},${h.account_name},${h.asset_class},${h.units},${h.market_value},${h.cost_basis},${h.unrealized_gain_loss},${h.currency}`
    ).join('\n')
    const blob = new Blob([header + rows], { type: 'text/csv' })
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'holdings_export.csv'; a.click()
  }

  return (
    <div className="space-y-4 max-w-7xl">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[13px] text-adp-text-secondary">
            {holdings.length} positions &middot; ${(totalMV / 1_000_000).toFixed(2)}M total
          </p>
        </div>
        <button onClick={exportCSV}
          className="flex items-center gap-1.5 px-3 py-1.5 text-[12px] bg-adp-surface text-adp-text-secondary rounded border border-adp-border hover:bg-adp-bg transition">
          <Download size={13} /> Export CSV
        </button>
      </div>

      {/* Grouping selector */}
      <div className="flex items-center gap-1.5">
        <span className="text-[11px] text-adp-text-muted mr-1">Groupings:</span>
        {([
          ['custodian_asset', 'Custodian \u2192 Asset Class'],
          ['custodian', 'Custodian'],
          ['asset_class', 'Asset Class'],
          ['flat', 'None (Flat)'],
        ] as [GroupMode, string][]).map(([mode, label]) => (
          <button key={mode}
            onClick={() => { setGroupMode(mode); if (mode !== 'flat') expandAll() }}
            className={`px-2.5 py-1 text-[12px] rounded border transition ${
              groupMode === mode
                ? 'bg-adp-accent text-white border-adp-accent'
                : 'bg-adp-surface text-adp-text-secondary border-adp-border hover:bg-adp-bg'
            }`}>{label}</button>
        ))}
      </div>

      <div className="bg-adp-surface rounded-lg border border-adp-border">
        {isLoading ? (
          <div className="p-8 text-center text-adp-text-muted">Loading holdings...</div>
        ) : groupMode === 'flat' ? (
          <HoldingsTable holdings={holdings} totalPortfolioValue={totalMV} />
        ) : groups ? (
          <div className="overflow-x-auto">
            <table className="w-full text-[13px]">
              <thead>
                <tr className="text-left text-[11px] text-adp-text-muted uppercase tracking-wider border-b border-adp-border">
                  <th className="py-2 px-3 font-medium">Security</th>
                  <th className="py-2 px-3 font-medium">Name</th>
                  <th className="py-2 px-3 font-medium text-right">Shares</th>
                  <th className="py-2 px-3 font-medium text-right">Market Value</th>
                  <th className="py-2 px-3 font-medium text-right">% of Portfolio</th>
                  <th className="py-2 px-3 font-medium text-right">Cost Basis</th>
                  <th className="py-2 px-3 font-medium text-right">Gain/Loss</th>
                  <th className="py-2 px-3 font-medium text-right">TWR</th>
                </tr>
              </thead>
              <tbody>
                {groups.map(group => (
                  <GroupedSection key={group.key} group={group} depth={0} totalPortfolioValue={totalMV}
                    expandedGroups={expandedGroups} toggleGroup={toggleGroup} />
                ))}
              </tbody>
              <tfoot>
                <tr className="border-t-2 border-adp-border bg-adp-bg/50">
                  <td className="py-2.5 px-3 font-bold text-adp-text" colSpan={3}>Total</td>
                  <td className="py-2.5 px-3 text-right text-adp-text font-bold tabular-nums">
                    ${totalMV.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </td>
                  <td className="py-2.5 px-3 text-right text-adp-text font-semibold tabular-nums">100.0%</td>
                  <td className="py-2.5 px-3 text-right text-adp-text-secondary tabular-nums">
                    ${totalCB.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </td>
                  <td className={`py-2.5 px-3 text-right font-bold tabular-nums ${totalGL >= 0 ? 'text-gain' : 'text-loss'}`}>
                    {totalGL >= 0 ? '+' : '-'}${Math.abs(totalGL).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </td>
                  <td className={`py-2.5 px-3 text-right font-semibold tabular-nums ${twrTotal >= 0 ? 'text-gain' : 'text-loss'}`}>
                    {twrTotal >= 0 ? '+' : ''}{twrTotal.toFixed(1)}%
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        ) : null}
      </div>
    </div>
  )
}

function GroupedSection({ group, depth, totalPortfolioValue, expandedGroups, toggleGroup }: {
  group: GroupNode; depth: number; totalPortfolioValue: number; expandedGroups: Set<string>; toggleGroup: (key: string) => void
}) {
  const expanded = expandedGroups.has(group.key)
  return (
    <>
      <GroupRow node={group} depth={depth} totalPortfolioValue={totalPortfolioValue} expanded={expanded} onToggle={() => toggleGroup(group.key)} />
      {expanded && group.children && group.children.map(child => (
        <GroupedSection key={child.key} group={child} depth={depth + 1} totalPortfolioValue={totalPortfolioValue}
          expandedGroups={expandedGroups} toggleGroup={toggleGroup} />
      ))}
      {expanded && !group.children && group.holdings
        .sort((a, b) => b.market_value - a.market_value)
        .map((h, i) => <HoldingRow key={`${group.key}-${i}`} h={h} depth={depth + 1} totalPortfolioValue={totalPortfolioValue} />)}
    </>
  )
}

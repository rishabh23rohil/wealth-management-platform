import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'

export function useEntities(params?: Record<string, string>) {
  return useQuery({
    queryKey: ['entities', params],
    queryFn: () => api.entities.list(params),
  })
}

export function useHousehold() {
  return useQuery({
    queryKey: ['household'],
    queryFn: async () => {
      const res = await api.entities.list({ model_type: 'HOUSEHOLD' })
      return res.data?.[0] || null
    },
  })
}

export function usePortfolioSummary(entityId: string | undefined) {
  return useQuery({
    queryKey: ['portfolio-summary', entityId],
    queryFn: () => api.portfolio.summary(entityId!),
    enabled: !!entityId,
  })
}

export function useHierarchy(entityId: string | undefined) {
  return useQuery({
    queryKey: ['hierarchy', entityId],
    queryFn: () => api.entities.hierarchy(entityId!),
    enabled: !!entityId,
  })
}

export function useHoldings(params?: Record<string, string>) {
  return useQuery({
    queryKey: ['holdings', params],
    queryFn: () => api.holdings.list(params),
  })
}

export function useHoldingsByEntity(entityId: string | undefined) {
  return useQuery({
    queryKey: ['holdings-entity', entityId],
    queryFn: () => api.holdings.byEntity(entityId!),
    enabled: !!entityId,
  })
}

export function useTransactions(params?: Record<string, string>) {
  return useQuery({
    queryKey: ['transactions', params],
    queryFn: () => api.transactions.list(params),
  })
}

export function useTransactionsByEntity(entityId: string | undefined) {
  return useQuery({
    queryKey: ['transactions-entity', entityId],
    queryFn: () => api.transactions.byEntity(entityId!),
    enabled: !!entityId,
  })
}

export function useImports() {
  return useQuery({
    queryKey: ['imports'],
    queryFn: () => api.imports.list(),
  })
}

export function useAuditTrail(params?: Record<string, string>) {
  return useQuery({
    queryKey: ['audit', params],
    queryFn: () => api.audit.list(params),
  })
}

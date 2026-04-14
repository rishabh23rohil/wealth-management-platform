import { useState, useCallback } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { useImports } from '../hooks/usePortfolio'
import { Upload, FileText, AlertCircle, CheckCircle, AlertTriangle, X } from 'lucide-react'

export default function ImportCenter() {
  const [file, setFile] = useState<File | null>(null)
  const [importType, setImportType] = useState('TRANSACTIONS')
  const [isDryRun, setIsDryRun] = useState(true)
  const [result, setResult] = useState<any>(null)
  const [dragOver, setDragOver] = useState(false)
  const queryClient = useQueryClient()
  const { data: importsData } = useImports()

  const importMutation = useMutation({
    mutationFn: ({ file, importType, isDryRun }: { file: File; importType: string; isDryRun: boolean }) =>
      api.imports.upload(file, importType, isDryRun),
    onSuccess: (data) => { setResult(data); queryClient.invalidateQueries({ queryKey: ['imports'] }) },
  })

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault(); setDragOver(false)
    const f = e.dataTransfer.files[0]
    if (f && f.name.endsWith('.csv')) setFile(f)
  }, [])

  const handleUpload = () => { if (file) importMutation.mutate({ file, importType, isDryRun }) }

  const imports = importsData?.data || []
  const errors = result?.error_details?.filter((e: any) => e.severity === 'ERROR') || []
  const warnings = result?.error_details?.filter((e: any) => e.severity === 'WARNING') || []

  return (
    <div className="space-y-5 max-w-6xl">
      <p className="text-[13px] text-adp-text-secondary">Upload custodian data files for validation and import</p>

      <div className="grid grid-cols-3 gap-5">
        <div className="col-span-2 space-y-4">
          <div onDragOver={e => { e.preventDefault(); setDragOver(true) }} onDragLeave={() => setDragOver(false)} onDrop={handleDrop}
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors bg-adp-surface ${
              dragOver ? 'border-adp-accent bg-adp-accent-light' : 'border-adp-border hover:border-gray-400'}`}>
            <Upload size={28} className="mx-auto text-adp-text-muted mb-2" />
            <p className="text-[13px] text-adp-text">Drag & drop a CSV file here</p>
            <p className="text-[11px] text-adp-text-muted mt-1">or</p>
            <label className="mt-2 inline-block px-4 py-1.5 bg-adp-surface text-adp-accent text-[12px] rounded border border-adp-accent cursor-pointer hover:bg-adp-accent-light transition">
              Browse files
              <input type="file" accept=".csv" className="hidden" onChange={e => e.target.files?.[0] && setFile(e.target.files[0])} />
            </label>
          </div>

          {file && (
            <div className="bg-adp-surface rounded-lg p-3 border border-adp-border flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FileText size={18} className="text-adp-accent" />
                <div>
                  <p className="text-[13px] text-adp-text font-medium">{file.name}</p>
                  <p className="text-[11px] text-adp-text-muted">{(file.size / 1024).toFixed(1)} KB</p>
                </div>
              </div>
              <button onClick={() => { setFile(null); setResult(null) }} className="text-adp-text-muted hover:text-adp-text">
                <X size={16} />
              </button>
            </div>
          )}

          <div className="flex items-center gap-3">
            <select value={importType} onChange={e => setImportType(e.target.value)}
              className="bg-adp-surface border border-adp-border rounded px-3 py-1.5 text-[13px] text-adp-text">
              <option value="TRANSACTIONS">Transactions</option>
              <option value="HOLDINGS">Holdings</option>
            </select>
            <label className="flex items-center gap-1.5 text-[13px] text-adp-text cursor-pointer">
              <input type="checkbox" checked={isDryRun} onChange={e => setIsDryRun(e.target.checked)} className="rounded border-gray-300" />
              Dry Run (validate only)
            </label>
            <button onClick={handleUpload} disabled={!file || importMutation.isPending}
              className="px-4 py-1.5 bg-adp-accent text-white text-[13px] font-medium rounded hover:bg-blue-700 transition disabled:opacity-50">
              {importMutation.isPending ? 'Processing...' : isDryRun ? 'Validate' : 'Import'}
            </button>
          </div>

          {result && (
            <div className="space-y-4">
              <div className="bg-adp-surface rounded-lg p-5 border border-adp-border">
                <div className="flex items-center gap-2 mb-3">
                  {result.status?.includes('SUCCESSFUL') ? <CheckCircle size={16} className="text-gain" /> : <AlertCircle size={16} className="text-loss" />}
                  <h3 className="text-[13px] font-semibold text-adp-text m-0">{result.status?.replace(/_/g, ' ')}</h3>
                </div>
                <div className="grid grid-cols-4 gap-3">
                  {[
                    { label: 'Total Rows', value: result.total_rows, color: 'text-adp-text' },
                    { label: 'Valid', value: result.successful_rows, color: 'text-gain' },
                    { label: 'Errors', value: result.failed_rows, color: 'text-loss' },
                    { label: 'Warnings', value: result.warning_rows, color: 'text-amber-600' },
                  ].map(({ label, value, color }) => (
                    <div key={label} className="bg-adp-bg rounded-lg p-3 text-center border border-adp-border-light">
                      <p className={`text-2xl font-bold ${color}`}>{value}</p>
                      <p className="text-[11px] text-adp-text-muted">{label}</p>
                    </div>
                  ))}
                </div>
              </div>

              {errors.length > 0 && (
                <div className="bg-adp-surface rounded-lg border border-adp-border">
                  <div className="px-4 py-2.5 border-b border-adp-border flex items-center gap-1.5">
                    <AlertCircle size={13} className="text-loss" />
                    <h4 className="text-[12px] font-semibold text-loss m-0">Errors ({errors.length})</h4>
                  </div>
                  <table className="w-full text-[12px]">
                    <thead>
                      <tr className="text-left text-[11px] text-adp-text-muted border-b border-adp-border-light">
                        <th className="py-1.5 px-4 font-medium">Row</th>
                        <th className="py-1.5 px-4 font-medium">Field</th>
                        <th className="py-1.5 px-4 font-medium">Error</th>
                      </tr>
                    </thead>
                    <tbody>
                      {errors.map((e: any, i: number) => (
                        <tr key={i} className="border-b border-adp-border-light">
                          <td className="py-1.5 px-4 text-adp-text-secondary">{e.row}</td>
                          <td className="py-1.5 px-4 font-mono text-adp-accent">{e.field}</td>
                          <td className="py-1.5 px-4 text-loss">{e.error}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {warnings.length > 0 && (
                <div className="bg-adp-surface rounded-lg border border-adp-border">
                  <div className="px-4 py-2.5 border-b border-adp-border flex items-center gap-1.5">
                    <AlertTriangle size={13} className="text-amber-600" />
                    <h4 className="text-[12px] font-semibold text-amber-600 m-0">Warnings ({warnings.length})</h4>
                  </div>
                  <table className="w-full text-[12px]">
                    <thead>
                      <tr className="text-left text-[11px] text-adp-text-muted border-b border-adp-border-light">
                        <th className="py-1.5 px-4 font-medium">Row</th>
                        <th className="py-1.5 px-4 font-medium">Field</th>
                        <th className="py-1.5 px-4 font-medium">Warning</th>
                      </tr>
                    </thead>
                    <tbody>
                      {warnings.map((w: any, i: number) => (
                        <tr key={i} className="border-b border-adp-border-light">
                          <td className="py-1.5 px-4 text-adp-text-secondary">{w.row}</td>
                          <td className="py-1.5 px-4 font-mono text-adp-accent">{w.field}</td>
                          <td className="py-1.5 px-4 text-amber-600">{w.error}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="bg-adp-surface rounded-lg border border-adp-border">
          <div className="px-4 py-2.5 border-b border-adp-border">
            <h3 className="text-[12px] font-semibold text-adp-text-secondary uppercase tracking-wider m-0">Import History</h3>
          </div>
          <div className="divide-y divide-adp-border-light max-h-[500px] overflow-y-auto">
            {imports.length === 0 && <p className="p-4 text-[12px] text-adp-text-muted">No imports yet</p>}
            {imports.map((imp: any) => (
              <div key={imp.id} className="px-4 py-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-[12px] font-medium text-adp-text">{imp.file_name}</span>
                  {imp.status?.includes('SUCCESSFUL') ? <CheckCircle size={12} className="text-gain" /> : <AlertCircle size={12} className="text-loss" />}
                </div>
                <div className="flex items-center gap-2 mt-0.5">
                  <span className="text-[11px] text-adp-text-muted">{imp.import_type}</span>
                  <span className="text-[11px] text-adp-text-muted">&middot;</span>
                  <span className="text-[11px] text-adp-text-muted">{imp.total_rows} rows</span>
                  {imp.is_dry_run && <span className="text-[11px] text-amber-600">(dry run)</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

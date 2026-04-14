import { useState, useRef, useEffect } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Send, Bot, User, ChevronDown, ChevronRight, Sparkles, Database, AlertCircle } from 'lucide-react'

interface QueryResponse {
  answer: string
  sql_executed?: string
  explanation?: string
  data?: Record<string, any>[]
  error?: string
}

interface Message {
  role: 'user' | 'assistant'
  content: string
  sql?: string
  explanation?: string
  data?: Record<string, any>[]
  error?: string
}

async function askAI(question: string): Promise<QueryResponse> {
  const res = await fetch('/api/v1/ai/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Error: ${res.status}`)
  }
  return res.json()
}

function DataDetails({ sql, explanation, data, error }: { sql?: string; explanation?: string; data?: Record<string, any>[]; error?: string }) {
  const [open, setOpen] = useState(false)

  if (!sql && !data && !error) return null

  return (
    <div className="mt-2">
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-1 text-[11px] text-adp-text-muted hover:text-adp-accent transition"
      >
        {open ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        <Database size={11} />
        View query details
      </button>
      {open && (
        <div className="mt-2 space-y-2">
          {explanation && (
            <p className="text-[11px] text-adp-text-secondary italic">{explanation}</p>
          )}
          {sql && (
            <div>
              <p className="text-[10px] text-adp-text-muted uppercase tracking-wider mb-1">SQL Executed</p>
              <pre className="text-[11px] bg-adp-bg border border-adp-border-light rounded p-2 overflow-x-auto text-adp-text font-mono whitespace-pre-wrap">{sql}</pre>
            </div>
          )}
          {data && data.length > 0 && (
            <div>
              <p className="text-[10px] text-adp-text-muted uppercase tracking-wider mb-1">Raw Data ({data.length} rows)</p>
              <div className="overflow-x-auto max-h-40 border border-adp-border-light rounded">
                <table className="w-full text-[11px]">
                  <thead>
                    <tr className="bg-adp-bg border-b border-adp-border-light">
                      {Object.keys(data[0]).map(col => (
                        <th key={col} className="px-2 py-1 text-left text-adp-text-muted font-medium">{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.slice(0, 10).map((row, i) => (
                      <tr key={i} className="border-b border-adp-border-light">
                        {Object.values(row).map((val, j) => (
                          <td key={j} className="px-2 py-1 text-adp-text-secondary tabular-nums">{String(val ?? '—')}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          {error && (
            <div className="flex items-start gap-1.5 text-[11px] text-loss">
              <AlertCircle size={12} className="mt-0.5 shrink-0" />
              {error}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function AIAssistant() {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const { data: suggestionsData } = useQuery({
    queryKey: ['ai-suggestions'],
    queryFn: () => fetch('/api/v1/ai/suggestions').then(r => r.json()),
  })

  const mutation = useMutation({
    mutationFn: askAI,
    onSuccess: (data) => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.answer,
        sql: data.sql_executed || undefined,
        explanation: data.explanation || undefined,
        data: data.data || undefined,
        error: data.error || undefined,
      }])
    },
    onError: (err: Error) => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your question.',
        error: err.message,
      }])
    },
  })

  const handleSubmit = (question: string) => {
    if (!question.trim()) return
    setMessages(prev => [...prev, { role: 'user', content: question.trim() }])
    setInput('')
    mutation.mutate(question.trim())
  }

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const suggestions = suggestionsData?.suggestions || [
    "What is the Rodriguez family's total AUM?",
    "Break down asset allocation by class",
    "What does Maria own in Brazil?",
    "Which custodian holds the most assets?",
  ]

  return (
    <div className="max-w-4xl mx-auto h-full flex flex-col">
      {/* Header */}
      <div className="mb-4">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-adp-accent/10 flex items-center justify-center">
            <Sparkles size={16} className="text-adp-accent" />
          </div>
          <div>
            <h2 className="text-base font-semibold text-adp-text m-0">Portfolio AI Assistant</h2>
            <p className="text-[12px] text-adp-text-muted m-0">Ask questions about the portfolio — answers grounded in actual database</p>
          </div>
        </div>
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto bg-adp-surface rounded-lg border border-adp-border p-4 mb-4 min-h-[300px]">
        {messages.length === 0 && (
          <div className="h-full flex flex-col items-center justify-center text-center">
            <Sparkles size={32} className="text-adp-accent/30 mb-3" />
            <p className="text-sm text-adp-text-secondary mb-1">Ask anything about the portfolio</p>
            <p className="text-[12px] text-adp-text-muted mb-4">Every answer is backed by a real database query — no hallucinated numbers</p>

            {/* Suggestion chips */}
            <div className="flex flex-wrap gap-2 justify-center max-w-lg">
              {suggestions.map((s: string) => (
                <button
                  key={s}
                  onClick={() => handleSubmit(s)}
                  className="px-3 py-1.5 text-[12px] bg-adp-bg text-adp-text-secondary rounded-full border border-adp-border hover:border-adp-accent hover:text-adp-accent transition"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-3 mb-4 ${msg.role === 'user' ? 'justify-end' : ''}`}>
            {msg.role === 'assistant' && (
              <div className="w-7 h-7 rounded-lg bg-adp-accent/10 flex items-center justify-center shrink-0 mt-0.5">
                <Bot size={14} className="text-adp-accent" />
              </div>
            )}
            <div className={`max-w-[80%] ${msg.role === 'user' ? 'order-first' : ''}`}>
              <div className={`rounded-lg px-4 py-3 ${
                msg.role === 'user'
                  ? 'bg-adp-accent text-white text-[13px]'
                  : 'bg-adp-bg border border-adp-border-light text-[13px] text-adp-text leading-relaxed'
              }`}>
                {msg.content}
              </div>
              {msg.role === 'assistant' && (
                <DataDetails sql={msg.sql} explanation={msg.explanation} data={msg.data} error={msg.error} />
              )}
            </div>
            {msg.role === 'user' && (
              <div className="w-7 h-7 rounded-lg bg-adp-text/10 flex items-center justify-center shrink-0 mt-0.5">
                <User size={14} className="text-adp-text-secondary" />
              </div>
            )}
          </div>
        ))}

        {mutation.isPending && (
          <div className="flex gap-3 mb-4">
            <div className="w-7 h-7 rounded-lg bg-adp-accent/10 flex items-center justify-center shrink-0">
              <Bot size={14} className="text-adp-accent" />
            </div>
            <div className="bg-adp-bg border border-adp-border-light rounded-lg px-4 py-3">
              <div className="flex items-center gap-2 text-[13px] text-adp-text-muted">
                <div className="flex gap-1">
                  <div className="w-1.5 h-1.5 bg-adp-accent/40 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-1.5 h-1.5 bg-adp-accent/40 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-1.5 h-1.5 bg-adp-accent/40 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                Querying portfolio data...
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-adp-surface rounded-lg border border-adp-border p-2 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && handleSubmit(input)}
          placeholder="Ask about the portfolio... (e.g., 'What is our equity exposure?')"
          className="flex-1 px-3 py-2 text-[13px] bg-transparent text-adp-text placeholder-adp-text-muted outline-none"
          disabled={mutation.isPending}
        />
        <button
          onClick={() => handleSubmit(input)}
          disabled={!input.trim() || mutation.isPending}
          className="px-4 py-2 bg-adp-accent text-white rounded-md text-[13px] font-medium hover:bg-blue-700 transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1.5"
        >
          <Send size={14} />
          Ask
        </button>
      </div>

      <p className="text-[10px] text-adp-text-muted text-center mt-2">
        Powered by AI — every answer is grounded in actual portfolio data. SQL queries are read-only and logged.
      </p>
    </div>
  )
}

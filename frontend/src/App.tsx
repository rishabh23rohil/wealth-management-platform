import { Routes, Route, Navigate } from 'react-router-dom'
import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'
import Dashboard from './pages/Dashboard'
import Holdings from './pages/Holdings'
import Transactions from './pages/Transactions'
import OwnershipExplorer from './pages/OwnershipExplorer'
import ImportCenter from './pages/ImportCenter'
import AuditTrail from './pages/AuditTrail'
import Integrations from './pages/Integrations'
import AIAssistant from './pages/AIAssistant'

export default function App() {
  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-y-auto p-6 bg-adp-bg">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/holdings" element={<Holdings />} />
            <Route path="/transactions" element={<Transactions />} />
            <Route path="/ownership" element={<OwnershipExplorer />} />
            <Route path="/imports" element={<ImportCenter />} />
            <Route path="/audit" element={<AuditTrail />} />
            <Route path="/integrations" element={<Integrations />} />
            <Route path="/ai" element={<AIAssistant />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

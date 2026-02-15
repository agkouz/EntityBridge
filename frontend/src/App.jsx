import React from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import SourceSystemsPage from './pages/SourceSystemsPage'
import EntityRecordsPage from './pages/EntityRecordsPage'
import CanonicalCustomersPage from './pages/CanonicalCustomersPage'
import MappingLinksPage from './pages/MappingLinksPage'
import MatchSuggestionsPage from './pages/MatchSuggestionsPage'
import AuditLogPage from './pages/AuditLogPage'

function RequireAuth({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <p className="loading-full">Loading...</p>
  if (!user) return <Navigate to="/login" replace />
  return children
}

function AppRoutes() {
  const { user, loading } = useAuth()
  if (loading) return <p className="loading-full">Loading...</p>

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="source-systems" element={<SourceSystemsPage />} />
        <Route path="entity-records" element={<EntityRecordsPage />} />
        <Route path="canonical-customers" element={<CanonicalCustomersPage />} />
        <Route path="mapping-links" element={<MappingLinksPage />} />
        <Route path="match-suggestions" element={<MatchSuggestionsPage />} />
        <Route path="audit-log" element={<AuditLogPage />} />
      </Route>
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}

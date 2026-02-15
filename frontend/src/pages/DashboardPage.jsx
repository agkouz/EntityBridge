import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import client from '../api/client'

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    client.get('/dashboard/stats/')
      .then((res) => setStats(res.data))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p>Loading dashboard...</p>
  if (!stats) return <p>Failed to load stats.</p>

  const cards = [
    { label: 'Source Systems', value: stats.source_systems, link: '/source-systems', color: '#3b82f6' },
    { label: 'Entity Records', value: stats.entity_records, link: '/entity-records', color: '#8b5cf6' },
    { label: 'Canonical Customers', value: stats.canonical_customers, link: '/canonical-customers', color: '#10b981' },
    { label: 'Approved Mappings', value: stats.approved_mappings, link: '/mapping-links', color: '#f59e0b' },
    { label: 'Pending Suggestions', value: stats.pending_suggestions, link: '/match-suggestions', color: '#ef4444' },
    { label: 'Audit Events', value: stats.total_audit_events, link: '/audit-log', color: '#6366f1' },
  ]

  return (
    <div>
      <h1 className="page-title">Dashboard</h1>
      <div className="stats-grid">
        {cards.map((c) => (
          <Link to={c.link} key={c.label} className="stat-card" style={{ borderTopColor: c.color }}>
            <span className="stat-value">{c.value}</span>
            <span className="stat-label">{c.label}</span>
          </Link>
        ))}
      </div>
    </div>
  )
}

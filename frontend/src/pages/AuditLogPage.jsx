import React, { useEffect, useState } from 'react'
import client from '../api/client'

export default function AuditLogPage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  useEffect(() => {
    setLoading(true)
    const params = filter ? { action: filter } : {}
    client.get('/audit-events/', { params })
      .then((res) => setEvents(res.data.results))
      .finally(() => setLoading(false))
  }, [filter])

  const actionTypes = [
    'record.ingested', 'record.updated',
    'suggestion.created', 'suggestion.accepted', 'suggestion.rejected',
    'mapping.created', 'mapping.approved', 'mapping.revoked',
    'audit.viewed',
  ]

  return (
    <div>
      <h1 className="page-title">Audit Log</h1>
      <div className="filter-bar">
        <label>Filter by action:</label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All</option>
          {actionTypes.map((a) => <option key={a} value={a}>{a}</option>)}
        </select>
      </div>
      {loading ? <p>Loading...</p> : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Action</th>
              <th>Entity Type</th>
              <th>Entity ID</th>
              <th>Actor</th>
              <th>Before</th>
              <th>After</th>
            </tr>
          </thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.id}>
                <td>{new Date(e.created_at).toLocaleString()}</td>
                <td><span className="badge badge-info">{e.action}</span></td>
                <td>{e.entity_type}</td>
                <td><code title={e.entity_id}>{e.entity_id.slice(0, 8)}...</code></td>
                <td>{e.actor_username || '–'}</td>
                <td><pre className="json-cell">{e.before ? JSON.stringify(e.before, null, 1) : '–'}</pre></td>
                <td><pre className="json-cell">{e.after ? JSON.stringify(e.after, null, 1) : '–'}</pre></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

import React, { useEffect, useState } from 'react'
import client from '../api/client'

const STATUS_COLORS = {
  approved: 'badge-success',
  pending: 'badge-warning',
  rejected: 'badge-error',
  revoked: 'badge-muted',
}

export default function MappingLinksPage() {
  const [links, setLinks] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  function fetchLinks() {
    setLoading(true)
    const params = filter ? { status: filter } : {}
    client.get('/mapping-links/', { params })
      .then((res) => setLinks(res.data.results))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchLinks() }, [filter])

  async function handleAction(id, action) {
    await client.post(`/mapping-links/${id}/${action}/`)
    fetchLinks()
  }

  return (
    <div>
      <h1 className="page-title">Mapping Links</h1>
      <div className="filter-bar">
        <label>Filter by status:</label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="revoked">Revoked</option>
        </select>
      </div>
      {loading ? <p>Loading...</p> : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Canonical Customer</th>
              <th>Entity Record</th>
              <th>Type</th>
              <th>Status</th>
              <th>Created By</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {links.map((m) => (
              <tr key={m.id}>
                <td>{m.canonical_customer_name}</td>
                <td>
                  <span className="badge badge-info">{m.entity_record_detail?.source_system_key}</span>{' '}
                  <code>{m.entity_record_detail?.external_id}</code> – {m.entity_record_detail?.name_raw}
                </td>
                <td>{m.link_type}</td>
                <td><span className={`badge ${STATUS_COLORS[m.status]}`}>{m.status}</span></td>
                <td>{m.created_by_username || '–'}</td>
                <td className="actions-cell">
                  {m.status === 'pending' && (
                    <button className="btn btn-sm btn-success" onClick={() => handleAction(m.id, 'approve')}>Approve</button>
                  )}
                  {m.status === 'approved' && (
                    <button className="btn btn-sm btn-danger" onClick={() => handleAction(m.id, 'revoke')}>Revoke</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

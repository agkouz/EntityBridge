import React, { useEffect, useState } from 'react'
import client from '../api/client'

export default function CanonicalCustomersPage() {
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState(null)
  const [linkedRecords, setLinkedRecords] = useState([])

  useEffect(() => {
    client.get('/canonical-customers/')
      .then((res) => setCustomers(res.data.results))
      .finally(() => setLoading(false))
  }, [])

  function toggleExpand(id) {
    if (expanded === id) {
      setExpanded(null)
      setLinkedRecords([])
      return
    }
    setExpanded(id)
    client.get(`/canonical-customers/${id}/records/`)
      .then((res) => setLinkedRecords(res.data))
  }

  if (loading) return <p>Loading...</p>

  return (
    <div>
      <h1 className="page-title">Canonical Customers</h1>
      <table className="data-table">
        <thead>
          <tr>
            <th>Display Name</th>
            <th>Linked Records</th>
            <th>Created</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {customers.map((c) => (
            <React.Fragment key={c.id}>
              <tr>
                <td><strong>{c.display_name}</strong></td>
                <td>{c.record_count}</td>
                <td>{new Date(c.created_at).toLocaleDateString()}</td>
                <td>
                  <button className="btn btn-sm" onClick={() => toggleExpand(c.id)}>
                    {expanded === c.id ? 'Collapse' : 'View Records'}
                  </button>
                </td>
              </tr>
              {expanded === c.id && (
                <tr>
                  <td colSpan={4}>
                    <div className="nested-table">
                      {linkedRecords.length === 0 ? <p>No linked records.</p> : (
                        <table className="data-table data-table-nested">
                          <thead>
                            <tr><th>System</th><th>External ID</th><th>Name</th><th>Email</th><th>Country</th></tr>
                          </thead>
                          <tbody>
                            {linkedRecords.map((r) => (
                              <tr key={r.id}>
                                <td><span className="badge badge-info">{r.source_system_key}</span></td>
                                <td><code>{r.external_id}</code></td>
                                <td>{r.name_raw}</td>
                                <td>{r.email_norm || '–'}</td>
                                <td>{r.country_norm || '–'}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      )}
                    </div>
                  </td>
                </tr>
              )}
            </React.Fragment>
          ))}
        </tbody>
      </table>
    </div>
  )
}

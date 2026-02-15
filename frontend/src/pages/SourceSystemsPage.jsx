import React, { useEffect, useState } from 'react'
import client from '../api/client'

export default function SourceSystemsPage() {
  const [systems, setSystems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    client.get('/source-systems/')
      .then((res) => setSystems(res.data.results))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p>Loading...</p>

  return (
    <div>
      <h1 className="page-title">Source Systems</h1>
      <table className="data-table">
        <thead>
          <tr>
            <th>Key</th>
            <th>Name</th>
            <th>Description</th>
            <th>Records</th>
            <th>Active</th>
          </tr>
        </thead>
        <tbody>
          {systems.map((s) => (
            <tr key={s.id}>
              <td><code>{s.key}</code></td>
              <td>{s.name}</td>
              <td>{s.description}</td>
              <td>{s.record_count}</td>
              <td><span className={`badge ${s.is_active ? 'badge-success' : 'badge-muted'}`}>{s.is_active ? 'Active' : 'Inactive'}</span></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

import React, { useEffect, useState } from 'react'
import client from '../api/client'

export default function EntityRecordsPage() {
  const [records, setRecords] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')

  function fetchRecords(query) {
    setLoading(true)
    const params = query ? { search: query } : {}
    client.get('/entity-records/', { params })
      .then((res) => setRecords(res.data.results))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchRecords('') }, [])

  function handleSearch(e) {
    e.preventDefault()
    fetchRecords(search)
  }

  return (
    <div>
      <h1 className="page-title">Entity Records</h1>
      <form className="search-bar" onSubmit={handleSearch}>
        <input
          type="text"
          placeholder="Search by name, email, or external ID..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button type="submit" className="btn btn-primary">Search</button>
      </form>
      {loading ? <p>Loading...</p> : (
        <table className="data-table">
          <thead>
            <tr>
              <th>System</th>
              <th>External ID</th>
              <th>Name (raw)</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Country</th>
            </tr>
          </thead>
          <tbody>
            {records.map((r) => (
              <tr key={r.id}>
                <td><span className="badge badge-info">{r.source_system_key}</span></td>
                <td><code>{r.external_id}</code></td>
                <td>{r.name_raw}</td>
                <td>{r.email_norm || '–'}</td>
                <td>{r.phone_norm || '–'}</td>
                <td>{r.country_norm || '–'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

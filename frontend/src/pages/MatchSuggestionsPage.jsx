import React, { useEffect, useState } from 'react'
import client from '../api/client'

const STATUS_COLORS = {
  pending: 'badge-warning',
  accepted: 'badge-success',
  rejected: 'badge-error',
}

export default function MatchSuggestionsPage() {
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('pending')

  function fetchSuggestions() {
    setLoading(true)
    const params = filter ? { status: filter } : {}
    client.get('/match-suggestions/', { params })
      .then((res) => setSuggestions(res.data.results))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchSuggestions() }, [filter])

  async function handleAction(id, action) {
    await client.post(`/match-suggestions/${id}/${action}/`)
    fetchSuggestions()
  }

  return (
    <div>
      <h1 className="page-title">Match Suggestions</h1>
      <div className="filter-bar">
        <label>Filter by status:</label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="accepted">Accepted</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>
      {loading ? <p>Loading...</p> : suggestions.length === 0 ? (
        <p className="empty-state">No suggestions found for this filter.</p>
      ) : (
        <div className="suggestion-list">
          {suggestions.map((s) => (
            <div key={s.id} className="suggestion-card">
              <div className="suggestion-header">
                <span className={`badge ${STATUS_COLORS[s.status]}`}>{s.status}</span>
                <span className="suggestion-score">Score: <strong>{s.score}</strong></span>
              </div>
              <div className="suggestion-body">
                <div className="suggestion-side">
                  <h4>Entity Record</h4>
                  <p>
                    <span className="badge badge-info">{s.entity_record_detail?.source_system_key}</span>{' '}
                    <code>{s.entity_record_detail?.external_id}</code>
                  </p>
                  <p>{s.entity_record_detail?.name_raw}</p>
                </div>
                <div className="suggestion-arrow">→</div>
                <div className="suggestion-side">
                  <h4>Canonical Customer</h4>
                  <p><strong>{s.candidate_canonical_detail?.display_name}</strong></p>
                </div>
              </div>
              {s.reasons && Object.keys(s.reasons).length > 0 && (
                <div className="suggestion-reasons">
                  <strong>Match reasons:</strong>{' '}
                  {Object.entries(s.reasons).map(([k, v]) => (
                    <span key={k} className="reason-tag">
                      {k}: {typeof v === 'boolean' ? (v ? 'yes' : 'no') : v}
                    </span>
                  ))}
                </div>
              )}
              {s.status === 'pending' && (
                <div className="suggestion-actions">
                  <button className="btn btn-success" onClick={() => handleAction(s.id, 'accept')}>Accept</button>
                  <button className="btn btn-danger" onClick={() => handleAction(s.id, 'reject')}>Reject</button>
                </div>
              )}
              {s.reviewed_by_username && (
                <p className="suggestion-meta">Reviewed by {s.reviewed_by_username}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

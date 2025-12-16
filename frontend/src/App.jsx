import React from 'react'

const summaryItems = [
  {
    title: 'Unified Identity Graph',
    description: 'Link CRM, ERP, and Logistics identities into canonical customers.',
  },
  {
    title: 'Audit-First',
    description: 'Immutable logs document every mapping, merge, and stewardship action.',
  },
  {
    title: 'Data Quality Insights',
    description: 'Surface match suggestions, conflicts, and coverage metrics for stewards.',
  },
]

function App() {
  return (
    <main className="page">
      <header className="hero">
        <div>
          <p className="eyebrow">EntityBridge</p>
          <h1>Unified Customer Mapping &amp; Reconciliation</h1>
          <p className="lede">
            A Django + React starter stack with PostgreSQL foundations for ingesting, reconciling,
            and auditing customer identities across enterprise systems.
          </p>
        </div>
        <div className="cta-panel">
          <p className="cta-title">Stack Overview</p>
          <ul>
            <li><strong>Backend:</strong> Django, PostgreSQL</li>
            <li><strong>Frontend:</strong> React + Vite</li>
            <li><strong>Health Endpoint:</strong> /health</li>
          </ul>
        </div>
      </header>

      <section className="grid">
        {summaryItems.map((item) => (
          <article key={item.title} className="card">
            <h2>{item.title}</h2>
            <p>{item.description}</p>
          </article>
        ))}
      </section>
    </main>
  )
}

export default App

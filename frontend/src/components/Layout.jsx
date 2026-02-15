import React from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  return (
    <div className="app-layout">
      <nav className="sidebar">
        <div className="sidebar-brand">
          <Link to="/">EntityBridge</Link>
        </div>
        <ul className="nav-links">
          <li><NavLink to="/">Dashboard</NavLink></li>
          <li><NavLink to="/source-systems">Source Systems</NavLink></li>
          <li><NavLink to="/entity-records">Entity Records</NavLink></li>
          <li><NavLink to="/canonical-customers">Canonical Customers</NavLink></li>
          <li><NavLink to="/mapping-links">Mapping Links</NavLink></li>
          <li><NavLink to="/match-suggestions">Match Suggestions</NavLink></li>
          <li><NavLink to="/audit-log">Audit Log</NavLink></li>
        </ul>
        <div className="sidebar-footer">
          <span className="user-badge">{user?.username}</span>
          <button className="btn btn-sm" onClick={handleLogout}>Logout</button>
        </div>
      </nav>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}

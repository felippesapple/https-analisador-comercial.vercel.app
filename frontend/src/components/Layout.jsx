import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { LayoutDashboard, Target, PieChart, BarChart3, FileSpreadsheet } from 'lucide-react'

const Layout = ({ children }) => {
  const location = useLocation()

  const menuItems = [
    { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/goals', icon: Target, label: 'Goals' },
    { path: '/allocations', icon: PieChart, label: 'Allocations' },
    { path: '/analytics', icon: BarChart3, label: 'Analytics' },
    { path: '/excel', icon: FileSpreadsheet, label: 'Excel Import/Export' },
  ]

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-primary-600 text-white shadow-lg">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold">Goal Allocation & Analytics</h1>
          <p className="text-primary-100 text-sm">Data-driven goal distribution system</p>
        </div>
      </header>

      <div className="flex flex-1">
        <nav className="w-64 bg-white shadow-md">
          <ul className="py-4">
            {menuItems.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.path
              return (
                <li key={item.path}>
                  <Link
                    to={item.path}
                    className={`flex items-center px-6 py-3 hover:bg-primary-50 transition-colors ${
                      isActive ? 'bg-primary-100 text-primary-700 border-l-4 border-primary-600' : 'text-gray-700'
                    }`}
                  >
                    <Icon className="w-5 h-5 mr-3" />
                    <span className="font-medium">{item.label}</span>
                  </Link>
                </li>
              )
            })}
          </ul>
        </nav>

        <main className="flex-1 p-8 bg-gray-50">
          <div className="container mx-auto max-w-7xl">
            {children}
          </div>
        </main>
      </div>

      <footer className="bg-gray-800 text-white py-4">
        <div className="container mx-auto px-4 text-center text-sm">
          <p>Goal Allocation & Analytics System v1.0.0</p>
        </div>
      </footer>
    </div>
  )
}

export default Layout

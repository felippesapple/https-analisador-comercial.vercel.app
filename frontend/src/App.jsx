import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Goals from './pages/Goals'
import Allocations from './pages/Allocations'
import Analytics from './pages/Analytics'
import ExcelImport from './pages/ExcelImport'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/goals" element={<Goals />} />
        <Route path="/allocations" element={<Allocations />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/excel" element={<ExcelImport />} />
      </Routes>
    </Layout>
  )
}

export default App

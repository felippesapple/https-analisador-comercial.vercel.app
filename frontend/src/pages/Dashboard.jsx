import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { Target, TrendingUp, Users, CheckCircle } from 'lucide-react'
import { goalsAPI } from '../services/api'

const Dashboard = () => {
  const { data: goals, isLoading } = useQuery({
    queryKey: ['goals'],
    queryFn: () => goalsAPI.getAll().then(res => res.data)
  })

  const stats = [
    {
      icon: Target,
      label: 'Active Goals',
      value: goals?.length || 0,
      color: 'bg-blue-500',
    },
    {
      icon: TrendingUp,
      label: 'Total Target Value',
      value: `R$ ${goals?.reduce((acc, g) => acc + g.target_value, 0).toLocaleString() || 0}`,
      color: 'bg-green-500',
    },
    {
      icon: Users,
      label: 'Departments',
      value: '12',
      color: 'bg-purple-500',
    },
    {
      icon: CheckCircle,
      label: 'Completed',
      value: '8',
      color: 'bg-teal-500',
    },
  ]

  return (
    <div>
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Dashboard</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <div key={index} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm mb-1">{stat.label}</p>
                  <p className="text-2xl font-bold text-gray-800">{stat.value}</p>
                </div>
                <div className={`${stat.color} p-3 rounded-lg`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold text-gray-800 mb-4">Recent Goals</h3>
          {isLoading ? (
            <p className="text-gray-500">Loading...</p>
          ) : goals && goals.length > 0 ? (
            <div className="space-y-3">
              {goals.slice(0, 5).map(goal => (
                <div key={goal.id} className="border-l-4 border-primary-500 pl-4 py-2">
                  <p className="font-semibold text-gray-800">{goal.name}</p>
                  <p className="text-sm text-gray-600">Target: R$ {goal.target_value.toLocaleString()}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500">No goals created yet</p>
          )}
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold text-gray-800 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700 transition-colors">
              Create New Goal
            </button>
            <button className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors">
              Allocate Goals
            </button>
            <button className="w-full bg-purple-600 text-white py-2 px-4 rounded-lg hover:bg-purple-700 transition-colors">
              View Analytics
            </button>
            <button className="w-full bg-teal-600 text-white py-2 px-4 rounded-lg hover:bg-teal-700 transition-colors">
              Export to Excel
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard

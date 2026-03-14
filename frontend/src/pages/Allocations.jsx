import React, { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'
import { goalsAPI, allocationsAPI } from '../services/api'

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']

const Allocations = () => {
  const [selectedGoal, setSelectedGoal] = useState('')
  const [entities, setEntities] = useState([
    { id: 101, name: 'Sales North', weight: 0.3 },
    { id: 102, name: 'Sales South', weight: 0.25 },
    { id: 103, name: 'Sales East', weight: 0.25 },
    { id: 104, name: 'Sales West', weight: 0.2 },
  ])
  const [method, setMethod] = useState('weighted')
  const [allocationResult, setAllocationResult] = useState(null)

  const { data: goals } = useQuery({
    queryKey: ['goals'],
    queryFn: () => goalsAPI.getAll().then(res => res.data)
  })

  const allocateMutation = useMutation({
    mutationFn: (data) => allocationsAPI.create(data),
    onSuccess: (response) => {
      setAllocationResult(response.data)
    }
  })

  const handleAllocate = () => {
    if (!selectedGoal) return

    allocateMutation.mutate({
      goal_id: parseInt(selectedGoal),
      entities: entities,
      method: method
    })
  }

  const updateEntityWeight = (index, weight) => {
    const updated = [...entities]
    updated[index].weight = parseFloat(weight) || 0
    setEntities(updated)
  }

  const chartData = allocationResult?.allocations?.map((alloc, index) => ({
    name: alloc.entity_name,
    value: alloc.allocated_value,
    percentage: (alloc.weight * 100).toFixed(1)
  })) || []

  return (
    <div>
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Goal Allocation</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4">Configure Allocation</h3>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Select Goal</label>
              <select
                value={selectedGoal}
                onChange={(e) => setSelectedGoal(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              >
                <option value="">Choose a goal...</option>
                {goals?.map(goal => (
                  <option key={goal.id} value={goal.id}>
                    {goal.name} - {goal.target_value.toLocaleString()} {goal.unit}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Allocation Method</label>
              <select
                value={method}
                onChange={(e) => setMethod(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              >
                <option value="equal">Equal Distribution</option>
                <option value="proportional">Proportional by Capacity</option>
                <option value="weighted">Weighted Distribution</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Entities & Weights</label>
              <div className="space-y-2">
                {entities.map((entity, index) => (
                  <div key={entity.id} className="flex gap-2">
                    <input
                      type="text"
                      value={entity.name}
                      disabled
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    />
                    <input
                      type="number"
                      step="0.01"
                      value={entity.weight}
                      onChange={(e) => updateEntityWeight(index, e.target.value)}
                      className="w-24 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                    />
                  </div>
                ))}
              </div>
            </div>

            <button
              onClick={handleAllocate}
              disabled={!selectedGoal || allocateMutation.isPending}
              className="w-full bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700 transition-colors disabled:bg-gray-400"
            >
              {allocateMutation.isPending ? 'Allocating...' : 'Allocate Goal'}
            </button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4">Allocation Visualization</h3>
          {allocationResult ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={chartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percentage }) => `${name}: ${percentage}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-64 flex items-center justify-center text-gray-400">
              Run allocation to see visualization
            </div>
          )}
        </div>
      </div>

      {allocationResult && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4">Allocation Results</h3>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-blue-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Total Allocated</p>
              <p className="text-2xl font-bold text-blue-600">
                {allocationResult.summary.total_allocated.toLocaleString()}
              </p>
            </div>
            <div className="bg-green-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Allocation %</p>
              <p className="text-2xl font-bold text-green-600">
                {allocationResult.summary.allocation_percentage.toFixed(1)}%
              </p>
            </div>
            <div className="bg-purple-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Average Allocation</p>
              <p className="text-2xl font-bold text-purple-600">
                {allocationResult.summary.average_allocation.toLocaleString()}
              </p>
            </div>
            <div className="bg-orange-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Entities</p>
              <p className="text-2xl font-bold text-orange-600">
                {allocationResult.summary.number_of_entities}
              </p>
            </div>
          </div>

          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Entity</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Allocated Value</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Weight</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Percentage</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {allocationResult.allocations.map((alloc, index) => (
                <tr key={index}>
                  <td className="px-6 py-4 font-semibold">{alloc.entity_name}</td>
                  <td className="px-6 py-4">{alloc.allocated_value.toLocaleString()}</td>
                  <td className="px-6 py-4">{alloc.weight.toFixed(3)}</td>
                  <td className="px-6 py-4">{(alloc.weight * 100).toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default Allocations

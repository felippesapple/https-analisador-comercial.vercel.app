import React, { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts'
import { analyticsAPI } from '../services/api'

const Analytics = () => {
  const [analysisType, setAnalysisType] = useState('performance')
  const [result, setResult] = useState(null)

  const performanceMutation = useMutation({
    mutationFn: (data) => analyticsAPI.performance(data),
    onSuccess: (response) => setResult(response.data)
  })

  const distributionMutation = useMutation({
    mutationFn: (data) => analyticsAPI.distribution(data),
    onSuccess: (response) => setResult(response.data)
  })

  const forecastMutation = useMutation({
    mutationFn: (data) => analyticsAPI.forecast(data),
    onSuccess: (response) => setResult(response.data)
  })

  const handlePerformanceAnalysis = () => {
    const sampleData = {
      actual_values: [85000, 92000, 78000, 95000, 88000],
      target_values: [80000, 85000, 80000, 90000, 85000]
    }
    performanceMutation.mutate(sampleData)
  }

  const handleDistributionAnalysis = () => {
    const sampleData = {
      values: [85000, 92000, 78000, 95000, 88000, 91000, 86000, 89000, 93000, 87000]
    }
    distributionMutation.mutate(sampleData)
  }

  const handleForecast = () => {
    const sampleData = {
      historical_values: [75000, 78000, 82000, 85000, 88000, 92000],
      periods: 3
    }
    forecastMutation.mutate(sampleData)
  }

  return (
    <div>
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Analytics & Insights</h2>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <h3 className="text-xl font-semibold mb-4">Analysis Tools</h3>
        <div className="flex gap-4 mb-4">
          <button
            onClick={() => setAnalysisType('performance')}
            className={`px-4 py-2 rounded-lg ${analysisType === 'performance' ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-700'}`}
          >
            Performance Analysis
          </button>
          <button
            onClick={() => setAnalysisType('distribution')}
            className={`px-4 py-2 rounded-lg ${analysisType === 'distribution' ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-700'}`}
          >
            Distribution
          </button>
          <button
            onClick={() => setAnalysisType('forecast')}
            className={`px-4 py-2 rounded-lg ${analysisType === 'forecast' ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-700'}`}
          >
            Forecast
          </button>
        </div>

        <div className="flex gap-2">
          {analysisType === 'performance' && (
            <button
              onClick={handlePerformanceAnalysis}
              className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700"
            >
              Run Performance Analysis
            </button>
          )}
          {analysisType === 'distribution' && (
            <button
              onClick={handleDistributionAnalysis}
              className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700"
            >
              Run Distribution Analysis
            </button>
          )}
          {analysisType === 'forecast' && (
            <button
              onClick={handleForecast}
              className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700"
            >
              Generate Forecast
            </button>
          )}
        </div>
      </div>

      {result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4">Results</h3>

          {analysisType === 'performance' && (
            <div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div className="bg-green-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Overall Achievement</p>
                  <p className="text-2xl font-bold text-green-600">
                    {result.overall_achievement_rate?.toFixed(1)}%
                  </p>
                </div>
                <div className="bg-blue-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Above Target</p>
                  <p className="text-2xl font-bold text-blue-600">
                    {result.entities_above_target}
                  </p>
                </div>
                <div className="bg-red-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Below Target</p>
                  <p className="text-2xl font-bold text-red-600">
                    {result.entities_below_target}
                  </p>
                </div>
              </div>
              <pre className="bg-gray-50 p-4 rounded-lg text-xs overflow-auto">
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          )}

          {analysisType === 'distribution' && (
            <div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Mean</p>
                  <p className="text-xl font-bold text-blue-600">
                    {result.mean?.toLocaleString()}
                  </p>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Median</p>
                  <p className="text-xl font-bold text-green-600">
                    {result.median?.toLocaleString()}
                  </p>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Std Dev</p>
                  <p className="text-xl font-bold text-purple-600">
                    {result.std_deviation?.toLocaleString()}
                  </p>
                </div>
                <div className="bg-orange-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Range</p>
                  <p className="text-xl font-bold text-orange-600">
                    {result.range?.toLocaleString()}
                  </p>
                </div>
              </div>
              <pre className="bg-gray-50 p-4 rounded-lg text-xs overflow-auto">
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          )}

          {analysisType === 'forecast' && result.forecasted_values && (
            <div>
              <div className="mb-6">
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={[
                    ...result.historical_values.map((val, idx) => ({ period: idx + 1, value: val, type: 'Historical' })),
                    ...result.forecasted_values.map((val, idx) => ({
                      period: result.historical_values.length + idx + 1,
                      value: val,
                      type: 'Forecast'
                    }))
                  ]}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="period" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <div className="bg-blue-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600">Forecasted Values</p>
                <p className="text-lg font-bold text-blue-600">
                  {result.forecasted_values.map(v => v.toLocaleString()).join(', ')}
                </p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default Analytics

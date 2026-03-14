import React, { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { Upload, Download, FileSpreadsheet } from 'lucide-react'
import { excelAPI } from '../services/api'

const ExcelImport = () => {
  const [selectedFile, setSelectedFile] = useState(null)
  const [importResult, setImportResult] = useState(null)

  const importMutation = useMutation({
    mutationFn: (file) => excelAPI.importEntities(file),
    onSuccess: (response) => {
      setImportResult(response.data)
      setSelectedFile(null)
    }
  })

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0])
  }

  const handleImport = () => {
    if (selectedFile) {
      importMutation.mutate(selectedFile)
    }
  }

  const handleDownloadTemplate = async (templateType) => {
    try {
      const response = await excelAPI.downloadTemplate(templateType)
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `template_${templateType}.xlsx`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (error) {
      console.error('Error downloading template:', error)
    }
  }

  return (
    <div>
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Excel Import/Export</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Upload className="w-6 h-6" />
            Import Data
          </h3>

          <div className="space-y-4">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
              <FileSpreadsheet className="w-12 h-12 mx-auto mb-4 text-gray-400" />
              <input
                type="file"
                accept=".xlsx,.xls"
                onChange={handleFileChange}
                className="hidden"
                id="file-upload"
              />
              <label
                htmlFor="file-upload"
                className="cursor-pointer bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700 inline-block"
              >
                Choose File
              </label>
              {selectedFile && (
                <p className="mt-4 text-sm text-gray-600">
                  Selected: {selectedFile.name}
                </p>
              )}
            </div>

            <button
              onClick={handleImport}
              disabled={!selectedFile || importMutation.isPending}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors disabled:bg-gray-400"
            >
              {importMutation.isPending ? 'Importing...' : 'Import Entities'}
            </button>

            {importResult && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <p className="font-semibold text-green-800">Import Successful!</p>
                <p className="text-sm text-green-700">
                  Imported {importResult.count} entities
                </p>
              </div>
            )}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Download className="w-6 h-6" />
            Download Templates
          </h3>

          <div className="space-y-3">
            <div className="border border-gray-200 rounded-lg p-4">
              <h4 className="font-semibold mb-2">Entities Template</h4>
              <p className="text-sm text-gray-600 mb-3">
                Template for importing departments and entities
              </p>
              <button
                onClick={() => handleDownloadTemplate('entities')}
                className="w-full bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700"
              >
                Download
              </button>
            </div>

            <div className="border border-gray-200 rounded-lg p-4">
              <h4 className="font-semibold mb-2">Metrics Template</h4>
              <p className="text-sm text-gray-600 mb-3">
                Template for importing performance metrics
              </p>
              <button
                onClick={() => handleDownloadTemplate('metrics')}
                className="w-full bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700"
              >
                Download
              </button>
            </div>

            <div className="border border-gray-200 rounded-lg p-4">
              <h4 className="font-semibold mb-2">Goals Template</h4>
              <p className="text-sm text-gray-600 mb-3">
                Template for importing goals
              </p>
              <button
                onClick={() => handleDownloadTemplate('goals')}
                className="w-full bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700"
              >
                Download
              </button>
            </div>
          </div>
        </div>
      </div>

      {importResult && importResult.entities && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold mb-4">Imported Entities</h3>
          <div className="overflow-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">ID</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Weight</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Capacity</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {importResult.entities.map((entity, index) => (
                  <tr key={index}>
                    <td className="px-6 py-4">{entity.id}</td>
                    <td className="px-6 py-4 font-semibold">{entity.name}</td>
                    <td className="px-6 py-4">{entity.weight}</td>
                    <td className="px-6 py-4">{entity.capacity}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}

export default ExcelImport

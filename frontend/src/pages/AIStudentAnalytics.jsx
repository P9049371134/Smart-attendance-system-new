import React, { useState, useEffect } from 'react'
import { api } from '../api'

export default function AIStudentAnalytics({ me }) {
  const [students, setStudents] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState({
    department: '',
    risk_level: '',
    attendance_threshold: ''
  })
  const [dashboardStats, setDashboardStats] = useState(null)

  useEffect(() => {
    loadDashboardStats()
    loadAllStudents()
  }, [])

  const loadDashboardStats = async () => {
    try {
      const response = await api.get('/api/enhanced/analytics/dashboard')
      setDashboardStats(response.data)
    } catch (error) {
      console.error('Error loading dashboard stats:', error)
    }
  }

  const loadAllStudents = async () => {
    try {
      setLoading(true)
      const response = await api.get('/api/enhanced/students')
      setStudents(response.data.students || [])
    } catch (error) {
      console.error('Error loading students:', error)
      alert('Error loading students. Ensure database is initialized.')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async () => {
    try {
      setLoading(true)
      const searchData = {
        query: searchQuery,
        department: filters.department || null,
        risk_level: filters.risk_level || null,
        attendance_threshold: filters.attendance_threshold ? parseFloat(filters.attendance_threshold) : null
      }
      
      const response = await api.post('/api/enhanced/students/search', searchData)
      setStudents(response.data.students || [])
    } catch (error) {
      console.error('Error searching students:', error)
      alert('Error searching students')
    } finally {
      setLoading(false)
    }
  }

  const loadStudentAnalytics = async (studentId) => {
    try {
      setLoading(true)
      const response = await api.get(`/api/enhanced/student/${studentId}/analytics?days_back=30`)
      setAnalytics(response.data)
      setSelectedStudent(students.find(s => s.student_id === studentId))
    } catch (error) {
      console.error('Error loading student analytics:', error)
      alert('Error loading student analytics')
    } finally {
      setLoading(false)
    }
  }

  const migrateData = async () => {
    if (window.confirm('Migrate existing data to database? This will enable persistent storage and AI analytics.')) {
      try {
        setLoading(true)
        const response = await api.post('/api/enhanced/migrate-data')
        alert(`Data migration successful! Migrated: ${JSON.stringify(response.data.migrated_data, null, 2)}`)
        loadAllStudents()
        loadDashboardStats()
      } catch (error) {
        console.error('Error migrating data:', error)
        alert('Error migrating data')
      } finally {
        setLoading(false)
      }
    }
  }

  const refreshAnalytics = async () => {
    try {
      setLoading(true)
      await api.post('/api/enhanced/analytics/refresh')
      alert('AI analytics refreshed for all students!')
      loadAllStudents()
      loadDashboardStats()
    } catch (error) {
      console.error('Error refreshing analytics:', error)
      alert('Error refreshing analytics')
    } finally {
      setLoading(false)
    }
  }

  const getRiskBadgeColor = (riskScore) => {
    if (riskScore <= 2) return 'bg-green-100 text-green-800'
    if (riskScore <= 5) return 'bg-yellow-100 text-yellow-800'
    if (riskScore <= 7) return 'bg-orange-100 text-orange-800'
    return 'bg-red-100 text-red-800'
  }

  const getRiskLevel = (riskScore) => {
    if (riskScore <= 2) return 'Low'
    if (riskScore <= 5) return 'Medium'
    if (riskScore <= 7) return 'High'
    return 'Critical'
  }

  if (loading && students.length === 0) {
    return (
      <div className=\"flex items-center justify-center min-h-screen bg-gray-100\">
        <div className=\"text-center\">
          <div className=\"animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto\"></div>
          <p className=\"mt-4 text-gray-600\">Loading AI Analytics...</p>
        </div>
      </div>
    )
  }

  return (
    <div className=\"min-h-screen bg-gray-100 p-6\">
      {/* Header */}
      <div className=\"bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg p-6 mb-6\">
        <h1 className=\"text-3xl font-bold mb-2\">🤖 AI-Powered Student Analytics</h1>
        <p className=\"text-blue-100\">
          Advanced student insights with persistent database storage and intelligent recommendations
        </p>
        <div className=\"mt-4 flex space-x-4\">
          <button
            onClick={migrateData}
            className=\"bg-white bg-opacity-20 text-white px-4 py-2 rounded-lg hover:bg-opacity-30\"
          >
            📦 Migrate to Database
          </button>
          <button
            onClick={refreshAnalytics}
            className=\"bg-white bg-opacity-20 text-white px-4 py-2 rounded-lg hover:bg-opacity-30\"
          >
            🔄 Refresh AI Analytics
          </button>
        </div>
      </div>

      {/* Dashboard Stats */}
      {dashboardStats && (
        <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6\">
          <div className=\"bg-white rounded-lg shadow-sm border p-6\">
            <div className=\"flex items-center\">
              <div className=\"p-2 bg-blue-100 rounded-lg\">
                <span className=\"text-2xl\">👥</span>
              </div>
              <div className=\"ml-4\">
                <p className=\"text-sm font-medium text-gray-600\">Total Students</p>
                <p className=\"text-2xl font-semibold text-blue-600\">{dashboardStats.overview.total_students}</p>
              </div>
            </div>
          </div>
          
          <div className=\"bg-white rounded-lg shadow-sm border p-6\">
            <div className=\"flex items-center\">
              <div className=\"p-2 bg-green-100 rounded-lg\">
                <span className=\"text-2xl\">✅</span>
              </div>
              <div className=\"ml-4\">
                <p className=\"text-sm font-medium text-gray-600\">Present Today</p>
                <p className=\"text-2xl font-semibold text-green-600\">{dashboardStats.overview.present_today}</p>
                <p className=\"text-xs text-gray-500\">{dashboardStats.overview.attendance_rate_today}% rate</p>
              </div>
            </div>
          </div>
          
          <div className=\"bg-white rounded-lg shadow-sm border p-6\">
            <div className=\"flex items-center\">
              <div className=\"p-2 bg-red-100 rounded-lg\">
                <span className=\"text-2xl\">⚠️</span>
              </div>
              <div className=\"ml-4\">
                <p className=\"text-sm font-medium text-gray-600\">At Risk Students</p>
                <p className=\"text-2xl font-semibold text-red-600\">{dashboardStats.at_risk_students.length}</p>
                <p className=\"text-xs text-gray-500\">Need attention</p>
              </div>
            </div>
          </div>
          
          <div className=\"bg-white rounded-lg shadow-sm border p-6\">
            <div className=\"flex items-center\">
              <div className=\"p-2 bg-yellow-100 rounded-lg\">
                <span className=\"text-2xl\">⏰</span>
              </div>
              <div className=\"ml-4\">
                <p className=\"text-sm font-medium text-gray-600\">Late Today</p>
                <p className=\"text-2xl font-semibold text-yellow-600\">{dashboardStats.overview.late_today}</p>
                <p className=\"text-xs text-gray-500\">Punctuality tracking</p>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className=\"grid grid-cols-1 lg:grid-cols-3 gap-6\">
        {/* Student Search and List */}
        <div className=\"lg:col-span-2\">
          {/* Search and Filters */}
          <div className=\"bg-white rounded-lg shadow-sm border p-6 mb-6\">
            <h3 className=\"text-lg font-semibold text-gray-800 mb-4\">🔍 Advanced Student Search</h3>
            
            <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4\">
              <input
                type=\"text\"
                placeholder=\"Search name, email, roll no...\"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className=\"block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500\"
              />
              
              <select
                value={filters.department}
                onChange={(e) => setFilters({...filters, department: e.target.value})}
                className=\"block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500\"
              >
                <option value=\"\">All Departments</option>
                <option value=\"Computer Science\">Computer Science</option>
                <option value=\"Information Technology\">Information Technology</option>
                <option value=\"Electronics\">Electronics</option>
                <option value=\"Mechanical\">Mechanical</option>
              </select>
              
              <select
                value={filters.risk_level}
                onChange={(e) => setFilters({...filters, risk_level: e.target.value})}
                className=\"block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500\"
              >
                <option value=\"\">All Risk Levels</option>
                <option value=\"low\">Low Risk</option>
                <option value=\"medium\">Medium Risk</option>
                <option value=\"high\">High Risk</option>
                <option value=\"critical\">Critical Risk</option>
              </select>
              
              <input
                type=\"number\"
                placeholder=\"Min Attendance %\"
                value={filters.attendance_threshold}
                onChange={(e) => setFilters({...filters, attendance_threshold: e.target.value})}
                className=\"block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500\"
                min=\"0\"
                max=\"100\"
              />
            </div>
            
            <button
              onClick={handleSearch}
              className=\"bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700\"
              disabled={loading}
            >
              {loading ? '🔄 Searching...' : '🔍 Search Students'}
            </button>
          </div>

          {/* Students List */}
          <div className=\"bg-white rounded-lg shadow-sm border overflow-hidden\">
            <div className=\"px-6 py-4 border-b\">
              <h3 className=\"text-lg font-semibold text-gray-800\">📊 Students with AI Insights ({students.length})</h3>
            </div>
            
            <div className=\"max-h-96 overflow-y-auto\">
              {students.length === 0 ? (
                <div className=\"text-center py-8 text-gray-500\">
                  <div className=\"text-4xl mb-2\">🤖</div>
                  <p>No students found</p>
                  <p className=\"text-sm\">Try adjusting your search criteria or migrate data to database</p>
                </div>
              ) : (
                <div className=\"space-y-3 p-4\">
                  {students.map((student) => (
                    <div
                      key={student.student_id}
                      className=\"border rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors\"
                      onClick={() => loadStudentAnalytics(student.student_id)}
                    >
                      <div className=\"flex justify-between items-start\">
                        <div className=\"flex-1\">
                          <h4 className=\"font-medium text-gray-900\">{student.student_name}</h4>
                          <p className=\"text-sm text-gray-600\">{student.student_email}</p>
                          <p className=\"text-sm text-gray-500\">{student.roll_no} • {student.department}</p>
                        </div>
                        
                        <div className=\"text-right\">
                          <div className=\"flex items-center space-x-2\">
                            <span className=\"text-lg font-bold text-blue-600\">
                              {student.attendance_rate?.toFixed(1) || 0}%
                            </span>
                            <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                              getRiskBadgeColor(student.risk_assessment?.risk_score || 0)
                            }`}>
                              {getRiskLevel(student.risk_assessment?.risk_score || 0)} Risk
                            </span>
                          </div>
                          <p className=\"text-xs text-gray-500 mt-1\">
                            {student.classes_attended || 0}/{student.total_classes || 0} classes
                          </p>
                        </div>
                      </div>
                      
                      {student.ai_summary && (
                        <div className=\"mt-3 p-3 bg-blue-50 rounded-lg\">
                          <p className=\"text-sm text-blue-800\">🤖 AI Insight: {student.ai_summary}</p>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Student Analytics Detail */}
        <div className=\"lg:col-span-1\">
          {analytics ? (
            <div className=\"bg-white rounded-lg shadow-sm border p-6\">
              <h3 className=\"text-lg font-semibold text-gray-800 mb-4\">
                🎯 Detailed Analytics: {analytics.student_name}
              </h3>
              
              {/* Core Metrics */}
              <div className=\"space-y-4 mb-6\">
                <div className=\"flex justify-between\">
                  <span className=\"text-gray-600\">Attendance Rate:</span>
                  <span className={`font-bold ${
                    analytics.attendance_rate >= 90 ? 'text-green-600' :
                    analytics.attendance_rate >= 75 ? 'text-yellow-600' : 'text-red-600'
                  }`}>
                    {analytics.attendance_rate}%
                  </span>
                </div>
                
                <div className=\"flex justify-between\">
                  <span className=\"text-gray-600\">Risk Score:</span>
                  <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                    getRiskBadgeColor(analytics.risk_assessment.risk_score)
                  }`}>
                    {analytics.risk_assessment.risk_score}/10 ({analytics.risk_assessment.risk_level})
                  </span>
                </div>
                
                <div className=\"flex justify-between\">
                  <span className=\"text-gray-600\">Attendance Streak:</span>
                  <span className=\"font-medium text-blue-600\">
                    {analytics.attendance_patterns.attendance_streak} days
                  </span>
                </div>
                
                <div className=\"flex justify-between\">
                  <span className=\"text-gray-600\">Late Arrivals:</span>
                  <span className=\"font-medium text-yellow-600\">
                    {analytics.late_arrivals} times
                  </span>
                </div>
              </div>
              
              {/* AI Summary */}
              <div className=\"mb-6\">
                <h4 className=\"font-medium text-gray-800 mb-2\">🤖 AI Summary</h4>
                <p className=\"text-sm text-gray-700 bg-blue-50 p-3 rounded-lg\">
                  {analytics.ai_summary}
                </p>
              </div>
              
              {/* Behavioral Insights */}
              <div className=\"mb-6\">
                <h4 className=\"font-medium text-gray-800 mb-2\">🧠 Behavioral Insights</h4>
                <p className=\"text-sm text-gray-700 bg-green-50 p-3 rounded-lg\">
                  {analytics.behavioral_insights}
                </p>
              </div>
              
              {/* Recommendations */}
              <div className=\"mb-6\">
                <h4 className=\"font-medium text-gray-800 mb-2\">💡 Recommendations</h4>
                <ul className=\"text-sm text-gray-700 space-y-1\">
                  {analytics.recommendations.map((rec, index) => (
                    <li key={index} className=\"flex items-start\">
                      <span className=\"text-blue-600 mr-2\">•</span>
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
              
              {/* Risk Factors */}
              {analytics.risk_assessment.risk_factors.length > 0 && (
                <div className=\"mb-6\">
                  <h4 className=\"font-medium text-gray-800 mb-2\">⚠️ Risk Factors</h4>
                  <ul className=\"text-sm space-y-1\">
                    {analytics.risk_assessment.risk_factors.map((factor, index) => (
                      <li key={index} className=\"text-red-600 flex items-start\">
                        <span className=\"mr-2\">•</span>
                        {factor}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              
              {/* Next Actions */}
              {analytics.next_actions.length > 0 && (
                <div>
                  <h4 className=\"font-medium text-gray-800 mb-2\">🎯 Next Actions</h4>
                  <ul className=\"text-sm space-y-1\">
                    {analytics.next_actions.map((action, index) => (
                      <li key={index} className=\"text-purple-600 flex items-start\">
                        <span className=\"mr-2\">•</span>
                        {action}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : (
            <div className=\"bg-white rounded-lg shadow-sm border p-6 text-center\">
              <div className=\"text-4xl mb-4\">🎯</div>
              <h3 className=\"text-lg font-semibold text-gray-800 mb-2\">Student Analytics</h3>
              <p className=\"text-gray-600\">
                Click on a student to view detailed AI-powered analytics and insights
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
import React, { useEffect, useState, useCallback } from 'react'
import { auth } from '../firebaseConfig'
import { signOut } from 'firebase/auth'
import { api } from '../api'

// Real-time Dashboard Components
const LiveDashboardStats = ({ stats, loading }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <div className="flex items-center">
          <div className="p-2 bg-blue-100 rounded-lg">
            <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-2.25" />
            </svg>
          </div>
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">Total Students</p>
            <p className="text-2xl font-semibold text-gray-900">
              {loading ? '...' : stats.total_students}
            </p>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <div className="flex items-center">
          <div className="p-2 bg-green-100 rounded-lg">
            <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">Present Today</p>
            <p className="text-2xl font-semibold text-green-600">
              {loading ? '...' : stats.present_today}
            </p>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <div className="flex items-center">
          <div className="p-2 bg-yellow-100 rounded-lg">
            <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L5.082 15.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">Absent Today</p>
            <p className="text-2xl font-semibold text-yellow-600">
              {loading ? '...' : stats.absent_today}
            </p>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <div className="flex items-center">
          <div className="p-2 bg-purple-100 rounded-lg">
            <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div className="ml-4">
            <p className="text-sm font-medium text-gray-600">Attendance Rate</p>
            <p className="text-2xl font-semibold text-purple-600">
              {loading ? '...' : `${stats.attendance_rate}%`}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

const LiveDetectionsFeed = ({ detections, deviceStatus, onRefresh }) => {
  return (
    <div className="bg-white rounded-lg shadow-sm border p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold text-gray-800">🔴 Live Detections</h3>
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-500">Auto-refresh every 15s</span>
          <button
            onClick={onRefresh}
            className="p-2 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors"
          >
            <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
          </button>
        </div>
      </div>

      {/* Device Status */}
      <div className="mb-4 p-3 bg-gray-50 rounded-lg">
        <h4 className="text-sm font-medium text-gray-700 mb-2">📡 Scanner Status</h4>
        <div className="flex items-center space-x-4">
          {deviceStatus.map((device, index) => (
            <div key={index} className="flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full ${device.status === 'online' ? 'bg-green-500' : 'bg-red-500'}`}></div>
              <span className="text-sm text-gray-600">{device.device_name}</span>
              <span className="text-xs text-gray-400">
                {device.scans_today} scans today
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Live Detections */}
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {detections.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <svg className="w-12 h-12 mx-auto mb-2 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <p>No recent detections</p>
            <p className="text-sm">Devices will appear here when Pi scanner is active</p>
          </div>
        ) : (
          detections.map((detection, index) => (
            <div key={index} className="border-l-4 border-blue-500 pl-4 py-2">
              <div className="flex justify-between items-start">
                <div>
                  <p className="font-medium text-gray-800">
                    {detection.students_detected.length > 0 ? (
                      detection.students_detected.map(student => student.name).join(', ')
                    ) : (
                      `${detection.mac_count + detection.bluetooth_count} devices detected`
                    )}
                  </p>
                  <p className="text-sm text-gray-600">
                    📍 {detection.classroom_id} • 
                    📱 {detection.mac_count} WiFi • 
                    🔵 {detection.bluetooth_count} Bluetooth
                  </p>
                  {detection.students_detected.length > 0 && (
                    <div className="mt-1">
                      {detection.students_detected.map((student, i) => (
                        <span key={i} className="inline-block bg-green-100 text-green-800 text-xs px-2 py-1 rounded mr-1 mb-1">
                          👤 {student.name} ({student.device_type})
                        </span>
                      ))}
                    </div>
                  )}
                </div>
                <span className="text-xs text-gray-400">
                  {new Date(detection.timestamp).toLocaleTimeString()}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

const StudentOverviewTable = ({ students, onSendAlert }) => {
  return (
    <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
      <div className="px-6 py-4 border-b">
        <h3 className="text-lg font-semibold text-gray-800">👥 Student Overview</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Student
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Attendance Rate
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Classes
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Today Status
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Last Seen
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {students.map((student) => (
              <tr key={student.student_id} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div>
                    <div className="text-sm font-medium text-gray-900">
                      {student.student_name}
                    </div>
                    <div className="text-sm text-gray-500">{student.student_email}</div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className={`text-sm font-medium ${
                      student.attendance_rate >= 75 ? 'text-green-600' : 
                      student.attendance_rate >= 60 ? 'text-yellow-600' : 'text-red-600'
                    }`}>
                      {student.attendance_rate}%
                    </div>
                    {student.attendance_rate < 75 && (
                      <svg className="w-4 h-4 ml-1 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                      </svg>
                    )}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {student.attended_classes}/{student.total_classes}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    student.status_today === 'present' ? 'bg-green-100 text-green-800' :
                    student.status_today === 'absent' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {student.status_today === 'present' ? '✅ Present' :
                     student.status_today === 'absent' ? '❌ Absent' : '❓ Unknown'}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {student.last_seen ? 
                    new Date(student.last_seen).toLocaleDateString() : 
                    'Never'
                  }
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                  {student.attendance_rate < 75 && (
                    <button
                      onClick={() => onSendAlert(student)}
                      className="text-red-600 hover:text-red-900 mr-2"
                    >
                      📧 Send Alert
                    </button>
                  )}
                  <span className="text-gray-400">|</span>
                  <span className="ml-2 text-gray-600">
                    📱 {student.devices_registered} devices
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

const AttendanceAlerts = ({ alerts, onDismissAlert }) => {
  if (alerts.length === 0) return null

  return (
    <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">⚠️ Attendance Alerts</h3>
      <div className="space-y-3">
        {alerts.map((alert, index) => (
          <div key={index} className="flex items-center justify-between p-3 bg-red-50 border-l-4 border-red-500 rounded">
            <div>
              <p className="font-medium text-red-800">
                {alert.student_name} - {alert.attendance_rate}% attendance
              </p>
              <p className="text-sm text-red-600">
                {alert.attended_classes}/{alert.total_classes} classes attended
              </p>
            </div>
            <div className="flex space-x-2">
              <button
                className="px-3 py-1 bg-red-600 text-white text-sm rounded hover:bg-red-700"
                onClick={() => onSendAlert(alert)}
              >
                Send Alert
              </button>
              <button
                className="px-3 py-1 bg-gray-300 text-gray-700 text-sm rounded hover:bg-gray-400"
                onClick={() => onDismissAlert(index)}
              >
                Dismiss
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default function EnhancedAdminDashboard({ me }) {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [stats, setStats] = useState({
    total_students: 0,
    present_today: 0,
    absent_today: 0,
    attendance_rate: 0,
    total_devices_registered: 0,
    recent_detections: 0
  })
  const [students, setStudents] = useState([])
  const [liveDetections, setLiveDetections] = useState([])
  const [deviceStatus, setDeviceStatus] = useState([])
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [autoRefresh, setAutoRefresh] = useState(true)

  // Load dashboard data
  const loadDashboardData = useCallback(async () => {
    try {
      const [statsRes, studentsRes, detectionsRes, deviceStatusRes, alertsRes] = await Promise.all([
        api.get('/api/dashboard/stats'),
        api.get('/api/dashboard/students'),
        api.get('/api/dashboard/live-detections'),
        api.get('/api/dashboard/device-status'),
        api.get('/api/dashboard/alerts')
      ])

      setStats(statsRes.data)
      setStudents(studentsRes.data)
      setLiveDetections(detectionsRes.data.live_detections || [])
      setDeviceStatus(deviceStatusRes.data.devices || [])
      setAlerts(alertsRes.data.alerts || [])
      
    } catch (error) {
      console.error('Error loading dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }, [])

  // Auto-refresh effect
  useEffect(() => {
    loadDashboardData()
    
    if (autoRefresh) {
      const interval = setInterval(loadDashboardData, 15000) // Refresh every 15 seconds for better real-time experience
      return () => clearInterval(interval)
    }
  }, [loadDashboardData, autoRefresh])

  const handleSendAlert = async (student) => {
    try {
      await api.post('/api/notifications/send-alert', {
        recipient_email: student.student_email,
        recipient_name: student.student_name,
        subject: `Attendance Alert - ${student.student_name}`,
        message: `Your attendance rate is ${student.attendance_rate}%`,
        alert_type: 'low_attendance'
      })
      alert(`Alert sent to ${student.student_name}!`)
    } catch (error) {
      alert(`Error sending alert: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleDismissAlert = (index) => {
    setAlerts(alerts.filter((_, i) => i !== index))
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const handleSendWeeklyReports = async () => {
    if (window.confirm('Send weekly attendance reports to all students?')) {
      try {
        const response = await api.post('/api/notifications/weekly-reports')
        alert(`Weekly reports sent to ${response.data.reports_sent.length} students!`)
      } catch (error) {
        alert(`Error sending reports: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleCheckAlerts = async () => {
    try {
      const response = await api.get('/api/notifications/check-alerts')
      alert(`Checked ${response.data.message}`)
      loadDashboardData() // Refresh data
    } catch (error) {
      alert(`Error checking alerts: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleTestDetection = async () => {
    try {
      const response = await api.post('/demo/add-live-detection')
      if (response.status === 200) {
        alert(`✅ Demo detection added! Detection ID: ${response.data.detection_id}`)
        // Refresh the dashboard to show new detection
        setTimeout(() => {
          loadDashboardData()
        }, 1000)
      }
    } catch (error) {
      alert(`❌ Error adding test detection: ${error.response?.data?.detail || error.message}`)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading admin dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                🏫 Smart Attendance - Admin Dashboard
              </h1>
              <p className="text-sm text-gray-600">
                Welcome back, {me?.name || me?.email}
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <span className="text-sm text-gray-600">Auto-refresh</span>
                <button
                  onClick={() => setAutoRefresh(!autoRefresh)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                    autoRefresh ? 'bg-blue-600' : 'bg-gray-200'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      autoRefresh ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>
              <button
                onClick={handleLogout}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
              >
                Logout
              </button>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex space-x-8">
            {[
              { id: 'dashboard', name: '📊 Live Dashboard', icon: '📊' },
              { id: 'students', name: '👥 Students', icon: '👥' },
              { id: 'devices', name: '📱 Devices', icon: '📱' },
              { id: 'notifications', name: '📧 Notifications', icon: '📧' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                {tab.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && (
          <div>
            {/* Stats Cards */}
            <LiveDashboardStats stats={stats} loading={false} />

            {/* Alerts */}
            <AttendanceAlerts 
              alerts={alerts} 
              onSendAlert={handleSendAlert}
              onDismissAlert={handleDismissAlert}
            />

            {/* Live Detections and Student Overview */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <LiveDetectionsFeed 
                detections={liveDetections}
                deviceStatus={deviceStatus}
                onRefresh={loadDashboardData}
              />
              
              <div className="space-y-6">
                <div className="bg-white rounded-lg shadow-sm border p-6">
                  <h3 className="text-lg font-semibold text-gray-800 mb-4">🎯 Quick Actions</h3>
                  <div className="space-y-3">
                    <button
                      onClick={handleTestDetection}
                      className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700"
                    >
                      🧪 Test Live Detection
                    </button>
                    <button
                      onClick={handleCheckAlerts}
                      className="w-full bg-yellow-600 text-white py-2 px-4 rounded-lg hover:bg-yellow-700"
                    >
                      📧 Check & Send Low Attendance Alerts
                    </button>
                    <button
                      onClick={handleSendWeeklyReports}
                      className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700"
                    >
                      📊 Send Weekly Reports
                    </button>
                    <button
                      onClick={loadDashboardData}
                      className="w-full bg-gray-600 text-white py-2 px-4 rounded-lg hover:bg-gray-700"
                    >
                      🔄 Refresh Dashboard
                    </button>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border p-6">
                  <h3 className="text-lg font-semibold text-gray-800 mb-4">🍓 Pi Scanner Status</h3>
                  <div className="space-y-3">
                    <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                      <p className="text-sm text-blue-700 font-medium">
                        ℹ️ Live Detection Feed Info:
                      </p>
                      <ul className="text-xs text-blue-600 mt-1 ml-4 list-disc space-y-1">
                        <li>Shows detections from <strong>last 5 minutes only</strong></li>
                        <li>Auto-refreshes every 15 seconds</li>
                        <li>Demo detections expire after 5 minutes</li>
                        <li>Real Pi detections will replace demo data</li>
                      </ul>
                    </div>
                    <div className="p-3 bg-amber-50 rounded-lg border border-amber-200">
                      <p className="text-sm text-amber-700">
                        🍓 <strong>Pi Status:</strong> {liveDetections.length > 0 ? 'Receiving data' : 'Waiting for connection'}
                      </p>
                      <p className="text-xs text-amber-600 mt-1">
                        {liveDetections.length > 0 
                          ? 'Live detections are being received!' 
                          : 'Run scanner on Pi to see real-time detections'}
                      </p>
                    </div>
                    <div className="mt-3 p-3 bg-green-50 rounded-lg">
                      <p className="text-sm text-green-700">
                        <strong>Next Steps:</strong>
                      </p>
                      <ul className="text-xs text-green-600 mt-1 ml-4 list-disc">
                        <li>Power on your Raspberry Pi</li>
                        <li>Run: sudo python3 pi_client_rfid_himanshu.py</li>
                        <li>Watch live detections appear here!</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'students' && (
          <StudentOverviewTable 
            students={students}
            onSendAlert={handleSendAlert}
          />
        )}

        {activeTab === 'devices' && (
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">📱 Device Management</h3>
            <p className="text-gray-600">Device management features will be added here.</p>
          </div>
        )}

        {activeTab === 'notifications' && (
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">📧 Notification Center</h3>
            <div className="space-y-4">
              <div className="flex space-x-4">
                <button
                  onClick={handleCheckAlerts}
                  className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
                >
                  🚨 Send Low Attendance Alerts
                </button>
                <button
                  onClick={handleSendWeeklyReports}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  📊 Send Weekly Reports
                </button>
              </div>
              <div className="mt-6">
                <h4 className="font-medium text-gray-800 mb-2">Recent Notifications</h4>
                <p className="text-gray-600">Notification history will be displayed here.</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
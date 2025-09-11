import React, { useState, useEffect } from 'react'
import { auth } from '../firebaseConfig'
import { signOut } from 'firebase/auth'
import { api } from '../api'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js'
import { Line, Doughnut, Bar } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
)

export default function EnhancedStudentDashboard({ me }) {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [loading, setLoading] = useState(false)
  
  // Data states
  const [attendanceRecords, setAttendanceRecords] = useState([])
  const [todayStatus, setTodayStatus] = useState('unknown')
  const [overallStats, setOverallStats] = useState({})
  const [subjectWiseAttendance, setSubjectWiseAttendance] = useState([])
  const [registeredDevices, setRegisteredDevices] = useState([])
  const [notifications, setNotifications] = useState([])
  
  // Device registration states
  const [deviceRegistrationForm, setDeviceRegistrationForm] = useState({
    device_name: '',
    device_type: 'phone',
    mac_address: '',
    bluetooth_id: ''
  })
  const [registrationLoading, setRegistrationLoading] = useState(false)
  const [registrationMessage, setRegistrationMessage] = useState('')

  useEffect(() => {
    loadStudentData()
  }, [me.id])

  const loadStudentData = async () => {
    try {
      setLoading(true)
      
      // Load student attendance records
      const { data: records } = await api.get(`/attendance/user/${me.id}`)
      setAttendanceRecords(records)
      
      // Calculate today's status
      const today = new Date().toDateString()
      const todayRecord = records.find(r => 
        new Date(r.timestamp).toDateString() === today
      )
      setTodayStatus(todayRecord?.status || 'absent')
      
      // Calculate overall statistics
      const totalClasses = records.length
      const presentClasses = records.filter(r => r.status === 'present').length
      const overallRate = totalClasses > 0 ? (presentClasses / totalClasses) * 100 : 0
      
      setOverallStats({
        totalClasses,
        presentClasses,
        absentClasses: totalClasses - presentClasses,
        overallRate: overallRate.toFixed(1)
      })
      
      // Mock subject-wise attendance (in real app, this would come from backend)
      const mockSubjects = [
        {
          subject: 'Computer Science 101',
          code: 'CS101',
          total: 28,
          attended: 25,
          rate: 89.3,
          status: 'good'
        },
        {
          subject: 'Data Structures',
          code: 'CS201', 
          total: 24,
          attended: 20,
          rate: 83.3,
          status: 'good'
        },
        {
          subject: 'Database Systems',
          code: 'CS301',
          total: 22,
          attended: 15,
          rate: 68.2,
          status: 'warning'
        },
        {
          subject: 'Mathematics',
          code: 'MATH201',
          total: 26,
          attended: 18,
          rate: 69.2,
          status: 'warning'
        }
      ]
      
      setSubjectWiseAttendance(mockSubjects)
      
      // Load registered devices
      try {
        const { data: devices } = await api.get('/student-devices')
        const myDevices = devices.filter(d => d.student_email === me.email)
        setRegisteredDevices(myDevices)
      } catch (error) {
        console.log('Could not load devices:', error)
        setRegisteredDevices([])
      }
      
      // Generate notifications based on attendance
      const generatedNotifications = []
      
      if (overallRate < 75) {
        generatedNotifications.push({
          id: 1,
          type: 'warning',
          title: 'Low Overall Attendance',
          message: `Your overall attendance is ${overallRate.toFixed(1)}%. You need to maintain at least 75% to avoid academic penalties.`,
          timestamp: new Date().toISOString()
        })
      }
      
      mockSubjects.forEach(subject => {
        if (subject.rate < 75) {
          generatedNotifications.push({
            id: subject.code,
            type: 'alert',
            title: `${subject.subject} - Low Attendance`,
            message: `Your attendance in ${subject.subject} is ${subject.rate}%. Please attend regularly to meet the minimum requirement.`,
            timestamp: new Date().toISOString()
          })
        }
      })
      
      if (generatedNotifications.length === 0) {
        generatedNotifications.push({
          id: 'good',
          type: 'success',
          title: 'Great Attendance!',
          message: 'Keep up the good work! Your attendance is above the required threshold.',
          timestamp: new Date().toISOString()
        })
      }
      
      setNotifications(generatedNotifications)
      
    } catch (error) {
      console.error('Error loading student data:', error)
    } finally {
      setLoading(false)
    }
  }

  // Device Registration Functions
  const handleDeviceRegistration = async (e) => {
    e.preventDefault()
    setRegistrationLoading(true)
    setRegistrationMessage('')
    
    try {
      const deviceData = {
        student_email: me.email,
        device_name: deviceRegistrationForm.device_name,
        device_type: deviceRegistrationForm.device_type,
        mac_address: deviceRegistrationForm.mac_address || null,
        bluetooth_id: deviceRegistrationForm.bluetooth_id || null
      }
      
      // Validate that at least one identifier is provided
      if (!deviceData.mac_address && !deviceData.bluetooth_id) {
        setRegistrationMessage('Please provide either MAC address or Bluetooth ID (or both)')
        return
      }
      
      await api.post('/student-devices', deviceData)
      
      setRegistrationMessage('Device registered successfully! 🎉')
      setDeviceRegistrationForm({
        device_name: '',
        device_type: 'phone',
        mac_address: '',
        bluetooth_id: ''
      })
      
      // Reload devices
      loadStudentData()
      
    } catch (error) {
      console.error('Device registration failed:', error)
      setRegistrationMessage(error.response?.data?.detail || 'Failed to register device. Please try again.')
    } finally {
      setRegistrationLoading(false)
    }
  }
  
  const handleDeviceDelete = async (deviceId) => {
    if (!confirm('Are you sure you want to remove this device?')) return
    
    try {
      // Note: We'd need to add a DELETE endpoint in the backend
      // For now, just show a message
      alert('Device deletion feature will be implemented in the backend')
    } catch (error) {
      console.error('Failed to delete device:', error)
    }
  }
  
  const detectCurrentDevice = () => {
    // Auto-detect current device information (simplified)
    const userAgent = navigator.userAgent
    let deviceName = 'Unknown Device'
    let deviceType = 'phone'
    
    if (userAgent.includes('iPhone')) {
      deviceName = 'iPhone'
      deviceType = 'phone'
    } else if (userAgent.includes('Android')) {
      deviceName = 'Android Device'
      deviceType = 'phone'
    } else if (userAgent.includes('Windows')) {
      deviceName = 'Windows PC'
      deviceType = 'laptop'
    } else if (userAgent.includes('Mac')) {
      deviceName = 'Mac Computer'
      deviceType = 'laptop'
    }
    
    setDeviceRegistrationForm({
      ...deviceRegistrationForm,
      device_name: deviceName,
      device_type: deviceType
    })
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const getAttendanceColor = (rate) => {
    if (rate >= 80) return 'green'
    if (rate >= 75) return 'yellow'
    return 'red'
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'present': return '✅'
      case 'absent': return '❌'
      case 'late': return '🕐'
      default: return '❓'
    }
  }

  const StatCard = ({ title, value, icon, color, subtitle, onClick }) => (
    <div 
      className={`bg-white rounded-lg shadow-sm border p-6 ${onClick ? 'cursor-pointer hover:shadow-md' : ''} transition-shadow`}
      onClick={onClick}
    >
      <div className="flex items-center">
        <div className={`p-2 bg-${color}-100 rounded-lg`}>
          <span className="text-2xl">{icon}</span>
        </div>
        <div className="ml-4">
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className={`text-2xl font-semibold text-${color}-600`}>{value}</p>
          {subtitle && <p className="text-xs text-gray-500">{subtitle}</p>}
        </div>
      </div>
    </div>
  )

  if (loading && attendanceRecords.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your dashboard...</p>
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
                👨‍🎓 Student Dashboard
              </h1>
              <p className="text-sm text-gray-600">
                Welcome back, {me?.name || me?.email} • Personal Attendance Tracking
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <p className="text-sm text-gray-600">Today's Status</p>
                <p className={`text-lg font-semibold ${
                  todayStatus === 'present' ? 'text-green-600' : 
                  todayStatus === 'absent' ? 'text-red-600' : 'text-gray-600'
                }`}>
                  {getStatusIcon(todayStatus)} {todayStatus.charAt(0).toUpperCase() + todayStatus.slice(1)}
                </p>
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
              { id: 'dashboard', name: '📊 Dashboard', icon: '📊' },
              { id: 'attendance', name: '📅 My Attendance', icon: '📅' },
              { id: 'devices', name: '📱 Device Registration', icon: '📱' },
              { id: 'analytics', name: '📈 Analytics', icon: '📈' },
              { id: 'profile', name: '👤 Profile', icon: '👤' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-purple-500 text-purple-600'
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
          <div className="space-y-8">
            {/* Overview Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatCard 
                title="Overall Attendance" 
                value={`${overallStats.overallRate || 0}%`}
                icon="📊" 
                color={getAttendanceColor(parseFloat(overallStats.overallRate || 0))}
                subtitle={`${overallStats.presentClasses}/${overallStats.totalClasses} classes`}
              />
              <StatCard 
                title="Today's Status" 
                value={todayStatus.charAt(0).toUpperCase() + todayStatus.slice(1)}
                icon={getStatusIcon(todayStatus)}
                color={todayStatus === 'present' ? 'green' : todayStatus === 'absent' ? 'red' : 'gray'}
                subtitle={new Date().toLocaleDateString()}
              />
              <StatCard 
                title="Classes Attended" 
                value={overallStats.presentClasses || 0}
                icon="✅" 
                color="green"
                subtitle="This semester"
              />
              <StatCard 
                title="Classes Missed" 
                value={overallStats.absentClasses || 0}
                icon="❌" 
                color="red"
                subtitle="This semester"
              />
            </div>

            {/* Notifications */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">🔔 Notifications</h3>
              <div className="space-y-3">
                {notifications.map((notification) => (
                  <div key={notification.id} className={`p-4 rounded-lg border-l-4 ${
                    notification.type === 'warning' ? 'bg-yellow-50 border-yellow-500' :
                    notification.type === 'alert' ? 'bg-red-50 border-red-500' :
                    'bg-green-50 border-green-500'
                  }`}>
                    <div className="flex justify-between items-start">
                      <div>
                        <h4 className={`font-medium ${
                          notification.type === 'warning' ? 'text-yellow-800' :
                          notification.type === 'alert' ? 'text-red-800' :
                          'text-green-800'
                        }`}>
                          {notification.title}
                        </h4>
                        <p className={`text-sm mt-1 ${
                          notification.type === 'warning' ? 'text-yellow-700' :
                          notification.type === 'alert' ? 'text-red-700' :
                          'text-green-700'
                        }`}>
                          {notification.message}
                        </p>
                      </div>
                      <span className="text-xs text-gray-500">
                        {new Date(notification.timestamp).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Subject-wise Attendance */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">📚 Subject-wise Attendance</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {subjectWiseAttendance.map((subject) => (
                  <div key={subject.code} className="border rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h4 className="font-medium text-gray-800">{subject.subject}</h4>
                        <p className="text-sm text-gray-600">{subject.code}</p>
                      </div>
                      <div className={`text-right ${
                        subject.rate >= 75 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        <p className="text-lg font-bold">{subject.rate}%</p>
                        <p className="text-xs">{subject.attended}/{subject.total}</p>
                      </div>
                    </div>
                    
                    {/* Progress Bar */}
                    <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
                      <div 
                        className={`h-2 rounded-full ${
                          subject.rate >= 75 ? 'bg-green-500' : 'bg-red-500'
                        }`}
                        style={{ width: `${Math.min(subject.rate, 100)}%` }}
                      ></div>
                    </div>
                    
                    {subject.rate < 75 && (
                      <p className="text-xs text-red-600 mt-1">
                        ⚠️ Below minimum requirement (75%)
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'attendance' && (
          <div className="space-y-8">
            {/* Attendance History */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">📅 Attendance History</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Method</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Time</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {attendanceRecords.slice().reverse().map((record, index) => (
                      <tr key={record.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {new Date(record.timestamp).toLocaleDateString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                            record.status === 'present' ? 'bg-green-100 text-green-800' :
                            record.status === 'absent' ? 'bg-red-100 text-red-800' :
                            'bg-gray-100 text-gray-800'
                          }`}>
                            {getStatusIcon(record.status)} {record.status.charAt(0).toUpperCase() + record.status.slice(1)}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {record.method ? (
                            <span className="inline-flex items-center">
                              {record.method === 'wifi' && '📶 WiFi'}
                              {record.method === 'bluetooth' && '🔵 Bluetooth'}
                              {record.method === 'rfid' && '🏷️ RFID'}
                              {record.method === 'manual' && '✋ Manual'}
                            </span>
                          ) : 'N/A'}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {new Date(record.timestamp).toLocaleTimeString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'devices' && (
          <div className="space-y-8">
            {/* Device Registration Form */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-lg font-semibold text-gray-800">📱 Register New Device</h3>
                <button
                  onClick={detectCurrentDevice}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 text-sm"
                >
                  🅰️ Auto-Detect Device
                </button>
              </div>
              
              <div className="bg-blue-50 border-l-4 border-blue-400 p-4 mb-6">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <span className="text-blue-400 text-xl">📝</span>
                  </div>
                  <div className="ml-3">
                    <h4 className="text-sm font-medium text-blue-800">Why register your devices?</h4>
                    <div className="mt-2 text-sm text-blue-700">
                      <ul className="list-disc pl-5 space-y-1">
                        <li>Automatic attendance marking when you're in classroom</li>
                        <li>WiFi (Primary) → Bluetooth (Secondary) → RFID (Backup) detection</li>
                        <li>No need to manually mark attendance</li>
                        <li>Real-time presence tracking</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>

              <form onSubmit={handleDeviceRegistration} className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Device Name *
                    </label>
                    <input
                      type="text"
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="e.g., My iPhone, Work Laptop"
                      value={deviceRegistrationForm.device_name}
                      onChange={(e) => setDeviceRegistrationForm({
                        ...deviceRegistrationForm,
                        device_name: e.target.value
                      })}
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Device Type *
                    </label>
                    <select
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                      value={deviceRegistrationForm.device_type}
                      onChange={(e) => setDeviceRegistrationForm({
                        ...deviceRegistrationForm,
                        device_type: e.target.value
                      })}
                    >
                      <option value="phone">📱 Phone</option>
                      <option value="laptop">💻 Laptop</option>
                      <option value="tablet">📱 Tablet</option>
                      <option value="wearable">⌚ Wearable</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      📡 MAC Address (WiFi)
                    </label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="e.g., aa:bb:cc:dd:ee:ff"
                      value={deviceRegistrationForm.mac_address}
                      onChange={(e) => setDeviceRegistrationForm({
                        ...deviceRegistrationForm,
                        mac_address: e.target.value
                      })}
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Primary detection method - most reliable
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      🔵 Bluetooth ID
                    </label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                      placeholder="e.g., Device-Name-BT123"
                      value={deviceRegistrationForm.bluetooth_id}
                      onChange={(e) => setDeviceRegistrationForm({
                        ...deviceRegistrationForm,
                        bluetooth_id: e.target.value
                      })}
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Secondary detection method - backup
                    </p>
                  </div>
                </div>

                <div className="bg-gray-50 p-4 rounded-lg">
                  <h4 className="text-sm font-medium text-gray-800 mb-2">🔍 How to find your device identifiers:</h4>
                  <div className="text-sm text-gray-600 space-y-2">
                    <div>
                      <strong>MAC Address (WiFi):</strong>
                      <ul className="list-disc pl-5 mt-1">
                        <li><strong>Windows:</strong> cmd → ipconfig /all → Wireless LAN adapter WiFi</li>
                        <li><strong>Mac:</strong> System Preferences → Network → WiFi → Advanced → Hardware</li>
                        <li><strong>iPhone:</strong> Settings → General → About → WiFi Address</li>
                        <li><strong>Android:</strong> Settings → About → Status → WiFi MAC Address</li>
                      </ul>
                    </div>
                    <div>
                      <strong>Bluetooth ID:</strong> Usually your device name + Bluetooth MAC address
                    </div>
                  </div>
                </div>

                {registrationMessage && (
                  <div className={`p-4 rounded-lg ${
                    registrationMessage.includes('successfully') 
                      ? 'bg-green-50 text-green-800 border border-green-200' 
                      : 'bg-red-50 text-red-800 border border-red-200'
                  }`}>
                    {registrationMessage}
                  </div>
                )}

                <div className="flex justify-end">
                  <button
                    type="submit"
                    disabled={registrationLoading}
                    className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {registrationLoading ? 'Registering...' : '💾 Register Device'}
                  </button>
                </div>
              </form>
            </div>

            {/* Registered Devices */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">📱 Your Registered Devices</h3>
              {registeredDevices.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <div className="text-4xl mb-2">📱</div>
                  <p>No devices registered yet</p>
                  <p className="text-sm">Register your devices above to enable automatic attendance</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {registeredDevices.map((device, index) => (
                    <div key={index} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                      <div className="flex justify-between items-start mb-3">
                        <div>
                          <h4 className="font-medium text-gray-800 flex items-center">
                            {device.device_type === 'phone' && '📱'}
                            {device.device_type === 'laptop' && '💻'}
                            {device.device_type === 'tablet' && '📱'}
                            {device.device_type === 'wearable' && '⌚'}
                            <span className="ml-2">{device.device_name}</span>
                          </h4>
                          <p className="text-sm text-gray-600 capitalize">{device.device_type}</p>
                        </div>
                        <div className="flex space-x-2">
                          <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                            ✅ Active
                          </span>
                          <button
                            onClick={() => handleDeviceDelete(device.id)}
                            className="text-red-600 hover:text-red-800 text-sm"
                            title="Remove device"
                          >
                            🗑️
                          </button>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        {device.mac_address && (
                          <div className="flex items-center text-sm text-gray-600">
                            <span className="font-medium w-20">📡 WiFi:</span>
                            <code className="bg-gray-100 px-2 py-1 rounded text-xs">{device.mac_address}</code>
                          </div>
                        )}
                        {device.bluetooth_id && (
                          <div className="flex items-center text-sm text-gray-600">
                            <span className="font-medium w-20">🔵 BT:</span>
                            <code className="bg-gray-100 px-2 py-1 rounded text-xs">{device.bluetooth_id}</code>
                          </div>
                        )}
                        <div className="text-xs text-gray-500 pt-2 border-t">
                          Registered: {new Date(device.registered_at).toLocaleDateString()}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Detection Priority Info */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">🎯 Detection Priority System</h3>
              <div className="space-y-4">
                <div className="flex items-center space-x-4 p-3 bg-green-50 rounded-lg border border-green-200">
                  <div className="flex-shrink-0">
                    <span className="text-2xl">📡</span>
                  </div>
                  <div>
                    <h4 className="font-medium text-green-800">1. WiFi MAC Scanning (Primary)</h4>
                    <p className="text-sm text-green-700">Most reliable - detects when your device connects to classroom WiFi</p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                  <div className="flex-shrink-0">
                    <span className="text-2xl">🔵</span>
                  </div>
                  <div>
                    <h4 className="font-medium text-blue-800">2. Bluetooth Scanning (Secondary)</h4>
                    <p className="text-sm text-blue-700">Backup method - scans for nearby Bluetooth devices</p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-4 p-3 bg-yellow-50 rounded-lg border border-yellow-200">
                  <div className="flex-shrink-0">
                    <span className="text-2xl">🏷️</span>
                  </div>
                  <div>
                    <h4 className="font-medium text-yellow-800">3. RFID Card (Manual Backup)</h4>
                    <p className="text-sm text-yellow-700">Last resort - requires teacher approval and card tap</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'analytics' && (
          <div className="space-y-8">
            {/* Analytics Charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Weekly Attendance Chart */}
              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">📈 Weekly Attendance Trend</h3>
                <div className="h-64">
                  <Line 
                    data={{
                      labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Current Week'],
                      datasets: [{
                        label: 'Attendance %',
                        data: [85, 92, 78, 88, parseFloat(overallStats.overallRate) || 0],
                        borderColor: 'rgb(34, 197, 94)',
                        backgroundColor: 'rgba(34, 197, 94, 0.1)',
                        fill: true,
                        tension: 0.4
                      }]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          position: 'top',
                        },
                        title: {
                          display: false
                        }
                      },
                      scales: {
                        y: {
                          beginAtZero: true,
                          max: 100,
                          ticks: {
                            callback: function(value) {
                              return value + '%'
                            }
                          }
                        }
                      }
                    }}
                  />
                </div>
              </div>

              {/* Subject Performance */}
              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">📚 Subject Performance</h3>
                <div className="h-64">
                  <Bar 
                    data={{
                      labels: subjectWiseAttendance.map(s => s.code),
                      datasets: [{
                        label: 'Attendance %',
                        data: subjectWiseAttendance.map(s => s.rate),
                        backgroundColor: subjectWiseAttendance.map(s => 
                          s.rate >= 80 ? 'rgba(34, 197, 94, 0.8)' : 
                          s.rate >= 75 ? 'rgba(234, 179, 8, 0.8)' : 
                          'rgba(239, 68, 68, 0.8)'
                        ),
                        borderColor: subjectWiseAttendance.map(s => 
                          s.rate >= 80 ? 'rgb(34, 197, 94)' : 
                          s.rate >= 75 ? 'rgb(234, 179, 8)' : 
                          'rgb(239, 68, 68)'
                        ),
                        borderWidth: 1
                      }]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          display: false
                        }
                      },
                      scales: {
                        y: {
                          beginAtZero: true,
                          max: 100,
                          ticks: {
                            callback: function(value) {
                              return value + '%'
                            }
                          }
                        }
                      }
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Progress Tracking */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">🎯 Progress Tracking</h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-700">Overall Attendance Goal (75%)</span>
                  <span className={`text-sm font-medium ${
                    parseFloat(overallStats.overallRate) >= 75 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {overallStats.overallRate}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3">
                  <div 
                    className={`h-3 rounded-full ${
                      parseFloat(overallStats.overallRate) >= 75 ? 'bg-green-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${Math.min(parseFloat(overallStats.overallRate), 100)}%` }}
                  ></div>
                </div>
                {parseFloat(overallStats.overallRate) < 75 && (
                  <p className="text-sm text-red-600">
                    ⚠️ You need to attend {Math.ceil((75 * overallStats.totalClasses / 100) - overallStats.presentClasses)} more classes to reach 75%
                  </p>
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'profile' && (
          <div className="space-y-8">
            {/* Profile Information */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">👤 Profile Information</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">Name</label>
                  <p className="text-sm text-gray-900">{me?.name || 'Not provided'}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Email</label>
                  <p className="text-sm text-gray-900">{me?.email}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Student ID</label>
                  <p className="text-sm text-gray-900">{me?.id}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Role</label>
                  <p className="text-sm text-gray-900 capitalize">{me?.role}</p>
                </div>
              </div>
            </div>

            {/* Registered Devices */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">📱 Registered Devices</h3>
              {registeredDevices.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <div className="text-4xl mb-2">📱</div>
                  <p>No devices registered</p>
                  <p className="text-sm">Contact your admin to register your devices</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {registeredDevices.map((device, index) => (
                    <div key={index} className="border rounded-lg p-4">
                      <div className="flex justify-between items-start">
                        <div>
                          <h4 className="font-medium text-gray-800">{device.device_name}</h4>
                          <p className="text-sm text-gray-600 capitalize">{device.device_type}</p>
                        </div>
                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          ✅ Active
                        </span>
                      </div>
                      <div className="mt-2 space-y-1 text-sm text-gray-600">
                        {device.mac_address && (
                          <p>📶 MAC: {device.mac_address}</p>
                        )}
                        {device.bluetooth_id && (
                          <p>🔵 Bluetooth: {device.bluetooth_id}</p>
                        )}
                        <p className="text-xs text-gray-500">
                          Registered: {new Date(device.registered_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
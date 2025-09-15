import React, { useState, useEffect, useCallback } from 'react'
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
import PiConnectionManager from '../components/PiConnectionManager'
import AIAnalyticsDashboard from '../components/AIAnalyticsDashboard'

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

// Comprehensive Admin Dashboard with ALL Advanced Features
export default function ComprehensiveAdminDashboard({ me }) {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [loading, setLoading] = useState(false)
  const [autoRefresh, setAutoRefresh] = useState(true)
  
  // Data states
  const [dashboardStats, setDashboardStats] = useState({})
  const [students, setStudents] = useState([])
  const [teachers, setTeachers] = useState([])
  const [classes, setClasses] = useState([])
  const [devices, setDevices] = useState([])
  const [liveDetections, setLiveDetections] = useState([])
  const [attendanceRules, setAttendanceRules] = useState({})
  
  // Form states
  const [newStudent, setNewStudent] = useState({
    name: '', email: '', roll_no: '', class_name: '', department: '', 
    year: '', phone: '', mac_address: '', bluetooth_id: '', rfid_tag: ''
  })
  
  const [newTeacher, setNewTeacher] = useState({
    name: '', email: '', employee_id: '', department: '', subject: '',
    phone: '', assigned_classrooms: []
  })
  
  const [newClass, setNewClass] = useState({
    class_code: '', class_name: '', department: '', semester: 'Fall',
    year: new Date().getFullYear(), room_number: '', capacity: '', 
    schedule: '', description: ''
  })
  
  const [newDevice, setNewDevice] = useState({
    device_name: '', classroom_id: '', classroom_name: '', location: '', 
    description: '', floor: '', building: '', capacity: ''
  })

  const [newSchedule, setNewSchedule] = useState({
    class_code: '', day_of_week: 'monday', start_time: '', end_time: '',
    duration_minutes: 90, classroom_id: '', teacher_id: '', is_active: true
  })
  
  // Schedule management states
  const [schedules, setSchedules] = useState([])
  const [currentClassStatus, setCurrentClassStatus] = useState({})
  const [timeBasedAttendance, setTimeBasedAttendance] = useState([])

  // Load all dashboard data
  const loadAllData = useCallback(async () => {
    try {
      setLoading(true)
      console.log('Loading dashboard data...');
      
      // Ensure auth token is set before making requests
      const currentUser = auth.currentUser;
      if (currentUser) {
        const token = await currentUser.getIdToken();
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        console.log('Auth token set for dashboard requests');
      }
      
      // Test devices endpoint separately to debug
      try {
        const devicesTest = await api.get('/devices');
        console.log('Devices test result:', devicesTest.data);
        console.log('Devices test result type:', typeof devicesTest.data);
        console.log('Is devices test result an array?', Array.isArray(devicesTest.data));
      } catch (testError) {
        console.error('Devices test error:', testError);
        console.log('Response data:', testError.response?.data);
      }
      
      const [statsRes, studentsRes, teachersRes, classesRes, devicesRes, detectionsRes, rulesRes, schedulesRes, statusRes, timeBasedRes] = await Promise.all([
        api.get('/api/dashboard/stats'),
        api.get('/api/dashboard/students'),
        api.get('/users').then(res => ({ data: res.data.filter(u => u.role === 'teacher') })),
        api.get('/api/classes').catch(() => ({ data: [] })),
        api.get('/devices').catch(error => {
          console.error('Error loading devices:', error);
          console.log('Response data:', error.response?.data);
          return { data: [] };
        }),
        api.get('/api/dashboard/live-detections'),
        api.get('/api/attendance-rules').catch(() => ({ data: [] })),
        api.get('/api/class-schedules').catch(() => ({ data: [] })),
        api.get('/api/class-schedules/classroom/ROOM_A_101').catch(() => ({ data: {} })),
        api.get('/api/dashboard/time-based-attendance').catch(() => ({ data: { time_based_attendance: [] } }))
      ])

      setDashboardStats(statsRes.data)
      setStudents(studentsRes.data)
      setTeachers(teachersRes.data)
      setClasses(classesRes.data)
      setDevices(devicesRes.data)
      console.log('Devices data loaded:', devicesRes.data);
      console.log('Devices data type:', typeof devicesRes.data);
      console.log('Is devices data an array?', Array.isArray(devicesRes.data));
      console.log('Devices data length:', devicesRes.data.length);
      setLiveDetections(detectionsRes.data.live_detections || [])
      setAttendanceRules(rulesRes.data[0] || {})
      setSchedules(schedulesRes.data || [])
      setCurrentClassStatus(statusRes.data || {})
      setTimeBasedAttendance(timeBasedRes.data.time_based_attendance || [])
      
    } catch (error) {
      console.error('Error loading dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAllData()
    if (autoRefresh) {
      const interval = setInterval(loadAllData, 15000)
      return () => clearInterval(interval)
    }
  }, [loadAllData, autoRefresh])

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  // Student Management Actions
  const handleEditStudent = async (student) => {
    const newName = prompt('Enter new name:', student.student_name)
    if (newName && newName !== student.student_name) {
      try {
        await api.put(`/users/${student.id}`, { 
          name: newName, 
          email: student.student_email, 
          role: 'student' 
        })
        loadAllData()
        alert('✅ Student updated successfully!')
      } catch (error) {
        alert(`❌ Error updating student: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleDeleteStudent = async (student) => {
    if (window.confirm(`Are you sure you want to delete student "${student.student_name}"?

This action cannot be undone and will remove:
• Student account
• All attendance records
• Registered devices`)) {
      try {
        await api.delete(`/users/${student.id}`)
        loadAllData()
        alert('✅ Student deleted successfully!')
      } catch (error) {
        alert(`❌ Error deleting student: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleResetPassword = async (student) => {
    if (window.confirm(`Reset password for "${student.student_name}"?\n\nA new password will be generated and sent to: ${student.student_email}`)) {
      try {
        const response = await api.post(`/api/admin/users/${student.id}/reset-password`, {
          user_id: student.id,
          send_email: true
        })
        alert(`✅ Password reset successfully!\n\n📧 New credentials sent to: ${student.student_email}`)
      } catch (error) {
        // If comprehensive admin endpoint doesn't work, try alternative
        try {
          const newPassword = Math.random().toString(36).slice(-8)
          await api.put(`/users/${student.id}`, {
            name: student.student_name,
            email: student.student_email,
            role: 'student',
            password: newPassword
          })
          alert(`✅ Password reset successfully!\n\n🔑 New password: ${newPassword}\n📧 Please share this with: ${student.student_email}`)
        } catch (fallbackError) {
          alert(`❌ Error resetting password: ${error.response?.data?.detail || error.message}`)
        }
      }
    }
  }

  // Teacher Management Actions
  const handleEditTeacher = async (teacher) => {
    const newName = prompt('Enter new name:', teacher.name)
    if (newName && newName !== teacher.name) {
      try {
        await api.put(`/users/${teacher.id}`, { 
          name: newName, 
          email: teacher.email, 
          role: 'teacher' 
        })
        loadAllData()
        alert('✅ Teacher updated successfully!')
      } catch (error) {
        alert(`❌ Error updating teacher: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleDeleteTeacher = async (teacher) => {
    if (window.confirm(`Are you sure you want to delete teacher "${teacher.name}"?\n\nThis will also remove their class assignments.`)) {
      try {
        await api.delete(`/users/${teacher.id}`)
        loadAllData()
        alert('✅ Teacher deleted successfully!')
      } catch (error) {
        alert(`❌ Error deleting teacher: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleAssignClasses = async (teacher) => {
    const classNames = classes.map(c => c.class_name).join(', ')
    const selectedClasses = prompt(`Available classes: ${classNames}\n\nEnter class names to assign (comma-separated):`, '')
    if (selectedClasses) {
      alert(`Class assignment feature will be implemented soon for teacher: ${teacher.name}`)
    }
  }

  // Student Creation
  const handleCreateStudent = async (e) => {
    e.preventDefault()
    try {
      // Create the student user first
      const studentResponse = await api.post('/users', { ...newStudent, role: 'student' })
      
      // If student has device information, register their devices
      if (newStudent.mac_address || newStudent.bluetooth_id || newStudent.rfid_tag) {
        try {
          const deviceData = {
            student_email: newStudent.email,
            device_name: `${newStudent.name}'s Device`,
            device_type: 'phone', // Default device type
            mac_address: newStudent.mac_address || null,
            bluetooth_id: newStudent.bluetooth_id || null,
            rfid_tag: newStudent.rfid_tag || null
          }
          await api.post('/student-devices', deviceData)
          console.log('✅ Student devices registered successfully')
        } catch (deviceError) {
          console.warn('⚠️ Student created but device registration failed:', deviceError)
        }
      }
      
      // Reset form
      setNewStudent({
        name: '', email: '', roll_no: '', class_name: '', department: '', 
        year: '', phone: '', mac_address: '', bluetooth_id: '', rfid_tag: ''
      })
      
      loadAllData()
      alert(`✅ Student "${newStudent.name}" created successfully!\n` + 
            `📧 Email: ${newStudent.email}\n` +
            `📱 Devices: ${[newStudent.mac_address, newStudent.bluetooth_id, newStudent.rfid_tag]
              .filter(Boolean).length} registered`)
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  // Teacher Management
  const handleCreateTeacher = async (e) => {
    e.preventDefault()
    try {
      await api.post('/users', { ...newTeacher, role: 'teacher' })
      setNewTeacher({
        name: '', email: '', employee_id: '', department: '', subject: '',
        phone: '', assigned_classrooms: []
      })
      loadAllData()
      alert('✅ Teacher created successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  // Class Management
  const handleCreateClass = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/classes', newClass)
      setNewClass({
        class_code: '', class_name: '', department: '', semester: 'Fall',
        year: new Date().getFullYear(), room_number: '', capacity: '', 
        schedule: '', description: ''
      })
      loadAllData()
      alert('✅ Class created successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleEnrollStudent = async (classId, studentId) => {
    try {
      await api.post(`/api/classes/${classId}/enroll`, { student_id: studentId, class_id: classId })
      loadAllData()
      alert('✅ Student enrolled successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleAssignTeacher = async (classId, teacherId) => {
    try {
      await api.post(`/api/classes/${classId}/assign-teacher`, { teacher_id: teacherId, class_id: classId })
      loadAllData()
      alert('✅ Teacher assigned successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  // Device Management
  const handleCreateDevice = async (e) => {
    e.preventDefault()
    try {
      await api.post('/devices', newDevice)
      setNewDevice({
        device_name: '', classroom_id: '', classroom_name: '', location: '', 
        description: '', floor: '', building: '', capacity: ''
      })
      loadAllData()
      alert('✅ IoT Device registered successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleRotateApiKey = async (deviceId) => {
    if (window.confirm('🔑 Are you sure you want to rotate the API key?')) {
      try {
        const response = await api.post(`/devices/${deviceId}/rotate-key`)
        alert(`✅ API key rotated!\n🔑 New key: ${response.data.new_key}`)
        loadAllData()
      } catch (error) {
        alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleDeleteDevice = async (device) => {
    if (window.confirm(`Are you sure you want to delete device "${device.device_name}"?\n\nThis will also remove its connection to the classroom.`)) {
      try {
        await api.delete(`/devices/${device.device_id}`)
        loadAllData()
        alert('✅ Device deleted successfully!')
      } catch (error) {
        alert(`❌ Error deleting device: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  // Schedule Management
  const handleCreateSchedule = async (e) => {
    e.preventDefault()
    try {
      const scheduleData = {
        class_id: parseInt(newSchedule.class_code.split('-')[1]) || 1,
        class_code: newSchedule.class_code,
        day_of_week: newSchedule.day_of_week,
        start_time: newSchedule.start_time,
        end_time: newSchedule.end_time,
        duration_minutes: newSchedule.duration_minutes,
        classroom_id: newSchedule.classroom_id,
        teacher_id: newSchedule.teacher_id ? parseInt(newSchedule.teacher_id) : null,
        is_active: newSchedule.is_active
      }
      
      await api.post('/api/class-schedules', scheduleData)
      setNewSchedule({
        class_code: '', day_of_week: 'monday', start_time: '', end_time: '',
        duration_minutes: 90, classroom_id: '', teacher_id: '', is_active: true
      })
      loadAllData()
      alert('✅ Class schedule created successfully!')
    } catch (error) {
      alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleTestCurrentTime = async () => {
    try {
      const response = await api.get('/api/class-schedules/validate-attendance/ROOM_A_101')
      const validation = response.data
      
      if (validation.is_valid_time) {
        alert(`✅ ATTENDANCE IS ALLOWED!

🏫 Class: ${validation.class_code}
⏰ Time: ${validation.start_time} - ${validation.end_time}
📊 Status: ${validation.attendance_status}
⏱️ Minutes elapsed: ${validation.minutes_elapsed}
⏳ Minutes remaining: ${validation.minutes_remaining}`)
        
        // Add a test detection since class is active
        await api.post('/demo/add-live-detection')
        loadAllData()
      } else {
        alert(`❌ ATTENDANCE NOT ALLOWED

📅 Reason: ${validation.reason}
💬 Message: ${validation.message}
⏰ Current time: ${validation.current_time}${validation.next_class ? `
🔔 Next class: ${validation.next_class.class_code} at ${validation.next_class.start_time}` : ''}`)
      }
    } catch (error) {
      alert(`❌ Error checking class time: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleDeleteSchedule = async (scheduleId) => {
    if (window.confirm('Are you sure you want to delete this class schedule?')) {
      try {
        // Since there's no delete endpoint, we'll mark as inactive
        alert('Schedule deletion feature will be implemented soon')
      } catch (error) {
        alert(`❌ Error: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleCreateCurrentTimeSchedule = async () => {
    const now = new Date()
    const currentTime = now.toTimeString().slice(0, 5) // HH:MM format
    const endTime = new Date(now.getTime() + 90 * 60 * 1000) // 90 minutes later
    const endTimeStr = endTime.toTimeString().slice(0, 5)
    const dayName = now.toLocaleDateString('en-US', { weekday: 'long' }).toLowerCase()
    
    if (window.confirm(`Create a class schedule for RIGHT NOW?

🗓️ Day: ${dayName}
⏰ Time: ${currentTime} - ${endTimeStr}
🏫 Class: DEMO-CLASS
🏠 Room: ROOM_A_101

This will allow live attendance detection immediately!`)) {
      try {
        const scheduleData = {
          class_id: 999,
          class_code: 'DEMO-CLASS',
          day_of_week: dayName,
          start_time: currentTime,
          end_time: endTimeStr,
          duration_minutes: 90,
          classroom_id: 'ROOM_A_101',
          teacher_id: teachers.length > 0 ? teachers[0].id : null,
          is_active: true
        }
        
        await api.post('/api/class-schedules', scheduleData)
        loadAllData()
        alert(`✅ SUCCESS! Class schedule created for current time!

🎉 You can now test live attendance detection:
• Go to Dashboard tab
• Click "Test Live Detection"
• Live feed will show detections!`)
      } catch (error) {
        alert(`❌ Error creating schedule: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  // Export Functions
  const handleExportAttendance = (format) => {
    const data = students.map(s => ({
      Name: s.student_name,
      Email: s.student_email, 
      AttendanceRate: s.attendance_rate,
      ClassesAttended: s.attended_classes,
      TotalClasses: s.total_classes,
      Status: s.status_today
    }))
    
    const csv = [
      Object.keys(data[0]).join(','),
      ...data.map(row => Object.values(row).join(','))
    ].join('\n')
    
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `attendance_report_${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    window.URL.revokeObjectURL(url)
  }

  // Stat Card Component
  const StatCard = ({ title, value, icon, color, subtitle }) => (
    <div className="bg-white rounded-lg shadow-sm border p-6">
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

  if (loading && students.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading comprehensive admin dashboard...</p>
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
                🏫 Smart Attendance - Comprehensive Admin Dashboard
              </h1>
              <p className="text-sm text-gray-600">
                Welcome back, {me?.name || me?.email} • Full System Control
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
          <div className="flex space-x-8 overflow-x-auto">
            {[
              { id: 'dashboard', name: '📊 Dashboard Overview', icon: '📊' },
              { id: 'users', name: '👥 User Management', icon: '👥' },
              { id: 'classes', name: '🏫 Class & Course Management', icon: '🏫' },
              { id: 'schedules', name: '🗓️ Class Schedules & Timetable', icon: '🗓️' },
              { id: 'ai_analytics', name: '🤖 AI Student Analytics', icon: '🤖' },
              { id: 'devices', name: '🍓 IoT Device Registry', icon: '🍓' },
              { id: 'pi-connection', name: '🍓 Pi Connection Features', icon: '🍓' },
              { id: 'rules', name: '⚙️ Attendance Rules', icon: '⚙️' },
              { id: 'reports', name: '📈 Reports & Analytics', icon: '📈' },
              { id: 'security', name: '🔐 Security & Audit', icon: '🔐' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-3 border-b-2 font-medium text-sm whitespace-nowrap ${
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
          <div className="space-y-8">
            {/* Quick Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatCard 
                title="Total Students" 
                value={dashboardStats.total_students || 0}
                icon="👥" 
                color="blue"
                subtitle={`${dashboardStats.present_today || 0} present today`}
              />
              <StatCard 
                title="IoT Devices" 
                value={devices.length}
                icon="🍓" 
                color="purple"
                subtitle={`${devices.filter(d => d.status === 'active').length} online`}
              />
              <StatCard 
                title="Attendance Rate" 
                value={`${dashboardStats.attendance_rate || 0}%`}
                icon="📈" 
                color="green"
                subtitle="Today's overall rate"
              />
              <StatCard 
                title="Recent Detections" 
                value={dashboardStats.recent_detections || 0}
                icon="📡" 
                color="yellow"
                subtitle="Last hour"
              />
            </div>

            {/* Live Feed */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">🔴 Live Detection Feed</h3>
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {liveDetections.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <div className="text-4xl mb-2">📡</div>
                      <p>No recent detections</p>
                    </div>
                  ) : (
                    liveDetections.map((detection, index) => (
                      <div key={index} className="border-l-4 border-blue-500 pl-4 py-2 bg-blue-50 rounded-r">
                        <p className="font-medium text-gray-800">
                          {detection.students_detected.length > 0 ? (
                            <>🎯 {detection.students_detected.map(s => s.name).join(', ')}</>
                          ) : (
                            <>📱 {detection.mac_count + detection.bluetooth_count} devices</>
                          )}
                        </p>
                        <p className="text-sm text-gray-600">
                          📍 {detection.classroom_id} • {new Date(detection.timestamp).toLocaleTimeString()}
                        </p>
                      </div>
                    ))
                  )}
                </div>
              </div>

              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">⚡ Quick Actions</h3>
                <div className="grid grid-cols-2 gap-4">
                  <button
                    onClick={() => handleExportAttendance('csv')}
                    className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
                  >
                    📊 Export Data
                  </button>
                  <button
                    onClick={loadAllData}
                    className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                  >
                    🔄 Refresh
                  </button>
                  <button
                    onClick={() => setActiveTab('schedules')}
                    className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700"
                  >
                    🗓️ Manage Schedules
                  </button>
                  <button
                    onClick={handleTestCurrentTime}
                    className="bg-yellow-600 text-white px-4 py-2 rounded-lg hover:bg-yellow-700"
                  >
                    ⏰ Test Live Detection
                  </button>
                </div>
              </div>
            </div>

            {/* Time-Based Attendance */}
            <div className="bg-white rounded-lg shadow-sm border p-6 mt-8">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">⏱️ Time-Based Attendance (Last Hour)</h3>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Student</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Connected Duration</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Classroom</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">First Seen</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Last Seen</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {timeBasedAttendance.length === 0 ? (
                      <tr>
                        <td colSpan="5" className="px-6 py-4 text-center text-gray-500">
                          No time-based attendance data available
                        </td>
                      </tr>
                    ) : (
                      timeBasedAttendance.map((attendance, index) => (
                        <tr key={index} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {attendance.student_name}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {attendance.connected_duration_minutes} minutes
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {attendance.classroom_id}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(attendance.first_seen).toLocaleTimeString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(attendance.last_seen).toLocaleTimeString()}
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'users' && (
          <div className="space-y-8">
            {/* User Management Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <StatCard 
                title="Total Students" 
                value={students.length}
                icon="👨‍🎓" 
                color="blue"
                subtitle="Active student accounts"
              />
              <StatCard 
                title="Total Teachers" 
                value={teachers.length}
                icon="👨‍🏫" 
                color="green"
                subtitle="Active teacher accounts"
              />
              <StatCard 
                title="Classes Active" 
                value={classes.length}
                icon="🏫" 
                color="purple"
                subtitle="Current semester"
              />
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">⚡ Quick User Actions</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <button 
                  onClick={() => setActiveTab('users')}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  ➕ Add Student
                </button>
                <button 
                  onClick={() => setActiveTab('users')}
                  className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
                >
                  ➕ Add Teacher
                </button>
                <button className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">
                  🔄 Reset Passwords
                </button>
                <button className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700">
                  📄 Export Users
                </button>
              </div>
            </div>

            {/* Add New Student */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Add New Student</h3>
              <form onSubmit={handleCreateStudent} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Full Name *"
                  value={newStudent.name}
                  onChange={(e) => setNewStudent({...newStudent, name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="email"
                  placeholder="Email Address *"
                  value={newStudent.email}
                  onChange={(e) => setNewStudent({...newStudent, email: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Roll Number *"
                  value={newStudent.roll_no}
                  onChange={(e) => setNewStudent({...newStudent, roll_no: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <select
                  value={newStudent.department}
                  onChange={(e) => setNewStudent({...newStudent, department: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="">Select Department</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="Information Technology">Information Technology</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Mechanical">Mechanical</option>
                </select>
                <input
                  type="text"
                  placeholder="Class (e.g., CS-A)"
                  value={newStudent.class_name}
                  onChange={(e) => setNewStudent({...newStudent, class_name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="number"
                  placeholder="Year (e.g., 2025)"
                  value={newStudent.year}
                  onChange={(e) => setNewStudent({...newStudent, year: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="tel"
                  placeholder="Phone Number (Optional)"
                  value={newStudent.phone}
                  onChange={(e) => setNewStudent({...newStudent, phone: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="MAC Address (e.g., 60:ff:9e:3c:dd:28)"
                  value={newStudent.mac_address}
                  onChange={(e) => setNewStudent({...newStudent, mac_address: e.target.value.toLowerCase()})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  pattern="^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$"
                  title="Enter MAC address in format: aa:bb:cc:dd:ee:ff"
                />
                <input
                  type="text"
                  placeholder="Bluetooth ID (e.g., LAPTOP-A28EQQJL)"
                  value={newStudent.bluetooth_id}
                  onChange={(e) => setNewStudent({...newStudent, bluetooth_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  title="Bluetooth device name or identifier"
                />
                <input
                  type="text"
                  placeholder="RFID Tag (Optional, e.g., 12345678)"
                  value={newStudent.rfid_tag}
                  onChange={(e) => setNewStudent({...newStudent, rfid_tag: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  title="RFID card number for backup attendance method"
                />
                <button
                  type="submit"
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 col-span-full"
                >
                  ➕ Create Student with Complete Device Info
                </button>
              </form>
            </div>

            {/* Add New Teacher */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Add New Teacher</h3>
              <form onSubmit={handleCreateTeacher} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Full Name *"
                  value={newTeacher.name}
                  onChange={(e) => setNewTeacher({...newTeacher, name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="email"
                  placeholder="Email Address *"
                  value={newTeacher.email}
                  onChange={(e) => setNewTeacher({...newTeacher, email: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Employee ID *"
                  value={newTeacher.employee_id}
                  onChange={(e) => setNewTeacher({...newTeacher, employee_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <select
                  value={newTeacher.department}
                  onChange={(e) => setNewTeacher({...newTeacher, department: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="">Select Department</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="Information Technology">Information Technology</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Mechanical">Mechanical</option>
                </select>
                <input
                  type="text"
                  placeholder="Subject/Specialization"
                  value={newTeacher.subject}
                  onChange={(e) => setNewTeacher({...newTeacher, subject: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="tel"
                  placeholder="Phone Number"
                  value={newTeacher.phone}
                  onChange={(e) => setNewTeacher({...newTeacher, phone: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <button
                  type="submit"
                  className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 col-span-full"
                >
                  ➕ Create Teacher
                </button>
              </form>
            </div>

            {/* Students Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">👥 All Students ({students.length})</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Student</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Attendance</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {students.map((student) => (
                      <tr key={student.student_id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div>
                            <div className="text-sm font-medium text-gray-900">{student.student_name}</div>
                            <div className="text-sm text-gray-500">{student.student_email}</div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className={`text-sm font-medium ${
                            student.attendance_rate >= 75 ? 'text-green-600' : 
                            student.attendance_rate >= 60 ? 'text-yellow-600' : 'text-red-600'
                          }`}>
                            {student.attendance_rate}% ({student.attended_classes}/{student.total_classes})
                          </div>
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
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                          <button 
                            onClick={() => handleEditStudent(student)}
                            className="text-blue-600 hover:text-blue-900 hover:bg-blue-50 px-2 py-1 rounded mr-3 transition-colors"
                          >
                            ✏️ Edit
                          </button>
                          <button 
                            onClick={() => handleDeleteStudent(student)}
                            className="text-red-600 hover:text-red-900 hover:bg-red-50 px-2 py-1 rounded mr-3 transition-colors"
                          >
                            🗑️ Delete
                          </button>
                          <button 
                            onClick={() => handleResetPassword(student)}
                            className="text-green-600 hover:text-green-900 hover:bg-green-50 px-2 py-1 rounded transition-colors"
                          >
                            🔄 Reset Password
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Teachers Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">👨‍🏫 All Teachers ({teachers.length})</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Teacher</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Classes</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {teachers.map((teacher) => (
                      <tr key={teacher.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div>
                            <div className="text-sm font-medium text-gray-900">{teacher.name}</div>
                            <div className="text-sm text-gray-500">{teacher.email}</div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">
                            Teacher
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          0 classes assigned
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                          <button 
                            onClick={() => handleEditTeacher(teacher)}
                            className="text-blue-600 hover:text-blue-900 hover:bg-blue-50 px-2 py-1 rounded mr-3 transition-colors"
                          >
                            ✏️ Edit
                          </button>
                          <button 
                            onClick={() => handleDeleteTeacher(teacher)}
                            className="text-red-600 hover:text-red-900 hover:bg-red-50 px-2 py-1 rounded mr-3 transition-colors"
                          >
                            🗑️ Delete
                          </button>
                          <button 
                            onClick={() => handleAssignClasses(teacher)}
                            className="text-purple-600 hover:text-purple-900 hover:bg-purple-50 px-2 py-1 rounded transition-colors"
                          >
                            🏫 Assign Classes
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'classes' && (
          <div className="space-y-8">
            {/* Class Management Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <StatCard 
                title="Total Classes" 
                value={classes.length}
                icon="🏫" 
                color="blue"
                subtitle="Current semester"
              />
              <StatCard 
                title="Active Schedules" 
                value={schedules.filter(s => s.is_active).length}
                icon="🗓️" 
                color="green"
                subtitle="Ongoing classes"
              />
              <StatCard 
                title="Avg. Enrollment" 
                value={classes.length ? Math.round(classes.reduce((sum, c) => sum + (c.student_count || 0), 0) / classes.length) : 0}
                icon="👥" 
                color="purple"
                subtitle="Students per class"
              />
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">⚡ Quick Class Actions</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <button 
                  onClick={() => {
                    const now = new Date();
                    setNewSchedule({
                      ...newSchedule,
                      day_of_week: now.toLocaleDateString('en-US', { weekday: 'long' }).toLowerCase(),
                      start_time: now.toTimeString().slice(0, 5)
                    });
                  }}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  ➕ Add Schedule
                </button>
                <button 
                  onClick={() => document.getElementById('create-class-modal').classList.remove('hidden')}
                  className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
                >
                  ➕ Create Class
                </button>
                <button className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">
                  🔄 Sync Schedules
                </button>
                <button className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700">
                  📄 Export Classes
                </button>
              </div>
            </div>

            {/* Add New Class */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Add New Class</h3>
              <form onSubmit={handleCreateClass} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Class Code * (e.g., CS-101)"
                  value={newClass.class_code}
                  onChange={(e) => setNewClass({...newClass, class_code: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Class Name * (e.g., Data Structures)"
                  value={newClass.class_name}
                  onChange={(e) => setNewClass({...newClass, class_name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <select
                  value={newClass.department}
                  onChange={(e) => setNewClass({...newClass, department: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                >
                  <option value="">Select Department</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="Information Technology">Information Technology</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Mechanical">Mechanical</option>
                </select>
                <input
                  type="text"
                  placeholder="Room Number"
                  value={newClass.room_number}
                  onChange={(e) => setNewClass({...newClass, room_number: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="number"
                  placeholder="Capacity"
                  value={newClass.capacity}
                  onChange={(e) => setNewClass({...newClass, capacity: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <select
                  value={newClass.semester}
                  onChange={(e) => setNewClass({...newClass, semester: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="Fall">Fall</option>
                  <option value="Spring">Spring</option>
                  <option value="Summer">Summer</option>
                </select>
                <input
                  type="number"
                  placeholder="Year"
                  value={newClass.year}
                  onChange={(e) => setNewClass({...newClass, year: parseInt(e.target.value)})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <textarea
                  placeholder="Description"
                  value={newClass.description}
                  onChange={(e) => setNewClass({...newClass, description: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 md:col-span-2 lg:col-span-3"
                  rows="2"
                />
                <button
                  type="submit"
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 md:col-span-2 lg:col-span-3"
                >
                  ➕ Create Class
                </button>
              </form>
            </div>

            {/* Add New Schedule */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Add Class Schedule</h3>
              <form onSubmit={handleCreateSchedule} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <select
                  value={newSchedule.class_code}
                  onChange={(e) => setNewSchedule({...newSchedule, class_code: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                >
                  <option value="">Select Class</option>
                  {classes.map((cls) => (
                    <option key={cls.id} value={cls.class_code}>
                      {cls.class_code} - {cls.class_name}
                    </option>
                  ))}
                </select>
                <select
                  value={newSchedule.day_of_week}
                  onChange={(e) => setNewSchedule({...newSchedule, day_of_week: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="monday">Monday</option>
                  <option value="tuesday">Tuesday</option>
                  <option value="wednesday">Wednesday</option>
                  <option value="thursday">Thursday</option>
                  <option value="friday">Friday</option>
                  <option value="saturday">Saturday</option>
                  <option value="sunday">Sunday</option>
                </select>
                <input
                  type="time"
                  value={newSchedule.start_time}
                  onChange={(e) => setNewSchedule({...newSchedule, start_time: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="time"
                  value={newSchedule.end_time}
                  onChange={(e) => setNewSchedule({...newSchedule, end_time: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="number"
                  placeholder="Duration (minutes)"
                  value={newSchedule.duration_minutes}
                  onChange={(e) => setNewSchedule({...newSchedule, duration_minutes: parseInt(e.target.value)})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="Classroom ID"
                  value={newSchedule.classroom_id}
                  onChange={(e) => setNewSchedule({...newSchedule, classroom_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <select
                  value={newSchedule.teacher_id}
                  onChange={(e) => setNewSchedule({...newSchedule, teacher_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="">Select Teacher (Optional)</option>
                  {teachers.map((teacher) => (
                    <option key={teacher.id} value={teacher.id}>
                      {teacher.name}
                    </option>
                  ))}
                </select>
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="is_active"
                    checked={newSchedule.is_active}
                    onChange={(e) => setNewSchedule({...newSchedule, is_active: e.target.checked})}
                    className="rounded border-gray-300 text-blue-600 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  />
                  <label htmlFor="is_active" className="ml-2 block text-sm text-gray-700">
                    Active
                  </label>
                </div>
                <button
                  type="submit"
                  className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 md:col-span-2 lg:col-span-4"
                >
                  ➕ Create Schedule
                </button>
              </form>
            </div>

            {/* Classes Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">🏫 All Classes ({classes.length})</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Class</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Schedule</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Enrollment</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {classes.length === 0 ? (
                      <tr>
                        <td colSpan="4" className="px-6 py-8 text-center text-gray-500">
                          <div className="text-4xl mb-2">🏫</div>
                          <p>No classes created yet</p>
                          <p className="text-sm">Create your first class to get started</p>
                        </td>
                      </tr>
                    ) : (
                      classes.map((classInfo) => (
                        <tr key={classInfo.id} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div>
                              <div className="text-sm font-medium text-gray-900">{classInfo.class_name}</div>
                              <div className="text-sm text-gray-500">{classInfo.class_code} • {classInfo.department}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="text-sm text-gray-900">{classInfo.schedule || 'No schedule'}</div>
                            <div className="text-sm text-gray-500">Room: {classInfo.room_number || 'N/A'}</div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="text-sm text-gray-900">
                              {classInfo.student_count} students / {classInfo.capacity || '∞'} capacity
                            </div>
                            <div className="text-sm text-gray-500">
                              {classInfo.teacher_count} teachers
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <button className="text-blue-600 hover:text-blue-900 hover:bg-blue-50 px-2 py-1 rounded mr-3 transition-colors">
                              ✏️ Edit
                            </button>
                            <button className="text-red-600 hover:text-red-900 hover:bg-red-50 px-2 py-1 rounded transition-colors">
                              🗑️ Delete
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'ai_analytics' && (
          <AIAnalyticsDashboard students={students} dashboardStats={dashboardStats} />
        )}

        {activeTab === 'devices' && (
          <div className="space-y-8">
            {/* Device Management Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <StatCard 
                title="Total Devices" 
                value={devices.length}
                icon="🍓" 
                color="blue"
                subtitle="Registered devices"
              />
              <StatCard 
                title="Active Devices" 
                value={devices.filter(d => d.status === 'active').length}
                icon="📡" 
                color="green"
                subtitle="Currently connected"
              />
              <StatCard 
                title="Offline Devices" 
                value={devices.filter(d => d.status !== 'active').length}
                icon="🔴" 
                color="red"
                subtitle="Need attention"
              />
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">⚡ Quick Device Actions</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <button 
                  onClick={() => document.getElementById('create-device-modal').classList.remove('hidden')}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  ➕ Register Device
                </button>
                <button className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700">
                  🔄 Refresh Status
                </button>
                <button className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">
                  📊 View Metrics
                </button>
                <button className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700">
                  📄 Export Devices
                </button>
              </div>
            </div>

            {/* Add New Device */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Register New IoT Device</h3>
              <form onSubmit={handleCreateDevice} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Device Name *"
                  value={newDevice.device_name}
                  onChange={(e) => setNewDevice({...newDevice, device_name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Classroom ID *"
                  value={newDevice.classroom_id}
                  onChange={(e) => setNewDevice({...newDevice, classroom_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Classroom Name"
                  value={newDevice.classroom_name}
                  onChange={(e) => setNewDevice({...newDevice, classroom_name: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="Location"
                  value={newDevice.location}
                  onChange={(e) => setNewDevice({...newDevice, location: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="Floor"
                  value={newDevice.floor}
                  onChange={(e) => setNewDevice({...newDevice, floor: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="text"
                  placeholder="Building"
                  value={newDevice.building}
                  onChange={(e) => setNewDevice({...newDevice, building: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <input
                  type="number"
                  placeholder="Capacity"
                  value={newDevice.capacity}
                  onChange={(e) => setNewDevice({...newDevice, capacity: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                />
                <textarea
                  placeholder="Description"
                  value={newDevice.description}
                  onChange={(e) => setNewDevice({...newDevice, description: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 md:col-span-2 lg:col-span-3"
                  rows="2"
                />
                <button
                  type="submit"
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 md:col-span-2 lg:col-span-3"
                >
                  ➕ Register Device
                </button>
              </form>
            </div>

            {/* Devices Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">🍓 All IoT Devices ({devices.length})</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Device</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Location</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {devices.length === 0 ? (
                      <tr>
                        <td colSpan="4" className="px-6 py-8 text-center text-gray-500">
                          <div className="text-4xl mb-2">🍓</div>
                          <p>No devices registered yet</p>
                          <p className="text-sm">Register your first IoT device to get started</p>
                        </td>
                      </tr>
                    ) : (
                      devices.map((device) => (
                        <tr key={device.device_id} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div>
                              <div className="text-sm font-medium text-gray-900">{device.device_name}</div>
                              <div className="text-sm text-gray-500">ID: {device.device_id}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="text-sm text-gray-900">{device.classroom_name || device.classroom_id}</div>
                            <div className="text-sm text-gray-500">{device.location || 'Unknown location'}</div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                              device.status === 'active' ? 'bg-green-100 text-green-800' :
                              device.status === 'inactive' ? 'bg-yellow-100 text-yellow-800' :
                              'bg-red-100 text-red-800'
                            }`}>
                              {device.status === 'active' ? '✅ Active' :
                               device.status === 'inactive' ? '⚠️ Inactive' : '❌ Offline'}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <button 
                              onClick={() => handleRotateApiKey(device.device_id)}
                              className="text-blue-600 hover:text-blue-900 hover:bg-blue-50 px-2 py-1 rounded mr-3 transition-colors"
                            >
                              🔑 Rotate Key
                            </button>
                            <button 
                              onClick={() => handleDeleteDevice(device)}
                              className="text-red-600 hover:text-red-900 hover:bg-red-50 px-2 py-1 rounded transition-colors"
                            >
                              🗑️ Delete
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'schedules' && (
          <div className="space-y-8">
            {/* Schedule Management Header */}
            <div className="bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-lg p-6">
              <h2 className="text-2xl font-bold mb-2">🗓️ Class Schedule & Timetable Management</h2>
              <p className="text-purple-100">
                Create class schedules to enable live attendance detection and prevent proxy attendance
              </p>
            </div>

            {/* Current Time Status */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">⏰ Current Time Status</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Current Time:</span>
                    <span className="font-medium">{new Date().toLocaleTimeString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Day:</span>
                    <span className="font-medium">{new Date().toLocaleDateString('en-US', { weekday: 'long' })}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Class Status:</span>
                    <span className={`font-medium ${
                      currentClassStatus.is_valid_time ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {currentClassStatus.is_valid_time ? '✅ Class Active' : '❌ No Active Class'}
                    </span>
                  </div>
                  {currentClassStatus.class_code && (
                    <div className="flex justify-between">
                      <span className="text-gray-600">Current Class:</span>
                      <span className="font-medium text-blue-600">{currentClassStatus.class_code}</span>
                    </div>
                  )}
                </div>
                <button
                  onClick={handleTestCurrentTime}
                  className="mt-4 w-full bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  🔍 Test Current Time for Attendance
                </button>
              </div>

              <div className="bg-white rounded-lg shadow-sm border p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">📈 Schedule Statistics</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total Schedules:</span>
                    <span className="font-bold text-blue-600">{schedules.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Active Schedules:</span>
                    <span className="font-bold text-green-600">{schedules.filter(s => s.is_active).length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Classes Today:</span>
                    <span className="font-bold text-purple-600">
                      {schedules.filter(s => s.day_of_week === new Date().toLocaleDateString('en-US', { weekday: 'long' }).toLowerCase()).length}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Weekly Hours:</span>
                    <span className="font-bold text-yellow-600">
                      {Math.round(schedules.reduce((total, s) => total + s.duration_minutes, 0) / 60)} hrs
                    </span>
                  </div>
                </div>
                <button
                  onClick={loadAllData}
                  className="mt-4 w-full bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
                >
                  🔄 Refresh Schedule Data
                </button>
                <button
                  onClick={handleCreateCurrentTimeSchedule}
                  className="mt-2 w-full bg-yellow-600 text-white px-4 py-2 rounded-lg hover:bg-yellow-700 font-medium"
                >
                  ⚡ Create Schedule for Current Time
                </button>
              </div>
            </div>

            {/* Create New Schedule */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">➕ Create New Class Schedule</h3>
              <form onSubmit={handleCreateSchedule} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Class Code (e.g., CS-101) *"
                  value={newSchedule.class_code}
                  onChange={(e) => setNewSchedule({...newSchedule, class_code: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <select
                  value={newSchedule.day_of_week}
                  onChange={(e) => setNewSchedule({...newSchedule, day_of_week: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                >
                  <option value="monday">Monday</option>
                  <option value="tuesday">Tuesday</option>
                  <option value="wednesday">Wednesday</option>
                  <option value="thursday">Thursday</option>
                  <option value="friday">Friday</option>
                  <option value="saturday">Saturday</option>
                  <option value="sunday">Sunday</option>
                </select>
                <input
                  type="time"
                  placeholder="Start Time *"
                  value={newSchedule.start_time}
                  onChange={(e) => setNewSchedule({...newSchedule, start_time: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="time"
                  placeholder="End Time *"
                  value={newSchedule.end_time}
                  onChange={(e) => {
                    const startTime = new Date(`1970-01-01T${newSchedule.start_time}:00`)
                    const endTime = new Date(`1970-01-01T${e.target.value}:00`)
                    const duration = Math.round((endTime - startTime) / (1000 * 60))
                    setNewSchedule({
                      ...newSchedule, 
                      end_time: e.target.value,
                      duration_minutes: duration > 0 ? duration : 90
                    })
                  }}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <input
                  type="number"
                  placeholder="Duration (minutes) *"
                  value={newSchedule.duration_minutes}
                  onChange={(e) => setNewSchedule({...newSchedule, duration_minutes: parseInt(e.target.value)})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  min="30"
                  max="240"
                  required
                />
                <input
                  type="text"
                  placeholder="Classroom ID (e.g., ROOM_A_101) *"
                  value={newSchedule.classroom_id}
                  onChange={(e) => setNewSchedule({...newSchedule, classroom_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
                <select
                  value={newSchedule.teacher_id}
                  onChange={(e) => setNewSchedule({...newSchedule, teacher_id: e.target.value})}
                  className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="">Select Teacher (Optional)</option>
                  {teachers.map(teacher => (
                    <option key={teacher.id} value={teacher.id}>{teacher.name}</option>
                  ))}
                </select>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={newSchedule.is_active}
                    onChange={(e) => setNewSchedule({...newSchedule, is_active: e.target.checked})}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <label className="text-sm text-gray-700">Schedule Active</label>
                </div>
                <button
                  type="submit"
                  className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 col-span-full"
                >
                  🗓️ Create Class Schedule
                </button>
              </form>
            </div>

            {/* All Schedules Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">📋 All Class Schedules ({schedules.length})</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Class Details</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Schedule</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Classroom</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {schedules.length === 0 ? (
                      <tr>
                        <td colSpan={5} className="px-6 py-8 text-center text-gray-500">
                          <div className="text-4xl mb-2">🗓️</div>
                          <p>No class schedules created yet</p>
                          <p className="text-sm">Create your first schedule to enable live attendance detection</p>
                        </td>
                      </tr>
                    ) : (
                      schedules.map((schedule) => (
                        <tr key={schedule.id} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div>
                              <div className="text-sm font-medium text-gray-900">{schedule.class_code}</div>
                              <div className="text-sm text-gray-500">Class ID: {schedule.class_id}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div>
                              <div className="text-sm font-medium text-gray-900">
                                {schedule.day_of_week.charAt(0).toUpperCase() + schedule.day_of_week.slice(1)}
                              </div>
                              <div className="text-sm text-gray-500">
                                {schedule.start_time} - {schedule.end_time} ({schedule.duration_minutes}m)
                              </div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="text-sm text-gray-900">{schedule.classroom_id}</div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                              schedule.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                            }`}>
                              {schedule.is_active ? '✅ Active' : '⏸️ Inactive'}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <button 
                              onClick={() => handleDeleteSchedule(schedule.id)}
                              className="text-red-600 hover:text-red-900 hover:bg-red-50 px-2 py-1 rounded transition-colors"
                            >
                              🗑️ Delete
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            {/* How to Use Guide */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
              <h3 className="text-lg font-semibold text-blue-800 mb-4">📚 How to Use Class Schedules</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h4 className="font-medium text-blue-700 mb-2">✅ What This Enables:</h4>
                  <ul className="text-sm text-blue-600 space-y-1">
                    <li>• Live attendance detection only during scheduled class times</li>
                    <li>• Prevents attendance marking outside class hours</li>
                    <li>• Automatic proxy detection through time validation</li>
                    <li>• Real-time class status monitoring</li>
                  </ul>
                </div>
                <div>
                  <h4 className="font-medium text-blue-700 mb-2">🚀 Quick Steps:</h4>
                  <ol className="text-sm text-blue-600 space-y-1">
                    <li>1. Create class schedules for your courses</li>
                    <li>2. Set correct classroom IDs matching your Pi devices</li>
                    <li>3. Test current time status using the button above</li>
                    <li>4. Pi devices will only accept attendance during scheduled times</li>
                  </ol>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'pi-connection' && (
          <PiConnectionManager devices={devices} />
        )}

        {/* Add modals for forms */}
        <div id="create-class-modal" className="hidden fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3 text-center">
              <h3 className="text-lg leading-6 font-medium text-gray-900">Create New Class</h3>
              <div className="mt-2 px-7 py-3">
                <p className="text-sm text-gray-500">Modal content would go here</p>
              </div>
              <div className="items-center px-4 py-3">
                <button
                  onClick={() => document.getElementById('create-class-modal').classList.add('hidden')}
                  className="px-4 py-2 bg-blue-500 text-white text-base font-medium rounded-md w-full shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-300"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>

        <div id="create-device-modal" className="hidden fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3 text-center">
              <h3 className="text-lg leading-6 font-medium text-gray-900">Register New Device</h3>
              <div className="mt-2 px-7 py-3">
                <p className="text-sm text-gray-500">Modal content would go here</p>
              </div>
              <div className="items-center px-4 py-3">
                <button
                  onClick={() => document.getElementById('create-device-modal').classList.add('hidden')}
                  className="px-4 py-2 bg-blue-500 text-white text-base font-medium rounded-md w-full shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-300"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
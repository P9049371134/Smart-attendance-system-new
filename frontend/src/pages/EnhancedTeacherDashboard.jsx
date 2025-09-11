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
} from 'chart.js'
import { Bar, Line } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend
)

export default function EnhancedTeacherDashboard({ me }) {
  const [activeTab, setActiveTab] = useState('classes')
  const [loading, setLoading] = useState(false)
  
  // Data states
  const [myClasses, setMyClasses] = useState([])
  const [selectedClass, setSelectedClass] = useState(null)
  const [classAttendance, setClassAttendance] = useState([])
  const [analytics, setAnalytics] = useState({})
  const [studentsAtRisk, setStudentsAtRisk] = useState([])
  
  // RFID Approval states
  const [pendingRFIDApprovals, setPendingRFIDApprovals] = useState([])
  const [rfidApprovalStats, setRfidApprovalStats] = useState({})

  useEffect(() => {
    loadTeacherData()
    // Set up polling for RFID approvals every 10 seconds
    const interval = setInterval(loadPendingRFIDApprovals, 10000)
    return () => clearInterval(interval)
  }, [me.id])

  const loadTeacherData = async () => {
    try {
      setLoading(true)
      
      // Load teacher's assigned classes (mock data for now)
      const mockClasses = [
        {
          id: 'CS101',
          name: 'Computer Science 101',
          department: 'Computer Science',
          students_count: 45,
          schedule: 'Mon, Wed, Fri - 10:00 AM',
          attendance_rate: 82.5
        },
        {
          id: 'CS201', 
          name: 'Data Structures',
          department: 'Computer Science',
          students_count: 38,
          schedule: 'Tue, Thu - 2:00 PM',
          attendance_rate: 75.3
        },
        {
          id: 'CS301',
          name: 'Database Systems',
          department: 'Computer Science', 
          students_count: 42,
          schedule: 'Mon, Wed, Fri - 2:00 PM',
          attendance_rate: 88.1
        }
      ]
      
      setMyClasses(mockClasses)
      
      // Load overall attendance data
      const { data: attendanceData } = await api.get('/attendance/class')
      setClassAttendance(attendanceData.attendance || [])
      
      // Calculate students at risk (attendance < 75%)
      const atRiskStudents = attendanceData.attendance?.filter(student => {
        const rate = student.total_records > 0 ? (student.present_count / student.total_records) * 100 : 0
        return rate < 75
      }) || []
      
      setStudentsAtRisk(atRiskStudents)
      
      // Calculate analytics
      const analyticsData = {
        total_classes: mockClasses.length,
        average_attendance: mockClasses.reduce((sum, cls) => sum + cls.attendance_rate, 0) / mockClasses.length,
        students_at_risk: atRiskStudents.length,
        best_performing_class: mockClasses.reduce((best, cls) => 
          cls.attendance_rate > (best?.attendance_rate || 0) ? cls : best
        )
      }
      
      setAnalytics(analyticsData)
      
      // Load RFID approval data
      await loadPendingRFIDApprovals()
      await loadRFIDApprovalStats()
      
    } catch (error) {
      console.error('Error loading teacher data:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadPendingRFIDApprovals = async () => {
    try {
      const { data } = await api.get('/attendance/rfid-approvals/pending')
      setPendingRFIDApprovals(data.pending_approvals || [])
    } catch (error) {
      console.error('Error loading RFID approvals:', error)
      setPendingRFIDApprovals([])
    }
  }

  const loadRFIDApprovalStats = async () => {
    try {
      const { data } = await api.get('/attendance/rfid-approvals/stats')
      setRfidApprovalStats(data)
    } catch (error) {
      console.error('Error loading RFID stats:', error)
      setRfidApprovalStats({})
    }
  }

  const handleRFIDApproval = async (approvalId, approved, comment = '') => {
    try {
      const endpoint = approved ? 'approve' : 'reject'
      await api.post(`/attendance/rfid-approvals/${approvalId}/${endpoint}`, {
        teacher_id: me.id,
        approved: approved,
        teacher_comment: comment
      })
      
      // Reload pending approvals
      await loadPendingRFIDApprovals()
      await loadRFIDApprovalStats()
      
      // Show success message
      alert(approved ? 'RFID attendance approved successfully!' : 'RFID attendance rejected.')
      
    } catch (error) {
      console.error('Error processing RFID approval:', error)
      alert('Failed to process RFID approval. Please try again.')
    }
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const handleClassSelect = (classInfo) => {
    setSelectedClass(classInfo)
    setActiveTab('attendance')
  }

  const handleExportClassReport = (classId) => {
    // Filter students for this class (simplified for demo)
    const classStudents = classAttendance.filter(student => 
      student.user.email.includes('student') // Mock filter
    )
    
    const csvData = [
      ['Student Name', 'Email', 'Total Classes', 'Present', 'Attendance Rate', 'Status'],
      ...classStudents.map(student => [
        student.user.name,
        student.user.email,
        student.total_records,
        student.present_count,
        `${((student.present_count / student.total_records) * 100).toFixed(1)}%`,
        student.latest?.status || 'Unknown'
      ])
    ]
    
    const csv = csvData.map(row => row.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${classId}_attendance_report.csv`
    a.click()
    window.URL.revokeObjectURL(url)
  }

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

  if (loading && myClasses.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading teacher dashboard...</p>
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
                👨‍🏫 Teacher Dashboard
              </h1>
              <p className="text-sm text-gray-600">
                Welcome back, {me?.name || me?.email} • Class Supervision
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <p className="text-sm text-gray-600">My Classes</p>
                <p className="text-lg font-semibold text-green-600">{myClasses.length}</p>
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
              { id: 'classes', name: '🏫 My Classes', icon: '🏫' },
              { id: 'attendance', name: '📊 Class Attendance', icon: '📊' },
              { id: 'rfid-approvals', name: '🏷️ RFID Approvals', icon: '🏷️' },
              { id: 'reports', name: '📈 Reports & Analytics', icon: '📈' },
              { id: 'students', name: '👥 Student Details', icon: '👥' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-green-500 text-green-600'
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
        {activeTab === 'classes' && (
          <div className="space-y-8">
            {/* Overview Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatCard 
                title="Total Classes" 
                value={analytics.total_classes || 0}
                icon="🏫" 
                color="green"
                subtitle="Assigned to you"
              />
              <StatCard 
                title="Average Attendance" 
                value={`${(analytics.average_attendance || 0).toFixed(1)}%`}
                icon="📊" 
                color="blue"
                subtitle="Across all classes"
              />
              <StatCard 
                title="Students at Risk" 
                value={analytics.students_at_risk || 0}
                icon="⚠️" 
                color="red"
                subtitle="< 75% attendance"
              />
              <StatCard 
                title="Best Class" 
                value={analytics.best_performing_class?.attendance_rate?.toFixed(1) + '%' || 'N/A'}
                icon="🏆" 
                color="yellow"
                subtitle={analytics.best_performing_class?.name || 'None'}
              />
            </div>

            {/* My Classes Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {myClasses.map((classInfo) => (
                <div key={classInfo.id} className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-800">{classInfo.name}</h3>
                      <p className="text-sm text-gray-600">📚 {classInfo.id}</p>
                      <p className="text-sm text-gray-600">🏢 {classInfo.department}</p>
                    </div>
                    <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                      classInfo.attendance_rate >= 80 ? 'bg-green-100 text-green-800' :
                      classInfo.attendance_rate >= 70 ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {classInfo.attendance_rate.toFixed(1)}%
                    </div>
                  </div>
                  
                  <div className="space-y-2 mb-4">
                    <p className="text-sm text-gray-600">👥 {classInfo.students_count} Students</p>
                    <p className="text-sm text-gray-600">🕐 {classInfo.schedule}</p>
                  </div>
                  
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleClassSelect(classInfo)}
                      className="flex-1 bg-green-600 text-white px-3 py-2 rounded text-sm hover:bg-green-700"
                    >
                      📊 View Attendance
                    </button>
                    <button
                      onClick={() => handleExportClassReport(classInfo.id)}
                      className="flex-1 bg-blue-600 text-white px-3 py-2 rounded text-sm hover:bg-blue-700"
                    >
                      📋 Export Report
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'attendance' && (
          <div className="space-y-8">
            {selectedClass && (
              <div className="bg-white rounded-lg shadow-sm border p-6">
                <div className="flex justify-between items-center mb-6">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-800">
                      📊 {selectedClass.name} - Live Attendance
                    </h3>
                    <p className="text-gray-600">Real-time student presence monitoring</p>
                  </div>
                  <button
                    onClick={() => setSelectedClass(null)}
                    className="text-gray-500 hover:text-gray-700"
                  >
                    ✕ Close
                  </button>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                  <div className="bg-green-50 p-4 rounded-lg">
                    <p className="text-green-800 font-medium">✅ Present Students</p>
                    <p className="text-2xl font-bold text-green-600">
                      {Math.floor(selectedClass.students_count * selectedClass.attendance_rate / 100)}
                    </p>
                  </div>
                  <div className="bg-red-50 p-4 rounded-lg">
                    <p className="text-red-800 font-medium">❌ Absent Students</p>
                    <p className="text-2xl font-bold text-red-600">
                      {selectedClass.students_count - Math.floor(selectedClass.students_count * selectedClass.attendance_rate / 100)}
                    </p>
                  </div>
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <p className="text-blue-800 font-medium">📈 Attendance Rate</p>
                    <p className="text-2xl font-bold text-blue-600">{selectedClass.attendance_rate.toFixed(1)}%</p>
                  </div>
                </div>
              </div>
            )}

            {/* Class Attendance Table */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold text-gray-800">
                  👥 {selectedClass ? `${selectedClass.name} Students` : 'All Students'}
                </h3>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Student</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Today Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Overall Rate</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Classes</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Last Seen</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {classAttendance.map((student, index) => {
                      const attendanceRate = student.total_records > 0 ? 
                        ((student.present_count / student.total_records) * 100) : 0
                      
                      return (
                        <tr key={index} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div>
                              <div className="text-sm font-medium text-gray-900">
                                {student.user.name}
                              </div>
                              <div className="text-sm text-gray-500">{student.user.email}</div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                              student.latest?.status === 'present' ? 'bg-green-100 text-green-800' :
                              student.latest?.status === 'absent' ? 'bg-red-100 text-red-800' :
                              'bg-gray-100 text-gray-800'
                            }`}>
                              {student.latest?.status === 'present' ? '✅ Present' :
                               student.latest?.status === 'absent' ? '❌ Absent' : '❓ Unknown'}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className={`text-sm font-medium ${
                              attendanceRate >= 75 ? 'text-green-600' : 
                              attendanceRate >= 60 ? 'text-yellow-600' : 'text-red-600'
                            }`}>
                              {attendanceRate.toFixed(1)}%
                              {attendanceRate < 75 && (
                                <span className="ml-1 text-xs">⚠️</span>
                              )}
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {student.present_count}/{student.total_records}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {student.latest?.timestamp ? 
                              new Date(student.latest.timestamp).toLocaleDateString() : 'Never'
                            }
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'rfid-approvals' && (
          <div className="space-y-8">
            {/* RFID Approval Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatCard 
                title="Pending Approvals" 
                value={rfidApprovalStats.pending_count || 0}
                icon="⏳" 
                color="yellow"
                subtitle="Waiting for decision"
              />
              <StatCard 
                title="Approved Today" 
                value={rfidApprovalStats.approved_count || 0}
                icon="✅" 
                color="green"
                subtitle="Successfully approved"
              />
              <StatCard 
                title="Rejected Today" 
                value={rfidApprovalStats.rejected_count || 0}
                icon="❌" 
                color="red"
                subtitle="Denied requests"
              />
              <StatCard 
                title="Approval Rate" 
                value={`${rfidApprovalStats.approval_rate || 0}%`}
                icon="📊" 
                color="blue"
                subtitle="Overall success rate"
              />
            </div>

            {/* Pending RFID Approval Requests */}
            <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
              <div className="px-6 py-4 border-b bg-yellow-50">
                <div className="flex justify-between items-center">
                  <h3 className="text-lg font-semibold text-gray-800">🏷️ Pending RFID Approval Requests</h3>
                  <div className="flex items-center space-x-2">
                    <span className="bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full text-sm font-medium">
                      {pendingRFIDApprovals.length} Pending
                    </span>
                    <button 
                      onClick={loadPendingRFIDApprovals}
                      className="bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700"
                    >
                      🔄 Refresh
                    </button>
                  </div>
                </div>
              </div>
              
              {pendingRFIDApprovals.length === 0 ? (
                <div className="text-center py-12 text-gray-500">
                  <div className="text-4xl mb-4">🏷️</div>
                  <p className="text-lg">No pending RFID approvals</p>
                  <p className="text-sm">When students use RFID cards, approval requests will appear here</p>
                </div>
              ) : (
                <div className="divide-y divide-gray-200">
                  {pendingRFIDApprovals.map((approval) => (
                    <div key={approval.id} className="p-6 hover:bg-gray-50">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3 mb-3">
                            <div className="bg-blue-100 p-2 rounded-full">
                              <span className="text-blue-600 text-lg">👤</span>
                            </div>
                            <div>
                              <h4 className="text-lg font-semibold text-gray-800">{approval.student_name}</h4>
                              <p className="text-sm text-gray-600">{approval.student_email}</p>
                            </div>
                            <div className="bg-yellow-100 px-3 py-1 rounded-full">
                              <span className="text-yellow-800 text-sm font-medium">⏳ Pending Approval</span>
                            </div>
                          </div>
                          
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                            <div>
                              <p className="text-xs text-gray-500 uppercase tracking-wide">Classroom</p>
                              <p className="text-sm font-medium text-gray-800">{approval.classroom_id}</p>
                            </div>
                            <div>
                              <p className="text-xs text-gray-500 uppercase tracking-wide">RFID Tag</p>
                              <p className="text-sm font-medium text-gray-800">{approval.rfid_tag}</p>
                            </div>
                            <div>
                              <p className="text-xs text-gray-500 uppercase tracking-wide">Time</p>
                              <p className="text-sm font-medium text-gray-800">
                                {new Date(approval.timestamp).toLocaleTimeString()}
                              </p>
                            </div>
                            <div>
                              <p className="text-xs text-gray-500 uppercase tracking-wide">Device</p>
                              <p className="text-sm font-medium text-gray-800">{approval.device_id}</p>
                            </div>
                          </div>
                          
                          <div className="bg-blue-50 p-3 rounded-lg mb-4">
                            <p className="text-sm text-blue-800">
                              <strong>Reason:</strong> {approval.reason}
                            </p>
                          </div>
                        </div>
                        
                        <div className="flex flex-col space-y-2 ml-6">
                          <button
                            onClick={() => {
                              const comment = prompt('Add approval comment (optional):')
                              handleRFIDApproval(approval.id, true, comment || '')
                            }}
                            className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 font-medium"
                          >
                            ✅ Approve
                          </button>
                          <button
                            onClick={() => {
                              const reason = prompt('Why are you rejecting this request?', 'Not in classroom')
                              if (reason) handleRFIDApproval(approval.id, false, reason)
                            }}
                            className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 font-medium"
                          >
                            ❌ Reject
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* RFID System Information */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">ℹ️ RFID Backup System Information</h3>
              <div className="bg-blue-50 border-l-4 border-blue-400 p-4 mb-4">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <span className="text-blue-400 text-xl">🏷️</span>
                  </div>
                  <div className="ml-3">
                    <h4 className="text-sm font-medium text-blue-800">When do students use RFID?</h4>
                    <div className="mt-2 text-sm text-blue-700">
                      <ul className="list-disc pl-5 space-y-1">
                        <li>WiFi detection fails (device not connected to classroom WiFi)</li>
                        <li>Bluetooth detection fails (device not discoverable or out of range)</li>
                        <li>Student doesn't have registered devices</li>
                        <li>As a manual backup when automatic methods don't work</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-green-50 p-4 rounded-lg border border-green-200">
                  <h4 className="font-medium text-green-800 mb-2">✅ Approval Guidelines</h4>
                  <ul className="text-sm text-green-700 space-y-1">
                    <li>• Student is physically present in classroom</li>
                    <li>• RFID scan timestamp is reasonable</li>
                    <li>• Student explanation is valid</li>
                  </ul>
                </div>
                
                <div className="bg-red-50 p-4 rounded-lg border border-red-200">
                  <h4 className="font-medium text-red-800 mb-2">❌ Rejection Reasons</h4>
                  <ul className="text-sm text-red-700 space-y-1">
                    <li>• Student not physically present</li>
                    <li>• Suspicious timing or location</li>
                    <li>• Fraudulent activity suspected</li>
                  </ul>
                </div>
                
                <div className="bg-yellow-50 p-4 rounded-lg border border-yellow-200">
                  <h4 className="font-medium text-yellow-800 mb-2">⚠️ Important Notes</h4>
                  <ul className="text-sm text-yellow-700 space-y-1">
                    <li>• Approvals are logged for audit</li>
                    <li>• Students get notified of decisions</li>
                    <li>• False approvals affect attendance accuracy</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'reports' && (
          <div className="space-y-8">
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-6">📈 Class Analytics & Reports</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Weekly Attendance Chart */}
                <div>
                  <h4 className="text-lg font-medium mb-4">📊 Weekly Attendance Trends</h4>
                  <div className="h-64">
                    <Line 
                      data={{
                        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Current'],
                        datasets: [{
                          label: 'CS101',
                          data: [82, 85, 78, 88, 82.5],
                          borderColor: 'rgb(59, 130, 246)',
                          backgroundColor: 'rgba(59, 130, 246, 0.1)',
                          tension: 0.4
                        }, {
                          label: 'CS201',
                          data: [75, 72, 78, 73, 75.3],
                          borderColor: 'rgb(239, 68, 68)',
                          backgroundColor: 'rgba(239, 68, 68, 0.1)',
                          tension: 0.4
                        }, {
                          label: 'CS301',
                          data: [88, 92, 85, 90, 88.1],
                          borderColor: 'rgb(34, 197, 94)',
                          backgroundColor: 'rgba(34, 197, 94, 0.1)',
                          tension: 0.4
                        }]
                      }}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                          legend: {
                            position: 'top',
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

                {/* Class Performance Comparison */}
                <div>
                  <h4 className="text-lg font-medium mb-4">📋 Class Performance Comparison</h4>
                  <div className="h-64">
                    <Bar 
                      data={{
                        labels: myClasses.map(c => c.id),
                        datasets: [{
                          label: 'Attendance Rate %',
                          data: myClasses.map(c => c.attendance_rate),
                          backgroundColor: myClasses.map(c => 
                            c.attendance_rate >= 80 ? 'rgba(34, 197, 94, 0.8)' :
                            c.attendance_rate >= 75 ? 'rgba(234, 179, 8, 0.8)' :
                            'rgba(239, 68, 68, 0.8)'
                          ),
                          borderColor: myClasses.map(c => 
                            c.attendance_rate >= 80 ? 'rgb(34, 197, 94)' :
                            c.attendance_rate >= 75 ? 'rgb(234, 179, 8)' :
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

              {/* Export Options */}
              <div className="mt-8 pt-6 border-t">
                <h4 className="text-lg font-medium mb-4">📋 Export Options</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <button className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700">
                    📊 Weekly Report
                  </button>
                  <button className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
                    📈 Monthly Summary
                  </button>
                  <button className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">
                    📋 Class Comparison
                  </button>
                  <button className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700">
                    📄 Full Export
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'students' && (
          <div className="space-y-8">
            {/* Students at Risk */}
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">⚠️ Students at Risk (&lt; 75% Attendance)</h3>
              
              {studentsAtRisk.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <div className="text-4xl mb-2">🎉</div>
                  <p>No students at risk!</p>
                  <p className="text-sm">All students have good attendance</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {studentsAtRisk.map((student, index) => {
                    const attendanceRate = ((student.present_count / student.total_records) * 100)
                    return (
                      <div key={index} className="border border-red-200 bg-red-50 p-4 rounded-lg">
                        <div className="flex justify-between items-start mb-2">
                          <h4 className="font-medium text-gray-800">{student.user.name}</h4>
                          <span className="text-red-600 font-bold">{attendanceRate.toFixed(1)}%</span>
                        </div>
                        <p className="text-sm text-gray-600 mb-2">{student.user.email}</p>
                        <p className="text-sm text-gray-600">
                          {student.present_count}/{student.total_records} classes attended
                        </p>
                        <button className="mt-2 bg-red-600 text-white px-3 py-1 rounded text-sm hover:bg-red-700">
                          📧 Send Alert
                        </button>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
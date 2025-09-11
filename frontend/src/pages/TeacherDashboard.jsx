import React, { useEffect, useState } from 'react'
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

export default function TeacherDashboard({ me }) {
  const [rows, setRows] = useState([])
  const [activeTab, setActiveTab] = useState('overview')
  const [analytics, setAnalytics] = useState(null)
  const [selectedStudent, setSelectedStudent] = useState(null)

  async function load() {
    try {
      const { data } = await api.get('/attendance/class')
      setRows(data.attendance || [])
      
      // Calculate analytics
      const analyticsData = calculateAnalytics(data.attendance || [])
      setAnalytics(analyticsData)
    } catch (error) {
      console.error('Error loading class attendance:', error)
    }
  }
  
  useEffect(() => { 
    load()
    const id = setInterval(load, 30000) // Update every 30 seconds
    return () => clearInterval(id)
  }, [])

  const calculateAnalytics = (attendance) => {
    const totalStudents = attendance.length
    const presentToday = attendance.filter(s => s.latest?.status === 'present').length
    const absentToday = totalStudents - presentToday
    const lowAttendanceStudents = attendance.filter(s => {
      const rate = s.total_records > 0 ? (s.present_count / s.total_records) * 100 : 0
      return rate < 75
    })

    // Weekly trends (mock data for demo)
    const weeklyData = {
      labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
      datasets: [{
        label: 'Average Attendance %',
        data: [85, 78, 82, 88],
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.5)',
      }]
    }

    // Student performance data
    const studentPerformance = {
      labels: attendance.map(s => s.user.name),
      datasets: [{
        label: 'Attendance Rate %',
        data: attendance.map(s => {
          return s.total_records > 0 ? Math.round((s.present_count / s.total_records) * 100) : 0
        }),
        backgroundColor: attendance.map(s => {
          const rate = s.total_records > 0 ? (s.present_count / s.total_records) * 100 : 0
          return rate >= 75 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)'
        }),
      }]
    }

    return {
      totalStudents,
      presentToday,
      absentToday,
      attendanceRate: totalStudents > 0 ? Math.round((presentToday / totalStudents) * 100) : 0,
      lowAttendanceStudents,
      weeklyData,
      studentPerformance
    }
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const exportToCSV = () => {
    const csvContent = generateCSV(rows)
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.style.display = 'none'
    a.href = url
    a.download = `attendance_${new Date().toISOString().split('T')[0]}.csv`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
  }

  const generateCSV = (data) => {
    const headers = ['Name', 'Email', 'Total Records', 'Present', 'Absent', 'Attendance Rate', 'Last Seen', 'Status']
    const csvRows = [headers.join(',')]
    
    data.forEach(student => {
      const rate = student.total_records > 0 ? Math.round((student.present_count / student.total_records) * 100) : 0
      const lastSeen = student.latest ? new Date(student.latest.timestamp).toLocaleString() : 'Never'
      const status = student.latest?.status || 'Absent'
      
      const row = [
        `"${student.user.name}"`,
        `"${student.user.email}"`,
        student.total_records,
        student.present_count,
        student.absent_count,
        `${rate}%`,
        `"${lastSeen}"`,
        `"${status}"`
      ]
      csvRows.push(row.join(','))
    })
    
    return csvRows.join('\n')
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow p-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <h1 className="font-bold text-xl text-green-600">Teacher Dashboard</h1>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">{me?.name || 'Teacher'} &bull; Class Overview</span>
            <button 
              onClick={exportToCSV}
              className="bg-green-500 text-white px-3 py-1 rounded hover:bg-green-600"
            >
              Export CSV
            </button>
            <button 
              onClick={handleLogout}
              className="bg-red-500 text-white px-3 py-1 rounded hover:bg-red-600"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto p-6">
        {/* Analytics Cards */}
        {analytics && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <StatCard 
              title="Total Students" 
              value={analytics.totalStudents} 
              color="blue" 
            />
            <StatCard 
              title="Present Today" 
              value={analytics.presentToday} 
              color="green" 
            />
            <StatCard 
              title="Absent Today" 
              value={analytics.absentToday} 
              color="red" 
            />
            <StatCard 
              title="Attendance Rate" 
              value={`${analytics.attendanceRate}%`} 
              color="purple" 
            />
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="bg-white rounded-lg shadow mb-6">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8 px-6">
              {[
                { id: 'overview', name: 'Class Overview' },
                { id: 'analytics', name: 'Analytics' },
                { id: 'individual', name: 'Individual Students' }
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
            </nav>
          </div>

          <div className="p-6">
            {activeTab === 'overview' && <OverviewTab rows={rows} analytics={analytics} />}
            {activeTab === 'analytics' && <AnalyticsTab analytics={analytics} />}
            {activeTab === 'individual' && (
              <IndividualTab 
                rows={rows} 
                selectedStudent={selectedStudent}
                setSelectedStudent={setSelectedStudent}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, color }) {
  const colors = {
    blue: 'border-blue-500 text-blue-600',
    green: 'border-green-500 text-green-600',
    red: 'border-red-500 text-red-600',
    purple: 'border-purple-500 text-purple-600'
  }

  return (
    <div className={`bg-white rounded-lg shadow p-6 border-l-4 ${colors[color]}`}>
      <div className="text-gray-600 text-sm">{title}</div>
      <div className="text-3xl font-bold mt-2">{value}</div>
    </div>
  )
}

function OverviewTab({ rows, analytics }) {
  return (
    <div className="space-y-6">
      {/* Low Attendance Alert */}
      {analytics && analytics.lowAttendanceStudents.length > 0 && (
        <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4">
          <div className="flex">
            <div className="ml-3">
              <p className="text-sm text-yellow-700">
                <strong>&#9888; Attention:</strong> {analytics.lowAttendanceStudents.length} student(s) have attendance below 75%
              </p>
              <ul className="mt-2 text-sm text-yellow-600">
                {analytics.lowAttendanceStudents.map((student, idx) => (
                  <li key={idx}>&bull; {student.user.name}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Class Table */}
      <div className="bg-white rounded shadow overflow-x-auto">
        <table className="w-full">
          <thead className="border-b bg-gray-50">
            <tr>
              <th className="text-left p-3">Student</th>
              <th className="text-left p-3">Email</th>
              <th className="text-left p-3">Total Records</th>
              <th className="text-left p-3">Present/Absent</th>
              <th className="text-left p-3">Rate</th>
              <th className="text-left p-3">Latest</th>
              <th className="text-left p-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({user, latest, total_records, present_count, absent_count}) => {
              const rate = total_records > 0 ? Math.round((present_count / total_records) * 100) : 0
              return (
                <tr key={user.id} className="border-b hover:bg-gray-50">
                  <td className="p-3 font-medium">{user.name}</td>
                  <td className="p-3 text-gray-600">{user.email}</td>
                  <td className="p-3">{total_records}</td>
                  <td className="p-3">
                    <span className="text-green-600 font-semibold">{present_count}</span>
                    {" / "}
                    <span className="text-red-600 font-semibold">{absent_count}</span>
                  </td>
                  <td className="p-3">
                    <span className={`font-semibold ${
                      rate >= 75 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {rate}%
                    </span>
                  </td>
                  <td className="p-3 text-sm text-gray-500">
                    {latest ? new Date(latest.timestamp).toLocaleString() : 'Never'}
                  </td>
                  <td className={`p-3 font-semibold ${
                    latest && latest.status==='present' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {latest ? latest.status.toUpperCase() : 'ABSENT'}
                  </td>
                </tr>
              )
            })}
            {!rows.length && (
              <tr>
                <td className="p-4 text-gray-500 text-center" colSpan="7">
                  No students found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function AnalyticsTab({ analytics }) {
  if (!analytics) {
    return <div className="text-center text-gray-500">Loading analytics...</div>
  }

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Attendance Analytics'
      },
    },
  }

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Weekly Trends */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-lg font-semibold mb-4">Weekly Attendance Trends</h3>
          <Line data={analytics.weeklyData} options={chartOptions} />
        </div>

        {/* Student Performance */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-lg font-semibold mb-4">Student Attendance Rates</h3>
          <Bar data={analytics.studentPerformance} options={chartOptions} />
        </div>
      </div>

      {/* Summary Stats */}
      <div className="bg-white p-6 rounded-lg border">
        <h3 className="text-lg font-semibold mb-4">Class Summary</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-gray-50 rounded">
            <div className="text-2xl font-bold text-green-600">
              {analytics.totalStudents - analytics.lowAttendanceStudents.length}
            </div>
            <div className="text-sm text-gray-600">Students with Good Attendance (&gt;=75%)</div>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded">
            <div className="text-2xl font-bold text-red-600">
              {analytics.lowAttendanceStudents.length}
            </div>
            <div className="text-sm text-gray-600">Students with Low Attendance (&lt;75%)</div>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded">
            <div className="text-2xl font-bold text-blue-600">
              {analytics.attendanceRate}%
            </div>
            <div className="text-sm text-gray-600">Overall Class Attendance Today</div>
          </div>
        </div>
      </div>
    </div>
  )
}

function IndividualTab({ rows, selectedStudent, setSelectedStudent }) {
  const handleStudentSelect = async (student) => {
    try {
      const response = await api.get(`/attendance/analytics/${student.user.id}?days=30`)
      setSelectedStudent({
        ...student,
        analytics: response.data
      })
    } catch (error) {
      console.error('Error loading student analytics:', error)
    }
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Student List */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-semibold mb-4">Select Student</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {rows.map((student) => {
              const rate = student.total_records > 0 ? 
                Math.round((student.present_count / student.total_records) * 100) : 0
              
              return (
                <button
                  key={student.user.id}
                  onClick={() => handleStudentSelect(student)}
                  className={`w-full text-left p-3 rounded border hover:bg-white transition-colors ${
                    selectedStudent?.user.id === student.user.id ? 'bg-white border-blue-500' : 'bg-gray-100'
                  }`}
                >
                  <div className="font-medium">{student.user.name}</div>
                  <div className="text-sm text-gray-600">
                    Attendance: <span className={rate >= 75 ? 'text-green-600' : 'text-red-600'}>
                      {rate}%
                    </span>
                  </div>
                </button>
              )
            })}
          </div>
        </div>

        {/* Student Details */}
        <div className="lg:col-span-2">
          {selectedStudent ? (
            <div className="space-y-6">
              <div className="bg-white p-6 rounded-lg border">
                <h3 className="text-lg font-semibold mb-4">
                  {selectedStudent.user.name} - Detailed Analytics
                </h3>
                
                {selectedStudent.analytics && (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                    <div className="text-center p-4 bg-green-50 rounded">
                      <div className="text-2xl font-bold text-green-600">
                        {selectedStudent.analytics.present_count}
                      </div>
                      <div className="text-sm text-gray-600">Days Present</div>
                    </div>
                    <div className="text-center p-4 bg-red-50 rounded">
                      <div className="text-2xl font-bold text-red-600">
                        {selectedStudent.analytics.total_records - selectedStudent.analytics.present_count}
                      </div>
                      <div className="text-sm text-gray-600">Days Absent</div>
                    </div>
                    <div className="text-center p-4 bg-blue-50 rounded">
                      <div className="text-2xl font-bold text-blue-600">
                        {selectedStudent.analytics.attendance_rate}%
                      </div>
                      <div className="text-sm text-gray-600">Attendance Rate</div>
                    </div>
                  </div>
                )}

                {selectedStudent.analytics?.low_attendance_alert && (
                  <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4">
                    <p className="text-yellow-700">
                      &#9888; <strong>Alert:</strong> This student's attendance is below 75%
                    </p>
                  </div>
                )}

                <div className="bg-gray-50 p-4 rounded">
                  <h4 className="font-medium mb-2">Recent Activity</h4>
                  <div className="text-sm text-gray-600">
                    Last seen: {selectedStudent.latest ? 
                      new Date(selectedStudent.latest.timestamp).toLocaleString() : 'Never'
                    }
                  </div>
                  <div className="text-sm text-gray-600">
                    Status: <span className={selectedStudent.latest?.status === 'present' ? 
                      'text-green-600 font-medium' : 'text-red-600 font-medium'
                    }>
                      {selectedStudent.latest?.status?.toUpperCase() || 'ABSENT'}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-white p-8 rounded-lg border text-center text-gray-500">
              <p>Select a student from the list to view detailed analytics</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
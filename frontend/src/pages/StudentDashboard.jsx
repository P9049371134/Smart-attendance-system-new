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
  ArcElement,
} from 'chart.js'
import { Line, Doughnut } from 'react-chartjs-2'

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

export default function StudentDashboard({ me }) {
  const [rows, setRows] = useState([])
  const [present, setPresent] = useState(0)
  const [analytics, setAnalytics] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    loadData()
  }, [me.id])

  const loadData = async () => {
    try {
      const [attendanceRes, analyticsRes] = await Promise.all([
        api.get(`/attendance/user/${me.id}`),
        api.get(`/attendance/analytics/${me.id}?days=30`)
      ])
      
      setRows(attendanceRes.data)
      setAnalytics(analyticsRes.data)
      const pres = attendanceRes.data.filter(r => r.status === 'present').length
      setPresent(pres)
    } catch (error) {
      console.error('Error fetching attendance:', error)
    }
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const exportToPDF = () => {
    // Simple PDF export using window.print()
    const printWindow = window.open('', '_blank')
    printWindow.document.write(`
      <html>
        <head>
          <title>Attendance Report - ${me.name}</title>
          <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .header { text-align: center; margin-bottom: 30px; }
            .stats { display: flex; justify-content: space-around; margin-bottom: 30px; }
            .stat { text-align: center; padding: 20px; border: 1px solid #ddd; }
            table { width: 100%; border-collapse: collapse; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
          </style>
        </head>
        <body>
          <div class="header">
            <h1>Attendance Report</h1>
            <h2>${me.name} (${me.email})</h2>
            <p>Generated on: ${new Date().toLocaleDateString()}</p>
          </div>
          
          <div class="stats">
            <div class="stat">
              <h3>${analytics?.attendance_rate || 0}%</h3>
              <p>Attendance Rate</p>
            </div>
            <div class="stat">
              <h3>${present}</h3>
              <p>Days Present</p>
            </div>
            <div class="stat">
              <h3>${rows.length - present}</h3>
              <p>Days Absent</p>
            </div>
          </div>
          
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Time</th>
                <th>Status</th>
                <th>Method</th>
              </tr>
            </thead>
            <tbody>
              ${rows.map(r => `
                <tr>
                  <td>${new Date(r.timestamp).toLocaleDateString()}</td>
                  <td>${new Date(r.timestamp).toLocaleTimeString()}</td>
                  <td>${r.status.toUpperCase()}</td>
                  <td>${r.method || 'Manual'}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </body>
      </html>
    `)
    printWindow.document.close()
    printWindow.print()
  }

  const generateChartData = () => {
    if (!analytics?.weekly_trends) return null

    return {
      labels: analytics.weekly_trends.map(w => w.week),
      datasets: [{
        label: 'Weekly Attendance %',
        data: analytics.weekly_trends.map(w => w.attendance_percentage),
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.2)',
        fill: true,
      }]
    }
  }

  const generateDonutData = () => {
    const total = rows.length
    const absent = total - present
    
    return {
      labels: ['Present', 'Absent'],
      datasets: [{
        data: [present, absent],
        backgroundColor: [
          'rgba(34, 197, 94, 0.8)',
          'rgba(239, 68, 68, 0.8)'
        ],
        borderColor: [
          'rgb(34, 197, 94)',
          'rgb(239, 68, 68)'
        ],
        borderWidth: 2
      }]
    }
  }

  const total = rows.length
  const absent = total - present
  const rate = total ? Math.round(present * 100 / total) : 0

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow p-4">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
          <h1 className="font-bold text-xl text-blue-600">Student Dashboard</h1>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">{me.name} &bull; {me.email}</span>
            <button 
              onClick={exportToPDF}
              className="bg-blue-500 text-white px-3 py-1 rounded hover:bg-blue-600"
            >
              Export PDF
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
      
      <main className="max-w-6xl mx-auto p-6 space-y-6">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card title="Attendance Rate" value={`${rate}%`} color="green" alert={rate < 75} />
          <Card title="Days Present" value={present} color="blue" />
          <Card title="Days Absent" value={absent} color="red" />
          <Card title="Total Records" value={total} color="purple" />
        </div>

        {/* Alert for low attendance */}
        {analytics?.low_attendance_alert && (
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4">
            <div className="flex">
              <div className="ml-3">
                <p className="text-sm text-yellow-700">
                  <strong>&#9888; Attention:</strong> Your attendance is below 75%. Please improve your attendance to meet academic requirements.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="bg-white rounded shadow">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8 px-6">
              {[
                { id: 'overview', name: 'Overview' },
                { id: 'analytics', name: 'Analytics' },
                { id: 'history', name: 'History' }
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
            </nav>
          </div>

          <div className="p-6">
            {activeTab === 'overview' && <OverviewTab analytics={analytics} rate={rate} />}
            {activeTab === 'analytics' && (
              <AnalyticsTab 
                chartData={generateChartData()} 
                donutData={generateDonutData()}
                analytics={analytics}
              />
            )}
            {activeTab === 'history' && <HistoryTab rows={rows} />}
          </div>
        </div>
      </main>
    </div>
  )
}

function Card({ title, value, color, alert }) {
  const border = {
    green: alert ? 'border-red-500' : 'border-green-500', 
    blue: 'border-blue-500', 
    red: 'border-red-500', 
    purple: 'border-purple-500'
  }[color]
  
  return (
    <div className={`bg-white rounded shadow p-4 border-l-4 ${border}`}>
      <div className="text-gray-600">{title}</div>
      <div className={`text-3xl font-bold ${alert ? 'text-red-600' : ''}`}>{value}</div>
      {alert && <div className="text-xs text-red-600 mt-1">&#9888; Below 75%</div>}
    </div>
  )
}

function OverviewTab({ analytics, rate }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-50 p-6 rounded-lg">
          <h3 className="font-semibold mb-4">Performance Summary</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span>Current Attendance Rate:</span>
              <span className={`font-bold ${
                rate >= 90 ? 'text-green-600' : 
                rate >= 75 ? 'text-yellow-600' : 'text-red-600'
              }`}>
                {rate}%
              </span>
            </div>
            <div className="flex justify-between">
              <span>Performance Level:</span>
              <span className={`font-bold ${
                rate >= 90 ? 'text-green-600' : 
                rate >= 75 ? 'text-yellow-600' : 'text-red-600'
              }`}>
                {rate >= 90 ? 'Excellent' : rate >= 75 ? 'Good' : 'Needs Improvement'}
              </span>
            </div>
            <div className="flex justify-between">
              <span>Days Analyzed:</span>
              <span className="font-bold">{analytics?.period_days || 30} days</span>
            </div>
          </div>
        </div>

        <div className="bg-gray-50 p-6 rounded-lg">
          <h3 className="font-semibold mb-4">Recommendations</h3>
          <ul className="space-y-2 text-sm">
            {rate >= 90 && (
              <>
                <li className="text-green-600">&#10003; Excellent attendance! Keep it up!</li>
                <li className="text-gray-600">&bull; Continue your consistent attendance pattern</li>
              </>
            )}
            {rate >= 75 && rate < 90 && (
              <>
                <li className="text-yellow-600">&bull; Good attendance, but room for improvement</li>
                <li className="text-gray-600">&bull; Try to attend more regularly</li>
              </>
            )}
            {rate < 75 && (
              <>
                <li className="text-red-600">&#9888; Attendance below minimum requirement</li>
                <li className="text-gray-600">&bull; Contact your advisor for support</li>
                <li className="text-gray-600">&bull; Set up a consistent attendance routine</li>
              </>
            )}
          </ul>
        </div>
      </div>
    </div>
  )
}

function AnalyticsTab({ chartData, donutData, analytics }) {
  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Your Attendance Trends'
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100
      }
    }
  }

  const donutOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'bottom',
      },
      title: {
        display: true,
        text: 'Overall Attendance Distribution'
      },
    },
  }

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {chartData && (
          <div className="bg-white p-6 rounded-lg border">
            <Line data={chartData} options={chartOptions} />
          </div>
        )}
        
        <div className="bg-white p-6 rounded-lg border">
          <Doughnut data={donutData} options={donutOptions} />
        </div>
      </div>

      {analytics?.weekly_trends && (
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="font-semibold mb-4">Weekly Breakdown</h3>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-2">Week</th>
                  <th className="text-left p-2">Present</th>
                  <th className="text-left p-2">Absent</th>
                  <th className="text-left p-2">Rate</th>
                </tr>
              </thead>
              <tbody>
                {analytics.weekly_trends.map((week, idx) => (
                  <tr key={idx} className="border-b">
                    <td className="p-2">{week.week}</td>
                    <td className="p-2 text-green-600">{week.present}</td>
                    <td className="p-2 text-red-600">{week.absent}</td>
                    <td className={`p-2 font-semibold ${
                      week.attendance_percentage >= 75 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {week.attendance_percentage}%
                    </td>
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

function HistoryTab({ rows }) {
  return (
    <div className="bg-white rounded shadow">
      <div className="p-4 border-b font-semibold">Attendance History</div>
      <div className="divide-y max-h-96 overflow-y-auto">
        {rows.map(r => (
          <div key={r.id} className="p-3 flex justify-between items-center hover:bg-gray-50">
            <div>
              <div className="font-medium">{new Date(r.timestamp).toLocaleDateString()}</div>
              <div className="text-sm text-gray-500">
                {new Date(r.timestamp).toLocaleTimeString()}
                {r.method && ` &bull; via ${r.method}`}
              </div>
            </div>
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${
              r.status === 'present' 
                ? 'bg-green-100 text-green-800' 
                : 'bg-red-100 text-red-800'
            }`}>
              {r.status.toUpperCase()}
            </span>
          </div>
        ))}
        {!rows.length && <div className="p-4 text-gray-500">No attendance records yet.</div>}
      </div>
    </div>
  )
}
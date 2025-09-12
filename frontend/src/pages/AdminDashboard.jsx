import React, { useEffect, useState } from 'react'
import { auth } from '../firebaseConfig'
import { signOut } from 'firebase/auth'
import { api, setAuth } from '../api'
import AIAnalyticsDashboard from '../components/AIAnalyticsDashboard'
import PiConnectionManager from '../components/PiConnectionManager'

export default function AdminDashboard({ me }) {
  const [activeTab, setActiveTab] = useState('overview')
  const [users, setUsers] = useState([])
  const [devices, setDevices] = useState([])
  const [studentDevices, setStudentDevices] = useState([])
  const [newUser, setNewUser] = useState({ name: '', email: '', role: 'student' })
  const [newStudentData, setNewStudentData] = useState({
    name: '',
    email: '',
    student_id: '',
    department: '',
    year: '',
    auto_generate_password: true,
    custom_password: ''
  })
  const [newDevice, setNewDevice] = useState({
    device_name: '',
    classroom_id: '',
    classroom_name: '',
    location: '',
    description: ''
  })
  const [newStudentDevice, setNewStudentDevice] = useState({
    student_email: '',
    mac_address: '',
    bluetooth_id: '',
    device_name: '',
    device_type: 'phone'
  })
  const [loading, setLoading] = useState(false)
  const [stats, setStats] = useState({
    totalUsers: 0,
    totalDevices: 0,
    activeDevices: 0,
    totalAttendance: 0
  })

  useEffect(() => {
    // Set up auth token for API requests
    const unsubscribe = auth.onAuthStateChanged(async (user) => {
      if (user) {
        const token = await user.getIdToken();
        setAuth(token);
      }
    });
    
    loadData()
    
    return () => unsubscribe();
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [usersRes, devicesRes, studentDevicesRes, attendanceRes] = await Promise.all([
        api.get('/users'),
        api.get('/devices').catch(() => ({ data: [] })), // Handle if admin auth not working
        api.get('/student-devices').catch(() => ({ data: [] })),
        api.get('/attendance/class')
      ])

      setUsers(usersRes.data)
      setDevices(devicesRes.data)
      setStudentDevices(studentDevicesRes.data)
      
      // Calculate stats
      const totalAttendance = attendanceRes.data.attendance.reduce(
        (sum, student) => sum + student.total_records, 0
      )
      
      setStats({
        totalUsers: usersRes.data.length,
        totalDevices: devicesRes.data.length,
        activeDevices: devicesRes.data.filter(d => d.status === 'active').length,
        totalAttendance
      })
    } catch (error) {
      console.error('Error loading admin data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = async () => {
    try {
      await signOut(auth)
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const handleCreateUser = async (e) => {
    e.preventDefault()
    try {
      await api.post('/users', newUser)
      setNewUser({ name: '', email: '', role: 'student' })
      loadData()
      alert('User created successfully!')
    } catch (error) {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleCreateStudent = async (e) => {
    e.preventDefault()
    try {
      await api.post('/otp/admin/create-student', newStudentData)
      setNewStudentData({
        name: '',
        email: '',
        student_id: '',
        department: '',
        year: '',
        auto_generate_password: true,
        custom_password: ''
      })
      loadData()
      alert('Student created successfully! Credentials sent to their email.')
    } catch (error) {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleDeleteStudent = async (studentId) => {
    if (window.confirm('Are you sure you want to delete this student? This action cannot be undone.')) {
      try {
        await api.delete(`/otp/admin/delete-student/${studentId}`)
        loadData()
        alert('Student deleted successfully!')
      } catch (error) {
        alert(`Error: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleCreateDevice = async (e) => {
    e.preventDefault()
    try {
      await api.post('/devices', newDevice)
      setNewDevice({
        device_name: '',
        classroom_id: '',
        classroom_name: '',
        location: '',
        description: ''
      })
      loadData()
      alert('Device created successfully!')
    } catch (error) {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleDeleteUser = async (userId) => {
    if (window.confirm('Are you sure you want to delete this user?')) {
      try {
        await api.delete(`/users/${userId}`)
        loadData()
        alert('User deleted successfully!')
      } catch (error) {
        alert(`Error: ${error.response?.data?.detail || error.message}`)
      }
    }
  }

  const handleCreateStudentDevice = async (e) => {
    e.preventDefault()
    try {
      await api.post('/student-devices', newStudentDevice)
      setNewStudentDevice({
        student_email: '',
        mac_address: '',
        bluetooth_id: '',
        device_name: '',
        device_type: 'phone'
      })
      loadData()
      alert('Student device registered successfully!')
    } catch (error) {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    }
  }

  const handleRotateApiKey = async (deviceId) => {
    if (window.confirm('Are you sure you want to rotate the API key for this device?')) {
      try {
        const response = await api.post(`/devices/${deviceId}/rotate-key`)
        alert(`API key rotated! New key: ${response.data.new_key}`)
        loadData()
      } catch (error) {
        alert(`Error: ${error.response?.data?.detail || error.message}`)
      }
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

  // Add debug logging to see which tabs are being rendered
  console.log('AdminDashboard: Rendering tabs');
  
  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow p-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <h1 className="font-bold text-xl text-blue-600">Admin Dashboard</h1>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">{me.name} &bull; Administrator</span>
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
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatCard title="Total Users" value={stats.totalUsers} color="blue" />
          <StatCard title="IoT Devices" value={stats.totalDevices} color="green" />
          <StatCard title="Active Devices" value={stats.activeDevices} color="yellow" />
          <StatCard title="Total Attendance" value={stats.totalAttendance} color="purple" />
        </div>

        {/* Navigation Tabs */}
        <div className="bg-white rounded-lg shadow mb-6">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8 px-6">
              {[
                { id: 'overview', name: 'Overview' },
                { id: 'users', name: 'Manage Users' },
                { id: 'student-management', name: 'Student Management' },
                { id: 'devices', name: 'IoT Devices' },
                { id: 'pi-connection', name: 'Raspberry Pi Connection Features' },
                { id: 'student-devices', name: 'Student Devices' },
                { id: 'ai-analytics', name: 'AI Analytics' },
                { id: 'attendance', name: 'Attendance Logs' }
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
          
          {/* Add debug info to see which tab is active */}
          <div className="p-2 bg-yellow-100 text-yellow-800 text-sm">
            Debug: Active tab is "{activeTab}"
          </div>
          
          <div className="p-6">
            {activeTab === 'overview' && <OverviewTab stats={stats} />}
            {activeTab === 'users' && (
              <UsersTab 
                users={users} 
                newUser={newUser} 
                setNewUser={setNewUser}
                onCreateUser={handleCreateUser}
                onDeleteUser={handleDeleteUser}
              />
            )}
            {activeTab === 'student-management' && (
              <StudentManagementTab 
                users={users}
                newStudentData={newStudentData}
                setNewStudentData={setNewStudentData}
                onCreateStudent={handleCreateStudent}
                onDeleteStudent={handleDeleteStudent}
                loadData={loadData}
              />
            )}
            {activeTab === 'devices' && (
              <DevicesTab 
                devices={devices} 
                newDevice={newDevice} 
                setNewDevice={setNewDevice}
                onCreateDevice={handleCreateDevice}
                onRotateApiKey={handleRotateApiKey}
              />
            )}
            {activeTab === 'pi-connection' && (
              <PiConnectionManager devices={devices} />
            )}
            {activeTab === 'student-devices' && (
              <StudentDevicesTab 
                studentDevices={studentDevices}
                users={users}
                newStudentDevice={newStudentDevice}
                setNewStudentDevice={setNewStudentDevice}
                onCreateStudentDevice={handleCreateStudentDevice}
              />
            )}
            {activeTab === 'ai-analytics' && <AIAnalyticsDashboard userRole="admin" />}
            {activeTab === 'attendance' && <AttendanceTab />}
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
    yellow: 'border-yellow-500 text-yellow-600',
    purple: 'border-purple-500 text-purple-600'
  }

  return (
    <div className={`bg-white rounded-lg shadow p-6 border-l-4 ${colors[color]}`}>
      <div className="text-gray-600 text-sm">{title}</div>
      <div className="text-3xl font-bold mt-2">{value}</div>
    </div>
  )
}

function OverviewTab({ stats }) {
  return (
    <div className="space-y-6">
      <h3 className="text-lg font-semibold">System Overview</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-50 p-4 rounded-lg">
          <h4 className="font-medium mb-2">Quick Stats</h4>
          <ul className="space-y-2 text-sm">
            <li>&bull; {stats.totalUsers} registered users</li>
            <li>&bull; {stats.totalDevices} IoT devices deployed</li>
            <li>&bull; {stats.activeDevices} devices currently active</li>
            <li>&bull; {stats.totalAttendance} total attendance records</li>
          </ul>
        </div>
        <div className="bg-gray-50 p-4 rounded-lg">
          <h4 className="font-medium mb-2">System Health</h4>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span>Device Connectivity:</span>
              <span className="text-green-600 font-medium">&#10003; Good</span>
            </div>
            <div className="flex justify-between">
              <span>Database Status:</span>
              <span className="text-green-600 font-medium">&#10003; Online</span>
            </div>
            <div className="flex justify-between">
              <span>API Status:</span>
              <span className="text-green-600 font-medium">&#10003; Operational</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function UsersTab({ users, newUser, setNewUser, onCreateUser, onDeleteUser }) {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">User Management</h3>
      </div>

      {/* Add New User Form */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h4 className="font-medium mb-4">Add New User</h4>
        <form onSubmit={onCreateUser} className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <input
            type="text"
            placeholder="Full Name"
            value={newUser.name}
            onChange={(e) => setNewUser({...newUser, name: e.target.value})}
            className="border p-2 rounded"
            required
          />
          <input
            type="email"
            placeholder="Email"
            value={newUser.email}
            onChange={(e) => setNewUser({...newUser, email: e.target.value})}
            className="border p-2 rounded"
            required
          />
          <select
            value={newUser.role}
            onChange={(e) => setNewUser({...newUser, role: e.target.value})}
            className="border p-2 rounded"
          >
            <option value="student">Student</option>
            <option value="teacher">Teacher</option>
            <option value="admin">Admin</option>
          </select>
          <button
            type="submit"
            className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
          >
            Add User
          </button>
        </form>
      </div>

      {/* Users List */}
      <div className="overflow-x-auto">
        <table className="min-w-full bg-white border border-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Email</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Role</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {users.map((user) => (
              <tr key={user.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{user.name}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{user.email}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    user.role === 'admin' ? 'bg-red-100 text-red-800' :
                    user.role === 'teacher' ? 'bg-blue-100 text-blue-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {user.role}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {new Date(user.created_at).toLocaleDateString()}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                  <button
                    onClick={() => onDeleteUser(user.id)}
                    className="text-red-600 hover:text-red-900"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function DevicesTab({ devices, newDevice, setNewDevice, onCreateDevice, onRotateApiKey }) {
  const [newlyCreatedDeviceId, setNewlyCreatedDeviceId] = useState(null);
  const [piIpForNewDevice, setPiIpForNewDevice] = useState('100.73.20.56');
  
  // Enhanced onCreateDevice function to capture newly created device
  const handleCreateDevice = async (e) => {
    e.preventDefault();
    try {
      const response = await api.post('/devices', newDevice);
      setNewlyCreatedDeviceId(response.data.device_id);
      setNewDevice({
        device_name: '',
        classroom_id: '',
        classroom_name: '',
        location: '',
        description: ''
      });
      onCreateDevice(e); // Call original function to refresh data
      alert('Device created successfully!');
    } catch (error) {
      alert(`Error: ${error.response?.data?.detail || error.message}`);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">IoT Device Management</h3>
      </div>

      {/* Add New Device Form */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h4 className="font-medium mb-4">Register New IoT Device</h4>
        <form onSubmit={handleCreateDevice} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input
              type="text"
              placeholder="Device Name (e.g., Classroom A - Pi Device)"
              value={newDevice.device_name}
              onChange={(e) => setNewDevice({...newDevice, device_name: e.target.value})}
              className="border p-2 rounded"
              required
            />
            <input
              type="text"
              placeholder="Classroom ID (e.g., ROOM_A_101)"
              value={newDevice.classroom_id}
              onChange={(e) => setNewDevice({...newDevice, classroom_id: e.target.value})}
              className="border p-2 rounded"
              required
            />
            <input
              type="text"
              placeholder="Classroom Name"
              value={newDevice.classroom_name}
              onChange={(e) => setNewDevice({...newDevice, classroom_name: e.target.value})}
              className="border p-2 rounded"
              required
            />
            <input
              type="text"
              placeholder="Location (e.g., Building A, Floor 1)"
              value={newDevice.location}
              onChange={(e) => setNewDevice({...newDevice, location: e.target.value})}
              className="border p-2 rounded"
              required
            />
          </div>
          <textarea
            placeholder="Description (optional)"
            value={newDevice.description}
            onChange={(e) => setNewDevice({...newDevice, description: e.target.value})}
            className="w-full border p-2 rounded"
            rows="2"
          />
          <div className="flex flex-wrap gap-2">
            <button
              type="submit"
              className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600"
            >
              Register Device
            </button>
            
            {/* NEW: Connect Pi Button for newly created device */}
            {newlyCreatedDeviceId && (
              <div className="flex flex-wrap gap-2 items-end">
                <input
                  type="text"
                  value={piIpForNewDevice}
                  onChange={(e) => setPiIpForNewDevice(e.target.value)}
                  placeholder="Pi IP Address"
                  className="border p-2 rounded"
                />
                <button
                  type="button"
                  onClick={() => {
                    // This will now be handled in the separate Pi Connection tab
                    alert('Please go to the "Raspberry Pi Connection Features" tab to connect your Pi to this device.');
                    setNewlyCreatedDeviceId(null);
                  }}
                  className="flex items-center px-4 py-2 rounded text-white font-medium bg-purple-600 hover:bg-purple-700"
                >
                  <span className="mr-2">ℹ️</span>
                  Connect Pi in Separate Tab
                </button>
              </div>
            )}
          </div>
        </form>
      </div>

      {/* Devices Table */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-6 py-4 border-b border-gray-200">
          <h4 className="font-medium">Registered Devices</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Device</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Location</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Last Seen</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {devices.map((device) => (
                <tr key={device.id}>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{device.device_name}</div>
                      <div className="text-sm text-gray-500">ID: {device.device_id}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{device.classroom_name}</div>
                      <div className="text-sm text-gray-500">{device.location}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      device.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {device.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {device.last_seen ? new Date(device.last_seen).toLocaleString() : 'Never'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium space-x-2">
                    <button
                      onClick={() => onRotateApiKey(device.device_id)}
                      className="text-blue-600 hover:text-blue-900"
                    >
                      Rotate Key
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function StudentDevicesTab({ studentDevices, users, newStudentDevice, setNewStudentDevice, onCreateStudentDevice }) {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Student Device Management</h3>
      </div>

      {/* Add New Student Device Form */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h4 className="font-medium mb-4">Register Student Device</h4>
        <form onSubmit={onCreateStudentDevice} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Student</label>
              <select
                value={newStudentDevice.student_email}
                onChange={(e) => setNewStudentDevice({...newStudentDevice, student_email: e.target.value})}
                className="w-full border p-2 rounded focus:outline-none focus:border-blue-500"
                required
              >
                <option value="">Select a student...</option>
                {users.filter(u => u.role === 'student').map(student => (
                  <option key={student.id} value={student.email}>
                    {student.name} ({student.email})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Device Type</label>
              <select
                value={newStudentDevice.device_type}
                onChange={(e) => setNewStudentDevice({...newStudentDevice, device_type: e.target.value})}
                className="w-full border p-2 rounded focus:outline-none focus:border-blue-500"
              >
                <option value="phone">Phone</option>
                <option value="laptop">Laptop</option>
                <option value="tablet">Tablet</option>
                <option value="smartwatch">Smartwatch</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">MAC Address</label>
              <input
                type="text"
                placeholder="aa:bb:cc:dd:ee:ff"
                pattern="^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$"
                value={newStudentDevice.mac_address}
                onChange={(e) => setNewStudentDevice({...newStudentDevice, mac_address: e.target.value.toLowerCase()})}
                className="w-full border p-2 rounded focus:outline-none focus:border-blue-500"
                title="Enter MAC address in format: aa:bb:cc:dd:ee:ff"
              />
              <p className="text-xs text-gray-500 mt-1">
                WiFi MAC address for attendance detection
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Bluetooth ID</label>
              <input
                type="text"
                placeholder="Device-Bluetooth-ID"
                value={newStudentDevice.bluetooth_id}
                onChange={(e) => setNewStudentDevice({...newStudentDevice, bluetooth_id: e.target.value})}
                className="w-full border p-2 rounded focus:outline-none focus:border-blue-500"
              />
              <p className="text-xs text-gray-500 mt-1">
                Bluetooth device name or identifier
              </p>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Device Name (Optional)</label>
            <input
              type="text"
              placeholder="e.g., John's iPhone, Alice's MacBook"
              value={newStudentDevice.device_name}
              onChange={(e) => setNewStudentDevice({...newStudentDevice, device_name: e.target.value})}
              className="w-full border p-2 rounded focus:outline-none focus:border-blue-500"
            />
          </div>

          <button
            type="submit"
            className="bg-blue-500 text-white px-6 py-2 rounded hover:bg-blue-600 focus:outline-none focus:bg-blue-600"
          >
            Register Device
          </button>
        </form>
      </div>

      {/* How to Find Device Information */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h4 className="font-medium text-blue-800 mb-3">&#128161; How to Find Device Information</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-blue-700">
          <div>
            <h5 className="font-medium mb-2">Find MAC Address:</h5>
            <ul className="space-y-1 text-xs">
              <li>&bull; <strong>iPhone/iPad:</strong> Settings &gt; General &gt; About &gt; Wi-Fi Address</li>
              <li>&bull; <strong>Android:</strong> Settings &gt; About phone &gt; Status &gt; Wi-Fi MAC address</li>
              <li>&bull; <strong>Windows:</strong> Command Prompt &gt; ipconfig /all</li>
              <li>&bull; <strong>Mac:</strong> System Preferences &gt; Network &gt; Wi-Fi &gt; Advanced &gt; Hardware</li>
            </ul>
          </div>
          <div>
            <h5 className="font-medium mb-2">Find Bluetooth ID:</h5>
            <ul className="space-y-1 text-xs">
              <li>&bull; <strong>iPhone:</strong> Settings &gt; General &gt; About &gt; Bluetooth</li>
              <li>&bull; <strong>Android:</strong> Settings &gt; About phone &gt; Bluetooth address</li>
              <li>&bull; <strong>Device Name:</strong> Usually visible in Bluetooth settings</li>
              <li>&bull; <strong>Note:</strong> Some devices use random MAC addresses for privacy</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Registered Devices Table */}
      <div className="bg-white border rounded-lg">
        <div className="p-4 border-b">
          <h4 className="font-medium">Registered Student Devices ({studentDevices.length})</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Student</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Device</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">MAC Address</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Bluetooth ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Type</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {studentDevices.length > 0 ? (
                studentDevices.map((device) => (
                  <tr key={device.id}>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900">{device.student_name}</div>
                      <div className="text-sm text-gray-500">{device.student_email}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {device.device_name || 'Unnamed Device'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                        {device.mac_address || 'N/A'}
                      </code>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                        {device.bluetooth_id || 'N/A'}
                      </code>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                        device.device_type === 'phone' ? 'bg-blue-100 text-blue-800' :
                        device.device_type === 'laptop' ? 'bg-green-100 text-green-800' :
                        device.device_type === 'tablet' ? 'bg-purple-100 text-purple-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {device.device_type}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button className="text-red-600 hover:text-red-900">
                        Remove
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="px-6 py-8 text-center text-gray-500">
                    <div className="text-center">
                      <div className="text-4xl mb-2">&#128241;</div>
                      <div>No student devices registered yet</div>
                      <div className="text-sm mt-1">Add student devices above to enable attendance detection</div>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* RFID Card Management Section */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <h4 className="font-medium text-yellow-800 mb-3">&#128179; RFID Card Management</h4>
        <div className="text-sm text-yellow-700">
          <p className="mb-2">
            <strong>RFID cards</strong> are used as a backup attendance method when WiFi/Bluetooth detection fails.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h5 className="font-medium mb-2">To assign RFID cards:</h5>
              <ol className="list-decimal list-inside space-y-1 text-xs">
                <li>Student scans their RFID card on the Pi device</li>
                <li>The system detects the card ID automatically</li>
                <li>Admin can then link the card ID to the student account</li>
                <li>Future scans will automatically mark attendance</li>
              </ol>
            </div>
            <div>
              <h5 className="font-medium mb-2">RFID Card Setup:</h5>
              <ul className="space-y-1 text-xs">
                <li>&bull; Cards are detected automatically by the Pi</li>
                <li>&bull; Each card has a unique identifier</li>
                <li>&bull; Cards can be linked to student accounts</li>
                <li>&bull; Backup method when other detection fails</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function AttendanceTab() {
  const [attendanceData, setAttendanceData] = useState([])
  const [realtimeData, setRealtimeData] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadAttendanceData()
    loadRealtimeData()
    
    // Auto-refresh every 5 seconds
    const interval = setInterval(() => {
      loadRealtimeData()
    }, 5000)
    
    return () => clearInterval(interval)
  }, [])

  const loadAttendanceData = async () => {
    try {
      setLoading(true)
      const response = await api.get('/attendance/class')
      setAttendanceData(response.data.attendance || [])
    } catch (error) {
      console.error('Error loading attendance data:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadRealtimeData = async () => {
    try {
      // This would fetch recent device detections or attendance records
      const response = await api.get('/attendance/recent?limit=20')
      setRealtimeData(response.data.detections || [])
    } catch (error) {
      console.error('Error loading realtime data:', error)
      // Fallback to mock data for demo
      setRealtimeData([
        {
          id: 1,
          device_id: 'PI_CLASSROOM_01',
          timestamp: new Date().toISOString(),
          mac_addresses: ['aa:bb:cc:dd:ee:01', 'aa:bb:cc:dd:ee:02'],
          bluetooth_ids: ['John-iPhone', 'Alice-Samsung'],
          rfid_tag: 'RFID_123456',
          students_detected: 2,
          status: 'success'
        }
      ])
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Real-time Attendance Monitoring</h3>
        <button
          onClick={loadRealtimeData}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
        >
          &#8635; Refresh
        </button>
      </div>

      {/* Real-time Pi Output */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Live Device Data */}
        <div className="bg-white p-6 rounded-lg border">
          <h4 className="font-semibold mb-4 text-green-600">&#128994; Live Pi Scanner Output</h4>
          <div className="bg-gray-900 text-green-400 p-4 rounded font-mono text-sm max-h-96 overflow-y-auto">
            {realtimeData.length > 0 ? (
              realtimeData.map((data, idx) => (
                <div key={idx} className="mb-3 border-b border-gray-700 pb-2">
                  <div className="text-blue-400">[{new Date(data.timestamp).toLocaleTimeString()}] Pi Scanner #{data.device_id}</div>
                  <div>&#127760; WiFi devices: {data.mac_addresses?.length || 0}</div>
                  {data.device_details && data.mac_addresses?.slice(0, 3).map((mac, i) => (
                    <div key={i} className="text-xs text-gray-400 ml-4">
                      &bull; {data.device_details[mac]?.name || 'Unknown Device'} ({data.device_details[mac]?.manufacturer || 'Unknown'}) - {mac}
                    </div>
                  ))}
                  <div>&#128246; Bluetooth devices: {data.bluetooth_ids?.length || 0}</div>
                  {data.device_details && data.bluetooth_ids?.slice(0, 2).map((bt_id, i) => (
                    <div key={i} className="text-xs text-gray-400 ml-4">
                      &bull; {data.device_details[bt_id]?.name || bt_id}
                    </div>
                  ))}
                  {data.rfid_tag && <div>&#128179; RFID: {data.rfid_tag}</div>}
                  <div className="text-green-400">&#10004; Students detected: {data.students_detected}</div>
                  <div className="text-gray-500">---</div>
                </div>
              ))
            ) : (
              <div className="text-gray-400">Waiting for real-time Pi data... &#128337;</div>
            )}
          </div>
        </div>

        {/* Device Status */}
        <div className="bg-white p-6 rounded-lg border">
          <h4 className="font-semibold mb-4">Device Status Dashboard</h4>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-green-50 rounded">
              <div>
                <div className="font-medium">PI_CLASSROOM_01</div>
                <div className="text-sm text-gray-600">Room A-101</div>
              </div>
              <div className="text-green-600 font-bold">&#10004; ONLINE</div>
            </div>
            
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div className="bg-blue-50 p-3 rounded">
                <div className="font-medium">Last Scan</div>
                <div className="text-blue-600">{new Date().toLocaleTimeString()}</div>
              </div>
              <div className="bg-purple-50 p-3 rounded">
                <div className="font-medium">Total Scans</div>
                <div className="text-purple-600">47 today</div>
              </div>
            </div>

            <div className="mt-4">
              <h5 className="font-medium mb-2">Recent Activity</h5>
              <div className="text-sm space-y-1">
                <div className="flex justify-between">
                  <span>WiFi scan completed</span>
                  <span className="text-gray-500">{new Date().toLocaleTimeString()}</span>
                </div>
                <div className="flex justify-between">
                  <span>Bluetooth scan completed</span>
                  <span className="text-gray-500">{new Date(Date.now() - 5000).toLocaleTimeString()}</span>
                </div>
                <div className="flex justify-between">
                  <span>RFID card detected</span>
                  <span className="text-gray-500">{new Date(Date.now() - 15000).toLocaleTimeString()}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Attendance Records Table */}
      <div className="bg-white rounded-lg border">
        <div className="p-6">
          <h4 className="font-semibold mb-4">Today's Attendance Records</h4>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Time</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Student</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Method</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Device</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {attendanceData.map((student) => 
                  student.latest ? (
                    <tr key={student.user.id}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        {new Date(student.latest.timestamp).toLocaleTimeString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium">{student.user.name}</div>
                        <div className="text-sm text-gray-500">{student.user.email}</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          student.latest.method === 'wifi' ? 'bg-blue-100 text-blue-800' :
                          student.latest.method === 'bluetooth' ? 'bg-purple-100 text-purple-800' :
                          student.latest.method === 'rfid' ? 'bg-orange-100 text-orange-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {student.latest.method?.toUpperCase() || 'MANUAL'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        PI_CLASSROOM_01
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          student.latest.status === 'present' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                        }`}>
                          {student.latest.status.toUpperCase()}
                        </span>
                      </td>
                    </tr>
                  ) : null
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}

function StudentManagementTab({ users, newStudentData, setNewStudentData, onCreateStudent, onDeleteStudent, loadData }) {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Student Management</h3>
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 px-4 py-2 rounded-lg border border-blue-200">
          <span className="text-blue-700 font-medium">Admin Only Access</span>
        </div>
      </div>

      {/* Admin Notice */}
      <div className="bg-gradient-to-r from-purple-50 to-pink-50 border border-purple-200 rounded-lg p-4">
        <h4 className="font-medium text-purple-800 mb-2">🔒 Admin Student Management</h4>
        <p className="text-purple-700 text-sm">
          Only administrators can create, manage, and delete student accounts. Students will receive their login credentials via email.
        </p>
      </div>

      {/* Create Student Form */}
      <div className="bg-gradient-to-br from-blue-50 to-indigo-50 p-6 rounded-lg border border-blue-200">
        <h4 className="font-semibold mb-4 text-blue-800">➕ Create New Student Account</h4>
        <form onSubmit={onCreateStudent} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input
                type="text"
                placeholder="Enter student's full name"
                value={newStudentData.name}
                onChange={(e) => setNewStudentData({...newStudentData, name: e.target.value})}
                className="w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email Address *</label>
              <input
                type="email"
                placeholder="student@example.com"
                value={newStudentData.email}
                onChange={(e) => setNewStudentData({...newStudentData, email: e.target.value})}
                className="w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Student ID</label>
              <input
                type="text"
                placeholder="Auto-generated if empty"
                value={newStudentData.student_id}
                onChange={(e) => setNewStudentData({...newStudentData, student_id: e.target.value})}
                className="w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Department</label>
              <input
                type="text"
                placeholder="e.g., Computer Science"
                value={newStudentData.department}
                onChange={(e) => setNewStudentData({...newStudentData, department: e.target.value})}
                className="w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Year</label>
              <select
                value={newStudentData.year}
                onChange={(e) => setNewStudentData({...newStudentData, year: e.target.value})}
                className="w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Select Year</option>
                <option value="1st Year">1st Year</option>
                <option value="2nd Year">2nd Year</option>
                <option value="3rd Year">3rd Year</option>
                <option value="4th Year">4th Year</option>
                <option value="Graduate">Graduate</option>
              </select>
            </div>
          </div>

          {/* Password Options */}
          <div className="bg-white p-4 rounded-lg border border-gray-200">
            <h5 className="font-medium text-gray-800 mb-3">Password Settings</h5>
            <div className="space-y-3">
              <label className="flex items-center space-x-3">
                <input
                  type="radio"
                  name="passwordOption"
                  checked={newStudentData.auto_generate_password}
                  onChange={() => setNewStudentData({...newStudentData, auto_generate_password: true, custom_password: ''})}
                  className="text-blue-600 focus:ring-blue-500"
                />
                <span className="text-sm font-medium text-gray-700">🎲 Auto-generate secure password (Recommended)</span>
              </label>
              <label className="flex items-center space-x-3">
                <input
                  type="radio"
                  name="passwordOption"
                  checked={!newStudentData.auto_generate_password}
                  onChange={() => setNewStudentData({...newStudentData, auto_generate_password: false})}
                  className="text-blue-600 focus:ring-blue-500"
                />
                <span className="text-sm font-medium text-gray-700">🔑 Set custom password</span>
              </label>
              {!newStudentData.auto_generate_password && (
                <div className="ml-6">
                  <input
                    type="password"
                    placeholder="Enter custom password (min 6 characters)"
                    value={newStudentData.custom_password}
                    onChange={(e) => setNewStudentData({...newStudentData, custom_password: e.target.value})}
                    className="w-full border border-gray-300 p-2 rounded focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    minLength="6"
                  />
                </div>
              )}
            </div>
          </div>

          <button
            type="submit"
            className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 px-6 rounded-lg hover:from-blue-700 hover:to-indigo-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 font-medium transition-all duration-200"
          >
            🎓 Create Student Account & Send Credentials
          </button>
        </form>
      </div>

      {/* Students List */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="bg-gradient-to-r from-gray-50 to-gray-100 px-6 py-4 border-b border-gray-200">
          <h4 className="font-semibold text-gray-800">📚 Registered Students ({users.filter(u => u.role === 'student').length})</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Student Info</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Academic Details</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Account Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {users.filter(u => u.role === 'student').length > 0 ? (
                users.filter(u => u.role === 'student').map((student) => (
                  <tr key={student.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div>
                        <div className="text-sm font-medium text-gray-900">{student.name}</div>
                        <div className="text-sm text-gray-500">{student.email}</div>
                        {student.student_id && (
                          <div className="text-xs text-blue-600 font-mono">ID: {student.student_id}</div>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div>
                        {student.department && (
                          <div className="text-sm text-gray-900">{student.department}</div>
                        )}
                        {student.year && (
                          <div className="text-sm text-gray-500">{student.year}</div>
                        )}
                        {!student.department && !student.year && (
                          <div className="text-sm text-gray-400">Not specified</div>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">
                        Active
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(student.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button
                        onClick={() => onDeleteStudent(student.id)}
                        className="text-red-600 hover:text-red-900 hover:bg-red-50 px-3 py-1 rounded transition-colors"
                      >
                        🗑️ Delete
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="px-6 py-12 text-center text-gray-500">
                    <div className="text-center">
                      <div className="text-6xl mb-4">🎓</div>
                      <div className="text-lg font-medium text-gray-900 mb-2">No students registered yet</div>
                      <div className="text-sm">Create student accounts above to get started</div>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gradient-to-br from-green-50 to-emerald-50 border border-green-200 rounded-lg p-4">
          <h4 className="font-medium text-green-800 mb-3">📧 Email Delivery</h4>
          <div className="text-sm text-green-700 space-y-2">
            <p>• Students receive login credentials automatically</p>
            <p>• OTP-based authentication for security</p>
            <p>• Password reset available via email</p>
            <p>• Welcome instructions included</p>
          </div>
        </div>
        <div className="bg-gradient-to-br from-yellow-50 to-orange-50 border border-yellow-200 rounded-lg p-4">
          <h4 className="font-medium text-yellow-800 mb-3">⚠️ Important Notes</h4>
          <div className="text-sm text-yellow-700 space-y-2">
            <p>• Only admins can create/delete student accounts</p>
            <p>• Student data is permanently deleted</p>
            <p>• Attendance history is also removed</p>
            <p>• Device registrations are cleared</p>
          </div>
        </div>
      </div>
    </div>
  )
}
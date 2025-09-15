import React, { useState, useEffect } from 'react';
import { api } from '../api';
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
} from 'chart.js';
import { Bar, Line, Doughnut } from 'react-chartjs-2';

// Register Chart.js components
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
);

const AIAnalyticsDashboard = ({ students: propStudents = [], dashboardStats: propDashboardStats = {} }) => {
  const [classAnalytics, setClassAnalytics] = useState(null);
  const [selectedStudent, setSelectedStudent] = useState(null);
  const [studentAnalytics, setStudentAnalytics] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [students, setStudents] = useState(propStudents);
  const [dashboardStats, setDashboardStats] = useState(propDashboardStats);

  useEffect(() => {
    loadAllData();
  }, []);

  const loadAllData = async () => {
    try {
      setLoading(true);
      
      // Load dashboard stats if not provided via props
      if (Object.keys(propDashboardStats).length === 0) {
        const statsResponse = await api.get('/api/dashboard/stats');
        setDashboardStats(statsResponse.data);
      }
      
      // Load students data if not provided via props
      if (propStudents.length === 0) {
        const studentsResponse = await api.get('/api/dashboard/students');
        setStudents(studentsResponse.data);
      }
      
      // Load class analytics
      await loadClassAnalytics();
      await loadRecommendations();
    } catch (error) {
      console.error('Error loading analytics data:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadClassAnalytics = async () => {
    try {
      setLoading(true);
      // Get comprehensive class analytics from AI endpoint
      const response = await api.get('/api/ai-analytics/class');
      
      setClassAnalytics(response.data);
    } catch (error) {
      console.error('Error loading class analytics:', error);
      // Fallback to basic dashboard stats
      try {
        const statsResponse = await api.get('/api/dashboard/stats');
        setClassAnalytics({
          class_summary: {
            total_students: statsResponse.data.total_students || 0,
            class_average: (statsResponse.data.attendance_rate || 0) / 100,
            high_risk_count: 0,
            medium_risk_count: 0,
            low_risk_count: 0
          },
          student_analytics: [],
          ai_insights: []
        });
      } catch (fallbackError) {
        console.error('Error loading fallback data:', fallbackError);
      }
    } finally {
      setLoading(false);
    }
  };

  const loadStudentAnalytics = async (studentId) => {
    try {
      setLoading(true);
      // Get detailed student analytics from AI endpoint
      const response = await api.get(`/api/ai-analytics/student/${studentId}`);
      
      setStudentAnalytics(response.data);
      setSelectedStudent(studentId);
    } catch (error) {
      console.error('Error loading student analytics:', error);
      // Fallback to basic student data
      try {
        const studentResponse = await api.get(`/users/${studentId}`);
        const attendanceResponse = await api.get(`/attendance/user/${studentId}`);
        
        const presentCount = attendanceResponse.data.filter(r => r.status === 'present').length;
        const attendanceRate = attendanceResponse.data.length > 0 ? 
          (presentCount / attendanceResponse.data.length * 100) : 0;
          
        setStudentAnalytics({
          student_name: studentResponse.data.name,
          insights: [
            {
              title: "Attendance Summary",
              description: `This student has ${attendanceResponse.data.length} attendance records with ${attendanceRate.toFixed(1)}% attendance rate.`,
              severity: attendanceRate < 60 ? "high" : attendanceRate < 75 ? "medium" : "low",
              type: "summary"
            }
          ],
          attendance_data: attendanceResponse.data,
          risk_level: attendanceRate < 60 ? "high" : attendanceRate < 75 ? "medium" : "low"
        });
        setSelectedStudent(studentId);
      } catch (fallbackError) {
        console.error('Error loading fallback student data:', fallbackError);
      }
    } finally {
      setLoading(false);
    }
  };

  const loadRecommendations = async () => {
    try {
      // Get AI recommendations
      const response = await api.get('/api/ai-analytics/recommendations');
      setRecommendations(response.data.recommendations || []);
    } catch (error) {
      console.error('Error loading recommendations:', error);
      // Fallback to basic recommendations
      setRecommendations([
        {
          title: "Improve Overall Attendance",
          description: "Current class attendance is at " + (dashboardStats.attendance_rate || 0) + "%. Consider implementing engagement strategies to improve participation.",
          priority: "medium",
          type: "general"
        },
        {
          title: "Focus on At-Risk Students",
          description: "Identify and support students with attendance below 75% through personalized interventions.",
          priority: "high",
          type: "action"
        },
        {
          title: "Track Attendance Trends",
          description: "Monitor weekly attendance patterns to identify recurring issues and address them proactively.",
          priority: "medium",
          type: "monitoring"
        }
      ]);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'bg-red-100 text-red-800 border-red-200';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'low': return 'bg-green-100 text-green-800 border-green-200';
      default: return 'bg-blue-100 text-blue-800 border-blue-200';
    }
  };

  const getInsightIcon = (type) => {
    switch (type) {
      case 'alert': return '🚨';
      case 'trend': return '📈';
      case 'recommendation': return '💡';
      case 'summary': return '📊';
      default: return '📋';
    }
  };

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'high': return 'text-red-600 bg-red-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'border-l-4 border-red-500';
      case 'medium': return 'border-l-4 border-yellow-500';
      case 'low': return 'border-l-4 border-green-500';
      default: return 'border-l-4 border-blue-500';
    }
  };

  // Chart data configurations
  const attendanceDistributionData = {
    labels: ['Excellent (90%+)', 'Good (75-89%)', 'Fair (60-74%)', 'Needs Attention (<60%)'],
    datasets: [
      {
        label: 'Number of Students',
        data: [
          students.filter(s => s.attendance_rate >= 90).length,
          students.filter(s => s.attendance_rate >= 75 && s.attendance_rate < 90).length,
          students.filter(s => s.attendance_rate >= 60 && s.attendance_rate < 75).length,
          students.filter(s => s.attendance_rate < 60).length
        ],
        backgroundColor: [
          'rgba(34, 197, 94, 0.6)',
          'rgba(59, 130, 246, 0.6)',
          'rgba(255, 193, 7, 0.6)',
          'rgba(239, 68, 68, 0.6)'
        ],
        borderColor: [
          'rgba(34, 197, 94, 1)',
          'rgba(59, 130, 246, 1)',
          'rgba(255, 193, 7, 1)',
          'rgba(239, 68, 68, 1)'
        ],
        borderWidth: 1,
      },
    ],
  };

  const attendanceTrendData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
    datasets: [
      {
        label: 'Attendance Rate',
        data: [75, 82, 78, 85, 80],
        fill: false,
        borderColor: 'rgb(59, 130, 246)',
        tension: 0.1,
      },
    ],
  };

  const riskDistributionData = {
    labels: ['Low Risk', 'Medium Risk', 'High Risk'],
    datasets: [
      {
        data: [
          students.filter(s => s.attendance_rate >= 75).length,
          students.filter(s => s.attendance_rate >= 60 && s.attendance_rate < 75).length,
          students.filter(s => s.attendance_rate < 60).length
        ],
        backgroundColor: [
          'rgba(34, 197, 94, 0.6)',
          'rgba(255, 193, 7, 0.6)',
          'rgba(239, 68, 68, 0.6)'
        ],
        borderColor: [
          'rgba(34, 197, 94, 1)',
          'rgba(255, 193, 7, 1)',
          'rgba(239, 68, 68, 1)'
        ],
        borderWidth: 1,
      },
    ],
  };

  if (loading && (!classAnalytics || students.length === 0)) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        <span className="ml-3 text-gray-600">Loading Analytics...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-blue-600 text-white p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-2">🤖 AI Student Analytics Dashboard</h2>
        <p className="opacity-90">Advanced insights and recommendations for student attendance patterns</p>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'overview', name: '📊 Overview', icon: '' },
            { id: 'analytics', name: '📈 Class Analytics', icon: '' },
            { id: 'students', name: '👥 Student Insights', icon: '' },
            { id: 'recommendations', name: '💡 AI Recommendations', icon: '' }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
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

      {/* Overview Tab */}
      {activeTab === 'overview' && classAnalytics && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">👥</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Total Students</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {classAnalytics.class_summary?.total_students || 0}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">📈</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Attendance Rate</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {classAnalytics.class_summary?.class_average ? (classAnalytics.class_summary.class_average * 100).toFixed(1) : '0.0'}%
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">⚠️</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">High Risk Students</p>
                <p className="text-2xl font-semibold text-red-600">
                  {classAnalytics.class_summary?.high_risk_count || 0}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">📊</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">AI Insights</p>
                <p className="text-2xl font-semibold text-purple-600">
                  {classAnalytics.ai_insights?.length || 0}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Overview Tab - AI Insights */}
      {activeTab === 'overview' && classAnalytics && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">🤖 AI-Powered Insights</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {classAnalytics.ai_insights && classAnalytics.ai_insights.length > 0 ? (
              classAnalytics.ai_insights.slice(0, 4).map((insight, index) => (
                <div key={index} className={`p-4 rounded-lg border ${getSeverityColor(insight.severity)}`}>
                  <div className="flex items-start">
                    <span className="text-xl mr-3">{getInsightIcon(insight.type)}</span>
                    <div className="flex-1">
                      <h4 className="font-semibold text-gray-900">{insight.title}</h4>
                      <p className="text-gray-700 mt-1 text-sm">{insight.description}</p>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="col-span-2 text-center py-8 text-gray-500">
                <div className="text-4xl mb-2">🤖</div>
                <p>No AI insights available yet</p>
                <p className="text-sm">AI insights will appear as attendance patterns emerge</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Class Analytics Tab */}
      {activeTab === 'analytics' && (
        <div className="space-y-6">
          {/* Attendance Distribution Chart */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">📊 Attendance Distribution</h3>
            <div className="h-64">
              <Bar 
                data={attendanceDistributionData} 
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      position: 'top',
                    },
                  }
                }} 
              />
            </div>
          </div>

          {/* Risk Distribution */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">⚠️ Risk Distribution</h3>
              <div className="h-48">
                <Doughnut 
                  data={riskDistributionData} 
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: {
                        position: 'bottom',
                      },
                    }
                  }} 
                />
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">📈 Attendance Trends</h3>
              <div className="h-48">
                <Line 
                  data={attendanceTrendData} 
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: {
                        position: 'bottom',
                      },
                    }
                  }} 
                />
              </div>
            </div>
          </div>

          {/* Detailed Analytics */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">📋 Detailed Class Analytics</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Metric</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Value</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">Total Students</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{classAnalytics?.class_summary?.total_students || 0}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-green-100 text-green-800">
                        Active
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">Class Average</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {classAnalytics?.class_summary?.class_average ? (classAnalytics.class_summary.class_average * 100).toFixed(1) : '0.0'}%
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        (classAnalytics?.class_summary?.class_average || 0) >= 0.75 ? 'bg-green-100 text-green-800' : 
                        (classAnalytics?.class_summary?.class_average || 0) >= 0.60 ? 'bg-yellow-100 text-yellow-800' : 
                        'bg-red-100 text-red-800'
                      }`}>
                        {(classAnalytics?.class_summary?.class_average || 0) >= 0.75 ? 'Excellent' : 
                         (classAnalytics?.class_summary?.class_average || 0) >= 0.60 ? 'Good' : 'Needs Attention'}
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">High Risk Students</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{classAnalytics?.class_summary?.high_risk_count || 0}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-red-100 text-red-800">
                        Attention Required
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">AI Insights Generated</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{classAnalytics?.ai_insights?.length || 0}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-purple-100 text-purple-800">
                        Analyzed
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Student Insights Tab */}
      {activeTab === 'students' && (
        <div className="space-y-6">
          {/* Student Selection */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">👥 Select Student for Detailed Insights</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {students.map((student) => (
                <button
                  key={student.student_id}
                  onClick={() => loadStudentAnalytics(student.student_id)}
                  className={`p-4 text-left rounded-lg border ${
                    selectedStudent === student.student_id 
                      ? 'border-blue-500 bg-blue-50' 
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-medium text-gray-900">{student.student_name}</h4>
                      <p className="text-sm text-gray-500">{student.student_email}</p>
                    </div>
                    <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                      student.attendance_rate >= 75 ? 'bg-green-100 text-green-800' :
                      student.attendance_rate >= 60 ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {student.attendance_rate?.toFixed(1) || '0.0'}%
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Detailed Student Analytics */}
          {studentAnalytics && (
            <div className="bg-white p-6 rounded-lg shadow">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-gray-900">
                  🎓 {studentAnalytics.student_name} - Detailed Analytics
                </h3>
                <span className={`px-3 py-1 rounded-full text-sm font-semibold ${getRiskColor(studentAnalytics.risk_level)}`}>
                  {studentAnalytics.risk_level?.charAt(0).toUpperCase() + studentAnalytics.risk_level?.slice(1) || 'Unknown'} Risk
                </span>
              </div>

              {/* AI Insights for Student */}
              <div className="mb-6">
                <h4 className="font-medium text-gray-900 mb-3">🤖 AI-Powered Insights</h4>
                <div className="space-y-3">
                  {studentAnalytics.insights && studentAnalytics.insights.length > 0 ? (
                    studentAnalytics.insights.map((insight, index) => (
                      <div key={index} className={`p-3 rounded-lg border-l-4 ${getSeverityColor(insight.severity)}`}>
                        <div className="flex items-start">
                          <span className="text-lg mr-2">{getInsightIcon(insight.type)}</span>
                          <div>
                            <h5 className="font-medium text-gray-900">{insight.title}</h5>
                            <p className="text-sm text-gray-700 mt-1">{insight.description}</p>
                          </div>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="text-center py-4 text-gray-500">
                      <p>No specific insights available for this student</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Attendance History */}
              <div>
                <h4 className="font-medium text-gray-900 mb-3">📅 Recent Attendance History</h4>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Class</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {studentAnalytics.attendance_data && studentAnalytics.attendance_data.length > 0 ? (
                        studentAnalytics.attendance_data.slice(0, 5).map((record, index) => (
                          <tr key={index}>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                              {new Date(record.timestamp).toLocaleDateString()}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                              {record.class_code || 'Unknown Class'}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm">
                              <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                                record.status === 'present' ? 'bg-green-100 text-green-800' :
                                record.status === 'absent' ? 'bg-red-100 text-red-800' :
                                'bg-gray-100 text-gray-800'
                              }`}>
                                {record.status?.charAt(0).toUpperCase() + record.status?.slice(1) || 'Unknown'}
                              </span>
                            </td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan="3" className="px-6 py-4 text-center text-sm text-gray-500">
                            No attendance records found
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* AI Recommendations Tab */}
      {activeTab === 'recommendations' && (
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">💡 AI-Powered Recommendations</h3>
            <div className="space-y-4">
              {recommendations && recommendations.length > 0 ? (
                recommendations.map((recommendation, index) => (
                  <div 
                    key={index} 
                    className={`p-4 rounded-lg border ${getPriorityColor(recommendation.priority)}`}
                  >
                    <div className="flex items-start">
                      <span className="text-xl mr-3">💡</span>
                      <div className="flex-1">
                        <h4 className="font-semibold text-gray-900">{recommendation.title}</h4>
                        <p className="text-gray-700 mt-1">{recommendation.description}</p>
                        <div className="mt-2 flex items-center">
                          <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                            recommendation.priority === 'high' ? 'bg-red-100 text-red-800' :
                            recommendation.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                            'bg-green-100 text-green-800'
                          }`}>
                            {recommendation.priority?.charAt(0).toUpperCase() + recommendation.priority?.slice(1) || 'Medium'} Priority
                          </span>
                          <span className="ml-2 px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                            {recommendation.type || 'General'}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <div className="text-4xl mb-2">💡</div>
                  <p>No AI recommendations available yet</p>
                  <p className="text-sm">AI recommendations will appear as attendance patterns emerge</p>
                </div>
              )}
            </div>
          </div>

          {/* Actionable Steps */}
          <div className="bg-blue-50 border-l-4 border-blue-400 p-4 rounded">
            <div className="flex">
              <div className="flex-shrink-0">
                <span className="text-blue-400 text-xl">ℹ️</span>
              </div>
              <div className="ml-3">
                <p className="text-sm text-blue-700">
                  <strong>How to use these recommendations:</strong> Review the high-priority items first and implement 
                  actionable steps to improve student attendance. The AI system continuously analyzes patterns to 
                  provide these insights.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AIAnalyticsDashboard;
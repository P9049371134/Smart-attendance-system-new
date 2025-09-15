import React, { useState, useEffect } from 'react';
import { api } from '../api';

const AIAnalyticsDashboard = ({ userRole = 'teacher' }) => {
  const [classAnalytics, setClassAnalytics] = useState(null);
  const [selectedStudent, setSelectedStudent] = useState(null);
  const [studentAnalytics, setStudentAnalytics] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadClassAnalytics();
    loadRecommendations();
  }, []);

  const loadClassAnalytics = async () => {
    try {
      setLoading(true);
      // For simplicity, we'll use dashboard stats instead of complex AI analytics
      const response = await api.get('/dashboard/stats');
      setClassAnalytics({
        class_summary: {
          total_students: response.data.total_students,
          class_average: response.data.attendance_rate / 100,
          high_risk_count: 0,
          medium_risk_count: 0
        },
        ai_insights: [
          {
            title: "Attendance Overview",
            description: `Current attendance rate is ${response.data.attendance_rate}%. ${response.data.present_today} out of ${response.data.total_students} students are present today.`,
            severity: "info",
            type: "summary"
          }
        ],
        student_analytics: []
      });
    } catch (error) {
      console.error('Error loading class analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStudentAnalytics = async (studentId) => {
    try {
      setLoading(true);
      // Simplified student analytics
      const studentResponse = await api.get(`/users/${studentId}`);
      const attendanceResponse = await api.get(`/attendance/user/${studentId}`);
      
      setStudentAnalytics({
        student_name: studentResponse.data.name,
        insights: [
          {
            title: "Attendance Summary",
            description: `This student has ${attendanceResponse.data.length} attendance records with ${(attendanceResponse.data.filter(r => r.status === 'present').length / attendanceResponse.data.length * 100 || 0).toFixed(1)}% attendance rate.`,
            severity: "info",
            type: "summary"
          }
        ]
      });
      setSelectedStudent(studentId);
    } catch (error) {
      console.error('Error loading student analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadRecommendations = async () => {
    try {
      // Simplified recommendations
      setRecommendations([
        {
          title: "Improve Attendance",
          description: "Encourage students to attend classes regularly for better learning outcomes.",
          priority: "medium",
          type: "general"
        },
        {
          title: "Track Absentees",
          description: "Follow up with students who have low attendance rates.",
          priority: "high",
          type: "action"
        }
      ]);
    } catch (error) {
      console.error('Error loading recommendations:', error);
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

  if (loading && !classAnalytics) {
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
        <h2 className="text-2xl font-bold mb-2">📊 Attendance Analytics</h2>
        <p className="opacity-90">Simple insights for better attendance management</p>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'overview', name: 'Overview', icon: '📊' },
            { id: 'students', name: 'Students', icon: '👥' },
            { id: 'recommendations', name: 'Tips', icon: '💡' }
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
              {tab.icon} {tab.name}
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
                  {classAnalytics.class_summary.total_students}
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
                  {(classAnalytics.class_summary.class_average * 100).toFixed(1)}%
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">✅</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Present Today</p>
                <p className="text-2xl font-semibold text-green-600">
                  {classAnalytics.class_summary.total_students > 0 ? Math.round(classAnalytics.class_summary.class_average * classAnalytics.class_summary.total_students) : 0}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">❌</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Absent Today</p>
                <p className="text-2xl font-semibold text-red-600">
                  {classAnalytics.class_summary.total_students > 0 ? Math.round((1 - classAnalytics.class_summary.class_average) * classAnalytics.class_summary.total_students) : 0}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* AI Insights Tab - Simplified */}
      {activeTab === 'overview' && classAnalytics && (
        <div className="space-y-4">
          {classAnalytics.ai_insights.map((insight, index) => (
            <div key={index} className={`p-4 rounded-lg border-l-4 ${getSeverityColor(insight.severity)}`}>
              <div className="flex items-start">
                <span className="text-xl mr-3">{getInsightIcon(insight.type)}</span>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">{insight.title}</h4>
                  <p className="text-gray-700 mt-1">{insight.description}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Students Analysis Tab */}
      {activeTab === 'students' && (
        <div className="space-y-6">
          {/* Simple message */}
          <div className="bg-blue-50 border-l-4 border-blue-400 p-4">
            <div className="flex">
              <div className="flex-shrink-0">
                <span className="text-blue-400 text-xl">ℹ️</span>
              </div>
              <div className="ml-3">
                <p className="text-sm text-blue-700">
                  <strong>Student Analysis:</strong> Visit the main dashboard to see detailed student attendance information.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Recommendations Tab - Simplified as Tips */}
      {activeTab === 'recommendations' && (
        <div className="space-y-4">
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">💡 Simple Tips for Better Attendance</h3>
            <ul className="space-y-3">
              <li className="flex items-start">
                <span className="text-green-500 mr-2">✅</span>
                <span>Encourage students to attend classes regularly for better learning outcomes.</span>
              </li>
              <li className="flex items-start">
                <span className="text-green-500 mr-2">✅</span>
                <span>Follow up with students who have low attendance rates.</span>
              </li>
              <li className="flex items-start">
                <span className="text-green-500 mr-2">✅</span>
                <span>Use the real-time detection feed to monitor classroom activity.</span>
              </li>
              <li className="flex items-start">
                <span className="text-green-500 mr-2">✅</span>
                <span>Review attendance trends weekly to identify patterns.</span>
              </li>
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};

export default AIAnalyticsDashboard;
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
      const response = await api.get('/api/ai-analytics/class');
      setClassAnalytics(response.data);
    } catch (error) {
      console.error('Error loading class analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStudentAnalytics = async (studentId) => {
    try {
      setLoading(true);
      const response = await api.get(`/api/ai-analytics/student/${studentId}`);
      setStudentAnalytics(response.data);
      setSelectedStudent(studentId);
    } catch (error) {
      console.error('Error loading student analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadRecommendations = async () => {
    try {
      const response = await api.get('/api/ai-analytics/recommendations');
      setRecommendations(response.data.recommendations);
    } catch (error) {
      console.error('Error loading recommendations:', error);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'bg-red-100 text-red-800 border-red-200';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'low': return 'bg-green-100 text-green-800 border-green-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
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
        <span className="ml-3 text-gray-600">Loading AI Analytics...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-blue-600 text-white p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-2">🤖 AI-Powered Attendance Analytics</h2>
        <p className="opacity-90">Intelligent insights and recommendations for better attendance management</p>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'overview', name: 'Class Overview', icon: '📊' },
            { id: 'insights', name: 'AI Insights', icon: '🔍' },
            { id: 'students', name: 'Student Analysis', icon: '👥' },
            { id: 'recommendations', name: 'Recommendations', icon: '💡' }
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

      {/* Class Overview Tab */}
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
                <p className="text-sm font-medium text-gray-500">Class Average</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {(classAnalytics.class_summary.class_average * 100).toFixed(1)}%
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">🔴</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">High Risk</p>
                <p className="text-2xl font-semibold text-red-600">
                  {classAnalytics.class_summary.high_risk_count}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow border">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl">🟡</div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Medium Risk</p>
                <p className="text-2xl font-semibold text-yellow-600">
                  {classAnalytics.class_summary.medium_risk_count}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* AI Insights Tab */}
      {activeTab === 'insights' && classAnalytics && (
        <div className="space-y-4">
          {classAnalytics.ai_insights.map((insight, index) => (
            <div key={index} className={`p-4 rounded-lg border-l-4 ${getSeverityColor(insight.severity)}`}>
              <div className="flex items-start">
                <span className="text-xl mr-3">{getInsightIcon(insight.type)}</span>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">{insight.title}</h4>
                  <p className="text-gray-700 mt-1">{insight.description}</p>
                  {insight.data && (
                    <div className="mt-2 text-sm text-gray-600">
                      {insight.data.students && (
                        <p><strong>Affected Students:</strong> {insight.data.students.join(', ')}</p>
                      )}
                      {insight.data.class_average && (
                        <p><strong>Class Average:</strong> {(insight.data.class_average * 100).toFixed(1)}%</p>
                      )}
                    </div>
                  )}
                </div>
                <span className={`px-2 py-1 rounded text-xs font-medium ${getSeverityColor(insight.severity)}`}>
                  {insight.severity.toUpperCase()}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Students Analysis Tab */}
      {activeTab === 'students' && classAnalytics && (
        <div className="space-y-6">
          {/* Student List */}
          <div className="bg-white rounded-lg shadow overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Student Performance Analysis</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Student</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Attendance Rate</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Trend</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Risk Level</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {classAnalytics.student_analytics.map((student) => (
                    <tr key={student.student_id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium text-gray-900">{student.student_name}</div>
                        <div className="text-sm text-gray-500">{student.attended}/{student.total_classes} classes</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm text-gray-900">{(student.attendance_rate * 100).toFixed(1)}%</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          student.trend === 'improving' ? 'bg-green-100 text-green-800' :
                          student.trend === 'declining' ? 'bg-red-100 text-red-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {student.trend === 'improving' ? '📈 Improving' :
                           student.trend === 'declining' ? '📉 Declining' : '➡️ Stable'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getRiskColor(student.risk_level)}`}>
                          {student.risk_level.toUpperCase()}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                        <button
                          onClick={() => loadStudentAnalytics(student.student_id)}
                          className="text-blue-600 hover:text-blue-900"
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Selected Student Details */}
          {studentAnalytics && (
            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="text-lg font-medium text-gray-900 mb-4">
                📋 Detailed Analysis: {studentAnalytics.student_name}
              </h4>
              <div className="space-y-4">
                {studentAnalytics.insights.map((insight, index) => (
                  <div key={index} className={`p-3 rounded border-l-4 ${getSeverityColor(insight.severity)}`}>
                    <div className="flex items-start">
                      <span className="text-lg mr-2">{getInsightIcon(insight.type)}</span>
                      <div>
                        <h5 className="font-medium">{insight.title}</h5>
                        <p className="text-sm text-gray-600 mt-1">{insight.description}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Recommendations Tab */}
      {activeTab === 'recommendations' && (
        <div className="space-y-4">
          {recommendations.map((rec, index) => (
            <div key={index} className="bg-white p-6 rounded-lg shadow border-l-4 border-blue-500">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h4 className="text-lg font-semibold text-gray-900 mb-2">{rec.title}</h4>
                  <p className="text-gray-700 mb-3">{rec.description}</p>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      rec.priority === 'high' ? 'bg-red-100 text-red-800' :
                      rec.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {rec.priority.toUpperCase()} PRIORITY
                    </span>
                    <span className="text-xs text-gray-500">{rec.type}</span>
                  </div>
                </div>
                <div className="text-2xl">💡</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AIAnalyticsDashboard;
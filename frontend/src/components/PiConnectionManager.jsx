import React, { useState, useEffect } from 'react';
import { api } from '../api';
import { auth } from '../firebaseConfig';

const PiConnectionManager = ({ devices }) => {
  console.log('PiConnectionManager: Component loaded with devices:', devices);
  console.log('Devices length:', devices ? devices.length : 'undefined');
  console.log('Devices type:', typeof devices);
  console.log('Is devices an array?', Array.isArray(devices));
  
  // Check if devices prop is valid
  const isValidDevices = Array.isArray(devices) && devices.length > 0;
  console.log('isValidDevices:', isValidDevices);
  
  // Add a fallback for empty devices
  const devicesToUse = isValidDevices ? devices : [
    {
      device_id: 'demo_1',
      device_name: 'Demo Device 1',
      classroom_id: 'ROOM_A_101',
      classroom_name: 'Demo Classroom'
    },
    {
      device_id: 'demo_2', 
      device_name: 'Demo Device 2',
      classroom_id: 'ROOM_B_202',
      classroom_name: 'Demo Classroom 2'
    }
  ];
  const showDemoDevices = !isValidDevices;
  console.log('Using devices:', devicesToUse, 'Show demo:', showDemoDevices);
  
  const [selectedDevice, setSelectedDevice] = useState('');
  const [piIp, setPiIp] = useState('100.73.20.56'); // Default Tailscale IP
  const [piUsername, setPiUsername] = useState('pruthviraj');
  const [connectionStatus, setConnectionStatus] = useState(null);
  const [isConnecting, setIsConnecting] = useState(false);
  const [isCheckingStatus, setIsCheckingStatus] = useState(false);
  const [verificationResult, setVerificationResult] = useState(null);

  // Set auth token for API requests
  useEffect(() => {
    const setAuthToken = async () => {
      try {
        const user = auth.currentUser;
        if (user) {
          const token = await user.getIdToken();
          api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
          console.log('Auth token set for PiConnectionManager');
        } else {
          console.log('No current user for PiConnectionManager');
        }
      } catch (error) {
        console.error('Error setting auth token:', error);
      }
    };
    setAuthToken();
  }, []);

  // Load connection status when component mounts or selected device changes
  useEffect(() => {
    console.log('PiConnectionManager: useEffect triggered, selectedDevice:', selectedDevice);
    if (selectedDevice) {
      checkStatus();
    }
  }, [selectedDevice]);

  const connectPi = async () => {
    if (!selectedDevice) {
      alert('Please select a device');
      return;
    }

    if (!piIp) {
      alert('Please enter a Pi IP address');
      return;
    }

    setIsConnecting(true);
    try {
      const response = await api.post('/api/pi/connect', {
        device_id: selectedDevice,
        pi_ip: piIp,
        pi_username: piUsername,
        tailscale_ip: piIp
      });

      setConnectionStatus(response.data);
      setVerificationResult({
        status: 'success',
        message: `✅ Pi successfully connected and verified!\nIP: ${piIp}\nDevice: ${response.data.device_id}`
      });
      alert(`✅ Pi connected and verified successfully to device ${selectedDevice}!`);
    } catch (error) {
      console.error('Error connecting Pi:', error);
      const errorMessage = error.response?.data?.detail || error.message;
      setVerificationResult({
        status: 'error',
        message: `❌ Failed to connect Pi: ${errorMessage}`
      });
      alert(`❌ Failed to connect Pi: ${errorMessage}`);
    } finally {
      setIsConnecting(false);
    }
  };

  const checkStatus = async () => {
    if (!selectedDevice) {
      alert('Please select a device');
      return;
    }

    setIsCheckingStatus(true);
    try {
      const response = await api.get(`/api/pi/status/${selectedDevice}`);
      setConnectionStatus(response.data);
      
      // Show verification result
      if (response.data.status === 'connected') {
        setVerificationResult({
          status: 'success',
          message: `✅ Pi is connected and verified!\nIP: ${response.data.pi_ip}\nStatus: ${response.data.status}`
        });
      } else {
        setVerificationResult({
          status: 'warning',
          message: `⚠️ Pi connection issue\nIP: ${response.data.pi_ip}\nStatus: ${response.data.status}`
        });
      }
    } catch (error) {
      console.error('Error checking Pi status:', error);
      const errorMessage = error.response?.data?.detail || error.message;
      setVerificationResult({
        status: 'error',
        message: `❌ Failed to check Pi status: ${errorMessage}`
      });
      setConnectionStatus(null);
    } finally {
      setIsCheckingStatus(false);
    }
  };

  const verifyConnection = async () => {
    if (!selectedDevice) {
      alert('Please select a device');
      return;
    }

    setIsCheckingStatus(true);
    try {
      const response = await api.post(`/api/pi/verify/${selectedDevice}`);
      setConnectionStatus(response.data);
      
      // Show verification result
      if (response.data.status === 'success' || response.data.status === 'connected') {
        setVerificationResult({
          status: 'success',
          message: `✅ Pi connection verified!\nIP: ${response.data.pi_ip}\n${response.data.message}`
        });
        alert(`✅ Pi connection verified successfully!`);
      } else {
        setVerificationResult({
          status: 'warning',
          message: `⚠️ Pi connection issue: ${response.data.message}\nIP: ${response.data.pi_ip}`
        });
        alert(`⚠️ Pi connection issue: ${response.data.message}`);
      }
    } catch (error) {
      console.error('Error verifying Pi connection:', error);
      const errorMessage = error.response?.data?.detail || error.message;
      setVerificationResult({
        status: 'error',
        message: `❌ Failed to verify Pi connection: ${errorMessage}`
      });
      alert(`❌ Failed to verify Pi connection: ${errorMessage}`);
    } finally {
      setIsCheckingStatus(false);
    }
  };

  const disconnectPi = async () => {
    if (!selectedDevice) {
      alert('Please select a device');
      return;
    }

    if (!window.confirm('Are you sure you want to disconnect the Pi from this device?')) {
      return;
    }

    try {
      await api.post(`/api/pi/disconnect/${selectedDevice}`);
      setConnectionStatus(null);
      setVerificationResult({
        status: 'info',
        message: `ℹ️ Pi disconnected from device ${selectedDevice}`
      });
      alert(`✅ Pi disconnected from device ${selectedDevice}`);
    } catch (error) {
      console.error('Error disconnecting Pi:', error);
      const errorMessage = error.response?.data?.detail || error.message;
      setVerificationResult({
        status: 'error',
        message: `❌ Failed to disconnect Pi: ${errorMessage}`
      });
      alert(`❌ Failed to disconnect Pi: ${errorMessage}`);
    }
  };

  return (
    <div className="bg-gradient-to-r from-purple-50 to-pink-50 border border-purple-200 rounded-lg shadow p-6 mb-6">
      <div className="flex items-center mb-4">
        <div className="text-2xl mr-3">🍓</div>
        <h3 className="text-xl font-bold text-purple-800">Raspberry Pi Connection Features</h3>
      </div>
      
      {showDemoDevices && (
        <div className="bg-yellow-100 text-yellow-800 p-4 rounded mb-4">
          <h4 className="font-bold mb-2">⚠️ Demo Mode</h4>
          <p className="mb-2">Devices data not available, showing demo devices instead.</p>
          <p className="text-sm">In a real environment, this would show actual registered IoT devices.</p>
        </div>
      )}
      
      <div className="bg-yellow-100 text-yellow-800 p-2 rounded mb-4 text-sm">
        Debug: PiConnectionManager component is loaded and rendered
      </div>
      
      <p className="text-purple-700 mb-6">
        Connect your Raspberry Pi to any IoT device. The system will verify the connection to ensure your Pi is actually reachable.
      </p>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Connection Form */}
        <div className="bg-white p-4 rounded-lg border border-gray-200 lg:col-span-2">
          <h4 className="font-semibold mb-3 text-gray-800">🔌 Connect Pi to Device</h4>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Select Device</label>
              <select
                value={selectedDevice}
                onChange={(e) => {
                  setSelectedDevice(e.target.value);
                  // Clear previous verification result when changing device
                  setVerificationResult(null);
                }}
                className="w-full border border-gray-300 p-2 rounded focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              >
                <option value="">Select a device...</option>
                {devicesToUse.map(device => (
                  <option key={device.device_id} value={device.device_id}>
                    {device.device_name} ({device.device_id})
                  </option>
                ))}
              </select>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Pi IP Address</label>
                <input
                  type="text"
                  value={piIp}
                  onChange={(e) => {
                    setPiIp(e.target.value);
                    // Clear previous verification result when changing IP
                    setVerificationResult(null);
                  }}
                  className="w-full border border-gray-300 p-2 rounded focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  placeholder="e.g., 100.73.20.56 or 192.168.1.100"
                />
                <p className="text-xs text-gray-500 mt-1">Enter your Pi's Tailscale or local IP address</p>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Pi Username</label>
                <input
                  type="text"
                  value={piUsername}
                  onChange={(e) => setPiUsername(e.target.value)}
                  className="w-full border border-gray-300 p-2 rounded focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  placeholder="e.g., pruthviraj"
                />
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2">
              <button
                onClick={connectPi}
                disabled={isConnecting || !selectedDevice || !piIp}
                className={`flex items-center px-4 py-2 rounded font-medium transition-colors ${
                  isConnecting || !selectedDevice || !piIp
                    ? 'bg-gray-400 text-gray-700 cursor-not-allowed' 
                    : 'bg-purple-600 hover:bg-purple-700 text-white'
                }`}
              >
                <span className="mr-2">🔌</span>
                {isConnecting ? 'Connecting & Verifying...' : 'Connect & Verify Pi'}
              </button>
              
              <button
                onClick={checkStatus}
                disabled={isCheckingStatus || !selectedDevice}
                className={`flex items-center px-4 py-2 rounded font-medium transition-colors ${
                  isCheckingStatus || !selectedDevice
                    ? 'bg-gray-400 text-gray-700 cursor-not-allowed' 
                    : 'bg-blue-500 hover:bg-blue-600 text-white'
                }`}
              >
                <span className="mr-2">🔍</span>
                {isCheckingStatus ? 'Checking Status...' : 'Check Status'}
              </button>
              
              <button
                onClick={verifyConnection}
                disabled={isCheckingStatus || !selectedDevice}
                className={`flex items-center px-4 py-2 rounded font-medium transition-colors ${
                  isCheckingStatus || !selectedDevice
                    ? 'bg-gray-400 text-gray-700 cursor-not-allowed' 
                    : 'bg-green-500 hover:bg-green-600 text-white'
                }`}
              >
                <span className="mr-2">✅</span>
                {isCheckingStatus ? 'Verifying...' : 'Verify Connection'}
              </button>
            </div>
            
            {selectedDevice && (
              <button
                onClick={disconnectPi}
                className="w-full bg-red-500 hover:bg-red-600 text-white py-2 px-4 rounded font-medium transition-colors"
              >
                🚫 Disconnect Pi
              </button>
            )}
          </div>
        </div>
        
        {/* Connection Status & Verification */}
        <div className="space-y-4">
          {/* Verification Result */}
          {verificationResult && (
            <div className={`p-4 rounded-lg border ${
              verificationResult.status === 'success' ? 'bg-green-50 border-green-200' :
              verificationResult.status === 'warning' ? 'bg-yellow-50 border-yellow-200' :
              verificationResult.status === 'error' ? 'bg-red-50 border-red-200' :
              'bg-blue-50 border-blue-200'
            }`}>
              <h4 className="font-semibold mb-2">
                {verificationResult.status === 'success' ? '✅ Verification Success' :
                 verificationResult.status === 'warning' ? '⚠️ Verification Warning' :
                 verificationResult.status === 'error' ? '❌ Verification Error' :
                 'ℹ️ Information'}
              </h4>
              <pre className="text-sm whitespace-pre-wrap">
                {verificationResult.message}
              </pre>
            </div>
          )}
          
          {/* Connection Status */}
          <div className="bg-white p-4 rounded-lg border border-gray-200">
            <h4 className="font-semibold text-gray-800 mb-3">📊 Connection Status</h4>
            
            {connectionStatus ? (
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="font-medium">Device ID:</span>
                  <span className="text-gray-700">{connectionStatus.device_id}</span>
                </div>
                <div className="flex justify-between">
                  <span className="font-medium">Pi IP:</span>
                  <span className="text-gray-700">{connectionStatus.pi_ip}</span>
                </div>
                <div className="flex justify-between">
                  <span className="font-medium">Username:</span>
                  <span className="text-gray-700">{connectionStatus.pi_username}</span>
                </div>
                <div className="flex justify-between">
                  <span className="font-medium">Status:</span>
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${
                    connectionStatus.status === 'success' || connectionStatus.status === 'connected' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {connectionStatus.status}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="font-medium">Connected At:</span>
                  <span className="text-gray-700">{new Date(connectionStatus.timestamp).toLocaleString()}</span>
                </div>
                <div className="mt-3 p-3 bg-blue-50 rounded border border-blue-200">
                  <p className="text-sm text-blue-700">{connectionStatus.message}</p>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 text-gray-500">
                <div className="text-4xl mb-3">🍓</div>
                <p className="font-medium text-gray-700">No Pi Connection</p>
                <p className="text-sm mt-1">Select a device and click "Connect & Verify Pi"</p>
              </div>
            )}
          </div>
        </div>
      </div>
      
      {/* Instructions */}
      <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <h4 className="font-semibold text-yellow-800 mb-2">📋 How to Use</h4>
        <ol className="list-decimal list-inside text-sm text-yellow-700 space-y-1">
          <li><strong>Select</strong> the IoT device you want to connect your Pi to</li>
          <li><strong>Enter</strong> your Pi's IP address (Tailscale or local network)</li>
          <li><strong>Enter</strong> your Pi's username (usually "pruthviraj")</li>
          <li><strong>Click</strong> "Connect & Verify Pi" to establish and verify the connection</li>
          <li><strong>Use</strong> "Check Status" or "Verify Connection" to confirm ongoing connectivity</li>
        </ol>
        <div className="mt-3 p-3 bg-white rounded border border-green-200">
          <p className="text-sm text-green-700">
            💡 <strong>Verification Process:</strong> The system will:
            <br />1. Ping your Pi to check if it's online
            <br />2. Check if SSH port is accessible
            <br />3. Confirm the connection is real, not just registered
          </p>
        </div>
      </div>
    </div>
  );
};

export default PiConnectionManager;
import { useState } from \"react\";
import { auth } from \"../firebaseConfig\";
import {
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
} from \"firebase/auth\";
import { setupDemoUsers } from \"../setup-demo-users.js\";
import { api } from \"../api\";

export default function Login() {
  const [email, setEmail] = useState(\"\");
  const [password, setPassword] = useState(\"\");
  const [otp, setOtp] = useState(\"\");
  const [isRegister, setIsRegister] = useState(false);
  const [useOTP, setUseOTP] = useState(false);
  const [otpSent, setOtpSent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [setupLoading, setSetupLoading] = useState(false);
  const [otpTimer, setOtpTimer] = useState(0);

  const handleAuth = async () => {
    if (!email || !password) {
      alert(\"Please fill in all fields\");
      return;
    }

    setLoading(true);
    try {
      if (isRegister) {
        await createUserWithEmailAndPassword(auth, email, password);
        alert(\"✅ User registered successfully!\");
      } else {
        await signInWithEmailAndPassword(auth, email, password);
        // No need to alert here - the auth state change will handle navigation
      }
    } catch (err) {
      alert(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleRequestOTP = async () => {
    if (!email) {
      alert(\"Please enter your email address\");
      return;
    }

    setLoading(true);
    try {
      const response = await api.post('/otp/request-otp', {
        email: email
      });
      
      setOtpSent(true);
      setOtpTimer(600); // 10 minutes
      
      // Start countdown timer
      const timer = setInterval(() => {
        setOtpTimer(prev => {
          if (prev <= 1) {
            clearInterval(timer);
            setOtpSent(false);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
      
      alert(`✅ ${response.data.message}\n\n${response.data.dev_otp ? `Development OTP: ${response.data.dev_otp}` : 'Check your email for the OTP code.'}`);
    } catch (err) {
      alert(`Error: ${err.response?.data?.detail || err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = async () => {
    if (!email || !otp) {
      alert(\"Please enter email and OTP\");
      return;
    }

    setLoading(true);
    try {
      const response = await api.post('/otp/verify-otp', {
        email: email,
        otp: otp
      });
      
      // Store user data and session
      localStorage.setItem('user', JSON.stringify(response.data.user));
      localStorage.setItem('session_token', response.data.session_token);
      
      alert(`✅ ${response.data.message}`);
      
      // Trigger auth state change manually for OTP login
      window.location.reload();
    } catch (err) {
      alert(`Error: ${err.response?.data?.detail || err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSetupDemo = async () => {
    setSetupLoading(true);
    try {
      await setupDemoUsers();
      alert(\"✅ Demo users created! You can now login with:\n\n\" +
            \"Admin: admin@test.com / password123\n\" +
            \"Teacher: teacher@test.com / password123\n\" +
            \"Student: student@test.com / password123\n\n\" + 
            \"Or use OTP login with any registered email!\");
    } catch (err) {
      alert(`Error setting up demo users: ${err.message}`);
    } finally {
      setSetupLoading(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className=\"flex flex-col items-center justify-center min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100\">
      <div className=\"bg-white p-8 shadow-2xl rounded-xl w-96 border border-gray-200\">
        <div className=\"text-center mb-6\">
          <h2 className=\"text-3xl font-bold text-gray-800 mb-2\">
            🎓 Smart Attendance
          </h2>
          <p className=\"text-gray-600 text-sm\">
            Complete IoT-based Hybrid Attendance System
          </p>
        </div>

        {/* Login Method Toggle */}
        <div className=\"flex bg-gray-100 rounded-lg p-1 mb-6\">
          <button
            onClick={() => { setUseOTP(false); setOtpSent(false); }}
            className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
              !useOTP 
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            Password Login
          </button>
          <button
            onClick={() => { setUseOTP(true); setIsRegister(false); }}
            className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
              useOTP 
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            🔐 OTP Login
          </button>
        </div>

        {useOTP ? (
          /* OTP Login Form */
          <div className=\"space-y-4\">
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">
                Email Address
              </label>
              <input
                type=\"email\"
                className=\"w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent\"
                placeholder=\"Enter your registered email\"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                disabled={loading || otpSent}
              />
            </div>

            {!otpSent ? (
              <button
                onClick={handleRequestOTP}
                disabled={loading}
                className=\"w-full bg-blue-600 text-white p-3 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium transition-colors\"
              >
                {loading ? '📤 Sending OTP...' : '📨 Send OTP to Email'}
              </button>
            ) : (
              <div className=\"space-y-4\">
                <div>
                  <label className=\"block text-sm font-medium text-gray-700 mb-1\">
                    Enter OTP Code
                  </label>
                  <input
                    type=\"text\"
                    className=\"w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-center text-lg font-mono\"
                    placeholder=\"000000\"
                    value={otp}
                    onChange={(e) => setOtp(e.target.value.replace(/\\D/g, '').slice(0, 6))}
                    disabled={loading}
                    maxLength={6}
                  />
                  <p className=\"text-sm text-gray-500 mt-1 text-center\">
                    ⏰ Expires in: {formatTime(otpTimer)}
                  </p>
                </div>
                
                <button
                  onClick={handleVerifyOTP}
                  disabled={loading || otp.length !== 6}
                  className=\"w-full bg-green-600 text-white p-3 rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium transition-colors\"
                >
                  {loading ? '🔄 Verifying...' : '✅ Verify OTP & Login'}
                </button>
                
                <button
                  onClick={() => { setOtpSent(false); setOtp(''); }}
                  className=\"w-full text-blue-600 hover:text-blue-800 text-sm font-medium\"
                >
                  ← Request New OTP
                </button>
              </div>
            )}
          </div>
        ) : (
          /* Password Login Form */
          <div className=\"space-y-4\">
            <h3 className=\"text-lg mb-4 text-center text-gray-700 font-medium\">
              {isRegister ? \"Create Account\" : \"Sign In\"}
            </h3>
            
            <input
              type=\"email\"
              className=\"w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent\"
              placeholder=\"Email\"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              disabled={loading}
            />
            
            <input
              type=\"password\"
              className=\"w-full border border-gray-300 p-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent\"
              placeholder=\"Password\"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={loading}
            />
            
            <button
              onClick={handleAuth}
              disabled={loading || setupLoading}
              className=\"w-full bg-blue-600 text-white p-3 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium transition-colors\"
            >
              {loading ? '🔄 Processing...' : (isRegister ? '✨ Create Account' : '🔑 Sign In')}
            </button>
            
            <button
              onClick={() => setIsRegister(!isRegister)}
              className=\"w-full text-blue-600 hover:text-blue-800 text-sm font-medium\"
            >
              {isRegister ? \"Already have an account? Sign In\" : \"Need an account? Register\"}
            </button>
          </div>
        )}

        {/* Demo Setup */}
        <div className=\"mt-6 pt-6 border-t border-gray-200\">
          <button
            onClick={handleSetupDemo}
            disabled={loading || setupLoading}
            className=\"w-full bg-gray-100 text-gray-700 p-2 rounded-lg hover:bg-gray-200 disabled:bg-gray-300 disabled:cursor-not-allowed text-sm font-medium transition-colors\"
          >
            {setupLoading ? '⚙️ Setting up...' : '🚀 Setup Demo Users'}
          </button>
          
          <div className=\"mt-4 text-xs text-gray-500 text-center space-y-1\">
            <p>🎯 <strong>Admin:</strong> dandekarhimanshu2006@gmail.com</p>
            <p>🍓 <strong>Real-time Pi Scanning:</strong> Active</p>
            <p>🤖 <strong>AI Analytics:</strong> Enabled</p>
          </div>
        </div>
      </div>
    </div>
  );
}"
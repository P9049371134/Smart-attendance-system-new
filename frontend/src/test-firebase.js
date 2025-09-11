// Simple Firebase connection test
import { auth } from './firebaseConfig.js';
import { signInWithEmailAndPassword } from 'firebase/auth';

console.log('🔥 Firebase Auth instance:', auth);
console.log('📧 Firebase Auth app:', auth.app.name);
console.log('🆔 Firebase Auth app options:', auth.app.options);

// Test function to verify Firebase is working
window.testFirebaseAuth = async (email, password) => {
  try {
    console.log('🧪 Testing Firebase auth with:', email);
    const userCredential = await signInWithEmailAndPassword(auth, email, password);
    console.log('✅ Firebase auth successful:', userCredential.user);
    return userCredential;
  } catch (error) {
    console.error('❌ Firebase auth failed:', error.code, error.message);
    throw error;
  }
};

console.log('🎯 Run testFirebaseAuth("email", "password") in browser console to test');
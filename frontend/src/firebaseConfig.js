// Import the functions you need from the SDKs you need
import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";
import { getAnalytics } from "firebase/analytics";
// TODO: Add SDKs for Firebase products that you want to use
// https://firebase.google.com/docs/web/setup#available-libraries

// Your web app's Firebase configuration
// For Firebase JS SDK v7.20.0 and later, measurementId is optional
const firebaseConfig = {
  apiKey: "AIzaSyBzG4MZrQZ9vwC2V0v3T7gypltVRw8U0z0",
  authDomain: "smart-attendance-system-307ee.firebaseapp.com",
  projectId: "smart-attendance-system-307ee",
  storageBucket: "smart-attendance-system-307ee.firebasestorage.app",
  messagingSenderId: "159724636031",
  appId: "1:159724636031:web:fdf1b54552d11b99957c4a",
  measurementId: "G-WC4RQD80FK"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const analytics = getAnalytics(app);

// Initialize Firebase Authentication and get a reference to the service
export const auth = getAuth(app);
export { analytics };
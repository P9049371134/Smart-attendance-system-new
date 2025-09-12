// Demo user setup script
import { auth } from './firebaseConfig.js';
import { createUserWithEmailAndPassword, signOut } from 'firebase/auth';

const demoUsers = [
  { email: 'pruthvirajpedgaonkar039@gmail.com', password: 'Pruthviraj@123', role: 'Main Admin' },
  { email: 'admin@test.com', password: 'password123', role: 'Demo Admin' },
  { email: 'teacher@test.com', password: 'password123', role: 'Teacher' },
  { email: 'student@test.com', password: 'password123', role: 'Student' }
];

export async function setupDemoUsers() {
  console.log('🚀 Setting up demo users...');
  
  for (const user of demoUsers) {
    try {
      console.log(`📝 Creating ${user.role}: ${user.email}`);
      await createUserWithEmailAndPassword(auth, user.email, user.password);
      console.log(`✅ Created ${user.role} user: ${user.email}`);
      
      // Sign out immediately after creation
      await signOut(auth);
    } catch (error) {
      if (error.code === 'auth/email-already-in-use') {
        console.log(`ℹ️  ${user.role} user already exists: ${user.email}`);
      } else {
        console.error(`❌ Failed to create ${user.role} user:`, error.message);
      }
    }
  }
  
  console.log('🎉 Demo user setup complete!');
}

// Make it available globally for browser console
window.setupDemoUsers = setupDemoUsers;
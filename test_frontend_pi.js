// Simple test to verify Pi connection components are loaded in the frontend
const http = require('http');

function makeRequest(url, method = 'GET') {
  return new Promise((resolve, reject) => {
    const req = http.request(url, { method }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve({ statusCode: res.statusCode, data }));
    });
    req.on('error', reject);
    req.end();
  });
}

async function testFrontendPiComponents() {
  try {
    // Test if we can access the main page
    const frontendResponse = await makeRequest('http://localhost:5173');
    console.log('✅ Frontend is accessible');
    
    // Check if Pi-related text is present in the frontend
    if (frontendResponse.data.includes('Raspberry Pi') || frontendResponse.data.includes('Connect Pi')) {
      console.log('✅ Pi connection components are present in the frontend');
    } else {
      console.log('⚠️ Pi connection components may not be visible in the frontend');
      console.log('   This could be because you need to log in first');
    }
    
    // Test backend Pi endpoints
    const backendDocsResponse = await makeRequest('http://localhost:8000/docs');
    console.log('✅ Backend API documentation is accessible');
    
    // Check if Pi endpoints are documented
    if (backendDocsResponse.data.includes('/api/pi')) {
      console.log('✅ Pi connection endpoints are documented in the backend');
    } else {
      console.log('⚠️ Pi connection endpoints may not be properly documented');
    }
    
    // Test specific Pi endpoint
    const piEndpointResponse = await makeRequest('http://localhost:8000/openapi.json');
    if (piEndpointResponse.data.includes('pi_ip') && piEndpointResponse.data.includes('PiConnectionRequest')) {
      console.log('✅ Pi connection models are properly defined in the backend');
    } else {
      console.log('⚠️ Pi connection models may not be properly defined');
    }
    
    console.log('\n🎉 All basic tests completed!');
    console.log('\n📝 Next steps:');
    console.log('1. Open your browser and navigate to http://localhost:5173');
    console.log('2. Log in as an admin user');
    console.log('3. Navigate to the "IoT Devices" section');
    console.log('4. Look for the "One-Click Raspberry Pi Connection" banner');
    console.log('5. Check the device registration form for the "Connect Pi to New Device" button');
    console.log('\n💡 If you still don\'t see the changes:');
    console.log('   - Try clearing your browser cache');
    console.log('   - Try opening in an incognito/private window');
    console.log('   - Make sure you\'re logged in as an admin user');
    
  } catch (error) {
    console.error('❌ Error during testing:', error.message);
    console.log('\n🔧 Troubleshooting tips:');
    console.log('   - Make sure both backend (port 8000) and frontend (port 5173) are running');
    console.log('   - Check if there are any error messages in the terminal where you started the services');
  }
}

testFrontendPiComponents();
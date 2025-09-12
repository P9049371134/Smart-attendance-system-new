import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import PiConnectionManager from './PiConnectionManager';

// Mock the api module
jest.mock('../api', () => ({
  api: {
    post: jest.fn(),
    get: jest.fn(),
    defaults: {
      headers: {
        common: {}
      }
    }
  }
}));

// Mock firebase auth
jest.mock('../firebaseConfig', () => ({
  auth: {
    currentUser: {
      getIdToken: jest.fn().mockResolvedValue('mock-token')
    }
  }
}));

describe('PiConnectionManager', () => {
  const mockDevices = [
    {
      device_id: 'PI_TEST_001',
      device_name: 'Test Device 1'
    },
    {
      device_id: 'PI_TEST_002',
      device_name: 'Test Device 2'
    }
  ];

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders without crashing', () => {
    render(<PiConnectionManager devices={mockDevices} />);
    expect(screen.getByText('Raspberry Pi Connection Manager')).toBeInTheDocument();
  });

  test('shows device selection dropdown', () => {
    render(<PiConnectionManager devices={mockDevices} />);
    expect(screen.getByRole('combobox')).toBeInTheDocument();
  });

  test('allows device selection', () => {
    render(<PiConnectionManager devices={mockDevices} />);
    const select = screen.getByRole('combobox');
    fireEvent.change(select, { target: { value: 'PI_TEST_001' } });
    expect(select.value).toBe('PI_TEST_001');
  });
});
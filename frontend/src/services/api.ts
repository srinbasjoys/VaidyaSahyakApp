import axios, { AxiosInstance, AxiosError } from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';

const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL || 'http://localhost:8001';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api`,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor for adding auth token
    this.client.interceptors.request.use(
      async (config) => {
        const token = await AsyncStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for handling errors
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Token expired, try to refresh
          const refreshToken = await AsyncStorage.getItem('refresh_token');
          if (refreshToken) {
            try {
              const response = await axios.post(`${API_URL}/api/auth/refresh`, {
                refresh_token: refreshToken,
              });
              const { access_token } = response.data;
              await AsyncStorage.setItem('access_token', access_token);
              
              // Retry the original request
              if (error.config) {
                error.config.headers.Authorization = `Bearer ${access_token}`;
                return this.client.request(error.config);
              }
            } catch (refreshError) {
              // Refresh failed, logout user
              await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user']);
              // You can emit an event here to trigger logout in the app
            }
          }
        }
        return Promise.reject(error);
      }
    );
  }

  // Authentication
  async sendOTP(phone: string) {
    const response = await this.client.post('/auth/send-otp', { phone });
    return response.data;
  }

  async verifyOTP(phone: string, otp: string, role: string, name?: string) {
    const response = await this.client.post('/auth/verify-otp', {
      phone,
      otp,
      role,
      name,
    });
    return response.data;
  }

  async logout() {
    const response = await this.client.post('/auth/logout');
    await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user']);
    return response.data;
  }

  // Patient
  async getPatientProfile() {
    const response = await this.client.get('/patient/profile');
    return response.data;
  }

  async updatePatientProfile(data: any) {
    const response = await this.client.put('/patient/profile', data);
    return response.data;
  }

  async getPatientHistory() {
    const response = await this.client.get('/patient/history');
    return response.data;
  }

  async getPatientPrescriptions() {
    const response = await this.client.get('/patient/prescriptions');
    return response.data;
  }

  // AI Triage
  async startAISession() {
    const response = await this.client.post('/ai/start-session');
    return response.data;
  }

  async sendAIMessage(sessionId: string, message: string) {
    const response = await this.client.post('/ai/chat', {
      session_id: sessionId,
      message,
    });
    return response.data;
  }

  async getAISession(sessionId: string) {
    const response = await this.client.get(`/ai/session/${sessionId}`);
    return response.data;
  }

  // Doctor
  async registerDoctor(data: any) {
    const response = await this.client.post('/doctor/register', data);
    return response.data;
  }

  async getDoctorProfile() {
    const response = await this.client.get('/doctor/profile');
    return response.data;
  }

  async updateDoctorProfile(data: any) {
    const response = await this.client.put('/doctor/profile', data);
    return response.data;
  }

  async updateDoctorPricing(data: any) {
    const response = await this.client.put('/doctor/pricing', data);
    return response.data;
  }

  async updateDoctorAvailability(isOnline: boolean) {
    const response = await this.client.put('/doctor/availability', {
      is_online: isOnline,
    });
    return response.data;
  }

  async listDoctors(filters?: any) {
    const response = await this.client.get('/doctor/list', { params: filters });
    return response.data;
  }

  async getDoctorById(doctorId: string) {
    const response = await this.client.get(`/doctor/${doctorId}`);
    return response.data;
  }

  async getDoctorEarnings() {
    const response = await this.client.get('/doctor/dashboard/earnings');
    return response.data;
  }

  // Appointment
  async bookAppointment(data: any) {
    const response = await this.client.post('/appointment/book', data);
    return response.data;
  }

  async getAppointment(appointmentId: string) {
    const response = await this.client.get(`/appointment/${appointmentId}`);
    return response.data;
  }

  async getMyAppointments(statusFilter?: string) {
    const response = await this.client.get('/appointment/list/my-appointments', {
      params: { status_filter: statusFilter },
    });
    return response.data;
  }

  async cancelAppointment(appointmentId: string) {
    const response = await this.client.put(`/appointment/${appointmentId}/cancel`);
    return response.data;
  }

  // Payment
  async createPaymentOrder(appointmentId: string) {
    const response = await this.client.post('/payment/create-order', {
      appointment_id: appointmentId,
    });
    return response.data;
  }

  async verifyPayment(data: any) {
    const response = await this.client.post('/payment/verify', data);
    return response.data;
  }

  // Consultation
  async startConsultation(appointmentId: string) {
    const response = await this.client.post('/consultation/start', {
      appointment_id: appointmentId,
    });
    return response.data;
  }

  async endConsultation(consultationId: string, notes?: string) {
    const response = await this.client.put(`/consultation/${consultationId}/end`, {
      notes,
    });
    return response.data;
  }

  // Prescription
  async createPrescription(data: any) {
    const response = await this.client.post('/prescription/create', data);
    return response.data;
  }

  async getPrescription(prescriptionId: string) {
    const response = await this.client.get(`/prescription/${prescriptionId}`);
    return response.data;
  }

  // Admin
  async getAdminStats() {
    const response = await this.client.get('/admin/dashboard/stats');
    return response.data;
  }

  async getPendingDoctors(skip: number = 0, limit: number = 20) {
    const response = await this.client.get('/admin/doctors/pending', {
      params: { skip, limit },
    });
    return response.data;
  }

  async approveDo ctor(doctorId: string, isApproved: boolean, rejectionReason?: string) {
    const response = await this.client.put(`/admin/doctors/${doctorId}/approve`, {
      is_approved: isApproved,
      rejection_reason: rejectionReason,
    });
    return response.data;
  }

  async getAllConsultations(statusFilter?: string, skip: number = 0, limit: number = 50) {
    const response = await this.client.get('/admin/consultations', {
      params: { status_filter: statusFilter, skip, limit },
    });
    return response.data;
  }

  async getAllPayments(statusFilter?: string, skip: number = 0, limit: number = 50) {
    const response = await this.client.get('/admin/payments', {
      params: { status_filter: statusFilter, skip, limit },
    });
    return response.data;
  }

  async auditLedger(ledgerType: 'patient' | 'doctor', skip: number = 0, limit: number = 100) {
    const response = await this.client.get('/admin/ledger/audit', {
      params: { ledger_type: ledgerType, skip, limit },
    });
    return response.data;
  }

  async getEmergencyLogs(handled?: boolean, skip: number = 0, limit: number = 50) {
    const response = await this.client.get('/admin/emergency/logs', {
      params: { handled, skip, limit },
    });
    return response.data;
  }
}

export default new APIClient();
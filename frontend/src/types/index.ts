// User Types
export type UserRole = 'patient' | 'doctor' | 'admin';

export interface User {
  id: string;
  phone: string;
  role: UserRole;
  name?: string;
  email?: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

// Patient Types
export interface Patient {
  id: string;
  user_id: string;
  name?: string;
  age?: number;
  gender?: 'male' | 'female' | 'other';
  abha_id?: string;
  medical_history?: string[];
  allergies?: string[];
  current_medications?: string[];
  profile_image?: string;
  created_at: string;
  updated_at: string;
}

// Doctor Types
export interface Doctor {
  id: string;
  user_id: string;
  name: string;
  qualification: string;
  specialization: string;
  medical_council_number: string;
  experience_years: number;
  languages: string[];
  bio?: string;
  profile_image?: string;
  is_approved: boolean;
  is_online: boolean;
  rating: number;
  total_consultations: number;
  pricing?: DoctorPricing;
}

export interface DoctorPricing {
  online_consultation_fee: number;
  offline_consultation_fee: number;
  follow_up_fee: number;
}

// Appointment Types
export interface Appointment {
  id: string;
  patient_id: string;
  doctor_id: string;
  type: 'online' | 'offline';
  scheduled_time?: string;
  consultation_fee: number;
  status: 'pending_payment' | 'confirmed' | 'in_progress' | 'completed' | 'cancelled';
  ai_session_id?: string;
  notes?: string;
  patient_name?: string;
  doctor_name?: string;
  specialization?: string;
  created_at: string;
}

// AI Session Types
export interface AIMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface AISession {
  id: string;
  patient_id: string;
  messages: AIMessage[];
  chief_complaint?: string;
  symptoms: string[];
  urgency_level?: 'low' | 'medium' | 'high' | 'emergency';
  recommended_specialization?: string;
  ai_summary?: string;
  status: 'active' | 'completed' | 'emergency';
  created_at: string;
}

// Prescription Types
export interface Medicine {
  name: string;
  dosage: string;
  frequency: string;
  duration: string;
  instructions?: string;
}

export interface Prescription {
  id: string;
  consultation_id: string;
  patient_id: string;
  doctor_id: string;
  medicines: Medicine[];
  diagnosis?: string;
  lab_tests?: string[];
  notes?: string;
  created_at: string;
}

// Consultation Types
export interface Consultation {
  id: string;
  appointment_id: string;
  patient_id: string;
  doctor_id: string;
  start_time?: string;
  end_time?: string;
  status: 'pending' | 'in_progress' | 'completed';
  notes?: string;
  created_at: string;
}

// Payment Types
export interface Payment {
  id: string;
  appointment_id: string;
  amount: number;
  currency: string;
  razorpay_order_id?: string;
  status: 'pending' | 'success' | 'failed';
  created_at: string;
}

// API Response Types
export interface APIResponse<T = any> {
  success: boolean;
  message?: string;
  data?: T;
  error?: string;
}

export interface ListResponse<T> {
  success: boolean;
  data: T[];
  total: number;
  page?: number;
  total_pages?: number;
}
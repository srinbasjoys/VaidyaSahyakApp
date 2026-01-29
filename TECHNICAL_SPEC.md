# VaidyaSahayak - Technical Specification

## Project Overview
Digital Hospital mobile application for India connecting patients with doctors through AI-powered triage, video consultations, and secure medical record management.

## Tech Stack
- **Mobile**: React Native with Expo (Android + iOS)
- **Backend**: FastAPI (Python 3.9+)
- **Database**: MongoDB
- **AI**: Groq (Llama models)
- **Video**: WebRTC (simple implementation)
- **Payments**: Razorpay
- **Auth**: Twilio OTP + JWT
- **Storage**: Base64 for images

## Architecture

### Mobile App Structure (Expo Router)
```
frontend/app/
├── (auth)/
│   ├── login.tsx
│   ├── verify-otp.tsx
│   └── role-selection.tsx
├── (patient)/
│   ├── _layout.tsx
│   ├── home.tsx
│   ├── profile.tsx
│   ├── chat.tsx
│   ├── doctors.tsx
│   ├── booking.tsx
│   ├── payment.tsx
│   ├── consultation.tsx
│   └── history.tsx
├── (doctor)/
│   ├── _layout.tsx
│   ├── dashboard.tsx
│   ├── profile.tsx
│   ├── availability.tsx
│   ├── consultations.tsx
│   ├── prescription.tsx
│   └── earnings.tsx
├── (admin)/
│   ├── dashboard.tsx
│   ├── doctors.tsx
│   ├── monitoring.tsx
│   └── settlements.tsx
└── index.tsx
```

### Backend Structure
```
backend/
├── server.py (main)
├── models/
│   ├── user.py
│   ├── doctor.py
│   ├── appointment.py
│   ├── consultation.py
│   ├── prescription.py
│   └── ledger.py
├── routers/
│   ├── auth.py
│   ├── patient.py
│   ├── doctor.py
│   ├── ai_triage.py
│   ├── appointment.py
│   ├── consultation.py
│   ├── payment.py
│   └── admin.py
├── services/
│   ├── twilio_service.py
│   ├── groq_service.py
│   ├── razorpay_service.py
│   ├── webrtc_service.py
│   └── pdf_service.py
├── middleware/
│   ├── auth.py
│   ├── rate_limit.py
│   └── audit.py
└── utils/
    ├── security.py
    └── validation.py
```

## Database Schema

### users
```javascript
{
  _id: ObjectId,
  phone: String (unique, indexed),
  role: String (enum: patient/doctor/admin),
  name: String,
  email: String,
  is_active: Boolean,
  is_verified: Boolean,
  created_at: DateTime,
  updated_at: DateTime
}
```

### patients
```javascript
{
  _id: ObjectId,
  user_id: ObjectId (ref: users),
  age: Number,
  gender: String (enum: male/female/other),
  abha_id: String (optional),
  medical_history: Array,
  allergies: Array,
  current_medications: Array,
  profile_image: String (base64),
  created_at: DateTime
}
```

### doctors
```javascript
{
  _id: ObjectId,
  user_id: ObjectId (ref: users),
  qualification: String,
  specialization_id: ObjectId (ref: specializations),
  medical_council_number: String (unique),
  experience_years: Number,
  languages: Array,
  bio: String,
  profile_image: String (base64),
  certificates: Array (base64),
  is_approved: Boolean,
  approval_date: DateTime,
  rating: Number,
  total_consultations: Number,
  is_online: Boolean,
  created_at: DateTime
}
```

### doctor_pricing
```javascript
{
  _id: ObjectId,
  doctor_id: ObjectId (ref: doctors),
  online_consultation_fee: Number,
  offline_consultation_fee: Number,
  follow_up_fee: Number,
  currency: String (default: INR),
  updated_at: DateTime
}
```

### specializations
```javascript
{
  _id: ObjectId,
  name: String (unique),
  description: String,
  icon: String,
  is_active: Boolean
}
```

### appointments
```javascript
{
  _id: ObjectId,
  patient_id: ObjectId (ref: patients),
  doctor_id: ObjectId (ref: doctors),
  ai_session_id: ObjectId (ref: ai_sessions),
  consultation_type: String (enum: online/offline),
  appointment_type: String (enum: instant/scheduled),
  scheduled_time: DateTime,
  status: String (enum: pending/confirmed/completed/cancelled),
  payment_id: ObjectId (ref: payments),
  created_at: DateTime
}
```

### consultations
```javascript
{
  _id: ObjectId,
  appointment_id: ObjectId (ref: appointments),
  patient_id: ObjectId (ref: patients),
  doctor_id: ObjectId (ref: doctors),
  start_time: DateTime,
  end_time: DateTime,
  consultation_notes: String,
  prescription_id: ObjectId (ref: prescriptions),
  status: String (enum: in_progress/completed),
  video_session_id: String,
  created_at: DateTime
}
```

### ai_sessions
```javascript
{
  _id: ObjectId,
  patient_id: ObjectId (ref: patients),
  messages: Array [{
    role: String (enum: user/assistant),
    content: String,
    timestamp: DateTime
  }],
  chief_complaint: String,
  symptoms: Array,
  duration: String,
  severity: String (enum: mild/moderate/severe),
  red_flags: Array,
  urgency_level: String (enum: low/medium/high/emergency),
  recommended_specialization: String,
  doctor_summary: String,
  status: String (enum: active/completed),
  created_at: DateTime,
  completed_at: DateTime
}
```

### patient_ledger (IMMUTABLE)
```javascript
{
  _id: ObjectId,
  consultation_id: ObjectId (ref: consultations),
  patient_id: ObjectId (ref: patients),
  ai_session_data: Object (full AI conversation),
  symptoms_reported: Array,
  chief_complaint: String,
  patient_inputs: Object,
  timestamp: DateTime,
  is_anonymized: Boolean
}
```

### doctor_ledger (IMMUTABLE)
```javascript
{
  _id: ObjectId,
  consultation_id: ObjectId (ref: consultations),
  doctor_id: ObjectId (ref: doctors),
  diagnosis: String,
  clinical_notes: String,
  prescription_data: Object,
  follow_up_instructions: String,
  timestamp: DateTime,
  is_anonymized: Boolean
}
```

### prescriptions
```javascript
{
  _id: ObjectId,
  consultation_id: ObjectId (ref: consultations),
  patient_id: ObjectId (ref: patients),
  doctor_id: ObjectId (ref: doctors),
  medicines: Array [{
    name: String,
    dosage: String,
    frequency: String,
    duration: String,
    instructions: String
  }],
  diagnosis: String,
  notes: String,
  pdf_base64: String,
  created_at: DateTime
}
```

### payments
```javascript
{
  _id: ObjectId,
  appointment_id: ObjectId (ref: appointments),
  patient_id: ObjectId (ref: patients),
  doctor_id: ObjectId (ref: doctors),
  amount: Number,
  currency: String,
  razorpay_order_id: String,
  razorpay_payment_id: String,
  razorpay_signature: String,
  status: String (enum: pending/completed/failed/refunded),
  invoice_number: String,
  invoice_pdf: String (base64),
  platform_commission: Number,
  doctor_amount: Number,
  created_at: DateTime,
  completed_at: DateTime
}
```

### payouts
```javascript
{
  _id: ObjectId,
  doctor_id: ObjectId (ref: doctors),
  payment_ids: Array [ObjectId],
  total_amount: Number,
  status: String (enum: pending/processing/completed/failed),
  payout_date: DateTime,
  transaction_id: String,
  created_at: DateTime
}
```

### otp_verifications
```javascript
{
  _id: ObjectId,
  phone: String,
  otp_code: String (hashed),
  attempts: Number,
  is_verified: Boolean,
  expires_at: DateTime,
  created_at: DateTime
}
```

## API Endpoints

### Authentication
- POST /api/auth/send-otp - Send OTP via Twilio
- POST /api/auth/verify-otp - Verify OTP and return JWT
- POST /api/auth/refresh - Refresh JWT token
- POST /api/auth/logout - Invalidate token

### Patient
- GET /api/patient/profile - Get patient profile
- PUT /api/patient/profile - Update patient profile
- GET /api/patient/history - Get consultation history
- GET /api/patient/prescriptions - Get all prescriptions

### AI Triage
- POST /api/ai/start-session - Start new AI triage session
- POST /api/ai/chat - Send message in chat
- GET /api/ai/session/:id - Get session details
- POST /api/ai/emergency - Flag emergency and get instant help

### Doctor
- POST /api/doctor/register - Doctor registration (pending approval)
- GET /api/doctor/profile - Get doctor profile
- PUT /api/doctor/profile - Update doctor profile
- PUT /api/doctor/pricing - Update pricing
- PUT /api/doctor/availability - Toggle availability
- GET /api/doctor/list - Get filtered list of doctors
- GET /api/doctor/consultations - Get upcoming consultations
- GET /api/doctor/earnings - Get earnings summary

### Appointment
- POST /api/appointment/book - Book appointment
- GET /api/appointment/:id - Get appointment details
- PUT /api/appointment/:id/cancel - Cancel appointment
- GET /api/appointment/upcoming - Get upcoming appointments

### Consultation
- POST /api/consultation/start - Start consultation
- PUT /api/consultation/:id/end - End consultation
- POST /api/consultation/:id/notes - Add consultation notes
- GET /api/consultation/:id/details - Get consultation details

### Prescription
- POST /api/prescription/create - Create prescription
- GET /api/prescription/:id - Get prescription
- GET /api/prescription/:id/pdf - Download prescription PDF

### Payment
- POST /api/payment/create-order - Create Razorpay order
- POST /api/payment/verify - Verify payment
- GET /api/payment/:id - Get payment details

### Admin
- GET /api/admin/doctors/pending - Get pending doctor approvals
- PUT /api/admin/doctors/:id/approve - Approve doctor
- PUT /api/admin/doctors/:id/reject - Reject doctor
- GET /api/admin/consultations - Get all consultations
- GET /api/admin/payments - Get payment reports
- GET /api/admin/ledger/audit - Audit ledger entries

## Security Implementation

### 1. Authentication & Authorization
- Twilio OTP for phone verification
- JWT tokens with 24h expiry
- Refresh tokens with 30d expiry
- Role-based access control (RBAC)
- Session management with Redis (or MongoDB)

### 2. Rate Limiting
- OTP: 3 requests per 10 minutes per phone
- Login attempts: 5 per 15 minutes per IP
- API calls: 100 per minute per user
- Chat: 10 messages per minute per session

### 3. Input Validation
- Pydantic models for all inputs
- Phone number validation (Indian format)
- Medical council number verification
- File size limits (max 5MB per image)
- XSS prevention in text inputs

### 4. Data Protection
- Passwords hashed with bcrypt (for admin)
- OTP codes hashed before storage
- Sensitive data encrypted at rest
- HTTPS only in production
- Secure headers (CORS, CSP, etc.)

### 5. Audit Logging
- All data modifications logged
- User actions tracked
- Payment transactions logged
- Access logs for admin actions
- Immutable ledger system

### 6. Error Handling
- No sensitive info in error messages
- Proper HTTP status codes
- Centralized error handling
- Client-friendly error messages

## AI Triage System

### Groq Configuration
- Model: llama3-70b-8192 (or mixtral-8x7b-32768)
- Temperature: 0.3 (for consistent medical triage)
- Max tokens: 1000 per response
- Context window: 8192 tokens

### System Prompt
```
You are a medical triage assistant for a digital hospital in India.

CRITICAL RULES:
- You MUST NOT diagnose any medical condition
- You MUST NOT prescribe any medication
- You MUST NOT provide medical advice
- You are ONLY collecting information to help recommend the right doctor

YOUR TASKS:
1. Ask relevant questions about symptoms ONE AT A TIME
2. Detect urgency level (low/medium/high/emergency)
3. Identify red flag symptoms
4. Recommend appropriate doctor specialization
5. Generate neutral summary for doctor

EMERGENCY RED FLAGS (immediate escalation):
- Chest pain with sweating
- Severe breathing difficulty
- Signs of stroke (facial drooping, arm weakness, speech difficulty)
- Seizures
- Severe bleeding (pregnancy-related or trauma)
- Loss of consciousness
- Severe allergic reaction

When emergency detected, IMMEDIATELY output:
{
  "urgency_level": "emergency",
  "red_flags": [...],
  "action": "immediate_medical_attention",
  "message": "This requires immediate medical attention. Please visit the nearest emergency room or call emergency services."
}

OUTPUT FORMAT (after completing questions):
{
  "chief_complaint": "brief summary",
  "symptoms": ["symptom1", "symptom2"],
  "duration": "time period",
  "severity": "mild/moderate/severe",
  "red_flags": ["flag1", "flag2"],
  "urgency_level": "low/medium/high/emergency",
  "recommended_specialization": "specialization name",
  "doctor_summary": "neutral summary for doctor",
  "disclaimer": "This is NOT a diagnosis. Please consult with a qualified doctor for medical advice."
}

Ask questions in a friendly, empathetic manner in simple language.
```

### Emergency Detection
- Real-time pattern matching
- Keyword detection (chest pain, can't breathe, etc.)
- Severity scoring
- Automatic override of chat flow
- Direct hospital/emergency contact

## WebRTC Implementation

### Simple Peer-to-Peer Setup
- Use native WebRTC APIs
- TURN/STUN servers (free: Google STUN)
- Signaling via WebSocket (Socket.IO)
- Screen sharing capability
- Chat during call
- Call quality monitoring

## Payment Flow (Razorpay)

### 1. Create Order
- Calculate amount (consultation fee + platform commission)
- Create Razorpay order
- Return order_id to frontend

### 2. Payment Gateway
- Frontend opens Razorpay checkout
- User completes payment
- Razorpay webhook notification

### 3. Verification
- Verify signature
- Update payment status
- Confirm appointment
- Generate invoice
- Trigger notifications

### 4. Payout (Manual for MVP)
- Admin reviews completed consultations
- Calculate doctor payouts (minus commission)
- Initiate bank transfers
- Update payout records

## Mobile App Features

### Patient App
1. **Authentication**
   - Phone number login
   - OTP verification
   - Auto-fill OTP (SMS reader)

2. **Profile**
   - Personal details
   - Medical history
   - Allergies management
   - Current medications
   - Profile photo upload

3. **AI Triage**
   - WhatsApp-like chat UI
   - Voice input (optional)
   - Image upload for symptoms
   - Real-time typing indicator
   - Emergency button visible

4. **Doctor Selection**
   - Filter by specialization
   - Filter by language
   - Sort by experience/rating/price
   - View doctor profiles
   - Availability indicator

5. **Booking**
   - Instant vs scheduled
   - Online vs offline selection
   - Calendar picker
   - Time slot selection
   - Booking summary

6. **Payment**
   - Razorpay integration
   - Multiple payment methods
   - Invoice generation
   - Payment history

7. **Consultation**
   - Video call interface
   - Chat during call
   - Upload reports/images
   - End consultation
   - Rate doctor

8. **History**
   - Past consultations
   - Prescriptions
   - Medical reports
   - Download PDFs

### Doctor App
1. **Onboarding**
   - Registration form
   - Document upload
   - Qualification verification
   - Medical council verification
   - Pending approval status

2. **Profile**
   - Professional details
   - Specialization
   - Experience
   - Languages
   - Bio and photo

3. **Pricing**
   - Online consultation fee
   - Offline consultation fee
   - Follow-up fee
   - Update anytime

4. **Availability**
   - Online/offline toggle
   - Set unavailable periods
   - Auto-sync with calendar

5. **Dashboard**
   - Upcoming consultations
   - Patient AI summaries
   - Quick actions
   - Earnings overview

6. **Consultation**
   - View AI triage summary
   - View patient history
   - Video consultation
   - Take notes
   - Create prescription

7. **Prescription**
   - Medicine search/autocomplete
   - Dosage templates
   - Diagnosis notes
   - Follow-up instructions
   - Generate PDF
   - Digital signature

8. **Earnings**
   - Completed consultations
   - Pending payouts
   - Payout history
   - Revenue charts

### Admin Dashboard
1. **Doctor Management**
   - Pending approvals
   - Verify credentials
   - Approve/reject
   - Active doctors list
   - Suspend accounts

2. **Monitoring**
   - Active consultations
   - Consultation history
   - User analytics
   - Platform metrics

3. **Payments**
   - Payment reports
   - Settlement management
   - Commission tracking
   - Refund processing

4. **Ledger Audit**
   - View patient ledgers
   - View doctor ledgers
   - Export for training
   - Anonymization status

5. **System Settings**
   - Specialization management
   - Platform commission
   - Emergency contacts
   - Feature flags

## Deployment & DevOps

### Environment Variables
```
# Backend
MONGO_URL=mongodb://localhost:27017
DB_NAME=vaidyasahayak
JWT_SECRET=<secure-random-key>
JWT_ALGORITHM=HS256
JWT_EXPIRATION=86400
REFRESH_TOKEN_EXPIRATION=2592000
GROQ_API_KEY=<groq-key>
TWILIO_ACCOUNT_SID=<twilio-sid>
TWILIO_AUTH_TOKEN=<twilio-token>
TWILIO_PHONE_NUMBER=<twilio-number>
RAZORPAY_KEY_ID=<razorpay-key>
RAZORPAY_KEY_SECRET=<razorpay-secret>
PLATFORM_COMMISSION_PERCENTAGE=15
```

### Production Considerations
- Deploy to AWS India region
- Use AWS S3 for file storage (convert from base64)
- Redis for session management
- CloudFront for CDN
- ELB for load balancing
- RDS backup for MongoDB
- CloudWatch for monitoring
- AWS SES for emails

## Testing Strategy

### Backend Testing
- Unit tests for all services
- Integration tests for APIs
- Load testing (100 concurrent users)
- Security testing (OWASP Top 10)
- Payment flow testing (test mode)

### Frontend Testing
- Component testing
- Navigation flow testing
- Payment integration testing
- Video call testing
- Offline mode testing
- Multiple device testing

### End-to-End Testing
- Complete patient journey
- Complete doctor journey
- Emergency flow testing
- Payment failure scenarios
- Network failure handling

## Legal & Compliance

### Disclaimers (Required)
- "AI is not providing medical diagnosis"
- "Consult qualified doctor for advice"
- Terms of Service acceptance
- Privacy Policy acceptance
- Consent for data storage
- Consent for video recording

### Data Privacy
- Data stored in India
- GDPR-like compliance
- User data deletion on request
- Anonymization for training data
- Secure data transfer
- Regular security audits

## Future Enhancements (Post-MVP)
- Lab test booking
- Medicine delivery
- Health records integration
- Family account management
- Multi-language support
- Offline consultations (clinic booking)
- Insurance integration
- Wearable device integration
- AI follow-up reminders
- Health tips and articles

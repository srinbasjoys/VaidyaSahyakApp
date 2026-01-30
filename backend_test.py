#!/usr/bin/env python3
"""
VaidyaSahayak Backend API Testing Suite
Tests all critical backend endpoints for production readiness
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, Any, Optional

# Backend URL from environment
BACKEND_URL = "https://healthapp-fix-1.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.tokens = {}
        self.test_data = {}
        self.results = []
        
    def log_result(self, test_name: str, status: str, details: str = "", response_data: Any = None):
        """Log test result"""
        result = {
            "test": test_name,
            "status": status,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.results.append(result)
        
        status_icon = "✅" if status == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {status}")
        if details:
            print(f"   Details: {details}")
        if response_data and status == "FAIL":
            print(f"   Response: {json.dumps(response_data, indent=2)}")
        print()
    
    def make_request(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None, token: str = None) -> Dict:
        """Make HTTP request with error handling"""
        url = f"{BACKEND_URL}{endpoint}"
        
        # Set headers
        req_headers = {"Content-Type": "application/json"}
        if headers:
            req_headers.update(headers)
        if token:
            req_headers["Authorization"] = f"Bearer {token}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=req_headers, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=req_headers, timeout=30)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=req_headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            return {
                "status_code": response.status_code,
                "data": response.json() if response.content else {},
                "headers": dict(response.headers)
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 0,
                "data": {"error": str(e)},
                "headers": {}
            }
        except json.JSONDecodeError:
            return {
                "status_code": response.status_code,
                "data": {"error": "Invalid JSON response", "content": response.text},
                "headers": dict(response.headers)
            }
    
    def test_health_check(self):
        """Test health endpoint"""
        print("🔍 Testing Health Check...")
        
        # Health endpoint is outside /api prefix
        health_url = BACKEND_URL.replace("/api", "/health")
        
        try:
            response = requests.get(health_url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_result("Health Check", "PASS", "Backend is healthy")
                else:
                    self.log_result("Health Check", "FAIL", f"Unhealthy status: {data}")
            else:
                self.log_result("Health Check", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Health Check", "FAIL", f"Connection error: {str(e)}")
    
    def get_otp_from_logs(self, phone: str) -> str:
        """Extract OTP from backend logs for development mode"""
        import subprocess
        try:
            # Get recent logs and extract OTP for the phone number
            result = subprocess.run(
                ["tail", "-n", "50", "/var/log/supervisor/backend.err.log"],
                capture_output=True, text=True
            )
            
            lines = result.stdout.split('\n')
            # Look for OTP in reverse order (most recent first)
            for line in reversed(lines):
                if f"OTP for {phone}:" in line:
                    # Extract OTP from line like: "INFO - [DEV MODE] OTP for +919876543210: 181757"
                    otp = line.split(":")[-1].strip()
                    if otp.isdigit() and len(otp) == 6:
                        return otp
            
            return None
        except Exception as e:
            print(f"Error extracting OTP from logs: {e}")
            return None
    
    def test_authentication_flow(self):
        """Test complete authentication flow for patient, doctor, and admin"""
        print("🔍 Testing Authentication Flow...")
        
        test_users = [
            {"phone": "+919876543210", "role": "patient", "name": "Test Patient"},
            {"phone": "+919876543211", "role": "doctor", "name": "Dr. Test"},
            {"phone": "+919876543212", "role": "admin", "name": "Admin User"}
        ]
        
        for user in test_users:
            print(f"  Testing {user['role']} authentication...")
            
            # Step 1: Send OTP
            otp_response = self.make_request("POST", "/auth/send-otp", {
                "phone": user["phone"],
                "role": user["role"]
            })
            
            if otp_response["status_code"] != 200:
                self.log_result(f"Send OTP ({user['role']})", "FAIL", 
                              f"Status: {otp_response['status_code']}", otp_response["data"])
                continue
            
            # Step 2: Get OTP from logs (development mode)
            time.sleep(1)  # Wait for log to be written
            test_otp = self.get_otp_from_logs(user["phone"])
            
            if not test_otp:
                self.log_result(f"Extract OTP ({user['role']})", "FAIL", 
                              "Could not extract OTP from logs")
                continue
            
            print(f"    Using OTP: {test_otp}")
            
            # Step 3: Verify OTP
            verify_response = self.make_request("POST", "/auth/verify-otp", {
                "phone": user["phone"],
                "otp": test_otp,
                "role": user["role"],
                "name": user["name"]
            })
            
            if verify_response["status_code"] == 200 and verify_response["data"].get("access_token"):
                self.tokens[user["role"]] = verify_response["data"]["access_token"]
                self.test_data[f"{user['role']}_user_id"] = verify_response["data"]["user"]["id"]
                self.log_result(f"Authentication ({user['role']})", "PASS", 
                              f"Token received, User ID: {verify_response['data']['user']['id']}")
            else:
                self.log_result(f"Authentication ({user['role']})", "FAIL", 
                              f"Status: {verify_response['status_code']}", verify_response["data"])
    
    def test_patient_endpoints(self):
        """Test patient profile management endpoints"""
        print("🔍 Testing Patient Endpoints...")
        
        if "patient" not in self.tokens:
            self.log_result("Patient Endpoints", "SKIP", "No patient token available")
            return
        
        token = self.tokens["patient"]
        
        # Test 1: Get patient profile
        profile_response = self.make_request("GET", "/patient/profile", token=token)
        
        if profile_response["status_code"] == 200:
            self.log_result("GET Patient Profile", "PASS", "Profile retrieved successfully")
        else:
            self.log_result("GET Patient Profile", "FAIL", 
                          f"Status: {profile_response['status_code']}", profile_response["data"])
            return
        
        # Test 2: Update patient profile
        update_data = {
            "name": "Test Patient Updated",
            "age": 30,
            "gender": "male"
        }
        
        update_response = self.make_request("PUT", "/patient/profile", update_data, token=token)
        
        if update_response["status_code"] == 200:
            self.log_result("PUT Patient Profile", "PASS", "Profile updated successfully")
        else:
            self.log_result("PUT Patient Profile", "FAIL", 
                          f"Status: {update_response['status_code']}", update_response["data"])
        
        # Test 3: Get patient history
        history_response = self.make_request("GET", "/patient/history", token=token)
        
        if history_response["status_code"] == 200:
            self.log_result("GET Patient History", "PASS", "History retrieved successfully")
        else:
            self.log_result("GET Patient History", "FAIL", 
                          f"Status: {history_response['status_code']}", history_response["data"])
        
        # Test 4: Get patient prescriptions
        prescriptions_response = self.make_request("GET", "/patient/prescriptions", token=token)
        
        if prescriptions_response["status_code"] == 200:
            self.log_result("GET Patient Prescriptions", "PASS", "Prescriptions retrieved successfully")
        else:
            self.log_result("GET Patient Prescriptions", "FAIL", 
                          f"Status: {prescriptions_response['status_code']}", prescriptions_response["data"])
    
    def test_doctor_endpoints(self):
        """Test doctor registration and management endpoints"""
        print("🔍 Testing Doctor Endpoints...")
        
        if "doctor" not in self.tokens:
            self.log_result("Doctor Endpoints", "SKIP", "No doctor token available")
            return
        
        token = self.tokens["doctor"]
        
        # Test 1: Register doctor with valid medical council number
        registration_data = {
            "name": "Dr. Test Doctor",
            "qualification": "MBBS, MD",
            "medical_council_number": "MCI-12345",
            "specialization": "General Medicine",
            "experience_years": 10,
            "languages": ["English", "Hindi"],
            "bio": "Experienced doctor with 10 years of practice"
        }
        
        register_response = self.make_request("POST", "/doctor/register", registration_data, token=token)
        
        if register_response["status_code"] == 200:
            self.log_result("Doctor Registration (MCI-12345)", "PASS", "Registration successful")
        else:
            self.log_result("Doctor Registration (MCI-12345)", "FAIL", 
                          f"Status: {register_response['status_code']}", register_response["data"])
        
        # Test 2: Test alternative medical council format
        alt_registration_data = registration_data.copy()
        alt_registration_data["medical_council_number"] = "ABC-XYZ-123"
        alt_registration_data["name"] = "Dr. Alternative Format"
        
        # This should fail since doctor is already registered, but we test the validation
        alt_response = self.make_request("POST", "/doctor/register", alt_registration_data, token=token)
        
        if alt_response["status_code"] == 400 and "already registered" in alt_response["data"].get("detail", ""):
            self.log_result("Doctor Registration (Already Registered)", "PASS", "Correctly rejected duplicate registration")
        else:
            self.log_result("Doctor Registration (Already Registered)", "FAIL", 
                          f"Status: {alt_response['status_code']}", alt_response["data"])
        
        # Test 3: Get doctor profile
        profile_response = self.make_request("GET", "/doctor/profile", token=token)
        
        if profile_response["status_code"] == 200:
            self.log_result("GET Doctor Profile", "PASS", "Profile retrieved successfully")
        else:
            self.log_result("GET Doctor Profile", "FAIL", 
                          f"Status: {profile_response['status_code']}", profile_response["data"])
        
        # Test 4: Update doctor pricing
        pricing_data = {
            "online_consultation_fee": 500.0,
            "offline_consultation_fee": 800.0,
            "follow_up_fee": 300.0
        }
        
        pricing_response = self.make_request("PUT", "/doctor/pricing", pricing_data, token=token)
        
        if pricing_response["status_code"] == 200:
            self.log_result("PUT Doctor Pricing", "PASS", "Pricing updated successfully")
        else:
            self.log_result("PUT Doctor Pricing", "FAIL", 
                          f"Status: {pricing_response['status_code']}", pricing_response["data"])
        
        # Test 5: Update doctor availability
        availability_data = {
            "is_online": True
        }
        
        availability_response = self.make_request("PUT", "/doctor/availability", availability_data, token=token)
        
        if availability_response["status_code"] == 200:
            self.log_result("PUT Doctor Availability", "PASS", "Availability updated successfully")
        else:
            self.log_result("PUT Doctor Availability", "FAIL", 
                          f"Status: {availability_response['status_code']}", availability_response["data"])
    
    def test_ai_triage_system(self):
        """Test AI triage system endpoints"""
        print("🔍 Testing AI Triage System...")
        
        if "patient" not in self.tokens:
            self.log_result("AI Triage System", "SKIP", "No patient token available")
            return
        
        token = self.tokens["patient"]
        
        # Test 1: Start AI session
        session_response = self.make_request("POST", "/ai/start-session", token=token)
        
        if session_response["status_code"] == 200 and session_response["data"].get("session_id"):
            session_id = session_response["data"]["session_id"]
            self.test_data["ai_session_id"] = session_id
            self.log_result("AI Start Session", "PASS", f"Session started: {session_id}")
        else:
            self.log_result("AI Start Session", "FAIL", 
                          f"Status: {session_response['status_code']}", session_response["data"])
            return
        
        # Test 2: Chat with AI
        chat_data = {
            "session_id": session_id,
            "message": "I have a headache and feel tired"
        }
        
        chat_response = self.make_request("POST", "/ai/chat", chat_data, token=token)
        
        if chat_response["status_code"] == 200:
            self.log_result("AI Chat", "PASS", "Chat message processed successfully")
        else:
            self.log_result("AI Chat", "FAIL", 
                          f"Status: {chat_response['status_code']}", chat_response["data"])
        
        # Test 3: Get AI session
        session_get_response = self.make_request("GET", f"/ai/session/{session_id}", token=token)
        
        if session_get_response["status_code"] == 200:
            self.log_result("GET AI Session", "PASS", "Session retrieved successfully")
        else:
            self.log_result("GET AI Session", "FAIL", 
                          f"Status: {session_get_response['status_code']}", session_get_response["data"])
    
    def test_admin_approval(self):
        """Test admin approval of doctor"""
        print("🔍 Testing Admin Doctor Approval...")
        
        if "admin" not in self.tokens or "doctor_user_id" not in self.test_data:
            self.log_result("Admin Doctor Approval", "SKIP", "No admin token or doctor ID available")
            return
        
        token = self.tokens["admin"]
        doctor_id = self.test_data["doctor_user_id"]
        
        # Test 1: Get pending doctors
        pending_response = self.make_request("GET", "/admin/doctors/pending", token=token)
        
        if pending_response["status_code"] == 200:
            self.log_result("GET Pending Doctors", "PASS", "Pending doctors retrieved successfully")
        else:
            self.log_result("GET Pending Doctors", "FAIL", 
                          f"Status: {pending_response['status_code']}", pending_response["data"])
        
        # Test 2: Approve doctor
        approval_data = {
            "is_approved": True
        }
        
        approval_response = self.make_request("PUT", f"/admin/doctors/{doctor_id}/approve", 
                                            approval_data, token=token)
        
        if approval_response["status_code"] == 200:
            self.log_result("Approve Doctor", "PASS", "Doctor approved successfully")
        else:
            self.log_result("Approve Doctor", "FAIL", 
                          f"Status: {approval_response['status_code']}", approval_response["data"])
    
    def test_appointment_booking(self):
        """Test appointment booking system"""
        print("🔍 Testing Appointment Booking...")
        
        if "patient" not in self.tokens or "doctor_user_id" not in self.test_data:
            self.log_result("Appointment Booking", "SKIP", "No patient token or doctor ID available")
            return
        
        patient_token = self.tokens["patient"]
        doctor_id = self.test_data["doctor_user_id"]
        
        # Test 1: Book appointment
        booking_data = {
            "doctor_id": doctor_id,
            "type": "online",
            "notes": "Test appointment booking"
        }
        
        if "ai_session_id" in self.test_data:
            booking_data["ai_session_id"] = self.test_data["ai_session_id"]
        
        booking_response = self.make_request("POST", "/appointment/book", booking_data, token=patient_token)
        
        if booking_response["status_code"] == 200 and booking_response["data"].get("appointment_id"):
            appointment_id = booking_response["data"]["appointment_id"]
            self.test_data["appointment_id"] = appointment_id
            self.log_result("Book Appointment", "PASS", f"Appointment booked: {appointment_id}")
        else:
            self.log_result("Book Appointment", "FAIL", 
                          f"Status: {booking_response['status_code']}", booking_response["data"])
            return
        
        # Test 2: Get appointment details
        get_response = self.make_request("GET", f"/appointment/{appointment_id}", token=patient_token)
        
        if get_response["status_code"] == 200:
            self.log_result("GET Appointment", "PASS", "Appointment details retrieved successfully")
        else:
            self.log_result("GET Appointment", "FAIL", 
                          f"Status: {get_response['status_code']}", get_response["data"])
        
        # Test 3: List my appointments
        list_response = self.make_request("GET", "/appointment/list/my-appointments", token=patient_token)
        
        if list_response["status_code"] == 200:
            self.log_result("List My Appointments", "PASS", "Appointments listed successfully")
        else:
            self.log_result("List My Appointments", "FAIL", 
                          f"Status: {list_response['status_code']}", list_response["data"])
    
    def test_admin_dashboard(self):
        """Test admin dashboard endpoints"""
        print("🔍 Testing Admin Dashboard...")
        
        if "admin" not in self.tokens:
            self.log_result("Admin Dashboard", "SKIP", "No admin token available")
            return
        
        token = self.tokens["admin"]
        
        # Test 1: Dashboard stats
        stats_response = self.make_request("GET", "/admin/dashboard/stats", token=token)
        
        if stats_response["status_code"] == 200:
            self.log_result("Admin Dashboard Stats", "PASS", "Stats retrieved successfully")
        else:
            self.log_result("Admin Dashboard Stats", "FAIL", 
                          f"Status: {stats_response['status_code']}", stats_response["data"])
        
        # Test 2: Get consultations
        consultations_response = self.make_request("GET", "/admin/consultations", token=token)
        
        if consultations_response["status_code"] == 200:
            self.log_result("Admin Consultations", "PASS", "Consultations retrieved successfully")
        else:
            self.log_result("Admin Consultations", "FAIL", 
                          f"Status: {consultations_response['status_code']}", consultations_response["data"])
        
        # Test 3: Get payments
        payments_response = self.make_request("GET", "/admin/payments", token=token)
        
        if payments_response["status_code"] == 200:
            self.log_result("Admin Payments", "PASS", "Payments retrieved successfully")
        else:
            self.log_result("Admin Payments", "FAIL", 
                          f"Status: {payments_response['status_code']}", payments_response["data"])
    
    def run_all_tests(self):
        """Run all backend tests in sequence"""
        print("🚀 Starting VaidyaSahayak Backend API Tests")
        print("=" * 60)
        print(f"Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        # Test sequence as per review request
        self.test_health_check()
        self.test_authentication_flow()
        self.test_patient_endpoints()
        self.test_doctor_endpoints()
        self.test_admin_approval()
        self.test_ai_triage_system()
        self.test_appointment_booking()
        self.test_admin_dashboard()
        
        # Summary
        print("=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = len([r for r in self.results if r["status"] == "PASS"])
        failed = len([r for r in self.results if r["status"] == "FAIL"])
        skipped = len([r for r in self.results if r["status"] == "SKIP"])
        
        print(f"✅ PASSED: {passed}")
        print(f"❌ FAILED: {failed}")
        print(f"⏭️  SKIPPED: {skipped}")
        print(f"📈 TOTAL: {len(self.results)}")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.results:
                if result["status"] == "FAIL":
                    print(f"  - {result['test']}: {result['details']}")
        
        print("\n" + "=" * 60)
        
        return failed == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    
    if success:
        print("🎉 ALL TESTS PASSED - Backend is production ready!")
        sys.exit(0)
    else:
        print("💥 SOME TESTS FAILED - Backend needs fixes")
        sys.exit(1)
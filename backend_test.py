#!/usr/bin/env python3
"""
VaidyaSahayak Backend API Testing Suite
Tests all backend endpoints according to the review request sequence.
"""

import requests
import json
import time
import re
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "https://healthfix-profiles.preview.emergentagent.com/api"
HEALTH_URL = "https://healthfix-profiles.preview.emergentagent.com/health"

# Test data
TEST_PHONES = {
    "patient": "+919876543210",
    "doctor": "+919876543211", 
    "admin": "+919876543212"
}

# Global variables to store tokens and IDs
tokens = {}
user_ids = {}
session_data = {}

class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        
    def log_success(self, test_name: str):
        self.passed += 1
        print(f"✅ {test_name}")
        
    def log_failure(self, test_name: str, error: str):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ {test_name}: {error}")
        
    def summary(self):
        total = self.passed + self.failed
        print(f"\n📊 Test Summary: {self.passed}/{total} passed")
        if self.errors:
            print("\n🔍 Failures:")
            for error in self.errors:
                print(f"  - {error}")

result = TestResult()

def make_request(method: str, endpoint: str, data: Dict = None, headers: Dict = None, role: str = None) -> Dict[str, Any]:
    """Make HTTP request with proper error handling."""
    url = f"{BASE_URL}{endpoint}"
    
    # Add authorization header if role specified
    if role and role in tokens:
        if headers is None:
            headers = {}
        headers["Authorization"] = f"Bearer {tokens[role]}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, timeout=30)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=30)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, headers=headers, timeout=30)
        else:
            raise ValueError(f"Unsupported method: {method}")
            
        return {
            "status_code": response.status_code,
            "data": response.json() if response.content else {},
            "success": response.status_code < 400
        }
    except requests.exceptions.RequestException as e:
        return {
            "status_code": 0,
            "data": {"error": str(e)},
            "success": False
        }
    except json.JSONDecodeError:
        return {
            "status_code": response.status_code,
            "data": {"error": "Invalid JSON response"},
            "success": False
        }

def extract_otp_from_logs() -> Optional[str]:
    """Extract OTP from backend logs."""
    try:
        import subprocess
        result = subprocess.run(
            ["grep", "-r", "OTP for", "/var/log/supervisor/"],
            capture_output=True, text=True
        )
        
        if result.stdout:
            # Look for pattern like "OTP for +919876543210: 123456"
            matches = re.findall(r'OTP for [+\d]+: (\d{6})', result.stdout)
            if matches:
                return matches[-1]  # Return the latest OTP
                
        # Fallback: check if it's development mode with fixed OTP
        return "123456"
    except Exception as e:
        print(f"Warning: Could not extract OTP from logs: {e}")
        return "123456"  # Default OTP for development

def test_health_check():
    """Test health check endpoint."""
    try:
        response = requests.get(HEALTH_URL, timeout=10)
        if response.status_code == 200:
            result.log_success("Health Check")
            return True
        else:
            result.log_failure("Health Check", f"Status: {response.status_code}")
            return False
    except Exception as e:
        result.log_failure("Health Check", str(e))
        return False

def test_authentication():
    """Test authentication flow for all roles."""
    print("\n🔐 Testing Authentication...")
    
    for role, phone in TEST_PHONES.items():
        # Step 1: Send OTP
        otp_data = {"phone": phone, "role": role}
        response = make_request("POST", "/auth/send-otp", otp_data)
        
        if not response["success"]:
            result.log_failure(f"Send OTP ({role})", f"Status: {response['status_code']}, Data: {response['data']}")
            continue
            
        result.log_success(f"Send OTP ({role})")
        
        # Step 2: Extract OTP from logs
        time.sleep(1)  # Wait for OTP to be logged
        otp = extract_otp_from_logs()
        
        if not otp:
            result.log_failure(f"Extract OTP ({role})", "Could not find OTP in logs")
            continue
            
        print(f"  📱 Using OTP: {otp}")
        
        # Step 3: Verify OTP
        verify_data = {
            "phone": phone,
            "otp": otp,
            "role": role,
            "name": f"Test {role.title()}"
        }
        
        response = make_request("POST", "/auth/verify-otp", verify_data)
        
        if not response["success"]:
            result.log_failure(f"Verify OTP ({role})", f"Status: {response['status_code']}, Data: {response['data']}")
            continue
            
        # Store token and user ID
        data = response["data"]
        if "access_token" in data:
            tokens[role] = data["access_token"]
            if "user" in data and "id" in data["user"]:
                user_ids[role] = data["user"]["id"]
                result.log_success(f"Verify OTP ({role})")
            else:
                result.log_failure(f"Verify OTP ({role})", "No user ID in response")
        else:
            result.log_failure(f"Verify OTP ({role})", "No access token in response")

def test_patient_endpoints():
    """Test patient API endpoints."""
    print("\n👤 Testing Patient Endpoints...")
    
    if "patient" not in tokens:
        result.log_failure("Patient Tests", "No patient token available")
        return
    
    # Test get profile
    response = make_request("GET", "/patient/profile", role="patient")
    if response["success"]:
        result.log_success("Get Patient Profile")
    else:
        result.log_failure("Get Patient Profile", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test update profile
    profile_data = {
        "name": "Test Patient",
        "age": 30,
        "gender": "male"
    }
    response = make_request("PUT", "/patient/profile", profile_data, role="patient")
    if response["success"]:
        result.log_success("Update Patient Profile")
    else:
        result.log_failure("Update Patient Profile", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get history
    response = make_request("GET", "/patient/history", role="patient")
    if response["success"]:
        result.log_success("Get Patient History")
    else:
        result.log_failure("Get Patient History", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get prescriptions
    response = make_request("GET", "/patient/prescriptions", role="patient")
    if response["success"]:
        result.log_success("Get Patient Prescriptions")
    else:
        result.log_failure("Get Patient Prescriptions", f"Status: {response['status_code']}, Data: {response['data']}")

def test_doctor_endpoints():
    """Test doctor API endpoints."""
    print("\n👨‍⚕️ Testing Doctor Endpoints...")
    
    if "doctor" not in tokens:
        result.log_failure("Doctor Tests", "No doctor token available")
        return
    
    # Test doctor registration
    registration_data = {
        "name": "Dr. Test Doctor",
        "qualification": "MBBS, MD",
        "medical_council_number": "MH-2024-12345",
        "specialization": "General Medicine",
        "experience_years": 5,
        "languages": ["English", "Hindi"],
        "bio": "Experienced general practitioner"
    }
    response = make_request("POST", "/doctor/register", registration_data, role="doctor")
    if response["success"]:
        result.log_success("Doctor Registration")
    else:
        result.log_failure("Doctor Registration", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get profile
    response = make_request("GET", "/doctor/profile", role="doctor")
    if response["success"]:
        result.log_success("Get Doctor Profile")
    else:
        result.log_failure("Get Doctor Profile", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test update pricing
    pricing_data = {
        "online_consultation_fee": 500.0,
        "offline_consultation_fee": 800.0,
        "follow_up_fee": 300.0
    }
    response = make_request("PUT", "/doctor/pricing", pricing_data, role="doctor")
    if response["success"]:
        result.log_success("Update Doctor Pricing")
    else:
        result.log_failure("Update Doctor Pricing", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test update availability
    availability_data = {"is_online": True}
    response = make_request("PUT", "/doctor/availability", availability_data, role="doctor")
    if response["success"]:
        result.log_success("Update Doctor Availability")
    else:
        result.log_failure("Update Doctor Availability", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test list doctors
    response = make_request("GET", "/doctor/list", role="patient")
    if response["success"]:
        result.log_success("List Doctors")
    else:
        result.log_failure("List Doctors", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get earnings
    response = make_request("GET", "/doctor/dashboard/earnings", role="doctor")
    if response["success"]:
        result.log_success("Get Doctor Earnings")
    else:
        result.log_failure("Get Doctor Earnings", f"Status: {response['status_code']}, Data: {response['data']}")

def test_admin_endpoints():
    """Test admin API endpoints."""
    print("\n🔧 Testing Admin Endpoints...")
    
    if "admin" not in tokens:
        result.log_failure("Admin Tests", "No admin token available")
        return
    
    # Test get pending doctors
    response = make_request("GET", "/admin/doctors/pending", role="admin")
    if response["success"]:
        result.log_success("Get Pending Doctors")
        
        # If there are pending doctors, approve the first one
        data = response["data"]
        if "doctors" in data and data["doctors"]:
            doctor_user_id = data["doctors"][0]["user_id"]
            approval_data = {"is_approved": True}
            
            approve_response = make_request("PUT", f"/admin/doctors/{doctor_user_id}/approve", approval_data, role="admin")
            if approve_response["success"]:
                result.log_success("Approve Doctor")
            else:
                result.log_failure("Approve Doctor", f"Status: {approve_response['status_code']}, Data: {approve_response['data']}")
    else:
        result.log_failure("Get Pending Doctors", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test dashboard stats
    response = make_request("GET", "/admin/dashboard/stats", role="admin")
    if response["success"]:
        result.log_success("Get Dashboard Stats")
    else:
        result.log_failure("Get Dashboard Stats", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get consultations
    response = make_request("GET", "/admin/consultations", role="admin")
    if response["success"]:
        result.log_success("Get Admin Consultations")
    else:
        result.log_failure("Get Admin Consultations", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get payments
    response = make_request("GET", "/admin/payments", role="admin")
    if response["success"]:
        result.log_success("Get Admin Payments")
    else:
        result.log_failure("Get Admin Payments", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test ledger audit
    response = make_request("GET", "/admin/ledger/audit?ledger_type=patient", role="admin")
    if response["success"]:
        result.log_success("Audit Patient Ledger")
    else:
        result.log_failure("Audit Patient Ledger", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test emergency logs
    response = make_request("GET", "/admin/emergency/logs", role="admin")
    if response["success"]:
        result.log_success("Get Emergency Logs")
    else:
        result.log_failure("Get Emergency Logs", f"Status: {response['status_code']}, Data: {response['data']}")

def test_ai_triage():
    """Test AI triage system."""
    print("\n🤖 Testing AI Triage System...")
    
    if "patient" not in tokens:
        result.log_failure("AI Triage Tests", "No patient token available")
        return
    
    # Test start session
    response = make_request("POST", "/ai/start-session", role="patient")
    if response["success"]:
        result.log_success("Start AI Session")
        data = response["data"]
        if "session_id" in data:
            session_data["ai_session_id"] = data["session_id"]
        else:
            result.log_failure("Start AI Session", "No session_id in response")
            return
    else:
        result.log_failure("Start AI Session", f"Status: {response['status_code']}, Data: {response['data']}")
        return
    
    # Test chat with AI
    chat_data = {
        "session_id": session_data["ai_session_id"],
        "message": "I have a headache and fever"
    }
    response = make_request("POST", "/ai/chat", chat_data, role="patient")
    if response["success"]:
        result.log_success("AI Chat - First Message")
    else:
        result.log_failure("AI Chat - First Message", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test second chat message
    chat_data["message"] = "It started 2 days ago"
    response = make_request("POST", "/ai/chat", chat_data, role="patient")
    if response["success"]:
        result.log_success("AI Chat - Second Message")
    else:
        result.log_failure("AI Chat - Second Message", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test get session
    response = make_request("GET", f"/ai/session/{session_data['ai_session_id']}", role="patient")
    if response["success"]:
        result.log_success("Get AI Session")
    else:
        result.log_failure("Get AI Session", f"Status: {response['status_code']}, Data: {response['data']}")

def test_appointment_booking():
    """Test appointment booking system."""
    print("\n📅 Testing Appointment Booking...")
    
    if "patient" not in tokens or "doctor" not in user_ids:
        result.log_failure("Appointment Tests", "Missing patient token or doctor ID")
        return
    
    # Test book appointment
    appointment_data = {
        "doctor_id": user_ids["doctor"],
        "type": "online",
        "scheduled_time": (datetime.utcnow() + timedelta(days=1)).isoformat() + "Z",
        "notes": "First consultation"
    }
    
    if "ai_session_id" in session_data:
        appointment_data["ai_session_id"] = session_data["ai_session_id"]
    
    response = make_request("POST", "/appointment/book", appointment_data, role="patient")
    if response["success"]:
        result.log_success("Book Appointment")
        data = response["data"]
        if "appointment_id" in data:
            session_data["appointment_id"] = data["appointment_id"]
        else:
            result.log_failure("Book Appointment", "No appointment_id in response")
            return
    else:
        result.log_failure("Book Appointment", f"Status: {response['status_code']}, Data: {response['data']}")
        return
    
    # Test get appointment
    response = make_request("GET", f"/appointment/{session_data['appointment_id']}", role="patient")
    if response["success"]:
        result.log_success("Get Appointment Details")
    else:
        result.log_failure("Get Appointment Details", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test list patient appointments
    response = make_request("GET", "/appointment/list/my-appointments", role="patient")
    if response["success"]:
        result.log_success("List Patient Appointments")
    else:
        result.log_failure("List Patient Appointments", f"Status: {response['status_code']}, Data: {response['data']}")
    
    # Test list doctor appointments
    response = make_request("GET", "/appointment/list/my-appointments", role="doctor")
    if response["success"]:
        result.log_success("List Doctor Appointments")
    else:
        result.log_failure("List Doctor Appointments", f"Status: {response['status_code']}, Data: {response['data']}")

def main():
    """Run all tests."""
    print("🏥 VaidyaSahayak Backend API Testing Suite")
    print("=" * 50)
    
    # Test health check first
    if not test_health_check():
        print("❌ Health check failed. Backend may not be running.")
        return
    
    # Run test sequence
    test_authentication()
    test_patient_endpoints()
    test_doctor_endpoints()
    test_admin_endpoints()
    test_ai_triage()
    test_appointment_booking()
    
    # Print summary
    result.summary()
    
    # Print collected data for debugging
    print(f"\n📋 Session Data:")
    print(f"  Tokens: {list(tokens.keys())}")
    print(f"  User IDs: {user_ids}")
    print(f"  Session Data: {session_data}")

if __name__ == "__main__":
    main()
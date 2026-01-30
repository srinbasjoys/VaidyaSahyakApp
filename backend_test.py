#!/usr/bin/env python3
"""
VaidyaSahayak Backend API Testing Suite
Tests all backend endpoints as requested by the user.
"""

import requests
import json
import time
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Base URL for backend API
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api"

class VaidyaSahayakTester:
    def __init__(self):
        self.access_token = None
        self.refresh_token = None
        self.user_id = None
        self.test_results = {}
        
    def log_test_result(self, test_name, success, message, response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {test_name}: {message}")
        
        self.test_results[test_name] = {
            "success": success,
            "message": message,
            "response_data": response_data,
            "timestamp": datetime.now().isoformat()
        }
    
    def make_request(self, method, endpoint, data=None, headers=None, use_auth=False):
        """Make HTTP request with optional authentication"""
        url = f"{API_BASE}{endpoint}" if endpoint.startswith('/') else f"{API_BASE}/{endpoint}"
        
        if headers is None:
            headers = {"Content-Type": "application/json"}
        
        if use_auth and self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method.upper() == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return None
    
    def test_health_check(self):
        """Test health check endpoint"""
        logger.info("Testing health check endpoint...")
        
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test_result("Health Check", True, "Backend is healthy", data)
                    return True
                else:
                    self.log_test_result("Health Check", False, f"Backend unhealthy: {data}")
                    return False
            else:
                self.log_test_result("Health Check", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test_result("Health Check", False, f"Exception: {str(e)}")
            return False
    
    def test_send_otp(self):
        """Test sending OTP"""
        logger.info("Testing OTP sending...")
        
        data = {"phone": "+919999999999"}
        response = self.make_request("POST", "/auth/send-otp", data)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Send OTP", True, "OTP sent successfully", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Send OTP", False, f"Failed to send OTP: {error_msg}")
            return False
    
    def test_verify_otp(self, otp_code):
        """Test OTP verification and authentication"""
        logger.info(f"Testing OTP verification with code: {otp_code}")
        
        data = {
            "phone": "+919999999999",
            "otp": otp_code,
            "role": "patient",
            "name": "Test Patient"
        }
        
        response = self.make_request("POST", "/auth/verify-otp", data)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.access_token = response_data.get("access_token")
            self.refresh_token = response_data.get("refresh_token")
            
            if response_data.get("user"):
                self.user_id = response_data["user"].get("id")
            
            self.log_test_result("Verify OTP", True, "OTP verified and authenticated", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Verify OTP", False, f"Failed to verify OTP: {error_msg}")
            return False
    
    def test_patient_profile_get(self):
        """Test getting patient profile"""
        logger.info("Testing patient profile retrieval...")
        
        response = self.make_request("GET", "/patient/profile", use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Patient Profile GET", True, "Profile retrieved successfully", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Patient Profile GET", False, f"Failed to get profile: {error_msg}")
            return False
    
    def test_patient_profile_update(self):
        """Test updating patient profile"""
        logger.info("Testing patient profile update...")
        
        data = {
            "name": "Updated Test Patient",
            "age": 30,
            "gender": "male"
        }
        
        response = self.make_request("PUT", "/patient/profile", data, use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Patient Profile UPDATE", True, "Profile updated successfully", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Patient Profile UPDATE", False, f"Failed to update profile: {error_msg}")
            return False
    
    def test_doctor_list(self):
        """Test doctor listing (no auth required)"""
        logger.info("Testing doctor listing...")
        
        response = self.make_request("GET", "/doctor/list", use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Doctor List", True, f"Retrieved {len(response_data.get('doctors', []))} doctors", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Doctor List", False, f"Failed to get doctors: {error_msg}")
            return False
    
    def test_doctor_list_with_filters(self):
        """Test doctor listing with filters"""
        logger.info("Testing doctor listing with filters...")
        
        response = self.make_request("GET", "/doctor/list?specialization=cardiology&is_online=true", use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Doctor List with Filters", True, f"Retrieved {len(response_data.get('doctors', []))} filtered doctors", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Doctor List with Filters", False, f"Failed to get filtered doctors: {error_msg}")
            return False
    
    def test_ai_triage_start_session(self):
        """Test AI triage session start"""
        logger.info("Testing AI triage session start...")
        
        data = {"symptoms": "I have a headache and fever"}
        response = self.make_request("POST", "/ai/start-session", data, use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("AI Triage Start Session", True, "AI session started successfully", response_data)
            return response_data.get("session_id")
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("AI Triage Start Session", False, f"Failed to start AI session: {error_msg}")
            return None
    
    def test_ai_triage_chat(self, session_id):
        """Test AI triage chat"""
        if not session_id:
            self.log_test_result("AI Triage Chat", False, "No session ID available")
            return False
            
        logger.info("Testing AI triage chat...")
        
        data = {
            "session_id": session_id,
            "message": "The headache is severe and I also have nausea"
        }
        response = self.make_request("POST", "/ai/chat", data, use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("AI Triage Chat", True, "AI chat response received", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("AI Triage Chat", False, f"Failed AI chat: {error_msg}")
            return False
    
    def test_patient_history(self):
        """Test patient consultation history"""
        logger.info("Testing patient history...")
        
        response = self.make_request("GET", "/patient/history", use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Patient History", True, f"Retrieved {len(response_data.get('history', []))} history items", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Patient History", False, f"Failed to get history: {error_msg}")
            return False
    
    def test_patient_prescriptions(self):
        """Test patient prescriptions"""
        logger.info("Testing patient prescriptions...")
        
        response = self.make_request("GET", "/patient/prescriptions", use_auth=True)
        
        if response and response.status_code == 200:
            response_data = response.json()
            self.log_test_result("Patient Prescriptions", True, f"Retrieved {len(response_data.get('prescriptions', []))} prescriptions", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Patient Prescriptions", False, f"Failed to get prescriptions: {error_msg}")
            return False
    
    def test_refresh_token(self):
        """Test token refresh"""
        if not self.refresh_token:
            self.log_test_result("Refresh Token", False, "No refresh token available")
            return False
            
        logger.info("Testing token refresh...")
        
        data = {"refresh_token": self.refresh_token}
        response = self.make_request("POST", "/auth/refresh", data)
        
        if response and response.status_code == 200:
            response_data = response.json()
            # Update access token
            if response_data.get("access_token"):
                self.access_token = response_data["access_token"]
            self.log_test_result("Refresh Token", True, "Token refreshed successfully", response_data)
            return True
        else:
            error_msg = response.text if response else "No response"
            self.log_test_result("Refresh Token", False, f"Failed to refresh token: {error_msg}")
            return False
    
    def run_all_tests(self):
        """Run all backend tests"""
        logger.info("=" * 60)
        logger.info("STARTING VAIDYASAHAYAK BACKEND API TESTS")
        logger.info("=" * 60)
        
        # Test 1: Health Check
        self.test_health_check()
        
        # Test 2: Authentication Flow
        logger.info("\n--- AUTHENTICATION FLOW ---")
        if self.test_send_otp():
            # Wait a moment for OTP to be generated
            time.sleep(2)
            
            # Use the OTP from logs (144274 as seen in the logs)
            otp_code = "144274"
            logger.info(f"Using OTP from backend logs: {otp_code}")
            
            if self.test_verify_otp(otp_code):
                # Test token refresh
                self.test_refresh_token()
        
        # Test 3: Patient Endpoints (requires authentication)
        if self.access_token:
            logger.info("\n--- PATIENT ENDPOINTS ---")
            self.test_patient_profile_get()
            self.test_patient_profile_update()
            self.test_patient_history()
            self.test_patient_prescriptions()
        
        # Test 4: Doctor Endpoints
        if self.access_token:
            logger.info("\n--- DOCTOR ENDPOINTS ---")
            self.test_doctor_list()
            self.test_doctor_list_with_filters()
        
        # Test 5: AI Triage System
        if self.access_token:
            logger.info("\n--- AI TRIAGE SYSTEM ---")
            session_id = self.test_ai_triage_start_session()
            if session_id:
                self.test_ai_triage_chat(session_id)
        
        # Print summary
        self.print_test_summary()
    
    def print_test_summary(self):
        """Print test results summary"""
        logger.info("\n" + "=" * 60)
        logger.info("TEST RESULTS SUMMARY")
        logger.info("=" * 60)
        
        passed = 0
        failed = 0
        
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result["success"] else "❌ FAIL"
            logger.info(f"{status} {test_name}")
            if result["success"]:
                passed += 1
            else:
                failed += 1
        
        logger.info(f"\nTotal Tests: {len(self.test_results)}")
        logger.info(f"Passed: {passed}")
        logger.info(f"Failed: {failed}")
        logger.info(f"Success Rate: {(passed/len(self.test_results)*100):.1f}%")
        
        # Print failed tests details
        if failed > 0:
            logger.info("\n--- FAILED TESTS DETAILS ---")
            for test_name, result in self.test_results.items():
                if not result["success"]:
                    logger.error(f"❌ {test_name}: {result['message']}")

if __name__ == "__main__":
    tester = VaidyaSahayakTester()
    tester.run_all_tests()
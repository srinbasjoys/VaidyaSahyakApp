#!/usr/bin/env python3
"""
VaidyaSahayak Backend API Testing Suite
Comprehensive testing for all backend endpoints
"""

import asyncio
import aiohttp
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VaidyaSahayakTester:
    def __init__(self):
        # Get backend URL from frontend .env
        self.base_url = "https://screen-verification.preview.emergentagent.com"
        self.api_url = f"{self.base_url}/api"
        
        # Test data
        self.patient_phone = "+919876543210"
        self.doctor_phone = "+919876543211"
        self.admin_phone = "+919876543212"
        
        # Store tokens and IDs
        self.patient_token = None
        self.doctor_token = None
        self.admin_token = None
        self.patient_id = None
        self.doctor_id = None
        self.admin_id = None
        
        # Store test data
        self.ai_session_id = None
        self.appointment_id = None
        self.payment_id = None
        
        # Test results
        self.results = {
            "health_check": False,
            "patient_auth": False,
            "doctor_auth": False,
            "admin_auth": False,
            "patient_profile": False,
            "doctor_registration": False,
            "doctor_profile": False,
            "ai_triage": False,
            "doctor_listing": False,
            "appointment_booking": False,
            "payment_flow": False,
            "admin_dashboard": False
        }
        
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_otp_from_logs(self, phone: str) -> str:
        """Extract OTP from backend logs."""
        try:
            import subprocess
            result = subprocess.run(['tail', '-n', '20', '/var/log/supervisor/backend.out.log'], 
                                  capture_output=True, text=True)
            
            lines = result.stdout.split('\n')
            for i, line in enumerate(lines):
                if f"Phone: {phone}" in line:
                    # Look for the next line with OTP Code
                    for j in range(i+1, min(i+3, len(lines))):
                        if "OTP Code:" in lines[j]:
                            otp = lines[j].split("OTP Code: ")[1].strip()
                            logger.info(f"Found OTP for {phone}: {otp}")
                            return otp
            
            logger.warning(f"Could not find OTP for {phone} in logs")
            return "123456"  # fallback
        except Exception as e:
            logger.error(f"Error reading logs: {str(e)}")
            return "123456"  # fallback
    
    async def make_request(self, method: str, endpoint: str, data: Dict = None, 
                          headers: Dict = None, token: str = None) -> Dict:
        """Make HTTP request to API."""
        url = f"{self.api_url}{endpoint}"
        
        request_headers = {"Content-Type": "application/json"}
        if headers:
            request_headers.update(headers)
        if token:
            request_headers["Authorization"] = f"Bearer {token}"
        
        try:
            async with self.session.request(
                method, url, json=data, headers=request_headers
            ) as response:
                response_text = await response.text()
                
                logger.info(f"{method} {endpoint} - Status: {response.status}")
                
                if response.status >= 400:
                    logger.error(f"Error response: {response_text}")
                
                try:
                    return {
                        "status": response.status,
                        "data": json.loads(response_text) if response_text else {}
                    }
                except json.JSONDecodeError:
                    return {
                        "status": response.status,
                        "data": {"raw_response": response_text}
                    }
        except Exception as e:
            logger.error(f"Request failed: {str(e)}")
            return {"status": 0, "data": {"error": str(e)}}
    
    async def test_health_check(self):
        """Test health check endpoint."""
        logger.info("=== Testing Health Check ===")
        
        # Test root API endpoint first
        result = await self.make_request("GET", "/")
        if result["status"] == 200:
            logger.info("✅ Root API endpoint working")
            self.results["health_check"] = True
        else:
            logger.error(f"❌ Root API endpoint failed: {result}")
        
        # Note: /health endpoint might not be accessible through the proxy
        # The API root endpoint working indicates the backend is healthy
    
    async def test_patient_authentication(self):
        """Test patient authentication flow."""
        logger.info("=== Testing Patient Authentication ===")
        
        try:
            # Step 1: Send OTP
            logger.info("Sending OTP to patient...")
            result = await self.make_request("POST", "/auth/send-otp", {
                "phone": self.patient_phone
            })
            
            if result["status"] != 200:
                logger.error(f"❌ Failed to send OTP: {result}")
                return
            
            logger.info("✅ OTP sent successfully")
            
            # Step 2: Get OTP from logs
            await asyncio.sleep(1)  # Wait for logs to be written
            otp = await self.get_otp_from_logs(self.patient_phone)
            logger.info(f"Retrieved OTP from logs: {otp}")
            
            # Step 3: Verify OTP
            logger.info("Verifying OTP...")
            result = await self.make_request("POST", "/auth/verify-otp", {
                "phone": self.patient_phone,
                "otp": otp,
                "role": "patient",
                "name": "Test Patient"
            })
            
            if result["status"] == 200 and result["data"].get("access_token"):
                self.patient_token = result["data"]["access_token"]
                self.patient_id = result["data"]["user"]["id"]
                logger.info("✅ Patient authentication successful")
                self.results["patient_auth"] = True
            else:
                logger.error(f"❌ Patient authentication failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Patient authentication error: {str(e)}")
    
    async def test_doctor_authentication(self):
        """Test doctor authentication flow."""
        logger.info("=== Testing Doctor Authentication ===")
        
        try:
            # Step 1: Send OTP
            logger.info("Sending OTP to doctor...")
            result = await self.make_request("POST", "/auth/send-otp", {
                "phone": self.doctor_phone
            })
            
            if result["status"] != 200:
                logger.error(f"❌ Failed to send OTP: {result}")
                return
            
            logger.info("✅ OTP sent successfully")
            
            # Step 2: Get OTP from logs
            await asyncio.sleep(1)  # Wait for logs to be written
            otp = await self.get_otp_from_logs(self.doctor_phone)
            logger.info(f"Retrieved OTP from logs: {otp}")
            
            # Step 3: Verify OTP
            logger.info("Verifying OTP...")
            result = await self.make_request("POST", "/auth/verify-otp", {
                "phone": self.doctor_phone,
                "otp": otp,
                "role": "doctor",
                "name": "Dr. Test Doctor"
            })
            
            if result["status"] == 200 and result["data"].get("access_token"):
                self.doctor_token = result["data"]["access_token"]
                self.doctor_id = result["data"]["user"]["id"]
                logger.info("✅ Doctor authentication successful")
                self.results["doctor_auth"] = True
            else:
                logger.error(f"❌ Doctor authentication failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Doctor authentication error: {str(e)}")
    
    async def test_admin_authentication(self):
        """Test admin authentication flow."""
        logger.info("=== Testing Admin Authentication ===")
        
        try:
            # Step 1: Send OTP
            logger.info("Sending OTP to admin...")
            result = await self.make_request("POST", "/auth/send-otp", {
                "phone": self.admin_phone
            })
            
            if result["status"] != 200:
                logger.error(f"❌ Failed to send OTP: {result}")
                return
            
            logger.info("✅ OTP sent successfully")
            
            # Step 2: Get OTP from logs
            await asyncio.sleep(1)  # Wait for logs to be written
            otp = await self.get_otp_from_logs(self.admin_phone)
            logger.info(f"Retrieved OTP from logs: {otp}")
            
            # Step 3: Verify OTP
            logger.info("Verifying OTP...")
            result = await self.make_request("POST", "/auth/verify-otp", {
                "phone": self.admin_phone,
                "otp": otp,
                "role": "admin",
                "name": "Admin User"
            })
            
            if result["status"] == 200 and result["data"].get("access_token"):
                self.admin_token = result["data"]["access_token"]
                self.admin_id = result["data"]["user"]["id"]
                logger.info("✅ Admin authentication successful")
                self.results["admin_auth"] = True
            else:
                logger.error(f"❌ Admin authentication failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Admin authentication error: {str(e)}")
    
    async def test_patient_profile(self):
        """Test patient profile endpoints."""
        if not self.patient_token:
            logger.error("❌ Patient not authenticated, skipping profile tests")
            return
        
        logger.info("=== Testing Patient Profile ===")
        
        try:
            # Get profile
            result = await self.make_request("GET", "/patient/profile", token=self.patient_token)
            
            if result["status"] == 200:
                logger.info("✅ Get patient profile successful")
                
                # Update profile
                update_result = await self.make_request("PUT", "/patient/profile", {
                    "name": "Updated Test Patient",
                    "age": 30,
                    "gender": "male"
                }, token=self.patient_token)
                
                if update_result["status"] == 200:
                    logger.info("✅ Update patient profile successful")
                    self.results["patient_profile"] = True
                else:
                    logger.error(f"❌ Update patient profile failed: {update_result}")
            else:
                logger.error(f"❌ Get patient profile failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Patient profile error: {str(e)}")
    
    async def test_doctor_registration(self):
        """Test doctor registration."""
        if not self.doctor_token:
            logger.error("❌ Doctor not authenticated, skipping registration tests")
            return
        
        logger.info("=== Testing Doctor Registration ===")
        
        try:
            # Register doctor
            result = await self.make_request("POST", "/doctor/register", {
                "name": "Dr. Rajesh Kumar",
                "qualification": "MBBS, MD (Internal Medicine)",
                "medical_council_number": "MH12345678",
                "specialization": "Internal Medicine",
                "experience_years": 10,
                "languages": ["English", "Hindi", "Marathi"],
                "bio": "Experienced internal medicine specialist with 10 years of practice."
            }, token=self.doctor_token)
            
            if result["status"] == 200:
                logger.info("✅ Doctor registration successful")
                self.results["doctor_registration"] = True
            else:
                logger.error(f"❌ Doctor registration failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Doctor registration error: {str(e)}")
    
    async def test_doctor_profile(self):
        """Test doctor profile endpoints."""
        if not self.doctor_token:
            logger.error("❌ Doctor not authenticated, skipping profile tests")
            return
        
        logger.info("=== Testing Doctor Profile ===")
        
        try:
            # Get profile
            result = await self.make_request("GET", "/doctor/profile", token=self.doctor_token)
            
            if result["status"] == 200:
                logger.info("✅ Get doctor profile successful")
                
                # Update pricing
                pricing_result = await self.make_request("PUT", "/doctor/pricing", {
                    "online_consultation_fee": 500.0,
                    "offline_consultation_fee": 800.0,
                    "follow_up_fee": 300.0
                }, token=self.doctor_token)
                
                if pricing_result["status"] == 200:
                    logger.info("✅ Update doctor pricing successful")
                    self.results["doctor_profile"] = True
                else:
                    logger.error(f"❌ Update doctor pricing failed: {pricing_result}")
            else:
                logger.error(f"❌ Get doctor profile failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Doctor profile error: {str(e)}")
    
    async def test_ai_triage(self):
        """Test AI triage functionality."""
        if not self.patient_token:
            logger.error("❌ Patient not authenticated, skipping AI triage tests")
            return
        
        logger.info("=== Testing AI Triage ===")
        
        try:
            # Start AI session
            result = await self.make_request("POST", "/ai/start-session", token=self.patient_token)
            
            if result["status"] == 200:
                self.ai_session_id = result["data"]["session_id"]
                logger.info("✅ AI session started successfully")
                
                # Send chat messages
                chat_messages = [
                    "I have been having headaches for the past 3 days",
                    "The pain is moderate and occurs mostly in the morning",
                    "I also feel a bit nauseous sometimes"
                ]
                
                for message in chat_messages:
                    chat_result = await self.make_request("POST", "/ai/chat", {
                        "session_id": self.ai_session_id,
                        "message": message
                    }, token=self.patient_token)
                    
                    if chat_result["status"] == 200:
                        logger.info(f"✅ AI chat response received for: {message[:30]}...")
                    else:
                        logger.error(f"❌ AI chat failed for: {message[:30]}...")
                        return
                
                self.results["ai_triage"] = True
                logger.info("✅ AI triage testing completed successfully")
            else:
                logger.error(f"❌ AI session start failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ AI triage error: {str(e)}")
    
    async def test_doctor_listing(self):
        """Test doctor listing endpoint."""
        if not self.patient_token:
            logger.error("❌ Patient not authenticated, skipping doctor listing tests")
            return
            
        logger.info("=== Testing Doctor Listing ===")
        
        try:
            # List all doctors (requires authentication)
            result = await self.make_request("GET", "/doctor/list", token=self.patient_token)
            
            if result["status"] == 200:
                doctors = result["data"].get("doctors", [])
                logger.info(f"✅ Doctor listing successful - Found {len(doctors)} doctors")
                self.results["doctor_listing"] = True
            else:
                logger.error(f"❌ Doctor listing failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Doctor listing error: {str(e)}")
    
    async def test_appointment_booking(self):
        """Test appointment booking flow."""
        if not self.patient_token or not self.doctor_id:
            logger.error("❌ Patient or doctor not authenticated, skipping appointment tests")
            return
        
        logger.info("=== Testing Appointment Booking ===")
        
        try:
            # Book appointment
            result = await self.make_request("POST", "/appointment/book", {
                "doctor_id": self.doctor_id,
                "type": "online",
                "scheduled_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
                "notes": "Test appointment booking",
                "ai_session_id": self.ai_session_id
            }, token=self.patient_token)
            
            if result["status"] == 200:
                self.appointment_id = result["data"]["appointment_id"]
                logger.info("✅ Appointment booking successful")
                
                # Get appointment details
                get_result = await self.make_request("GET", f"/appointment/{self.appointment_id}", 
                                                   token=self.patient_token)
                
                if get_result["status"] == 200:
                    logger.info("✅ Get appointment details successful")
                    
                    # List patient appointments
                    list_result = await self.make_request("GET", "/appointment/list/my-appointments", 
                                                        token=self.patient_token)
                    
                    if list_result["status"] == 200:
                        logger.info("✅ List patient appointments successful")
                        self.results["appointment_booking"] = True
                    else:
                        logger.error(f"❌ List appointments failed: {list_result}")
                else:
                    logger.error(f"❌ Get appointment details failed: {get_result}")
            else:
                logger.error(f"❌ Appointment booking failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Appointment booking error: {str(e)}")
    
    async def test_payment_flow(self):
        """Test payment flow (mock mode)."""
        if not self.patient_token or not self.appointment_id:
            logger.error("❌ Patient not authenticated or no appointment, skipping payment tests")
            return
        
        logger.info("=== Testing Payment Flow (Mock Mode) ===")
        
        try:
            # Create payment order
            result = await self.make_request("POST", "/payment/create-order", {
                "appointment_id": self.appointment_id
            }, token=self.patient_token)
            
            if result["status"] == 200:
                razorpay_order_id = result["data"]["razorpay_order_id"]
                logger.info("✅ Payment order created successfully")
                
                # Verify payment (mock)
                verify_result = await self.make_request("POST", "/payment/verify", {
                    "razorpay_order_id": razorpay_order_id,
                    "razorpay_payment_id": "pay_mock_123456",
                    "razorpay_signature": "mock_signature_123"
                }, token=self.patient_token)
                
                if verify_result["status"] == 200:
                    self.payment_id = verify_result["data"]["payment_id"]
                    logger.info("✅ Payment verification successful (mock)")
                    self.results["payment_flow"] = True
                else:
                    logger.error(f"❌ Payment verification failed: {verify_result}")
            else:
                logger.error(f"❌ Payment order creation failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Payment flow error: {str(e)}")
    
    async def test_admin_dashboard(self):
        """Test admin dashboard endpoints."""
        if not self.admin_token:
            logger.error("❌ Admin not authenticated, skipping admin tests")
            return
        
        logger.info("=== Testing Admin Dashboard ===")
        
        try:
            # Get dashboard stats
            result = await self.make_request("GET", "/admin/dashboard/stats", token=self.admin_token)
            
            if result["status"] == 200:
                logger.info("✅ Admin dashboard stats successful")
                
                # Get pending doctors
                pending_result = await self.make_request("GET", "/admin/doctors/pending", 
                                                       token=self.admin_token)
                
                if pending_result["status"] == 200:
                    logger.info("✅ Get pending doctors successful")
                    
                    # If there are pending doctors, approve one
                    doctors = pending_result["data"].get("doctors", [])
                    if doctors and self.doctor_id:
                        approve_result = await self.make_request("PUT", f"/admin/doctors/{self.doctor_id}/approve", {
                            "is_approved": True
                        }, token=self.admin_token)
                        
                        if approve_result["status"] == 200:
                            logger.info("✅ Doctor approval successful")
                            self.results["admin_dashboard"] = True
                        else:
                            logger.error(f"❌ Doctor approval failed: {approve_result}")
                    else:
                        self.results["admin_dashboard"] = True
                        logger.info("✅ Admin dashboard tests completed (no pending doctors)")
                else:
                    logger.error(f"❌ Get pending doctors failed: {pending_result}")
            else:
                logger.error(f"❌ Admin dashboard stats failed: {result}")
                
        except Exception as e:
            logger.error(f"❌ Admin dashboard error: {str(e)}")
    
    async def run_all_tests(self):
        """Run all backend tests."""
        logger.info("🚀 Starting VaidyaSahayak Backend API Tests")
        logger.info(f"Backend URL: {self.base_url}")
        
        # Run tests in sequence
        await self.test_health_check()
        await self.test_patient_authentication()
        await self.test_doctor_authentication()
        await self.test_admin_authentication()
        await self.test_patient_profile()
        await self.test_doctor_registration()
        await self.test_doctor_profile()
        await self.test_ai_triage()
        await self.test_doctor_listing()
        await self.test_appointment_booking()
        await self.test_payment_flow()
        await self.test_admin_dashboard()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test results summary."""
        logger.info("\n" + "="*60)
        logger.info("🏥 VAIDYASAHAYAK BACKEND TEST SUMMARY")
        logger.info("="*60)
        
        passed = sum(1 for result in self.results.values() if result)
        total = len(self.results)
        
        for test_name, result in self.results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            logger.info(f"{test_name.replace('_', ' ').title():<25} {status}")
        
        logger.info("-"*60)
        logger.info(f"TOTAL: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
        
        if passed == total:
            logger.info("🎉 ALL TESTS PASSED! Backend is ready for production.")
        else:
            logger.info("⚠️  Some tests failed. Please check the logs above.")
        
        logger.info("="*60)

async def main():
    """Main test runner."""
    async with VaidyaSahayakTester() as tester:
        await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
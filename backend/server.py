from fastapi import FastAPI, APIRouter, Request
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
import os
import logging
from pathlib import Path
import asyncio

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(
    mongo_url,
    maxPoolSize=100,  # Connection pool for high concurrency
    minPoolSize=10,
    maxIdleTimeMS=45000,
    serverSelectionTimeoutMS=5000
)
db = client[os.environ['DB_NAME']]

async def create_indexes():
    """
    Create database indexes for optimal performance with 2M+ users.
    Indexes are crucial for query performance and scalability.
    """
    try:
        logger.info("Creating database indexes...")
        
        # Users collection
        await db.users.create_index("phone", unique=True)
        await db.users.create_index("role")
        await db.users.create_index([("is_active", 1), ("role", 1)])
        
        # Patients collection
        await db.patients.create_index("user_id", unique=True)
        await db.patients.create_index("abha_id", sparse=True)
        
        # Doctors collection
        await db.doctors.create_index("user_id", unique=True)
        await db.doctors.create_index("medical_council_number", unique=True)
        await db.doctors.create_index([("is_approved", 1), ("is_online", 1)])
        await db.doctors.create_index("specialization")
        await db.doctors.create_index([("rating", -1), ("total_consultations", -1)])
        
        # Doctor pricing
        await db.doctor_pricing.create_index("doctor_id", unique=True)
        
        # AI Sessions
        await db.ai_sessions.create_index("patient_id")
        await db.ai_sessions.create_index([("status", 1), ("created_at", -1)])
        await db.ai_sessions.create_index([("patient_id", 1), ("status", 1)])
        
        # Appointments
        await db.appointments.create_index("patient_id")
        await db.appointments.create_index("doctor_id")
        await db.appointments.create_index([("status", 1), ("scheduled_time", 1)])
        await db.appointments.create_index([("patient_id", 1), ("status", 1), ("created_at", -1)])
        await db.appointments.create_index([("doctor_id", 1), ("status", 1), ("scheduled_time", 1)])
        
        # Consultations
        await db.consultations.create_index("appointment_id", unique=True)
        await db.consultations.create_index("patient_id")
        await db.consultations.create_index("doctor_id")
        await db.consultations.create_index([("status", 1), ("start_time", -1)])
        
        # Prescriptions
        await db.prescriptions.create_index("consultation_id", unique=True)
        await db.prescriptions.create_index("patient_id")
        await db.prescriptions.create_index([("patient_id", 1), ("created_at", -1)])
        
        # Payments
        await db.payments.create_index("appointment_id")
        await db.payments.create_index("patient_id")
        await db.payments.create_index("doctor_id")
        await db.payments.create_index("razorpay_order_id", sparse=True)
        await db.payments.create_index([("status", 1), ("created_at", -1)])
        
        # Payouts
        await db.payouts.create_index("doctor_id")
        await db.payouts.create_index([("status", 1), ("payout_date", -1)])
        
        # OTP Verifications (with TTL for automatic cleanup)
        await db.otp_verifications.create_index("phone")
        await db.otp_verifications.create_index("expires_at", expireAfterSeconds=0)  # TTL index
        
        # Ledgers (immutable, append-only)
        await db.patient_ledger.create_index("consultation_id")
        await db.patient_ledger.create_index("patient_id")
        await db.patient_ledger.create_index("timestamp")
        
        await db.doctor_ledger.create_index("consultation_id")
        await db.doctor_ledger.create_index("doctor_id")
        await db.doctor_ledger.create_index("timestamp")
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"Error creating indexes: {str(e)}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events for application startup and shutdown.
    """
    # Startup
    logger.info("Starting VaidyaSahayak API server...")
    
    # Create database indexes
    await create_indexes()
    
    # Start background cleanup tasks
    from services.webrtc_service import cleanup_background_task
    cleanup_task = asyncio.create_task(cleanup_background_task())
    
    logger.info("Server started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down server...")
    cleanup_task.cancel()
    client.close()
    logger.info("Server shutdown complete")

# Create FastAPI app with lifespan
app = FastAPI(
    title="VaidyaSahayak API",
    description="Digital Hospital Platform for India",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Health check endpoint (outside /api prefix)
@app.get("/health")
async def health_check():
    """Health check endpoint for load balancers."""
    try:
        # Check database connection
        await db.command("ping")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "disconnected"}
        )

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Import routers
from routers.auth import router as auth_router
from routers.patient import router as patient_router
from routers.doctor import router as doctor_router
from routers.ai_triage import router as ai_triage_router
from routers.appointment import router as appointment_router
from routers.consultation import router as consultation_router
from routers.prescription import router as prescription_router
from routers.payment import router as payment_router
from routers.admin import router as admin_router
from routers.webrtc import router as webrtc_router

# Include routers
api_router.include_router(auth_router)
api_router.include_router(patient_router)
api_router.include_router(doctor_router)
api_router.include_router(ai_triage_router)
api_router.include_router(appointment_router)
api_router.include_router(consultation_router)
api_router.include_router(prescription_router)
api_router.include_router(payment_router)
api_router.include_router(admin_router)
api_router.include_router(webrtc_router)

# Root endpoint
@api_router.get("/")
async def root():
    return {
        "message": "VaidyaSahayak API",
        "version": "1.0.0",
        "status": "running"
    }

# Include API router in main app
app.include_router(api_router)

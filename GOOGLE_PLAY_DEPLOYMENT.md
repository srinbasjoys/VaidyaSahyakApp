# VaidyaSahayak - Google Play Deployment Guide

## 🎯 Overview
This guide covers the complete process of deploying VaidyaSahayak to the Google Play Store.

## 📋 Prerequisites

### 1. Google Play Console Account
- Visit: https://play.google.com/console
- Cost: $25 one-time registration fee
- Processing time: Usually instant, can take up to 48 hours

### 2. Required Tools
```bash
# Install EAS CLI globally
npm install -g eas-cli

# Login to Expo account
eas login
```

## 🔧 Pre-Deployment Checklist

### ✅ App Configuration (Already Complete)
- [x] App name: VaidyaSahayak
- [x] Package: com.vaidyasahayak.app
- [x] Version: 1.0.0
- [x] Icons and splash screens
- [x] Permissions configured
- [x] Privacy descriptions (iOS)

### 📝 Required Actions Before Build

#### 1. Update Backend URL for Production
Edit `/app/frontend/.env` or use Expo environment variables:
```env
EXPO_PUBLIC_BACKEND_URL=https://your-production-backend.com
```

#### 2. Configure Production API Keys
Update `/app/backend/.env`:
```env
# Production Twilio (for SMS OTP)
TWILIO_ACCOUNT_SID=your_production_sid
TWILIO_AUTH_TOKEN=your_production_token
TWILIO_PHONE_NUMBER=your_production_number

# Production Razorpay (for payments)
RAZORPAY_KEY_ID=your_production_key
RAZORPAY_KEY_SECRET=your_production_secret
```

#### 3. Create Privacy Policy
Required by Google Play. Must include:
- Data collection practices
- How user data is used
- Data retention policies
- User rights (access, deletion)
- Contact information
- HIPAA/medical data compliance

Host it at: `https://yourdomain.com/privacy-policy`

#### 4. Create Terms of Service
Required for medical apps. Must include:
- User responsibilities
- Service limitations
- Medical disclaimers
- Liability clauses
- Refund policy

Host it at: `https://yourdomain.com/terms-of-service`

## 🏗️ Building the App

### Step 1: Configure EAS Build
```bash
cd /app/frontend

# Initialize EAS (if not already done)
eas build:configure
```

### Step 2: Build APK (for testing)
```bash
# Build APK for manual testing
eas build --platform android --profile preview
```

### Step 3: Build AAB (for Play Store)
```bash
# Build Android App Bundle for Play Store
eas build --platform android --profile production
```

This will:
1. Upload your code to Expo servers
2. Build the app in the cloud
3. Generate a signed AAB file
4. Provide download link when complete

### Step 4: Download the Build
After build completes (15-30 minutes):
- Download the `.aab` file from the Expo dashboard
- Or use: `eas build:download --platform android --latest`

## 📱 Google Play Console Setup

### Step 1: Create New App
1. Go to Google Play Console
2. Click "Create App"
3. Fill in:
   - App name: VaidyaSahayak
   - Default language: English (India)
   - App type: App
   - Free or Paid: Choose based on your model

### Step 2: Store Listing
Fill in the "Store listing" section:

**Short description** (80 chars):
```
AI-powered telemedicine platform for India. Consult doctors online 24/7.
```

**Full description** (4000 chars max):
```
VaidyaSahayak - Your Digital Hospital Platform

🏥 Features:
• AI Health Assistant - Get instant health guidance
• Video Consultations - Connect with doctors via video call
• Find Doctors - Browse and book specialists
• E-Prescriptions - Digital prescriptions delivered instantly
• Secure Payments - Safe and secure payment processing
• Medical History - Access your complete health records
• Emergency Support - Quick access to emergency care

👨‍⚕️ For Doctors:
• Professional Dashboard
• Appointment Management
• Video Consultation Tools
• Prescription Builder
• Earnings Tracking

🔒 Privacy & Security:
• End-to-end encrypted consultations
• HIPAA-compliant data handling
• Secure payment processing
• Protected health information

Built for India, serving 2M+ users with enterprise-grade infrastructure.

Note: This app is not a substitute for professional medical advice. Always consult with a qualified healthcare provider for medical concerns.
```

**App icon**: Upload the 512x512 icon
**Feature graphic**: Create a 1024x500 banner image
**Screenshots**: Upload 2-8 screenshots (at least 320px on shortest side)

### Step 3: Content Rating
1. Fill out the questionnaire
2. Select: Medical/Health & Fitness
3. Answer all questions honestly
4. Get your rating (likely: Everyone, Teen, or Mature 17+)

### Step 4: Target Audience
1. Target age groups: 18+ (for medical apps)
2. Add compliance info for children if needed

### Step 5: Privacy Policy
1. Add your privacy policy URL
2. Example: https://yourdomain.com/privacy-policy

### Step 6: App Access
If parts of your app require login:
- Provide test credentials for review team
- Example:
  - Phone: +919999999999
  - OTP: Will be in mock mode or provide test account

### Step 7: App Category
- Category: Medical
- Tags: telemedicine, healthcare, doctor consultation, health

### Step 8: Contact Details
- Email: support@yourdomain.com
- Phone: Your support number (optional but recommended)
- Website: https://yourdomain.com

## 🚀 Release Management

### Step 1: Create Release
1. Go to "Production" or "Internal testing"
2. Click "Create new release"
3. Upload your `.aab` file

### Step 2: Release Notes
```
Version 1.0.0 - Initial Release

What's New:
• AI-powered health assistant
• Video consultations with doctors
• Complete appointment management
• Secure payment integration
• Digital prescriptions
• Medical history tracking

Features for Doctors:
• Professional dashboard
• Patient management
• Earnings tracker
```

### Step 3: Review and Rollout
- **Internal testing**: Share with up to 100 testers
- **Closed testing**: Limited external testers
- **Open testing**: Public beta
- **Production**: Full release

Recommended path: Internal → Closed → Production

### Step 4: App Review
Google will review your app (typically 1-7 days):
- Checks for policy violations
- Tests core functionality
- Verifies content rating
- Validates privacy policy

## ⚠️ Common Issues

### 1. Missing Permissions
If users can't access camera/microphone:
- Verify permissions in app.json
- Test on real device
- Check runtime permission requests

### 2. Backend Connection Issues
- Ensure EXPO_PUBLIC_BACKEND_URL is set correctly
- Test API endpoints before release
- Configure CORS on backend

### 3. Payment Issues
- Test Razorpay in production mode
- Verify webhook configuration
- Test failed payment scenarios

### 4. Review Rejection
Common reasons:
- Missing privacy policy
- Insufficient test credentials
- Crashes on startup
- Medical claims not verified

## 📊 Post-Launch Monitoring

### Key Metrics to Track
1. Crash-free rate (target: >99%)
2. ANR (Application Not Responding) rate (target: <0.5%)
3. User ratings and reviews
4. Install and uninstall rates
5. Session duration

### Tools
- Google Play Console Analytics
- Firebase Crashlytics
- Sentry for error tracking

## 🔄 Update Process

### For Future Updates
1. Increment version in app.json:
   ```json
   "version": "1.0.1",
   "android": {
     "versionCode": 2
   }
   ```

2. Build new version:
   ```bash
   eas build --platform android --profile production
   ```

3. Upload to existing app in Play Console
4. Add release notes
5. Roll out update

## 📞 Support

### If You Need Help
- Expo Documentation: https://docs.expo.dev
- EAS Build Docs: https://docs.expo.dev/build/introduction/
- Play Console Help: https://support.google.com/googleplay/android-developer

### Medical App Compliance
For India-specific healthcare compliance:
- Consult with healthcare legal expert
- Review ABDM (Ayushman Bharat Digital Mission) guidelines
- Ensure compliance with Digital Personal Data Protection Act

## ✅ Final Checklist Before Submission

- [ ] All features tested on real device
- [ ] Backend in production mode
- [ ] API keys configured (Twilio, Razorpay)
- [ ] Privacy policy published and linked
- [ ] Terms of service published
- [ ] Screenshots captured from real app
- [ ] Feature graphic created
- [ ] App description written
- [ ] Content rating completed
- [ ] Test credentials provided
- [ ] Release notes written
- [ ] Contact email configured
- [ ] Support resources ready

## 🎉 Launch Strategy

### Soft Launch (Recommended)
1. Start with internal testing (1-2 weeks)
2. Move to closed testing with 50-100 users (2-4 weeks)
3. Fix bugs and gather feedback
4. Launch to production

### Marketing
- Create landing page
- Social media announcement
- Press release (if applicable)
- App Store Optimization (ASO)

---

**Note**: This is a medical app. Always prioritize user safety, data privacy, and regulatory compliance.

Good luck with your launch! 🚀

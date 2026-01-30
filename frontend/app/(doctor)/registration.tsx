import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Input } from '../../src/components/Input';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function DoctorRegistrationScreen() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    qualification: '',
    specialization: '',
    medicalCouncilNumber: '',
    experienceYears: '',
    languages: '',
    bio: '',
    onlineConsultationFee: '',
    offlineConsultationFee: '',
    followUpFee: '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.qualification.trim()) newErrors.qualification = 'Qualification is required';
    if (!formData.specialization.trim()) newErrors.specialization = 'Specialization is required';
    if (!formData.medicalCouncilNumber.trim()) 
      newErrors.medicalCouncilNumber = 'Medical council number is required';
    if (!formData.experienceYears || parseInt(formData.experienceYears) < 0)
      newErrors.experienceYears = 'Valid experience years required';
    if (!formData.languages.trim()) newErrors.languages = 'Languages are required';
    if (!formData.onlineConsultationFee || parseInt(formData.onlineConsultationFee) <= 0)
      newErrors.onlineConsultationFee = 'Valid consultation fee required';

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validateForm()) {
      Alert.alert('Validation Error', 'Please fill all required fields correctly');
      return;
    }

    try {
      setLoading(true);
      
      const registrationData = {
        name: formData.name.trim(),
        qualification: formData.qualification.trim(),
        specialization: formData.specialization.trim(),
        medical_council_number: formData.medicalCouncilNumber.trim(),
        experience_years: parseInt(formData.experienceYears),
        languages: formData.languages.split(',').map(l => l.trim()),
        bio: formData.bio.trim(),
        pricing: {
          online_consultation_fee: parseInt(formData.onlineConsultationFee),
          offline_consultation_fee: parseInt(formData.offlineConsultationFee || formData.onlineConsultationFee),
          follow_up_fee: parseInt(formData.followUpFee || '0'),
        },
      };

      await api.registerDoctor(registrationData);
      
      Alert.alert(
        'Registration Successful!',
        'Your profile has been submitted for verification. You will be notified once approved.',
        [
          {
            text: 'OK',
            onPress: () => router.replace('/(doctor)/dashboard'),
          },
        ]
      );
    } catch (error: any) {
      console.error('Registration error:', error);
      Alert.alert(
        'Registration Failed',
        error.response?.data?.detail || 'Failed to register. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardView}
      >
        <ScrollView 
          contentContainerStyle={styles.scrollContent}
          keyboardShouldPersistTaps="handled"
        >
          <View style={styles.header}>
            <Text style={styles.title}>Doctor Registration</Text>
            <Text style={styles.subtitle}>
              Complete your profile to start practicing
            </Text>
          </View>

          <View style={styles.form}>
            {/* Personal Information */}
            <Text style={styles.sectionTitle}>Personal Information</Text>
            
            <Input
              label="Full Name *"
              placeholder="Dr. John Doe"
              value={formData.name}
              onChangeText={(text) => setFormData({ ...formData, name: text })}
              error={errors.name}
            />

            <Input
              label="Qualification *"
              placeholder="MBBS, MD"
              value={formData.qualification}
              onChangeText={(text) => setFormData({ ...formData, qualification: text })}
              error={errors.qualification}
            />

            <Input
              label="Specialization *"
              placeholder="Cardiologist, Dermatologist, etc."
              value={formData.specialization}
              onChangeText={(text) => setFormData({ ...formData, specialization: text })}
              error={errors.specialization}
            />

            <Input
              label="Medical Council Registration Number *"
              placeholder="e.g., MCI-12345"
              value={formData.medicalCouncilNumber}
              onChangeText={(text) => setFormData({ ...formData, medicalCouncilNumber: text })}
              error={errors.medicalCouncilNumber}
            />

            <Input
              label="Years of Experience *"
              placeholder="5"
              keyboardType="numeric"
              value={formData.experienceYears}
              onChangeText={(text) => setFormData({ ...formData, experienceYears: text.replace(/[^0-9]/g, '') })}
              error={errors.experienceYears}
            />

            <Input
              label="Languages (comma separated) *"
              placeholder="English, Hindi, Tamil"
              value={formData.languages}
              onChangeText={(text) => setFormData({ ...formData, languages: text })}
              error={errors.languages}
            />

            <Input
              label="Bio (Optional)"
              placeholder="Brief description about yourself"
              multiline
              numberOfLines={3}
              value={formData.bio}
              onChangeText={(text) => setFormData({ ...formData, bio: text })}
            />

            {/* Pricing Information */}
            <Text style={styles.sectionTitle}>Consultation Fees</Text>

            <Input
              label="Online Consultation Fee (₹) *"
              placeholder="500"
              keyboardType="numeric"
              value={formData.onlineConsultationFee}
              onChangeText={(text) => 
                setFormData({ ...formData, onlineConsultationFee: text.replace(/[^0-9]/g, '') })
              }
              error={errors.onlineConsultationFee}
            />

            <Input
              label="Offline Consultation Fee (₹)"
              placeholder="700"
              keyboardType="numeric"
              value={formData.offlineConsultationFee}
              onChangeText={(text) => 
                setFormData({ ...formData, offlineConsultationFee: text.replace(/[^0-9]/g, '') })
              }
            />

            <Input
              label="Follow-up Fee (₹)"
              placeholder="300"
              keyboardType="numeric"
              value={formData.followUpFee}
              onChangeText={(text) => 
                setFormData({ ...formData, followUpFee: text.replace(/[^0-9]/g, '') })
              }
            />

            <View style={styles.infoBox}>
              <Text style={styles.infoText}>
                ℹ️ Platform charges 15% commission on all consultations
              </Text>
            </View>

            <Button
              title="Submit for Approval"
              onPress={handleSubmit}
              loading={loading}
              fullWidth
              size="lg"
            />
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.backgroundDark,
  },
  keyboardView: {
    flex: 1,
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  header: {
    marginBottom: SPACING.xl,
  },
  title: {
    fontSize: FONT_SIZE.xxxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  subtitle: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  form: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOW.md,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginTop: SPACING.lg,
    marginBottom: SPACING.md,
  },
  infoBox: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.lg,
  },
  infoText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
});

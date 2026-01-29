import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function BookingScreen() {
  const router = useRouter();
  const params = useLocalSearchParams();
  const doctorId = params.doctorId as string;

  const [doctor, setDoctor] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [booking, setBooking] = useState(false);
  const [appointmentType, setAppointmentType] = useState<'instant' | 'scheduled'>('instant');
  const [consultationType, setConsultationType] = useState<'online' | 'offline'>('online');
  const [selectedDate, setSelectedDate] = useState<Date>(new Date());
  const [selectedTime, setSelectedTime] = useState<string>('10:00');

  useEffect(() => {
    fetchDoctorDetails();
  }, []);

  const fetchDoctorDetails = async () => {
    try {
      setLoading(true);
      const response = await api.getDoctorById(doctorId);
      setDoctor(response.doctor);
    } catch (error: any) {
      Alert.alert('Error', 'Failed to fetch doctor details');
      router.back();
    } finally {
      setLoading(false);
    }
  };

  const handleBookAppointment = async () => {
    try {
      setBooking(true);

      const bookingData: any = {
        doctor_id: doctorId,
        appointment_type: appointmentType,
        consultation_type: consultationType,
      };

      if (appointmentType === 'scheduled') {
        const scheduledDateTime = new Date(selectedDate);
        const [hours, minutes] = selectedTime.split(':');
        scheduledDateTime.setHours(parseInt(hours), parseInt(minutes));
        bookingData.scheduled_time = scheduledDateTime.toISOString();
      }

      const response = await api.bookAppointment(bookingData);
      
      // Navigate to payment screen
      router.push({
        pathname: '/(patient)/payment',
        params: {
          appointmentId: response.appointment_id,
          amount: doctor.pricing?.online_consultation_fee || 0,
        },
      });
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to book appointment');
    } finally {
      setBooking(false);
    }
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={COLORS.primary} />
        </View>
      </SafeAreaView>
    );
  }

  if (!doctor) {
    return null;
  }

  const consultationFee =
    consultationType === 'online'
      ? doctor.pricing?.online_consultation_fee
      : doctor.pricing?.offline_consultation_fee;

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Doctor Info */}
        <View style={styles.doctorCard}>
          <View style={styles.doctorHeader}>
            <Text style={styles.doctorAvatar}>👨‍⚕️</Text>
            <View style={styles.doctorInfo}>
              <Text style={styles.doctorName}>{doctor.name}</Text>
              <Text style={styles.doctorSpecialization}>{doctor.specialization}</Text>
              <View style={styles.doctorDetails}>
                <Text style={styles.detailText}>⭐ {doctor.rating}</Text>
                <Text style={styles.separator}>•</Text>
                <Text style={styles.detailText}>{doctor.experience_years}+ years</Text>
              </View>
            </View>
          </View>
          {doctor.bio && (
            <Text style={styles.doctorBio}>{doctor.bio}</Text>
          )}
        </View>

        {/* Appointment Type */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Appointment Type</Text>
          <View style={styles.optionsRow}>
            <TouchableOpacity
              style={[
                styles.option,
                appointmentType === 'instant' && styles.optionActive,
              ]}
              onPress={() => setAppointmentType('instant')}
            >
              <Text
                style={[
                  styles.optionText,
                  appointmentType === 'instant' && styles.optionTextActive,
                ]}
              >
                ⚡ Instant
              </Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[
                styles.option,
                appointmentType === 'scheduled' && styles.optionActive,
              ]}
              onPress={() => setAppointmentType('scheduled')}
            >
              <Text
                style={[
                  styles.optionText,
                  appointmentType === 'scheduled' && styles.optionTextActive,
                ]}
              >
                📅 Scheduled
              </Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Consultation Type */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Consultation Type</Text>
          <View style={styles.optionsRow}>
            <TouchableOpacity
              style={[
                styles.option,
                consultationType === 'online' && styles.optionActive,
              ]}
              onPress={() => setConsultationType('online')}
            >
              <Text
                style={[
                  styles.optionText,
                  consultationType === 'online' && styles.optionTextActive,
                ]}
              >
                📱 Online
              </Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[
                styles.option,
                consultationType === 'offline' && styles.optionActive,
              ]}
              onPress={() => setConsultationType('offline')}
            >
              <Text
                style={[
                  styles.optionText,
                  consultationType === 'offline' && styles.optionTextActive,
                ]}
              >
                🏥 In-Person
              </Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Date & Time Selection (only for scheduled) */}
        {appointmentType === 'scheduled' && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Select Date & Time</Text>
            <Text style={styles.infoText}>
              Note: This is a simplified date/time picker. In production, use a proper date picker component.
            </Text>
            {/* Simplified date/time selection - would use proper date picker in production */}
          </View>
        )}

        {/* Pricing */}
        <View style={styles.pricingCard}>
          <View style={styles.pricingRow}>
            <Text style={styles.pricingLabel}>Consultation Fee</Text>
            <Text style={styles.pricingValue}>₹{consultationFee}</Text>
          </View>
          <View style={styles.pricingRow}>
            <Text style={styles.pricingLabel}>Platform Fee</Text>
            <Text style={styles.pricingValue}>₹0</Text>
          </View>
          <View style={[styles.pricingRow, styles.pricingTotal]}>
            <Text style={styles.pricingTotalLabel}>Total Amount</Text>
            <Text style={styles.pricingTotalValue}>₹{consultationFee}</Text>
          </View>
        </View>
      </ScrollView>

      {/* Book Button */}
      <View style={styles.footer}>
        <Button
          title={`Pay ₹${consultationFee} & Book`}
          onPress={handleBookAppointment}
          loading={booking}
          fullWidth
          size="lg"
        />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.backgroundDark,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  scrollContent: {
    padding: SPACING.md,
    paddingBottom: 100,
  },
  doctorCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOW.md,
  },
  doctorHeader: {
    flexDirection: 'row',
    marginBottom: SPACING.md,
  },
  doctorAvatar: {
    fontSize: 72,
    marginRight: SPACING.md,
  },
  doctorInfo: {
    flex: 1,
    justifyContent: 'center',
  },
  doctorName: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  doctorSpecialization: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    marginBottom: SPACING.xs,
  },
  doctorDetails: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  detailText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  separator: {
    marginHorizontal: SPACING.xs,
    color: COLORS.gray300,
  },
  doctorBio: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    lineHeight: 20,
  },
  section: {
    marginBottom: SPACING.md,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  optionsRow: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  option: {
    flex: 1,
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.md,
    borderWidth: 2,
    borderColor: COLORS.gray200,
    alignItems: 'center',
  },
  optionActive: {
    borderColor: COLORS.primary,
    backgroundColor: `${COLORS.primary}10`,
  },
  optionText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    fontWeight: '600',
  },
  optionTextActive: {
    color: COLORS.primary,
  },
  infoText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    fontStyle: 'italic',
  },
  pricingCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOW.sm,
  },
  pricingRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: SPACING.md,
  },
  pricingLabel: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  pricingValue: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    fontWeight: '600',
  },
  pricingTotal: {
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    paddingTop: SPACING.md,
    marginBottom: 0,
  },
  pricingTotalLabel: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
  },
  pricingTotalValue: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  footer: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: COLORS.white,
    padding: SPACING.md,
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    ...SHADOW.lg,
  },
});

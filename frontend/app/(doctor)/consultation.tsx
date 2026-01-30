import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function ConsultationScreen() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const [loading, setLoading] = useState(true);
  const [appointment, setAppointment] = useState<any>(null);
  const [aiSummary, setAiSummary] = useState<string>('');

  useEffect(() => {
    loadAppointmentDetails();
  }, [id]);

  const loadAppointmentDetails = async () => {
    try {
      setLoading(true);
      const response = await api.getAppointment(id as string);
      const data = response.appointment;
      setAppointment(data);
      
      if (data.ai_session_id) {
        try {
          const aiResponse = await api.getAISession(data.ai_session_id);
          setAiSummary(aiResponse.session?.ai_summary || '');
        } catch (aiError) {
          console.log('Could not load AI summary:', aiError);
        }
      }
    } catch (error) {
      console.error('Error loading appointment:', error);
      Alert.alert('Error', 'Failed to load appointment details');
    } finally {
      setLoading(false);
    }
  };

  const handleStartConsultation = async () => {
    if (appointment?.type === 'online') {
      // Navigate to video consultation screen
      router.push({
        pathname: '/(doctor)/video-consultation',
        params: { appointmentId: id },
      });
    } else {
      try {
        await api.startConsultation(id as string);
        Alert.alert('Consultation Started', 'You can now proceed with the offline consultation');
      } catch (error) {
        Alert.alert('Error', 'Failed to start consultation');
      }
    }
  };

  const handleEndConsultation = async () => {
    Alert.alert(
      'End Consultation',
      'Are you sure you want to end this consultation?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'End',
          style: 'destructive',
          onPress: async () => {
            try {
              // await api.endConsultation(consultationId);
              router.push({
                pathname: '/(doctor)/prescription',
                params: { appointmentId: id },
              });
            } catch (error) {
              Alert.alert('Error', 'Failed to end consultation');
            }
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContent}>
          <Text>Loading...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Patient Info */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Patient Information</Text>
          {appointment ? (
            <>
              <View style={styles.infoRow}>
                <Text style={styles.label}>Name:</Text>
                <Text style={styles.value}>{appointment.patient_name || 'N/A'}</Text>
              </View>
              <View style={styles.infoRow}>
                <Text style={styles.label}>Appointment Type:</Text>
                <Text style={styles.value}>
                  {appointment.type === 'online' ? '🎥 Online' : '🏥 Offline'}
                </Text>
              </View>
              <View style={styles.infoRow}>
                <Text style={styles.label}>Scheduled Time:</Text>
                <Text style={styles.value}>
                  {new Date(appointment.scheduled_time).toLocaleString('en-IN')}
                </Text>
              </View>
              <View style={styles.infoRow}>
                <Text style={styles.label}>Status:</Text>
                <Text style={styles.value}>{appointment.status}</Text>
              </View>
            </>
          ) : (
            <>
              <View style={styles.infoRow}>
                <Text style={styles.label}>Name:</Text>
                <Text style={styles.value}>Loading...</Text>
              </View>
            </>
          )}
        </View>

        {/* AI Summary */}
        {aiSummary && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>🤖 AI Health Summary</Text>
            <Text style={styles.summaryText}>{aiSummary}</Text>
          </View>
        )}

        {/* Action Buttons */}
        <View style={styles.buttonContainer}>
          <Button
            title="Start Video Consultation"
            onPress={handleStartConsultation}
            fullWidth
          />
          <Button
            title="End & Create Prescription"
            onPress={handleEndConsultation}
            variant="secondary"
            fullWidth
          />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.backgroundDark,
  },
  centerContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  section: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.sm,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  infoRow: {
    flexDirection: 'row',
    paddingVertical: SPACING.sm,
  },
  label: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    width: 100,
  },
  value: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    fontWeight: '500',
    flex: 1,
  },
  summaryText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    lineHeight: 24,
  },
  buttonContainer: {
    gap: SPACING.md,
  },
});

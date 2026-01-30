import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  Switch,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { useAuthStore } from '../../src/store/authStore';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function DoctorDashboardScreen() {
  const router = useRouter();
  const { user } = useAuthStore();
  const [loading, setLoading] = useState(true);
  const [doctorProfile, setDoctorProfile] = useState<any>(null);
  const [todayAppointments, setTodayAppointments] = useState<any[]>([]);
  const [stats, setStats] = useState({
    todayConsultations: 0,
    todayEarnings: 0,
    pendingAppointments: 0,
  });
  const [isOnline, setIsOnline] = useState(false);

  useEffect(() => {
    loadDoctorData();
  }, []);

  const loadDoctorData = async () => {
    try {
      setLoading(true);
      const response = await api.getDoctorProfile();
      const profile = response.doctor;
      setDoctorProfile(profile);
      setIsOnline(profile.is_online || false);

      // Load today's appointments
      try {
        const appointmentsResponse = await api.getMyAppointments('confirmed');
        const today = new Date().toDateString();
        const todaysAppointments = (appointmentsResponse.appointments || []).filter((apt: any) => {
          const aptDate = new Date(apt.scheduled_time).toDateString();
          return aptDate === today;
        });
        setTodayAppointments(todaysAppointments);

        // Calculate today's stats
        const todayCompleted = todaysAppointments.filter((apt: any) => apt.status === 'completed');
        setStats({
          todayConsultations: todayCompleted.length,
          todayEarnings: todayCompleted.reduce((sum: number, apt: any) => sum + (apt.amount || 0), 0),
          pendingAppointments: todaysAppointments.filter((apt: any) => apt.status === 'confirmed').length,
        });
      } catch (aptError) {
        console.log('Could not load appointments:', aptError);
        setTodayAppointments([]);
        setStats({
          todayConsultations: 0,
          todayEarnings: 0,
          pendingAppointments: 0,
        });
      }
    } catch (error: any) {
      console.error('Error loading doctor data:', error);
      if (error.response?.status === 404) {
        // Doctor not registered, redirect to registration
        router.replace('/(doctor)/registration');
      }
    } finally {
      setLoading(false);
    }
  };

  const toggleOnlineStatus = async (value: boolean) => {
    try {
      setIsOnline(value);
      await api.updateDoctorAvailability(value);
      Alert.alert(
        'Status Updated',
        `You are now ${value ? 'online' : 'offline'}`
      );
    } catch (error) {
      console.error('Error updating status:', error);
      setIsOnline(!value);
      Alert.alert('Error', 'Failed to update status');
    }
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContent}>
          <Text style={styles.loadingText}>Loading...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Doctor Header with Online Status */}
        <View style={styles.headerCard}>
          <View style={styles.doctorInfo}>
            <Text style={styles.greeting}>Hello,</Text>
            <Text style={styles.doctorName}>
              Dr. {doctorProfile?.name || user?.name || 'Doctor'}
            </Text>
            <Text style={styles.specialization}>
              {doctorProfile?.specialization || 'General Physician'}
            </Text>
          </View>
          <View style={styles.statusToggle}>
            <Text style={styles.statusLabel}>
              {isOnline ? '🟢 Online' : '⚫ Offline'}
            </Text>
            <Switch
              value={isOnline}
              onValueChange={toggleOnlineStatus}
              trackColor={{ false: COLORS.gray300, true: COLORS.primary }}
              thumbColor={COLORS.white}
            />
          </View>
        </View>

        {/* Today's Stats */}
        <View style={styles.statsContainer}>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{stats.todayConsultations}</Text>
            <Text style={styles.statLabel}>Today's Consultations</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>₹{stats.todayEarnings}</Text>
            <Text style={styles.statLabel}>Today's Earnings</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{stats.pendingAppointments}</Text>
            <Text style={styles.statLabel}>Pending</Text>
          </View>
        </View>

        {/* Today's Appointments */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>Today's Appointments</Text>
            <TouchableOpacity onPress={() => router.push('/(doctor)/appointments')}>
              <Text style={styles.viewAllText}>View All</Text>
            </TouchableOpacity>
          </View>

          {todayAppointments.length === 0 ? (
            <View style={styles.emptyState}>
              <Text style={styles.emptyEmoji}>📅</Text>
              <Text style={styles.emptyText}>No appointments scheduled for today</Text>
              <Text style={styles.emptySubtext}>
                {isOnline
                  ? 'You are online and ready to receive bookings'
                  : 'Go online to receive appointment bookings'}
              </Text>
            </View>
          ) : (
            todayAppointments.map((appointment) => (
              <TouchableOpacity
                key={appointment.id}
                style={styles.appointmentCard}
                onPress={() =>
                  router.push({
                    pathname: '/(doctor)/consultation',
                    params: { id: appointment.id },
                  })
                }
              >
                <View style={styles.appointmentTime}>
                  <Text style={styles.timeText}>
                    {new Date(appointment.scheduled_time).toLocaleTimeString('en-IN', {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </Text>
                </View>
                <View style={styles.appointmentInfo}>
                  <Text style={styles.patientName}>{appointment.patient_name}</Text>
                  <Text style={styles.appointmentType}>
                    {appointment.type === 'online' ? '🎥 Online' : '🏥 Offline'}
                  </Text>
                </View>
                <Text style={styles.arrow}>›</Text>
              </TouchableOpacity>
            ))
          )}
        </View>

        {/* Quick Actions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Quick Actions</Text>
          <View style={styles.quickActions}>
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => router.push('/(doctor)/appointments')}
            >
              <Text style={styles.actionIcon}>📋</Text>
              <Text style={styles.actionText}>View All Appointments</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => router.push('/(doctor)/earnings')}
            >
              <Text style={styles.actionIcon}>💰</Text>
              <Text style={styles.actionText}>Earnings Report</Text>
            </TouchableOpacity>
          </View>
          <View style={styles.quickActions}>
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => router.push('/(doctor)/availability')}
            >
              <Text style={styles.actionIcon}>📅</Text>
              <Text style={styles.actionText}>Set Availability</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => router.push('/(doctor)/profile')}
            >
              <Text style={styles.actionIcon}>👤</Text>
              <Text style={styles.actionText}>My Profile</Text>
            </TouchableOpacity>
          </View>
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
  loadingText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  headerCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.md,
  },
  doctorInfo: {
    marginBottom: SPACING.md,
  },
  greeting: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  doctorName: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginTop: SPACING.xs,
  },
  specialization: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    marginTop: SPACING.xs,
  },
  statusToggle: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: SPACING.md,
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
  },
  statusLabel: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  statsContainer: {
    flexDirection: 'row',
    marginBottom: SPACING.lg,
    gap: SPACING.md,
  },
  statCard: {
    flex: 1,
    backgroundColor: COLORS.white,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    alignItems: 'center',
    ...SHADOW.sm,
  },
  statValue: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.primary,
    marginBottom: SPACING.xs,
  },
  statLabel: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
    textAlign: 'center',
  },
  section: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.sm,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  viewAllText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.primary,
    fontWeight: '600',
  },
  emptyState: {
    alignItems: 'center',
    paddingVertical: SPACING.xl,
  },
  emptyEmoji: {
    fontSize: 48,
    marginBottom: SPACING.md,
  },
  emptyText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    fontWeight: '500',
    marginBottom: SPACING.xs,
  },
  emptySubtext: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    textAlign: 'center',
  },
  appointmentCard: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: SPACING.md,
    backgroundColor: COLORS.gray50,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.sm,
  },
  appointmentTime: {
    backgroundColor: COLORS.primary,
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
    borderRadius: BORDER_RADIUS.sm,
    marginRight: SPACING.md,
  },
  timeText: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.white,
  },
  appointmentInfo: {
    flex: 1,
  },
  patientName: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  appointmentType: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  arrow: {
    fontSize: 24,
    color: COLORS.gray400,
  },
  quickActions: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  actionButton: {
    flex: 1,
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    alignItems: 'center',
  },
  actionIcon: {
    fontSize: 32,
    marginBottom: SPACING.xs,
  },
  actionText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    textAlign: 'center',
  },
});
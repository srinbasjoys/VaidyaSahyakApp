import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function DoctorApprovalsScreen() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [doctors, setDoctors] = useState<any[]>([]);
  const [processing, setProcessing] = useState<string | null>(null);

  useEffect(() => {
    loadPendingDoctors();
  }, []);

  const loadPendingDoctors = async () => {
    try {
      setLoading(true);
      const response = await api.getPendingDoctors();
      setDoctors(response.doctors || []);
    } catch (error) {
      console.error('Error loading pending doctors:', error);
      setDoctors([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleApprove = async (doctorId: string, doctorName: string) => {
    Alert.alert(
      'Approve Doctor',
      `Are you sure you want to approve Dr. ${doctorName}?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Approve',
          onPress: async () => {
            try {
              setProcessing(doctorId);
              await api.approveDoctor(doctorId, true);
              Alert.alert('Success', 'Doctor approved successfully');
              loadPendingDoctors();
            } catch (error) {
              Alert.alert('Error', 'Failed to approve doctor');
            } finally {
              setProcessing(null);
            }
          },
        },
      ]
    );
  };

  const handleReject = async (doctorId: string, doctorName: string) => {
    Alert.prompt(
      'Reject Doctor',
      `Provide a reason for rejecting Dr. ${doctorName}:`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Reject',
          style: 'destructive',
          onPress: async (reason) => {
            try {
              setProcessing(doctorId);
              await api.approveDoctor(doctorId, false, reason);
              Alert.alert('Rejected', 'Doctor has been rejected');
              loadPendingDoctors();
            } catch (error) {
              Alert.alert('Error', 'Failed to reject doctor');
            } finally {
              setProcessing(null);
            }
          },
        },
      ],
      'plain-text'
    );
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadPendingDoctors();
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView 
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        <View style={styles.header}>
          <Text style={styles.title}>Doctor Approvals</Text>
          <Text style={styles.subtitle}>
            {doctors.length} doctor{doctors.length !== 1 ? 's' : ''} pending approval
          </Text>
        </View>

        {doctors.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyEmoji}>✅</Text>
            <Text style={styles.emptyText}>No pending approvals</Text>
            <Text style={styles.emptySubtext}>All doctors have been reviewed</Text>
          </View>
        ) : (
          doctors.map((doctor) => (
            <View key={doctor.id || doctor.user_id} style={styles.doctorCard}>
              <View style={styles.doctorHeader}>
                <View style={styles.doctorInfo}>
                  <Text style={styles.doctorName}>Dr. {doctor.name}</Text>
                  <Text style={styles.specialization}>{doctor.specialization}</Text>
                </View>
                <View style={styles.badge}>
                  <Text style={styles.badgeText}>Pending</Text>
                </View>
              </View>

              <View style={styles.doctorDetails}>
                <DetailRow label="Qualification" value={doctor.qualification} />
                <DetailRow label="Medical Council" value={doctor.medical_council_number} />
                <DetailRow label="Experience" value={`${doctor.experience_years} years`} />
                <DetailRow label="Languages" value={doctor.languages?.join(', ') || 'N/A'} />
                {doctor.phone && <DetailRow label="Phone" value={doctor.phone} />}
                {doctor.bio && <DetailRow label="Bio" value={doctor.bio} />}
              </View>

              <View style={styles.actions}>
                <Button
                  title="Approve"
                  onPress={() => handleApprove(doctor.user_id, doctor.name)}
                  loading={processing === doctor.user_id}
                  disabled={processing !== null}
                  size="sm"
                  style={styles.approveButton}
                />
                <Button
                  title="Reject"
                  onPress={() => handleReject(doctor.user_id, doctor.name)}
                  variant="outline"
                  disabled={processing !== null}
                  size="sm"
                  style={styles.rejectButton}
                />
              </View>
            </View>
          ))
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const DetailRow = ({ label, value }: { label: string; value: string }) => (
  <View style={styles.detailRow}>
    <Text style={styles.detailLabel}>{label}:</Text>
    <Text style={styles.detailValue}>{value}</Text>
  </View>
);

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.backgroundDark,
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  header: {
    marginBottom: SPACING.lg,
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
  emptyState: {
    alignItems: 'center',
    paddingVertical: SPACING.xxl * 2,
  },
  emptyEmoji: {
    fontSize: 64,
    marginBottom: SPACING.lg,
  },
  emptyText: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  emptySubtext: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  doctorCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.md,
  },
  doctorHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: SPACING.md,
  },
  doctorInfo: {
    flex: 1,
  },
  doctorName: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  specialization: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
  },
  badge: {
    backgroundColor: COLORS.warningLight || '#FFF9E6',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.full,
  },
  badgeText: {
    fontSize: FONT_SIZE.xs,
    fontWeight: '600',
    color: COLORS.warning || '#FFB800',
  },
  doctorDetails: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.md,
  },
  detailRow: {
    flexDirection: 'row',
    paddingVertical: SPACING.xs,
  },
  detailLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    width: 120,
    fontWeight: '500',
  },
  detailValue: {
    flex: 1,
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
  },
  actions: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  approveButton: {
    flex: 1,
  },
  rejectButton: {
    flex: 1,
  },
});

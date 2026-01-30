import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  RefreshControl,
  Modal,
  TextInput,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function DoctorApprovalsScreen() {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [pendingDoctors, setPendingDoctors] = useState<any[]>([]);
  const [selectedDoctor, setSelectedDoctor] = useState<any>(null);
  const [showModal, setShowModal] = useState(false);
  const [rejectionReason, setRejectionReason] = useState('');
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    loadPendingDoctors();
  }, []);

  const loadPendingDoctors = async () => {
    try {
      setLoading(true);
      const response = await api.getPendingDoctors();
      setPendingDoctors(response.doctors || []);
    } catch (error) {
      console.error('Error loading pending doctors:', error);
      setPendingDoctors([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadPendingDoctors();
  };

  const handleApprove = async (doctor: any) => {
    Alert.alert(
      'Approve Doctor',
      `Are you sure you want to approve Dr. ${doctor.name}?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Approve',
          onPress: async () => {
            try {
              setActionLoading(true);
              await api.approveDoctor(doctor.user_id, true);
              Alert.alert('Success', 'Doctor approved successfully');
              loadPendingDoctors();
            } catch (error: any) {
              Alert.alert('Error', error.response?.data?.detail || 'Failed to approve doctor');
            } finally {
              setActionLoading(false);
            }
          },
        },
      ]
    );
  };

  const handleReject = (doctor: any) => {
    setSelectedDoctor(doctor);
    setRejectionReason('');
    setShowModal(true);
  };

  const submitRejection = async () => {
    if (!rejectionReason.trim()) {
      Alert.alert('Error', 'Please provide a rejection reason');
      return;
    }

    try {
      setActionLoading(true);
      await api.approveDoctor(selectedDoctor.user_id, false, rejectionReason);
      Alert.alert('Rejected', 'Doctor application has been rejected');
      setShowModal(false);
      setSelectedDoctor(null);
      setRejectionReason('');
      loadPendingDoctors();
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to reject doctor');
    } finally {
      setActionLoading(false);
    }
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
            {pendingDoctors.length} pending application{pendingDoctors.length !== 1 ? 's' : ''}
          </Text>
        </View>

        {pendingDoctors.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyEmoji}>✅</Text>
            <Text style={styles.emptyText}>No pending approvals</Text>
            <Text style={styles.emptySubtext}>
              All doctor applications have been processed
            </Text>
          </View>
        ) : (
          pendingDoctors.map((doctor) => (
            <View key={doctor.user_id} style={styles.doctorCard}>
              {/* Doctor Header */}
              <View style={styles.doctorHeader}>
                <View style={styles.avatarContainer}>
                  <Text style={styles.avatarText}>
                    {doctor.name?.charAt(0)?.toUpperCase() || 'D'}
                  </Text>
                </View>
                <View style={styles.doctorInfo}>
                  <Text style={styles.doctorName}>Dr. {doctor.name}</Text>
                  <Text style={styles.specialization}>{doctor.specialization}</Text>
                </View>
              </View>

              {/* Doctor Details */}
              <View style={styles.detailsSection}>
                <View style={styles.detailRow}>
                  <Text style={styles.detailLabel}>Qualification:</Text>
                  <Text style={styles.detailValue}>{doctor.qualification}</Text>
                </View>
                <View style={styles.detailRow}>
                  <Text style={styles.detailLabel}>Medical Council No:</Text>
                  <Text style={styles.detailValue}>{doctor.medical_council_number}</Text>
                </View>
                <View style={styles.detailRow}>
                  <Text style={styles.detailLabel}>Experience:</Text>
                  <Text style={styles.detailValue}>{doctor.experience_years} years</Text>
                </View>
                <View style={styles.detailRow}>
                  <Text style={styles.detailLabel}>Languages:</Text>
                  <Text style={styles.detailValue}>
                    {(doctor.languages || []).join(', ')}
                  </Text>
                </View>
                {doctor.bio && (
                  <View style={styles.bioSection}>
                    <Text style={styles.detailLabel}>Bio:</Text>
                    <Text style={styles.bioText}>{doctor.bio}</Text>
                  </View>
                )}
              </View>

              {/* Pricing Info */}
              <View style={styles.pricingSection}>
                <Text style={styles.pricingTitle}>Consultation Fees</Text>
                <View style={styles.pricingRow}>
                  <Text style={styles.pricingLabel}>Online:</Text>
                  <Text style={styles.pricingValue}>
                    ₹{doctor.pricing?.online_consultation_fee || 0}
                  </Text>
                </View>
                <View style={styles.pricingRow}>
                  <Text style={styles.pricingLabel}>Offline:</Text>
                  <Text style={styles.pricingValue}>
                    ₹{doctor.pricing?.offline_consultation_fee || 0}
                  </Text>
                </View>
              </View>

              {/* Action Buttons */}
              <View style={styles.actionButtons}>
                <Button
                  title="Approve"
                  onPress={() => handleApprove(doctor)}
                  style={styles.approveButton}
                  loading={actionLoading}
                />
                <Button
                  title="Reject"
                  onPress={() => handleReject(doctor)}
                  variant="outline"
                  style={styles.rejectButton}
                  disabled={actionLoading}
                />
              </View>
            </View>
          ))
        )}
      </ScrollView>

      {/* Rejection Modal */}
      <Modal
        visible={showModal}
        transparent
        animationType="slide"
        onRequestClose={() => setShowModal(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <Text style={styles.modalTitle}>Reject Doctor Application</Text>
            <Text style={styles.modalSubtitle}>
              Please provide a reason for rejection
            </Text>
            <TextInput
              style={styles.reasonInput}
              placeholder="Enter rejection reason..."
              placeholderTextColor={COLORS.gray400}
              value={rejectionReason}
              onChangeText={setRejectionReason}
              multiline
              numberOfLines={4}
              textAlignVertical="top"
            />
            <View style={styles.modalActions}>
              <Button
                title="Submit Rejection"
                onPress={submitRejection}
                loading={actionLoading}
                fullWidth
              />
              <Button
                title="Cancel"
                onPress={() => setShowModal(false)}
                variant="outline"
                fullWidth
                disabled={actionLoading}
              />
            </View>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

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
    textAlign: 'center',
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
    alignItems: 'center',
    marginBottom: SPACING.lg,
  },
  avatarContainer: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: COLORS.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: SPACING.md,
  },
  avatarText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: COLORS.white,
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
  detailsSection: {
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
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    flex: 1,
  },
  bioSection: {
    marginTop: SPACING.sm,
  },
  bioText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    marginTop: SPACING.xs,
    lineHeight: 20,
  },
  pricingSection: {
    backgroundColor: COLORS.primaryLight,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.lg,
  },
  pricingTitle: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.primary,
    marginBottom: SPACING.sm,
  },
  pricingRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: SPACING.xs,
  },
  pricingLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  pricingValue: {
    fontSize: FONT_SIZE.md,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  actionButtons: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  approveButton: {
    flex: 1,
  },
  rejectButton: {
    flex: 1,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.lg,
  },
  modalContent: {
    backgroundColor: COLORS.white,
    borderRadius: BORDER_RADIUS.lg,
    padding: SPACING.xl,
    width: '100%',
    maxWidth: 400,
  },
  modalTitle: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  modalSubtitle: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    marginBottom: SPACING.lg,
  },
  reasonInput: {
    backgroundColor: COLORS.gray50,
    borderRadius: BORDER_RADIUS.md,
    padding: SPACING.md,
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    minHeight: 120,
    marginBottom: SPACING.lg,
    borderWidth: 1,
    borderColor: COLORS.gray200,
  },
  modalActions: {
    gap: SPACING.md,
  },
});

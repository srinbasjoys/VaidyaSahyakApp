import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  Share,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

interface Prescription {
  id: string;
  doctor_name: string;
  doctor_specialization: string;
  consultation_date: string;
  diagnosis: string;
  medications: Array<{
    name: string;
    dosage: string;
    frequency: string;
    duration: string;
  }>;
  notes?: string;
  created_at: string;
}

export default function PrescriptionsScreen() {
  const router = useRouter();
  const [prescriptions, setPrescriptions] = useState<Prescription[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedPrescription, setSelectedPrescription] = useState<Prescription | null>(null);

  useEffect(() => {
    fetchPrescriptions();
  }, []);

  const fetchPrescriptions = async () => {
    try {
      setLoading(true);
      const response = await api.getPatientPrescriptions();
      setPrescriptions(response.prescriptions || []);
    } catch (error: any) {
      Alert.alert('Error', 'Failed to fetch prescriptions');
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPrescription = async (prescriptionId: string) => {
    try {
      Alert.alert('Download', 'Prescription download feature coming soon!');
      // In production: await api.getPrescriptionPDF(prescriptionId);
    } catch (error) {
      Alert.alert('Error', 'Failed to download prescription');
    }
  };

  const handleSharePrescription = async (prescription: Prescription) => {
    try {
      await Share.share({
        message: `Prescription from Dr. ${prescription.doctor_name}\nDate: ${new Date(prescription.consultation_date).toLocaleDateString()}\nDiagnosis: ${prescription.diagnosis}`,
      });
    } catch (error) {
      console.error('Error sharing:', error);
    }
  };

  const renderPrescriptionCard = ({ item }: { item: Prescription }) => (
    <TouchableOpacity
      style={styles.card}
      onPress={() => setSelectedPrescription(item)}
      activeOpacity={0.7}
    >
      <View style={styles.cardHeader}>
        <View style={styles.iconContainer}>
          <Text style={styles.icon}>📝</Text>
        </View>
        <View style={styles.cardHeaderInfo}>
          <Text style={styles.doctorName}>Dr. {item.doctor_name}</Text>
          <Text style={styles.specialization}>{item.doctor_specialization}</Text>
        </View>
        <Text style={styles.date}>
          {new Date(item.consultation_date).toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'short',
          })}
        </Text>
      </View>

      <View style={styles.cardBody}>
        <View style={styles.diagnosisContainer}>
          <Text style={styles.diagnosisLabel}>Diagnosis:</Text>
          <Text style={styles.diagnosisText}>{item.diagnosis}</Text>
        </View>

        <Text style={styles.medicationsLabel}>
          {item.medications.length} Medication{item.medications.length !== 1 ? 's' : ''} prescribed
        </Text>
      </View>

      <View style={styles.cardFooter}>
        <TouchableOpacity
          style={styles.actionButton}
          onPress={() => handleSharePrescription(item)}
        >
          <Text style={styles.actionButtonText}>🔗 Share</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.actionButton}
          onPress={() => handleDownloadPrescription(item.id)}
        >
          <Text style={styles.actionButtonText}>⬇️ Download</Text>
        </TouchableOpacity>
      </View>
    </TouchableOpacity>
  );

  const renderPrescriptionDetail = () => {
    if (!selectedPrescription) return null;

    return (
      <View style={styles.detailContainer}>
        <View style={styles.detailHeader}>
          <Text style={styles.detailTitle}>Prescription Details</Text>
          <TouchableOpacity onPress={() => setSelectedPrescription(null)}>
            <Text style={styles.closeButton}>✕</Text>
          </TouchableOpacity>
        </View>

        <ScrollView style={styles.detailContent}>
          {/* Doctor Info */}
          <View style={styles.detailSection}>
            <Text style={styles.detailSectionTitle}>Doctor Information</Text>
            <Text style={styles.detailText}>Dr. {selectedPrescription.doctor_name}</Text>
            <Text style={styles.detailSubtext}>{selectedPrescription.doctor_specialization}</Text>
          </View>

          {/* Diagnosis */}
          <View style={styles.detailSection}>
            <Text style={styles.detailSectionTitle}>Diagnosis</Text>
            <Text style={styles.detailText}>{selectedPrescription.diagnosis}</Text>
          </View>

          {/* Medications */}
          <View style={styles.detailSection}>
            <Text style={styles.detailSectionTitle}>Medications</Text>
            {selectedPrescription.medications.map((med, index) => (
              <View key={index} style={styles.medicationItem}>
                <Text style={styles.medicationName}>
                  {index + 1}. {med.name}
                </Text>
                <Text style={styles.medicationDetail}>Dosage: {med.dosage}</Text>
                <Text style={styles.medicationDetail}>Frequency: {med.frequency}</Text>
                <Text style={styles.medicationDetail}>Duration: {med.duration}</Text>
              </View>
            ))}
          </View>

          {/* Notes */}
          {selectedPrescription.notes && (
            <View style={styles.detailSection}>
              <Text style={styles.detailSectionTitle}>Additional Notes</Text>
              <Text style={styles.detailText}>{selectedPrescription.notes}</Text>
            </View>
          )}

          {/* Date */}
          <View style={styles.detailSection}>
            <Text style={styles.detailSectionTitle}>Prescription Date</Text>
            <Text style={styles.detailText}>
              {new Date(selectedPrescription.consultation_date).toLocaleDateString('en-IN', {
                dateStyle: 'full',
              })}
            </Text>
          </View>
        </ScrollView>

        {/* Actions */}
        <View style={styles.detailActions}>
          <TouchableOpacity
            style={[styles.detailActionButton, styles.downloadButton]}
            onPress={() => handleDownloadPrescription(selectedPrescription.id)}
          >
            <Text style={styles.detailActionButtonText}>⬇️ Download PDF</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      {loading ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={COLORS.primary} />
        </View>
      ) : prescriptions.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyIcon}>📝</Text>
          <Text style={styles.emptyText}>No prescriptions yet</Text>
          <Text style={styles.emptySubtext}>
            Your prescriptions will appear here after consultations
          </Text>
        </View>
      ) : (
        <FlatList
          data={prescriptions}
          renderItem={renderPrescriptionCard}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
        />
      )}

      {/* Detail Modal */}
      {selectedPrescription && (
        <View style={styles.modalOverlay}>
          {renderPrescriptionDetail()}
        </View>
      )}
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
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.xl,
  },
  emptyIcon: {
    fontSize: 64,
    marginBottom: SPACING.md,
  },
  emptyText: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  emptySubtext: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    textAlign: 'center',
  },
  listContent: {
    padding: SPACING.md,
  },
  card: {
    backgroundColor: COLORS.white,
    borderRadius: BORDER_RADIUS.lg,
    padding: SPACING.lg,
    marginBottom: SPACING.md,
    ...SHADOW.md,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.primary + '20',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: SPACING.md,
  },
  icon: {
    fontSize: 24,
  },
  cardHeaderInfo: {
    flex: 1,
  },
  doctorName: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  specialization: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.primary,
  },
  date: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    fontWeight: '500',
  },
  cardBody: {
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    paddingTop: SPACING.md,
    marginBottom: SPACING.md,
  },
  diagnosisContainer: {
    marginBottom: SPACING.sm,
  },
  diagnosisLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  diagnosisText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  medicationsLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.info,
    fontWeight: '500',
  },
  cardFooter: {
    flexDirection: 'row',
    gap: SPACING.sm,
  },
  actionButton: {
    flex: 1,
    paddingVertical: SPACING.sm,
    paddingHorizontal: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.gray100,
    alignItems: 'center',
  },
  actionButtonText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  // Modal styles
  modalOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.lg,
  },
  detailContainer: {
    width: '100%',
    maxHeight: '90%',
    backgroundColor: COLORS.white,
    borderRadius: BORDER_RADIUS.lg,
    overflow: 'hidden',
  },
  detailHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: SPACING.lg,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray200,
  },
  detailTitle: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
  },
  closeButton: {
    fontSize: FONT_SIZE.xl,
    color: COLORS.textSecondary,
    fontWeight: 'bold',
  },
  detailContent: {
    padding: SPACING.lg,
  },
  detailSection: {
    marginBottom: SPACING.lg,
  },
  detailSectionTitle: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textSecondary,
    marginBottom: SPACING.sm,
  },
  detailText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    lineHeight: 22,
  },
  detailSubtext: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  medicationItem: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.sm,
  },
  medicationName: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  medicationDetail: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    marginBottom: 2,
  },
  detailActions: {
    padding: SPACING.lg,
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
  },
  detailActionButton: {
    paddingVertical: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    alignItems: 'center',
  },
  downloadButton: {
    backgroundColor: COLORS.primary,
  },
  detailActionButtonText: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.white,
  },
});
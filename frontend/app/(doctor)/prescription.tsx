import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Input } from '../../src/components/Button';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function PrescriptionScreen() {
  const router = useRouter();
  const { appointmentId } = useLocalSearchParams();
  const [loading, setLoading] = useState(false);
  const [diagnosis, setDiagnosis] = useState('');
  const [medicines, setMedicines] = useState<any[]>([
    { name: '', dosage: '', frequency: '', duration: '' },
  ]);
  const [labTests, setLabTests] = useState('');
  const [notes, setNotes] = useState('');

  const addMedicine = () => {
    setMedicines([...medicines, { name: '', dosage: '', frequency: '', duration: '' }]);
  };

  const removeMedicine = (index: number) => {
    setMedicines(medicines.filter((_, i) => i !== index));
  };

  const handleSubmit = async () => {
    if (!diagnosis.trim()) {
      Alert.alert('Validation Error', 'Please enter diagnosis');
      return;
    }

    const validMedicines = medicines.filter(m => m.name.trim());
    if (validMedicines.length === 0) {
      Alert.alert('Validation Error', 'Please add at least one medicine');
      return;
    }

    try {
      setLoading(true);
      const prescriptionData = {
        appointment_id: appointmentId,
        diagnosis: diagnosis.trim(),
        medicines: validMedicines,
        lab_tests: labTests.split(',').map(t => t.trim()).filter(Boolean),
        notes: notes.trim(),
      };

      await api.createPrescription(prescriptionData);
      
      Alert.alert(
        'Success!',
        'Prescription created successfully',
        [
          {
            text: 'OK',
            onPress: () => router.replace('/(doctor)/dashboard'),
          },
        ]
      );
    } catch (error) {
      console.error('Error creating prescription:', error);
      Alert.alert('Error', 'Failed to create prescription');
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
        <ScrollView contentContainerStyle={styles.scrollContent}>
          <View style={styles.header}>
            <Text style={styles.title}>Create Prescription</Text>
          </View>

          {/* Diagnosis */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Diagnosis *</Text>
            <Input
              placeholder="Enter diagnosis"
              value={diagnosis}
              onChangeText={setDiagnosis}
              multiline
              numberOfLines={2}
            />
          </View>

          {/* Medicines */}
          <View style={styles.section}>
            <View style={styles.sectionHeader}>
              <Text style={styles.sectionTitle}>Medicines *</Text>
              <TouchableOpacity onPress={addMedicine}>
                <Text style={styles.addButton}>+ Add</Text>
              </TouchableOpacity>
            </View>
            {medicines.map((medicine, index) => (
              <View key={index} style={styles.medicineCard}>
                <View style={styles.medicineHeader}>
                  <Text style={styles.medicineNumber}>Medicine {index + 1}</Text>
                  {medicines.length > 1 && (
                    <TouchableOpacity onPress={() => removeMedicine(index)}>
                      <Text style={styles.removeButton}>✕</Text>
                    </TouchableOpacity>
                  )}
                </View>
                <Input
                  placeholder="Medicine name"
                  value={medicine.name}
                  onChangeText={(text) => {
                    const updated = [...medicines];
                    updated[index].name = text;
                    setMedicines(updated);
                  }}
                />
                <View style={styles.medicineRow}>
                  <Input
                    placeholder="Dosage"
                    value={medicine.dosage}
                    onChangeText={(text) => {
                      const updated = [...medicines];
                      updated[index].dosage = text;
                      setMedicines(updated);
                    }}
                    style={styles.halfInput}
                  />
                  <Input
                    placeholder="Frequency"
                    value={medicine.frequency}
                    onChangeText={(text) => {
                      const updated = [...medicines];
                      updated[index].frequency = text;
                      setMedicines(updated);
                    }}
                    style={styles.halfInput}
                  />
                </View>
                <Input
                  placeholder="Duration (e.g., 7 days)"
                  value={medicine.duration}
                  onChangeText={(text) => {
                    const updated = [...medicines];
                    updated[index].duration = text;
                    setMedicines(updated);
                  }}
                />
              </View>
            ))}
          </View>

          {/* Lab Tests */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Lab Tests (Optional)</Text>
            <Input
              placeholder="Enter lab tests (comma separated)"
              value={labTests}
              onChangeText={setLabTests}
              multiline
            />
          </View>

          {/* Notes */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Additional Notes</Text>
            <Input
              placeholder="Any additional instructions for the patient"
              value={notes}
              onChangeText={setNotes}
              multiline
              numberOfLines={3}
            />
          </View>

          <Button
            title="Create Prescription"
            onPress={handleSubmit}
            loading={loading}
            fullWidth
            size="lg"
          />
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
    marginBottom: SPACING.lg,
  },
  title: {
    fontSize: FONT_SIZE.xxxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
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
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  addButton: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    fontWeight: '600',
  },
  medicineCard: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.md,
  },
  medicineHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.sm,
  },
  medicineNumber: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  removeButton: {
    fontSize: FONT_SIZE.lg,
    color: COLORS.error,
    fontWeight: 'bold',
  },
  medicineRow: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  halfInput: {
    flex: 1,
  },
});

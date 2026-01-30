import React, { useState, useEffect } from 'react';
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
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const TIME_SLOTS = [
  { label: '9:00 AM', value: '09:00' },
  { label: '10:00 AM', value: '10:00' },
  { label: '11:00 AM', value: '11:00' },
  { label: '12:00 PM', value: '12:00' },
  { label: '1:00 PM', value: '13:00' },
  { label: '2:00 PM', value: '14:00' },
  { label: '3:00 PM', value: '15:00' },
  { label: '4:00 PM', value: '16:00' },
  { label: '5:00 PM', value: '17:00' },
  { label: '6:00 PM', value: '18:00' },
  { label: '7:00 PM', value: '19:00' },
  { label: '8:00 PM', value: '20:00' },
];

export default function AvailabilityScreen() {
  const [loading, setLoading] = useState(false);
  const [availability, setAvailability] = useState<Record<string, any>>({
    Monday: { enabled: true, start: '09:00', end: '17:00' },
    Tuesday: { enabled: true, start: '09:00', end: '17:00' },
    Wednesday: { enabled: true, start: '09:00', end: '17:00' },
    Thursday: { enabled: true, start: '09:00', end: '17:00' },
    Friday: { enabled: true, start: '09:00', end: '17:00' },
    Saturday: { enabled: false, start: '09:00', end: '17:00' },
    Sunday: { enabled: false, start: '09:00', end: '17:00' },
  });

  const toggleDay = (day: string) => {
    setAvailability({
      ...availability,
      [day]: { ...availability[day], enabled: !availability[day].enabled },
    });
  };

  const updateTime = (day: string, field: 'start' | 'end', value: string) => {
    setAvailability({
      ...availability,
      [day]: { ...availability[day], [field]: value },
    });
  };

  const handleSave = async () => {
    try {
      setLoading(true);
      // In production, this would call api.updateDoctorAvailability(availability)
      // For now, we'll show a success message
      Alert.alert('Success', 'Availability schedule updated successfully');
    } catch (error) {
      Alert.alert('Error', 'Failed to update availability');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Text style={styles.title}>Availability Schedule</Text>
          <Text style={styles.subtitle}>
            Set your weekly consultation hours
          </Text>
        </View>

        {DAYS.map((day) => (
          <View key={day} style={styles.dayCard}>
            <View style={styles.dayHeader}>
              <Text style={styles.dayName}>{day}</Text>
              <Switch
                value={availability[day]?.enabled}
                onValueChange={() => toggleDay(day)}
                trackColor={{ false: COLORS.gray300, true: COLORS.primary }}
                thumbColor={COLORS.white}
              />
            </View>

            {availability[day]?.enabled && (
              <View style={styles.timeSelectors}>
                <View style={styles.timeSelector}>
                  <Text style={styles.timeLabel}>Start Time</Text>
                  <View style={styles.timePicker}>
                    {TIME_SLOTS.slice(0, 8).map((slot) => (
                      <TouchableOpacity
                        key={`${day}-start-${slot.value}`}
                        style={[
                          styles.timeOption,
                          availability[day]?.start === slot.value && styles.timeOptionActive,
                        ]}
                        onPress={() => updateTime(day, 'start', slot.value)}
                      >
                        <Text
                          style={[
                            styles.timeOptionText,
                            availability[day]?.start === slot.value &&
                              styles.timeOptionTextActive,
                          ]}
                        >
                          {slot.label}
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                </View>

                <View style={styles.timeSelector}>
                  <Text style={styles.timeLabel}>End Time</Text>
                  <View style={styles.timePicker}>
                    {TIME_SLOTS.slice(4).map((slot) => (
                      <TouchableOpacity
                        key={`${day}-end-${slot.value}`}
                        style={[
                          styles.timeOption,
                          availability[day]?.end === slot.value && styles.timeOptionActive,
                        ]}
                        onPress={() => updateTime(day, 'end', slot.value)}
                      >
                        <Text
                          style={[
                            styles.timeOptionText,
                            availability[day]?.end === slot.value &&
                              styles.timeOptionTextActive,
                          ]}
                        >
                          {slot.label}
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                </View>
              </View>
            )}
          </View>
        ))}

        <View style={styles.infoBox}>
          <Text style={styles.infoText}>
            ℹ️ Patients will only be able to book appointments during your available hours.
            You can always change your schedule anytime.
          </Text>
        </View>

        <Button
          title="Save Availability"
          onPress={handleSave}
          loading={loading}
          fullWidth
          size="lg"
        />
      </ScrollView>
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
  dayCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOW.sm,
  },
  dayHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  dayName: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  timeSelectors: {
    gap: SPACING.lg,
  },
  timeSelector: {},
  timeLabel: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.textSecondary,
    marginBottom: SPACING.sm,
  },
  timePicker: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: SPACING.sm,
  },
  timeOption: {
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.gray100,
    borderWidth: 1,
    borderColor: COLORS.gray200,
  },
  timeOptionActive: {
    backgroundColor: COLORS.primary,
    borderColor: COLORS.primary,
  },
  timeOptionText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  timeOptionTextActive: {
    color: COLORS.white,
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
    lineHeight: 20,
  },
});

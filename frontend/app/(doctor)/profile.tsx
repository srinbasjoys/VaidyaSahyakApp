import React, { useEffect, useState } from 'react';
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
import { useRouter } from 'expo-router';
import { useAuthStore } from '../../src/store/authStore';
import { Input } from '../../src/components/Input';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function DoctorProfileScreen() {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [doctorProfile, setDoctorProfile] = useState<any>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    bio: '',
    languages: '',
    onlineConsultationFee: '',
    offlineConsultationFee: '',
    followUpFee: '',
  });

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      setLoading(true);
      const response = await api.getDoctorProfile();
      const doctor = response.doctor;
      setDoctorProfile(doctor);
      
      setFormData({
        name: doctor.name || '',
        bio: doctor.bio || '',
        languages: (doctor.languages || []).join(', '),
        onlineConsultationFee: doctor.pricing?.online_consultation_fee?.toString() || '0',
        offlineConsultationFee: doctor.pricing?.offline_consultation_fee?.toString() || '0',
        followUpFee: doctor.pricing?.follow_up_fee?.toString() || '0',
      });
    } catch (error: any) {
      console.error('Error loading profile:', error);
      if (error.response?.status === 404) {
        Alert.alert(
          'Profile Not Found',
          'Please complete your registration first.',
          [{ text: 'OK', onPress: () => router.replace('/(doctor)/registration') }]
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      setSaving(true);

      // Update profile
      await api.updateDoctorProfile({
        name: formData.name.trim(),
        bio: formData.bio.trim(),
        languages: formData.languages.split(',').map(l => l.trim()).filter(Boolean),
      });

      // Update pricing
      await api.updateDoctorPricing({
        online_consultation_fee: parseInt(formData.onlineConsultationFee) || 0,
        offline_consultation_fee: parseInt(formData.offlineConsultationFee) || 0,
        follow_up_fee: parseInt(formData.followUpFee) || 0,
      });

      Alert.alert('Success', 'Profile updated successfully');
      setIsEditing(false);
      loadProfile();
    } catch (error) {
      console.error('Error saving profile:', error);
      Alert.alert('Error', 'Failed to update profile');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Logout',
          style: 'destructive',
          onPress: logout,
        },
      ]
    );
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContent}>
          <Text style={styles.loadingText}>Loading profile...</Text>
        </View>
      </SafeAreaView>
    );
  }

  if (!doctorProfile) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContent}>
          <Text style={styles.emptyText}>Profile not found</Text>
          <Button
            title="Complete Registration"
            onPress={() => router.replace('/(doctor)/registration')}
          />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardView}
      >
        <ScrollView contentContainerStyle={styles.scrollContent}>
          {/* Profile Header */}
          <View style={styles.headerCard}>
            <View style={styles.avatarContainer}>
              <Text style={styles.avatarText}>
                {doctorProfile.name?.charAt(0)?.toUpperCase() || 'D'}
              </Text>
            </View>
            <Text style={styles.doctorName}>Dr. {doctorProfile.name}</Text>
            <Text style={styles.specialization}>{doctorProfile.specialization}</Text>
            <View style={styles.statusBadge}>
              <Text style={styles.statusText}>
                {doctorProfile.is_approved ? '✅ Approved' : '⏳ Pending Approval'}
              </Text>
            </View>
          </View>

          {/* Stats Cards */}
          <View style={styles.statsContainer}>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>⭐ {doctorProfile.rating?.toFixed(1) || '0.0'}</Text>
              <Text style={styles.statLabel}>Rating</Text>
            </View>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{doctorProfile.total_consultations || 0}</Text>
              <Text style={styles.statLabel}>Consultations</Text>
            </View>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{doctorProfile.experience_years || 0}</Text>
              <Text style={styles.statLabel}>Years Exp.</Text>
            </View>
          </View>

          {/* Profile Information */}
          <View style={styles.section}>
            <View style={styles.sectionHeader}>
              <Text style={styles.sectionTitle}>Profile Information</Text>
              {!isEditing && (
                <TouchableOpacity onPress={() => setIsEditing(true)}>
                  <Text style={styles.editButton}>✏️ Edit</Text>
                </TouchableOpacity>
              )}
            </View>

            {isEditing ? (
              <>
                <Input
                  label="Full Name"
                  value={formData.name}
                  onChangeText={(text) => setFormData({ ...formData, name: text })}
                />
                <Input
                  label="Bio"
                  value={formData.bio}
                  onChangeText={(text) => setFormData({ ...formData, bio: text })}
                  multiline
                  numberOfLines={3}
                />
                <Input
                  label="Languages (comma separated)"
                  value={formData.languages}
                  onChangeText={(text) => setFormData({ ...formData, languages: text })}
                />
              </>
            ) : (
              <>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>Qualification:</Text>
                  <Text style={styles.infoValue}>{doctorProfile.qualification}</Text>
                </View>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>Medical Council No:</Text>
                  <Text style={styles.infoValue}>{doctorProfile.medical_council_number}</Text>
                </View>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>Languages:</Text>
                  <Text style={styles.infoValue}>
                    {(doctorProfile.languages || []).join(', ')}
                  </Text>
                </View>
                {doctorProfile.bio && (
                  <View style={styles.infoRow}>
                    <Text style={styles.infoLabel}>Bio:</Text>
                    <Text style={styles.infoValue}>{doctorProfile.bio}</Text>
                  </View>
                )}
              </>
            )}
          </View>

          {/* Pricing Information */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Consultation Fees</Text>

            {isEditing ? (
              <>
                <Input
                  label="Online Consultation Fee (₹)"
                  keyboardType="numeric"
                  value={formData.onlineConsultationFee}
                  onChangeText={(text) =>
                    setFormData({ ...formData, onlineConsultationFee: text.replace(/[^0-9]/g, '') })
                  }
                />
                <Input
                  label="Offline Consultation Fee (₹)"
                  keyboardType="numeric"
                  value={formData.offlineConsultationFee}
                  onChangeText={(text) =>
                    setFormData({ ...formData, offlineConsultationFee: text.replace(/[^0-9]/g, '') })
                  }
                />
                <Input
                  label="Follow-up Fee (₹)"
                  keyboardType="numeric"
                  value={formData.followUpFee}
                  onChangeText={(text) =>
                    setFormData({ ...formData, followUpFee: text.replace(/[^0-9]/g, '') })
                  }
                />
              </>
            ) : (
              <>
                <View style={styles.priceCard}>
                  <Text style={styles.priceLabel}>🎥 Online Consultation</Text>
                  <Text style={styles.priceValue}>
                    ₹{doctorProfile.pricing?.online_consultation_fee || 0}
                  </Text>
                </View>
                <View style={styles.priceCard}>
                  <Text style={styles.priceLabel}>🏥 Offline Consultation</Text>
                  <Text style={styles.priceValue}>
                    ₹{doctorProfile.pricing?.offline_consultation_fee || 0}
                  </Text>
                </View>
                <View style={styles.priceCard}>
                  <Text style={styles.priceLabel}>🔄 Follow-up</Text>
                  <Text style={styles.priceValue}>
                    ₹{doctorProfile.pricing?.follow_up_fee || 0}
                  </Text>
                </View>
              </>
            )}
          </View>

          {/* Action Buttons */}
          {isEditing ? (
            <View style={styles.buttonContainer}>
              <Button
                title="Save Changes"
                onPress={handleSave}
                loading={saving}
                fullWidth
              />
              <Button
                title="Cancel"
                onPress={() => {
                  setIsEditing(false);
                  loadProfile();
                }}
                variant="outline"
                fullWidth
              />
            </View>
          ) : (
            <Button
              title="Logout"
              onPress={handleLogout}
              variant="outline"
              fullWidth
            />
          )}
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
  centerContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.lg,
  },
  keyboardView: {
    flex: 1,
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  loadingText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  emptyText: {
    fontSize: FONT_SIZE.lg,
    color: COLORS.textPrimary,
    marginBottom: SPACING.lg,
  },
  headerCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.xl,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    alignItems: 'center',
    ...SHADOW.md,
  },
  avatarContainer: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: COLORS.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  avatarText: {
    fontSize: 32,
    fontWeight: 'bold',
    color: COLORS.white,
  },
  doctorName: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  specialization: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    marginBottom: SPACING.md,
  },
  statusBadge: {
    backgroundColor: COLORS.gray100,
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.full,
  },
  statusText: {
    fontSize: FONT_SIZE.sm,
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
    fontSize: FONT_SIZE.xl,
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
  editButton: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    fontWeight: '600',
  },
  infoRow: {
    paddingVertical: SPACING.sm,
  },
  infoLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  infoValue: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  priceCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray100,
  },
  priceLabel: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
  },
  priceValue: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  buttonContainer: {
    gap: SPACING.md,
  },
});

import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../constants/theme';

interface DoctorCardProps {
  doctor: {
    id: string;
    name: string;
    specialization: string;
    experience_years: number;
    languages: string[];
    rating: number;
    total_consultations: number;
    is_online: boolean;
    pricing?: {
      online_consultation_fee: number;
    };
  };
  onPress: () => void;
}

export const DoctorCard: React.FC<DoctorCardProps> = ({ doctor, onPress }) => {
  return (
    <TouchableOpacity
      style={styles.card}
      onPress={onPress}
      activeOpacity={0.7}
    >
      <View style={styles.header}>
        <View style={styles.avatarContainer}>
          <Text style={styles.avatar}>👨‍⚕️</Text>
          {doctor.is_online && <View style={styles.onlineBadge} />}
        </View>
        <View style={styles.info}>
          <Text style={styles.name}>{doctor.name}</Text>
          <Text style={styles.specialization}>{doctor.specialization}</Text>
          <View style={styles.details}>
            <Text style={styles.detailText}>⭐ {doctor.rating.toFixed(1)}</Text>
            <Text style={styles.separator}>•</Text>
            <Text style={styles.detailText}>{doctor.experience_years}+ yrs</Text>
            <Text style={styles.separator}>•</Text>
            <Text style={styles.detailText}>{doctor.total_consultations} consults</Text>
          </View>
        </View>
      </View>

      <View style={styles.footer}>
        <View style={styles.languages}>
          <Text style={styles.languagesText}>
            🗣 {doctor.languages.join(', ')}
          </Text>
        </View>
        <View style={styles.pricing}>
          <Text style={styles.price}>₹{doctor.pricing?.online_consultation_fee || 0}</Text>
          <Text style={styles.priceLabel}>per consult</Text>
        </View>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: COLORS.white,
    borderRadius: BORDER_RADIUS.lg,
    padding: SPACING.lg,
    marginBottom: SPACING.md,
    ...SHADOW.sm,
  },
  header: {
    flexDirection: 'row',
    marginBottom: SPACING.md,
  },
  avatarContainer: {
    position: 'relative',
    marginRight: SPACING.md,
  },
  avatar: {
    fontSize: 56,
  },
  onlineBadge: {
    position: 'absolute',
    bottom: 4,
    right: 4,
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: COLORS.success,
    borderWidth: 2,
    borderColor: COLORS.white,
  },
  info: {
    flex: 1,
    justifyContent: 'center',
  },
  name: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  specialization: {
    fontSize: FONT_SIZE.md,
    color: COLORS.primary,
    marginBottom: SPACING.xs,
  },
  details: {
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
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    paddingTop: SPACING.md,
  },
  languages: {
    flex: 1,
  },
  languagesText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  pricing: {
    alignItems: 'flex-end',
  },
  price: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  priceLabel: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
  },
});

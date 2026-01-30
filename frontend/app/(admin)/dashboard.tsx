import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, RefreshControl } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { useAuthStore } from '../../src/store/authStore';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function AdminDashboardScreen() {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      const response = await api.getAdminStats();
      setStats(response.stats);
    } catch (error) {
      console.error('Error loading stats:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadStats();
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView 
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        <View style={styles.welcomeCard}>
          <Text style={styles.greeting}>Admin Panel</Text>
          <Text style={styles.userName}>{user?.name || 'Admin'}</Text>
          <Text style={styles.subtitle}>VaidyaSahayak Management Dashboard</Text>
        </View>

        {/* Users Stats */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>👥 Users Overview</Text>
          <View style={styles.statsGrid}>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{stats?.users?.total_patients || 0}</Text>
              <Text style={styles.statLabel}>Total Patients</Text>
            </View>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{stats?.users?.total_doctors || 0}</Text>
              <Text style={styles.statLabel}>Active Doctors</Text>
            </View>
          </View>
          {stats?.users?.pending_doctors > 0 && (
            <TouchableOpacity 
              style={styles.alertCard}
              onPress={() => router.push('/(admin)/doctor-approvals')}
            >
              <Text style={styles.alertText}>
                ⚠️ {stats.users.pending_doctors} doctors pending approval
              </Text>
              <Text style={styles.alertAction}>›</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Consultations Stats */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>🏥 Consultations</Text>
          <View style={styles.statsGrid}>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{stats?.consultations?.total || 0}</Text>
              <Text style={styles.statLabel}>Total</Text>
            </View>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{stats?.consultations?.today || 0}</Text>
              <Text style={styles.statLabel}>Today</Text>
            </View>
          </View>
          <Button
            title="View All Consultations"
            onPress={() => router.push('/(admin)/consultations')}
            variant="outline"
            fullWidth
          />
        </View>

        {/* Revenue Stats */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>💰 Revenue</Text>
          <View style={styles.revenueCard}>
            <Text style={styles.revenueLabel}>Total Revenue</Text>
            <Text style={styles.revenueValue}>
              ₹{(stats?.payments?.total_revenue || 0).toLocaleString()}
            </Text>
          </View>
          <View style={styles.statsGrid}>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>{stats?.payments?.total_transactions || 0}</Text>
              <Text style={styles.statLabel}>Transactions</Text>
            </View>
            <View style={styles.statCard}>
              <Text style={styles.statValue}>
                ₹{Math.round(stats?.payments?.platform_commission || 0).toLocaleString()}
              </Text>
              <Text style={styles.statLabel}>Commission</Text>
            </View>
          </View>
          <Button
            title="View Payment Details"
            onPress={() => router.push('/(admin)/payments')}
            variant="outline"
            fullWidth
          />
        </View>

        {/* Emergency Alerts */}
        {stats?.emergencies?.unhandled > 0 && (
          <View style={[styles.section, styles.emergencySection]}>
            <Text style={styles.sectionTitle}>🚨 Emergency Alerts</Text>
            <TouchableOpacity 
              style={styles.emergencyCard}
              onPress={() => router.push('/(admin)/emergencies')}
            >
              <Text style={styles.emergencyText}>
                {stats.emergencies.unhandled} unhandled emergency alerts
              </Text>
              <Text style={styles.emergencyAction}>View ›</Text>
            </TouchableOpacity>
          </View>
        )}

        {/* Quick Actions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Quick Actions</Text>
          <View style={styles.quickActions}>
            <TouchableOpacity 
              style={styles.actionButton}
              onPress={() => router.push('/(admin)/doctor-approvals')}
            >
              <Text style={styles.actionIcon}>✅</Text>
              <Text style={styles.actionText}>Approve Doctors</Text>
            </TouchableOpacity>
            <TouchableOpacity 
              style={styles.actionButton}
              onPress={() => router.push('/(admin)/ledger')}
            >
              <Text style={styles.actionIcon}>📊</Text>
              <Text style={styles.actionText}>Audit Ledger</Text>
            </TouchableOpacity>
          </View>
        </View>

        <Button
          title="Logout"
          onPress={logout}
          variant="outline"
          fullWidth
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
  welcomeCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.xl,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.md,
  },
  greeting: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  userName: {
    fontSize: FONT_SIZE.xxxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  subtitle: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  section: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.sm,
  },
  emergencySection: {
    backgroundColor: COLORS.errorLight || '#FFF5F5',
    borderWidth: 2,
    borderColor: COLORS.error,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: SPACING.md,
    marginBottom: SPACING.md,
  },
  statCard: {
    flex: 1,
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    alignItems: 'center',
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
  alertCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: COLORS.warningLight || '#FFF9E6',
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.md,
    borderWidth: 1,
    borderColor: COLORS.warning || '#FFB800',
  },
  alertText: {
    flex: 1,
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  alertAction: {
    fontSize: 20,
    color: COLORS.primary,
  },
  revenueCard: {
    backgroundColor: COLORS.primary,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.md,
  },
  revenueLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.white,
    opacity: 0.9,
  },
  revenueValue: {
    fontSize: 36,
    fontWeight: 'bold',
    color: COLORS.white,
    marginTop: SPACING.xs,
  },
  emergencyCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: COLORS.white,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
  },
  emergencyText: {
    flex: 1,
    fontSize: FONT_SIZE.md,
    color: COLORS.error,
    fontWeight: '600',
  },
  emergencyAction: {
    fontSize: 18,
    color: COLORS.error,
    fontWeight: 'bold',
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
    fontWeight: '500',
  },
});

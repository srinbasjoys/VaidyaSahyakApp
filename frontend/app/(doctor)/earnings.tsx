import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

const PERIOD_FILTERS = ['today', 'week', 'month', 'all'];

export default function EarningsScreen() {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedPeriod, setSelectedPeriod] = useState('month');
  const [earnings, setEarnings] = useState({
    totalEarnings: 0,
    platformCommission: 0,
    netEarnings: 0,
    consultationsCount: 0,
    avgPerConsultation: 0,
    pendingPayout: 0,
  });
  const [recentPayouts, setRecentPayouts] = useState<any[]>([]);

  useEffect(() => {
    loadEarnings();
  }, [selectedPeriod]);

  const loadEarnings = async () => {
    try {
      setLoading(true);
      const response = await api.getDoctorEarnings();
      const data = response.earnings;
      
      setEarnings({
        totalEarnings: data.total_earnings || 0,
        platformCommission: data.platform_commission || 0,
        netEarnings: data.net_earnings || 0,
        consultationsCount: data.total_consultations || 0,
        avgPerConsultation: data.total_consultations > 0 
          ? Math.round((data.total_earnings || 0) / data.total_consultations)
          : 0,
        pendingPayout: data.pending_payout || 0,
      });
      
      setRecentPayouts(response.recent_payouts || []);
    } catch (error) {
      console.error('Error loading earnings:', error);
      setEarnings({
        totalEarnings: 0,
        platformCommission: 0,
        netEarnings: 0,
        consultationsCount: 0,
        avgPerConsultation: 0,
        pendingPayout: 0,
      });
      setRecentPayouts([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadEarnings();
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView 
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {/* Summary Cards */}
        <View style={styles.summaryCard}>
          <Text style={styles.summaryLabel}>Total Earnings</Text>
          <Text style={styles.summaryValue}>₹{earnings.totalEarnings.toLocaleString()}</Text>
        </View>

        <View style={styles.statsGrid}>
          <View style={styles.statCard}>
            <Text style={styles.statLabel}>Net Earnings</Text>
            <Text style={styles.statValue}>₹{earnings.netEarnings.toLocaleString()}</Text>
            <Text style={styles.statSubtext}>After 15% commission</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statLabel}>Consultations</Text>
            <Text style={styles.statValue}>{earnings.consultationsCount}</Text>
            <Text style={styles.statSubtext}>Completed</Text>
          </View>
        </View>

        <View style={styles.statCard}>
          <Text style={styles.statLabel}>Average per Consultation</Text>
          <Text style={styles.statValue}>₹{earnings.avgPerConsultation.toLocaleString()}</Text>
        </View>

        <View style={styles.statCard}>
          <Text style={styles.statLabel}>Pending Payout</Text>
          <Text style={styles.statValue}>₹{earnings.pendingPayout.toLocaleString()}</Text>
          <Text style={styles.statSubtext}>Will be settled soon</Text>
        </View>

        {/* Transaction History */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Recent Payouts</Text>
          {recentPayouts.length === 0 ? (
            <View style={styles.emptyState}>
              <Text style={styles.emptyText}>No payouts yet</Text>
            </View>
          ) : (
            recentPayouts.map((payout) => (
              <View key={payout.id} style={styles.transactionCard}>
                <View style={styles.transactionInfo}>
                  <Text style={styles.transactionTitle}>Payout</Text>
                  <Text style={styles.transactionDate}>
                    {new Date(payout.payout_date || payout.created_at).toLocaleDateString('en-IN')}
                  </Text>
                  <Text style={styles.transactionStatus}>
                    Status: {payout.status || 'pending'}
                  </Text>
                </View>
                <Text style={styles.transactionAmount}>
                  +₹{(payout.amount || 0).toLocaleString()}
                </Text>
              </View>
            ))
          )}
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
  filterContainer: {
    backgroundColor: COLORS.white,
    paddingVertical: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray200,
  },
  filterScrollContent: {
    paddingHorizontal: SPACING.lg,
    gap: SPACING.sm,
  },
  filterButton: {
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.sm,
    borderRadius: BORDER_RADIUS.full,
    backgroundColor: COLORS.gray100,
  },
  filterButtonActive: {
    backgroundColor: COLORS.primary,
  },
  filterButtonText: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.textSecondary,
  },
  filterButtonTextActive: {
    color: COLORS.white,
  },
  scrollContent: {
    padding: SPACING.lg,
  },
  summaryCard: {
    backgroundColor: COLORS.primary,
    padding: SPACING.xl,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.lg,
  },
  summaryLabel: {
    fontSize: FONT_SIZE.md,
    color: COLORS.white,
    opacity: 0.9,
  },
  summaryValue: {
    fontSize: 48,
    fontWeight: 'bold',
    color: COLORS.white,
    marginTop: SPACING.xs,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: SPACING.md,
    marginBottom: SPACING.lg,
  },
  statCard: {
    flex: 1,
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOW.sm,
  },
  statLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  statValue: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  statSubtext: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
  },
  section: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOW.sm,
  },
  sectionTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  emptyState: {
    alignItems: 'center',
    paddingVertical: SPACING.xl,
  },
  emptyText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  transactionCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray100,
  },
  transactionInfo: {
    flex: 1,
  },
  transactionTitle: {
    fontSize: FONT_SIZE.md,
    fontWeight: '500',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  transactionDate: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  transactionStatus: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
  },
  transactionAmount: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.success,
  },
});

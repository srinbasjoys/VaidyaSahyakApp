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

const FILTER_OPTIONS = ['all', 'unhandled', 'handled'];

export default function EmergencyLogsScreen() {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [emergencyLogs, setEmergencyLogs] = useState<any[]>([]);
  const [selectedFilter, setSelectedFilter] = useState('all');

  useEffect(() => {
    loadEmergencyLogs();
  }, [selectedFilter]);

  const loadEmergencyLogs = async () => {
    try {
      setLoading(true);
      const handledFilter = selectedFilter === 'all' ? undefined : selectedFilter === 'handled';
      const response = await api.getEmergencyLogs(handledFilter);
      setEmergencyLogs(response.logs || []);
    } catch (error) {
      console.error('Error loading emergency logs:', error);
      setEmergencyLogs([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadEmergencyLogs();
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <View style={styles.header}>
        <Text style={styles.title}>🚨 Emergency Logs</Text>
        <Text style={styles.subtitle}>AI-detected emergency cases requiring immediate attention</Text>
      </View>

      {/* Filters */}
      <View style={styles.filterContainer}>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.filterScrollContent}
        >
          {FILTER_OPTIONS.map((filter) => (
            <TouchableOpacity
              key={filter}
              style={[
                styles.filterButton,
                selectedFilter === filter && styles.filterButtonActive,
              ]}
              onPress={() => setSelectedFilter(filter)}
            >
              <Text
                style={[
                  styles.filterButtonText,
                  selectedFilter === filter && styles.filterButtonTextActive,
                ]}
              >
                {filter.charAt(0).toUpperCase() + filter.slice(1)}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      {/* Emergency Logs List */}
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {emergencyLogs.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyEmoji}>✅</Text>
            <Text style={styles.emptyText}>No emergency cases</Text>
            <Text style={styles.emptySubtext}>
              {selectedFilter === 'all'
                ? 'No emergency cases detected'
                : `No ${selectedFilter} emergency cases`}
            </Text>
          </View>
        ) : (
          emergencyLogs.map((log, index) => (
            <View key={log.id || index} style={styles.logCard}>
              <View style={styles.logHeader}>
                <View style={styles.emergencyBadge}>
                  <Text style={styles.emergencyIcon}>🚨</Text>
                  <Text style={styles.emergencyText}>EMERGENCY</Text>
                </View>
                <View
                  style={[
                    styles.statusBadge,
                    {
                      backgroundColor: log.handled
                        ? COLORS.success + '20'
                        : COLORS.error + '20',
                    },
                  ]}
                >
                  <Text
                    style={[
                      styles.statusText,
                      { color: log.handled ? COLORS.success : COLORS.error },
                    ]}
                  >
                    {log.handled ? 'HANDLED' : 'UNHANDLED'}
                  </Text>
                </View>
              </View>

              <View style={styles.logInfo}>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>👥 Patient:</Text>
                  <Text style={styles.infoValue}>{log.patient_name || 'N/A'}</Text>
                </View>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>📅 Detected:</Text>
                  <Text style={styles.infoValue}>{formatDate(log.created_at)}</Text>
                </View>
                {log.session_id && (
                  <View style={styles.infoRow}>
                    <Text style={styles.infoLabel}>🆔 Session ID:</Text>
                    <Text style={styles.infoValue}>{log.session_id.slice(0, 12)}...</Text>
                  </View>
                )}
              </View>

              {log.symptoms && (
                <View style={styles.symptomsSection}>
                  <Text style={styles.symptomsTitle}>Reported Symptoms:</Text>
                  <Text style={styles.symptomsText}>{log.symptoms}</Text>
                </View>
              )}

              {log.ai_recommendation && (
                <View style={styles.recommendationSection}>
                  <Text style={styles.recommendationTitle}>🤖 AI Recommendation:</Text>
                  <Text style={styles.recommendationText}>{log.ai_recommendation}</Text>
                </View>
              )}

              {log.handled_by && (
                <View style={styles.handledSection}>
                  <Text style={styles.handledText}>
                    ✅ Handled by: {log.handled_by} on {formatDate(log.handled_at)}
                  </Text>
                </View>
              )}
            </View>
          ))
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.backgroundDark,
  },
  header: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray200,
  },
  title: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  subtitle: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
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
    backgroundColor: COLORS.error,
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
  logCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.lg,
    ...SHADOW.md,
    borderLeftWidth: 4,
    borderLeftColor: COLORS.error,
  },
  logHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  emergencyBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.error + '15',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.full,
  },
  emergencyIcon: {
    fontSize: 16,
    marginRight: SPACING.xs,
  },
  emergencyText: {
    fontSize: FONT_SIZE.xs,
    fontWeight: 'bold',
    color: COLORS.error,
  },
  statusBadge: {
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.full,
  },
  statusText: {
    fontSize: FONT_SIZE.xs,
    fontWeight: '600',
  },
  logInfo: {
    gap: SPACING.sm,
    marginBottom: SPACING.md,
  },
  infoRow: {
    flexDirection: 'row',
  },
  infoLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    width: 100,
  },
  infoValue: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    fontWeight: '500',
    flex: 1,
  },
  symptomsSection: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.sm,
  },
  symptomsTitle: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  symptomsText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    lineHeight: 20,
  },
  recommendationSection: {
    backgroundColor: COLORS.warning + '15',
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.sm,
  },
  recommendationTitle: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.warning,
    marginBottom: SPACING.xs,
  },
  recommendationText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    lineHeight: 20,
  },
  handledSection: {
    backgroundColor: COLORS.success + '10',
    padding: SPACING.sm,
    borderRadius: BORDER_RADIUS.sm,
  },
  handledText: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.success,
    fontWeight: '500',
  },
});

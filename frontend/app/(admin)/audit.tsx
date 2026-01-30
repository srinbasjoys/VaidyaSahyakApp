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

const LEDGER_TYPES = ['patient', 'doctor'];

export default function AuditLedgerScreen() {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [ledgerEntries, setLedgerEntries] = useState<any[]>([]);
  const [selectedType, setSelectedType] = useState<'patient' | 'doctor'>('patient');

  useEffect(() => {
    loadLedgerEntries();
  }, [selectedType]);

  const loadLedgerEntries = async () => {
    try {
      setLoading(true);
      const response = await api.auditLedger(selectedType);
      setLedgerEntries(response.entries || []);
    } catch (error) {
      console.error('Error loading ledger entries:', error);
      setLedgerEntries([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadLedgerEntries();
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <View style={styles.header}>
        <Text style={styles.title}>📊 Audit Ledger</Text>
        <Text style={styles.subtitle}>Immutable transaction records</Text>
      </View>

      {/* Type Selector */}
      <View style={styles.typeSelector}>
        {LEDGER_TYPES.map((type) => (
          <TouchableOpacity
            key={type}
            style={[
              styles.typeButton,
              selectedType === type && styles.typeButtonActive,
            ]}
            onPress={() => setSelectedType(type as 'patient' | 'doctor')}
          >
            <Text
              style={[
                styles.typeButtonText,
                selectedType === type && styles.typeButtonTextActive,
              ]}
            >
              {type.charAt(0).toUpperCase() + type.slice(1)} Ledger
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* Ledger Entries */}
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {ledgerEntries.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyEmoji}>📄</Text>
            <Text style={styles.emptyText}>No ledger entries</Text>
            <Text style={styles.emptySubtext}>
              No {selectedType} ledger entries found
            </Text>
          </View>
        ) : (
          ledgerEntries.map((entry, index) => (
            <View key={entry.id || index} style={styles.entryCard}>
              <View style={styles.entryHeader}>
                <View style={styles.indexBadge}>
                  <Text style={styles.indexText}>#{index + 1}</Text>
                </View>
                <Text style={styles.entryDate}>{formatDate(entry.created_at)}</Text>
              </View>

              <View style={styles.entryInfo}>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>Transaction Type:</Text>
                  <Text style={styles.infoValue}>
                    {entry.transaction_type?.toUpperCase()}
                  </Text>
                </View>
                <View style={styles.infoRow}>
                  <Text style={styles.infoLabel}>Amount:</Text>
                  <Text style={[styles.infoValue, styles.amountText]}>
                    ₹{entry.amount}
                  </Text>
                </View>
                {entry.consultation_id && (
                  <View style={styles.infoRow}>
                    <Text style={styles.infoLabel}>Consultation ID:</Text>
                    <Text style={styles.infoValue}>
                      {entry.consultation_id.slice(0, 12)}...
                    </Text>
                  </View>
                )}
                {entry.payment_id && (
                  <View style={styles.infoRow}>
                    <Text style={styles.infoLabel}>Payment ID:</Text>
                    <Text style={styles.infoValue}>
                      {entry.payment_id.slice(0, 12)}...
                    </Text>
                  </View>
                )}
              </View>

              {entry.metadata && (
                <View style={styles.metadataSection}>
                  <Text style={styles.metadataTitle}>Metadata:</Text>
                  <Text style={styles.metadataText}>
                    {JSON.stringify(entry.metadata, null, 2)}
                  </Text>
                </View>
              )}

              <View style={styles.immutableBadge}>
                <Text style={styles.immutableIcon}>🔒</Text>
                <Text style={styles.immutableText}>Immutable Record</Text>
              </View>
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
  typeSelector: {
    flexDirection: 'row',
    backgroundColor: COLORS.white,
    padding: SPACING.md,
    gap: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray200,
  },
  typeButton: {
    flex: 1,
    paddingVertical: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.gray100,
    alignItems: 'center',
  },
  typeButtonActive: {
    backgroundColor: COLORS.primary,
  },
  typeButtonText: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textSecondary,
  },
  typeButtonTextActive: {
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
  entryCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOW.sm,
  },
  entryHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  indexBadge: {
    backgroundColor: COLORS.primary + '20',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.full,
  },
  indexText: {
    fontSize: FONT_SIZE.sm,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  entryDate: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  entryInfo: {
    gap: SPACING.sm,
    marginBottom: SPACING.md,
  },
  infoRow: {
    flexDirection: 'row',
  },
  infoLabel: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    width: 140,
  },
  infoValue: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textPrimary,
    fontWeight: '500',
    flex: 1,
  },
  amountText: {
    color: COLORS.success,
    fontWeight: 'bold',
  },
  metadataSection: {
    backgroundColor: COLORS.gray50,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginBottom: SPACING.md,
  },
  metadataTitle: {
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  metadataText: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
    fontFamily: 'monospace',
  },
  immutableBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.gray100,
    paddingVertical: SPACING.xs,
    borderRadius: BORDER_RADIUS.sm,
  },
  immutableIcon: {
    fontSize: 14,
    marginRight: SPACING.xs,
  },
  immutableText: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textSecondary,
    fontWeight: '600',
  },
});

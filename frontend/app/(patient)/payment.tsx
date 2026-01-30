import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

export default function PaymentScreen() {
  const router = useRouter();
  const params = useLocalSearchParams();
  const appointmentId = params.appointmentId as string;
  const amount = params.amount as string;

  const [loading, setLoading] = useState(false);
  const [paymentStatus, setPaymentStatus] = useState<'pending' | 'processing' | 'success' | 'failed'>('pending');

  const handlePayment = async () => {
    try {
      setLoading(true);
      setPaymentStatus('processing');

      // Create Razorpay order
      const orderResponse = await api.createPaymentOrder(appointmentId);
      
      // In a real mobile app, you would use Razorpay SDK here
      // For now, we'll simulate successful payment
      // Note: In production, integrate react-native-razorpay
      
      // Simulate payment delay
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Mock payment verification
      const paymentData = {
        appointment_id: appointmentId,
        razorpay_order_id: orderResponse.order_id,
        razorpay_payment_id: `pay_mock_${Date.now()}`,
        razorpay_signature: 'mock_signature',
      };

      await api.verifyPayment(paymentData);
      
      setPaymentStatus('success');
      
      Alert.alert(
        'Payment Successful! 🎉',
        'Your appointment has been confirmed. The doctor will contact you shortly.',
        [
          {
            text: 'View Appointments',
            onPress: () => router.replace('/(patient)/history'),
          },
          {
            text: 'Go to Home',
            onPress: () => router.replace('/(patient)/home'),
          },
        ]
      );
    } catch (error: any) {
      setPaymentStatus('failed');
      Alert.alert(
        'Payment Failed',
        error.response?.data?.detail || 'Something went wrong. Please try again.',
        [
          { text: 'Retry', onPress: () => setPaymentStatus('pending') },
          { text: 'Cancel', onPress: () => router.back() },
        ]
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Payment Info Card */}
        <View style={styles.card}>
          <Text style={styles.title}>Payment Summary</Text>
          
          <View style={styles.row}>
            <Text style={styles.label}>Consultation Fee</Text>
            <Text style={styles.value}>₹{amount}</Text>
          </View>
          
          <View style={styles.row}>
            <Text style={styles.label}>Platform Fee</Text>
            <Text style={styles.value}>₹0</Text>
          </View>
          
          <View style={styles.row}>
            <Text style={styles.label}>Taxes & Charges</Text>
            <Text style={styles.value}>₹0</Text>
          </View>
          
          <View style={[styles.row, styles.totalRow]}>
            <Text style={styles.totalLabel}>Total Amount</Text>
            <Text style={styles.totalValue}>₹{amount}</Text>
          </View>
        </View>

        {/* Payment Status */}
        {paymentStatus === 'processing' && (
          <View style={styles.statusCard}>
            <ActivityIndicator size="large" color={COLORS.primary} />
            <Text style={styles.statusText}>Processing Payment...</Text>
          </View>
        )}

        {paymentStatus === 'success' && (
          <View style={[styles.statusCard, styles.successCard]}>
            <Text style={styles.statusIcon}>✅</Text>
            <Text style={styles.statusText}>Payment Successful!</Text>
          </View>
        )}

        {paymentStatus === 'failed' && (
          <View style={[styles.statusCard, styles.errorCard]}>
            <Text style={styles.statusIcon}>❌</Text>
            <Text style={styles.statusText}>Payment Failed</Text>
          </View>
        )}

        {/* Payment Method Info */}
        <View style={styles.infoCard}>
          <Text style={styles.infoTitle}>💳 Payment Methods</Text>
          <Text style={styles.infoText}>• UPI (GPay, PhonePe, Paytm)</Text>
          <Text style={styles.infoText}>• Credit/Debit Cards</Text>
          <Text style={styles.infoText}>• Net Banking</Text>
          <Text style={styles.infoText}>• Wallets</Text>
        </View>

        {/* Security Info */}
        <View style={styles.securityBanner}>
          <Text style={styles.securityIcon}>🔒</Text>
          <Text style={styles.securityText}>
            Secure payment powered by Razorpay
          </Text>
        </View>
      </ScrollView>

      {/* Pay Button */}
      {paymentStatus === 'pending' && (
        <View style={styles.footer}>
          <Button
            title={`Pay ₹${amount}`}
            onPress={handlePayment}
            loading={loading}
            fullWidth
            size="lg"
          />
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
  scrollContent: {
    padding: SPACING.lg,
    paddingBottom: 100,
  },
  card: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOW.md,
  },
  title: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.lg,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: SPACING.md,
  },
  label: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
  },
  value: {
    fontSize: FONT_SIZE.md,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  totalRow: {
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    paddingTop: SPACING.md,
    marginTop: SPACING.sm,
    marginBottom: 0,
  },
  totalLabel: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
  },
  totalValue: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  statusCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.xl,
    borderRadius: BORDER_RADIUS.lg,
    alignItems: 'center',
    marginBottom: SPACING.md,
    ...SHADOW.sm,
  },
  successCard: {
    backgroundColor: COLORS.success + '10',
  },
  errorCard: {
    backgroundColor: COLORS.error + '10',
  },
  statusIcon: {
    fontSize: 48,
    marginBottom: SPACING.md,
  },
  statusText: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
  },
  infoCard: {
    backgroundColor: COLORS.white,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOW.sm,
  },
  infoTitle: {
    fontSize: FONT_SIZE.lg,
    fontWeight: '600',
    color: COLORS.textPrimary,
    marginBottom: SPACING.md,
  },
  infoText: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  securityBanner: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.gray100,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
  },
  securityIcon: {
    fontSize: 20,
    marginRight: SPACING.sm,
  },
  securityText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
    fontWeight: '500',
  },
  footer: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: COLORS.white,
    padding: SPACING.md,
    borderTopWidth: 1,
    borderTopColor: COLORS.gray200,
    ...SHADOW.lg,
  },
});
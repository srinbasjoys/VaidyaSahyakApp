import { Stack } from 'expo-router';
import React from 'react';
import { COLORS } from '../../src/constants/theme';

export default function AdminLayout() {
  return (
    <Stack
      screenOptions={{
        headerShown: true,
        headerStyle: {
          backgroundColor: COLORS.primary,
        },
        headerTintColor: COLORS.white,
      }}
    >
      <Stack.Screen
        name="dashboard"
        options={{
          title: 'Admin Dashboard',
        }}
      />
      <Stack.Screen
        name="doctor-approvals"
        options={{
          title: 'Doctor Approvals',
        }}
      />
      <Stack.Screen
        name="consultations"
        options={{
          title: 'All Consultations',
        }}
      />
      <Stack.Screen
        name="payments"
        options={{
          title: 'Payment Management',
        }}
      />
      <Stack.Screen
        name="ledger"
        options={{
          title: 'Audit Ledger',
        }}
      />
      <Stack.Screen
        name="emergencies"
        options={{
          title: 'Emergency Alerts',
        }}
      />
    </Stack>
  );
}
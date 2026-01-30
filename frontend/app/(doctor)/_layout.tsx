import React from 'react';
import { Tabs } from 'expo-router';
import { COLORS } from '../../src/constants/theme';

export default function DoctorLayout() {
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: COLORS.primary,
        tabBarInactiveTintColor: COLORS.gray400,
        headerShown: true,
        headerStyle: {
          backgroundColor: COLORS.primary,
        },
        headerTintColor: COLORS.white,
      }}
    >
      <Tabs.Screen
        name="dashboard"
        options={{
          title: 'Dashboard',
          tabBarIcon: () => '📊',
        }}
      />
      <Tabs.Screen
        name="appointments"
        options={{
          title: 'Appointments',
          tabBarIcon: () => '📅',
        }}
      />
      <Tabs.Screen
        name="earnings"
        options={{
          title: 'Earnings',
          tabBarIcon: () => '💰',
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: 'Profile',
          tabBarIcon: () => '👤',
        }}
      />
      {/* Hidden screens */}
      <Tabs.Screen
        name="registration"
        options={{
          href: null,
          title: 'Registration',
        }}
      />
      <Tabs.Screen
        name="consultation"
        options={{
          href: null,
          title: 'Consultation',
        }}
      />
      <Tabs.Screen
        name="prescription"
        options={{
          href: null,
          title: 'Create Prescription',
        }}
      />
    </Tabs>
  );
}
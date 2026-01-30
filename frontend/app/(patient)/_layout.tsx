import React from 'react';
import { Tabs } from 'expo-router';
import { COLORS } from '../../src/constants/theme';

export default function PatientLayout() {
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
        name="home"
        options={{
          title: 'Home',
          tabBarIcon: () => '🏠',
        }}
      />
      <Tabs.Screen
        name="chat"
        options={{
          title: 'AI Assistant',
          tabBarIcon: () => '🤖',
        }}
      />
      <Tabs.Screen
        name="doctors"
        options={{
          title: 'Doctors',
          tabBarIcon: () => '👨‍⚕️',
        }}
      />
      <Tabs.Screen
        name="history"
        options={{
          title: 'History',
          tabBarIcon: () => '📝',
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: 'Profile',
          tabBarIcon: () => '👤',
        }}
      />
      {/* Hidden screens - accessed via navigation only */}
      <Tabs.Screen
        name="booking"
        options={{
          href: null,
          title: 'Book Appointment',
        }}
      />
      <Tabs.Screen
        name="payment"
        options={{
          href: null,
          title: 'Payment',
        }}
      />
      <Tabs.Screen
        name="appointments"
        options={{
          href: null,
          title: 'Appointments',
        }}
      />
      <Tabs.Screen
        name="prescriptions"
        options={{
          href: null,
          title: 'Prescriptions',
        }}
      />
      <Tabs.Screen
        name="consultation"
        options={{
          href: null,
          title: 'Consultation',
        }}
      />
    </Tabs>
  );
}
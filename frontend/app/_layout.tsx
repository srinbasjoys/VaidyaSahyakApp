import React, { useEffect } from 'react';
import { Redirect, Slot } from 'expo-router';
import { useAuthStore } from '../src/store/authStore';
import { LoadingScreen } from '../src/components/LoadingScreen';

export default function RootLayout() {
  const { loadUser, isLoading, isAuthenticated, user } = useAuthStore();

  useEffect(() => {
    loadUser();
  }, []);

  if (isLoading) {
    return <LoadingScreen />;
  }

  if (!isAuthenticated) {
    return <Redirect href="/(auth)/login" />;
  }

  // Redirect based on user role
  if (user?.role === 'patient') {
    return <Redirect href="/(patient)/home" />;
  } else if (user?.role === 'doctor') {
    return <Redirect href="/(doctor)/dashboard" />;
  } else if (user?.role === 'admin') {
    return <Redirect href="/(admin)/dashboard" />;
  }

  return <Slot />;
}
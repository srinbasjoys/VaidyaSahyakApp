import React, { useEffect } from 'react';
import { useRouter } from 'expo-router';
import { useAuthStore } from '../src/store/authStore';
import { LoadingScreen } from '../src/components/LoadingScreen';

export default function Index() {
  const router = useRouter();
  const { loadUser, isLoading, isAuthenticated, user } = useAuthStore();

  useEffect(() => {
    loadUser();
  }, []);

  useEffect(() => {
    if (!isLoading) {
      if (!isAuthenticated) {
        router.replace('/(auth)/login');
      } else if (user?.role === 'patient') {
        router.replace('/(patient)/home');
      } else if (user?.role === 'doctor') {
        router.replace('/(doctor)/dashboard');
      } else if (user?.role === 'admin') {
        router.replace('/(admin)/dashboard');
      }
    }
  }, [isLoading, isAuthenticated, user]);

  return <LoadingScreen />;
}

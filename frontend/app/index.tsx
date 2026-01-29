import { Redirect } from 'expo-router';

export default function Index() {
  // The _layout.tsx handles all routing logic
  return <Redirect href="/(auth)/login" />;
}

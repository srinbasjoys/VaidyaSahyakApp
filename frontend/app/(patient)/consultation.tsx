import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  Dimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS } from '../../src/constants/theme';
import api from '../../src/services/api';

const { width, height } = Dimensions.get('window');

export default function ConsultationScreen() {
  const router = useRouter();
  const { appointmentId } = useLocalSearchParams<{ appointmentId: string }>();
  
  const [loading, setLoading] = useState(true);
  const [appointment, setAppointment] = useState<any>(null);
  const [callStatus, setCallStatus] = useState<'connecting' | 'connected' | 'ended'>('connecting');
  const [isMuted, setIsMuted] = useState(false);
  const [isVideoOff, setIsVideoOff] = useState(false);
  const [callDuration, setCallDuration] = useState(0);
  
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    fetchAppointmentAndStartConsultation();
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, []);

  useEffect(() => {
    if (callStatus === 'connected') {
      timerRef.current = setInterval(() => {
        setCallDuration((prev) => prev + 1);
      }, 1000);
    }
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [callStatus]);

  const fetchAppointmentAndStartConsultation = async () => {
    try {
      setLoading(true);
      // Fetch appointment details
      const appointmentData = await api.getAppointment(appointmentId);
      setAppointment(appointmentData);

      // Start consultation
      await api.startConsultation(appointmentId);
      
      // Simulate WebRTC connection
      // In production, integrate with WebRTC using react-native-webrtc
      setTimeout(() => {
        setCallStatus('connected');
        setLoading(false);
      }, 2000);
    } catch (error: any) {
      Alert.alert('Error', 'Failed to start consultation');
      router.back();
    }
  };

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const handleEndCall = () => {
    Alert.alert(
      'End Consultation',
      'Are you sure you want to end this consultation?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'End Call',
          style: 'destructive',
          onPress: async () => {
            try {
              setCallStatus('ended');
              // In production, close WebRTC connection here
              router.replace('/(patient)/history');
            } catch (error) {
              Alert.alert('Error', 'Failed to end consultation');
            }
          },
        },
      ]
    );
  };

  const toggleMute = () => {
    setIsMuted(!isMuted);
    // In production, mute/unmute audio track
  };

  const toggleVideo = () => {
    setIsVideoOff(!isVideoOff);
    // In production, disable/enable video track
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={COLORS.white} />
          <Text style={styles.loadingText}>Connecting to doctor...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      {/* Video Container */}
      <View style={styles.videoContainer}>
        {/* Remote Video (Doctor) */}
        <View style={styles.remoteVideo}>
          <View style={styles.placeholderVideo}>
            <Text style={styles.doctorAvatar}>👨‍⚕️</Text>
            <Text style={styles.doctorName}>
              {appointment?.doctor_name || 'Doctor'}
            </Text>
            {callStatus === 'connecting' && (
              <View style={styles.connectingBadge}>
                <ActivityIndicator size="small" color={COLORS.white} />
                <Text style={styles.connectingText}>Connecting...</Text>
              </View>
            )}
          </View>
        </View>

        {/* Local Video (Patient) - Small overlay */}
        <View style={styles.localVideo}>
          <View style={styles.placeholderLocalVideo}>
            {isVideoOff ? (
              <Text style={styles.videoOffText}>🚫</Text>
            ) : (
              <Text style={styles.localAvatar}>👤</Text>
            )}
          </View>
        </View>
      </View>

      {/* Call Info */}
      {callStatus === 'connected' && (
        <View style={styles.callInfo}>
          <Text style={styles.callDuration}>{formatDuration(callDuration)}</Text>
          <Text style={styles.callStatus}>• Connected</Text>
        </View>
      )}

      {/* Controls */}
      <View style={styles.controls}>
        <TouchableOpacity
          style={[styles.controlButton, isMuted && styles.controlButtonActive]}
          onPress={toggleMute}
        >
          <Text style={styles.controlIcon}>{isMuted ? '🔇' : '🎤'}</Text>
          <Text style={styles.controlLabel}>{isMuted ? 'Unmute' : 'Mute'}</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.controlButton, isVideoOff && styles.controlButtonActive]}
          onPress={toggleVideo}
        >
          <Text style={styles.controlIcon}>{isVideoOff ? '🚫' : '📹'}</Text>
          <Text style={styles.controlLabel}>{isVideoOff ? 'Video Off' : 'Video On'}</Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.endCallButton} onPress={handleEndCall}>
          <Text style={styles.endCallIcon}>☎️</Text>
          <Text style={styles.endCallText}>End Call</Text>
        </TouchableOpacity>
      </View>

      {/* Production Note */}
      <View style={styles.noteContainer}>
        <Text style={styles.noteText}>
          🚧 This is a demo video call interface. In production, this would use WebRTC with react-native-webrtc for real video streaming.
        </Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.textPrimary,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: SPACING.lg,
    fontSize: FONT_SIZE.lg,
    color: COLORS.white,
  },
  videoContainer: {
    flex: 1,
    position: 'relative',
  },
  remoteVideo: {
    width: width,
    height: height * 0.7,
    backgroundColor: COLORS.gray900,
  },
  placeholderVideo: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: COLORS.gray800,
  },
  doctorAvatar: {
    fontSize: 120,
    marginBottom: SPACING.lg,
  },
  doctorName: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.white,
  },
  connectingBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: SPACING.lg,
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.sm,
    backgroundColor: COLORS.warning + '40',
    borderRadius: BORDER_RADIUS.full,
  },
  connectingText: {
    marginLeft: SPACING.sm,
    fontSize: FONT_SIZE.sm,
    color: COLORS.white,
  },
  localVideo: {
    position: 'absolute',
    top: SPACING.xl,
    right: SPACING.xl,
    width: 120,
    height: 160,
    borderRadius: BORDER_RADIUS.lg,
    overflow: 'hidden',
    borderWidth: 2,
    borderColor: COLORS.white,
  },
  placeholderLocalVideo: {
    flex: 1,
    backgroundColor: COLORS.gray700,
    justifyContent: 'center',
    alignItems: 'center',
  },
  localAvatar: {
    fontSize: 48,
  },
  videoOffText: {
    fontSize: 32,
  },
  callInfo: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: SPACING.md,
  },
  callDuration: {
    fontSize: FONT_SIZE.xl,
    fontWeight: 'bold',
    color: COLORS.white,
    marginRight: SPACING.sm,
  },
  callStatus: {
    fontSize: FONT_SIZE.md,
    color: COLORS.success,
  },
  controls: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
    paddingHorizontal: SPACING.xl,
    paddingVertical: SPACING.lg,
  },
  controlButton: {
    alignItems: 'center',
    justifyContent: 'center',
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: COLORS.gray700,
  },
  controlButtonActive: {
    backgroundColor: COLORS.error,
  },
  controlIcon: {
    fontSize: 28,
  },
  controlLabel: {
    marginTop: SPACING.xs,
    fontSize: FONT_SIZE.xs,
    color: COLORS.white,
  },
  endCallButton: {
    alignItems: 'center',
    justifyContent: 'center',
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: COLORS.error,
  },
  endCallIcon: {
    fontSize: 28,
  },
  endCallText: {
    marginTop: SPACING.xs,
    fontSize: FONT_SIZE.xs,
    color: COLORS.white,
    fontWeight: '600',
  },
  noteContainer: {
    paddingHorizontal: SPACING.lg,
    paddingBottom: SPACING.md,
  },
  noteText: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.gray400,
    textAlign: 'center',
    fontStyle: 'italic',
  },
});
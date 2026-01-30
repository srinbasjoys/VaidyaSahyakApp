import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  Dimensions,
  TextInput,
  ScrollView,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Button } from '../../src/components/Button';
import { COLORS, SPACING, FONT_SIZE, BORDER_RADIUS, SHADOW } from '../../src/constants/theme';
import api from '../../src/services/api';

const { width, height } = Dimensions.get('window');

export default function DoctorVideoConsultationScreen() {
  const router = useRouter();
  const { appointmentId } = useLocalSearchParams<{ appointmentId: string }>();
  
  const [loading, setLoading] = useState(true);
  const [appointment, setAppointment] = useState<any>(null);
  const [callStatus, setCallStatus] = useState<'connecting' | 'connected' | 'ended'>('connecting');
  const [isMuted, setIsMuted] = useState(false);
  const [isVideoOff, setIsVideoOff] = useState(false);
  const [callDuration, setCallDuration] = useState(0);
  const [consultationNotes, setConsultationNotes] = useState('');
  const [showNotes, setShowNotes] = useState(false);
  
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
      const response = await api.getAppointment(appointmentId);
      setAppointment(response.appointment);

      // Start consultation
      await api.startConsultation(appointmentId);
      
      // Simulate WebRTC connection
      // In production, integrate with WebRTC using react-native-webrtc
      // This would initialize: RTCPeerConnection, getUserMedia, ICE candidates exchange
      setTimeout(() => {
        setCallStatus('connected');
        setLoading(false);
      }, 2000);
    } catch (error: any) {
      console.error('Error starting consultation:', error);
      Alert.alert('Error', 'Failed to start consultation');
      router.back();
    }
  };

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const toggleMute = () => {
    setIsMuted(!isMuted);
    // In production: localStream.getAudioTracks()[0].enabled = isMuted;
  };

  const toggleVideo = () => {
    setIsVideoOff(!isVideoOff);
    // In production: localStream.getVideoTracks()[0].enabled = isVideoOff;
  };

  const handleEndCall = () => {
    Alert.alert(
      'End Consultation',
      'Are you sure you want to end this consultation? Please add notes before ending.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'End & Add Notes',
          onPress: () => setShowNotes(true),
        },
      ]
    );
  };

  const handleSaveAndEnd = async () => {
    try {
      setCallStatus('ended');
      // Save consultation notes if provided
      if (consultationNotes.trim()) {
        // In a real app, you'd have a consultation ID from startConsultation response
        // await api.endConsultation(consultationId, consultationNotes);
      }
      // In production, close WebRTC connection here
      // peerConnection.close();
      router.push({
        pathname: '/(doctor)/prescription',
        params: { appointmentId },
      });
    } catch (error) {
      Alert.alert('Error', 'Failed to end consultation');
    }
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContent}>
          <ActivityIndicator size="large" color={COLORS.primary} />
          <Text style={styles.loadingText}>Connecting to video call...</Text>
        </View>
      </SafeAreaView>
    );
  }

  if (showNotes) {
    return (
      <SafeAreaView style={styles.container}>
        <ScrollView contentContainerStyle={styles.notesContainer}>
          <Text style={styles.notesTitle}>Consultation Notes</Text>
          <Text style={styles.notesSubtitle}>
            Add your observations and findings from the consultation
          </Text>
          
          <View style={styles.notesInputContainer}>
            <TextInput
              style={styles.notesInput}
              placeholder="Enter consultation notes, symptoms observed, examination findings, etc."
              placeholderTextColor={COLORS.gray400}
              value={consultationNotes}
              onChangeText={setConsultationNotes}
              multiline
              numberOfLines={10}
              textAlignVertical="top"
            />
          </View>

          <View style={styles.notesActions}>
            <Button
              title="Save & Create Prescription"
              onPress={handleSaveAndEnd}
              fullWidth
            />
            <Button
              title="Back to Call"
              onPress={() => setShowNotes(false)}
              variant="outline"
              fullWidth
            />
          </View>
        </ScrollView>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      {/* Video Views - In production, these would be RTCView components */}
      <View style={styles.videoContainer}>
        {/* Remote Video (Patient) */}
        <View style={styles.remoteVideo}>
          <View style={styles.videoPlaceholder}>
            <Text style={styles.videoPlaceholderText}>📹</Text>
            <Text style={styles.patientNameInVideo}>
              {appointment?.patient_name || 'Patient'}
            </Text>
          </View>
        </View>

        {/* Local Video (Doctor) */}
        <View style={styles.localVideo}>
          <View style={[styles.videoPlaceholder, styles.localVideoPlaceholder]}>
            <Text style={styles.localVideoText}>You</Text>
          </View>
        </View>

        {/* Call Status Overlay */}
        <View style={styles.statusOverlay}>
          <View style={styles.statusBadge}>
            <View style={styles.recordingDot} />
            <Text style={styles.statusText}>{formatDuration(callDuration)}</Text>
          </View>
        </View>
      </View>

      {/* Controls */}
      <View style={styles.controls}>
        {/* Patient Info */}
        <View style={styles.patientInfoCard}>
          <Text style={styles.patientNameText}>{appointment?.patient_name}</Text>
          <Text style={styles.appointmentTypeText}>
            {appointment?.type === 'online' ? '🎥 Online Consultation' : '🏥 Offline'}
          </Text>
        </View>

        {/* Action Buttons */}
        <View style={styles.actionButtons}>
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
            <Text style={styles.controlIcon}>{isVideoOff ? '📷' : '📹'}</Text>
            <Text style={styles.controlLabel}>{isVideoOff ? 'Turn On' : 'Turn Off'}</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.controlButton}
            onPress={() => setShowNotes(true)}
          >
            <Text style={styles.controlIcon}>📝</Text>
            <Text style={styles.controlLabel}>Notes</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.controlButton, styles.endCallButton]}
            onPress={handleEndCall}
          >
            <Text style={styles.controlIcon}>📞</Text>
            <Text style={styles.controlLabel}>End Call</Text>
          </TouchableOpacity>
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.black,
  },
  centerContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: SPACING.lg,
    fontSize: FONT_SIZE.md,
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
  localVideo: {
    position: 'absolute',
    top: SPACING.xl,
    right: SPACING.lg,
    width: 120,
    height: 160,
    borderRadius: BORDER_RADIUS.lg,
    overflow: 'hidden',
    borderWidth: 2,
    borderColor: COLORS.white,
  },
  videoPlaceholder: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: COLORS.gray800,
  },
  localVideoPlaceholder: {
    backgroundColor: COLORS.gray700,
  },
  videoPlaceholderText: {
    fontSize: 64,
    marginBottom: SPACING.md,
  },
  patientNameInVideo: {
    fontSize: FONT_SIZE.lg,
    color: COLORS.white,
    fontWeight: '600',
  },
  localVideoText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.white,
    fontWeight: '600',
  },
  statusOverlay: {
    position: 'absolute',
    top: SPACING.lg,
    left: SPACING.lg,
  },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(0, 0, 0, 0.6)',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
    borderRadius: BORDER_RADIUS.full,
  },
  recordingDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: COLORS.error,
    marginRight: SPACING.sm,
  },
  statusText: {
    color: COLORS.white,
    fontSize: FONT_SIZE.sm,
    fontWeight: '600',
  },
  controls: {
    backgroundColor: COLORS.white,
    paddingTop: SPACING.lg,
    paddingBottom: SPACING.xl,
    borderTopLeftRadius: BORDER_RADIUS.xl,
    borderTopRightRadius: BORDER_RADIUS.xl,
  },
  patientInfoCard: {
    paddingHorizontal: SPACING.lg,
    paddingBottom: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.gray200,
    marginBottom: SPACING.md,
  },
  patientNameText: {
    fontSize: FONT_SIZE.lg,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  appointmentTypeText: {
    fontSize: FONT_SIZE.sm,
    color: COLORS.textSecondary,
  },
  actionButtons: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    paddingHorizontal: SPACING.lg,
  },
  controlButton: {
    alignItems: 'center',
    justifyContent: 'center',
    width: 70,
    height: 70,
    borderRadius: 35,
    backgroundColor: COLORS.gray100,
  },
  controlButtonActive: {
    backgroundColor: COLORS.error + '20',
  },
  endCallButton: {
    backgroundColor: COLORS.error,
  },
  controlIcon: {
    fontSize: 28,
    marginBottom: SPACING.xs,
  },
  controlLabel: {
    fontSize: FONT_SIZE.xs,
    color: COLORS.textPrimary,
    fontWeight: '500',
  },
  notesContainer: {
    padding: SPACING.lg,
  },
  notesTitle: {
    fontSize: FONT_SIZE.xxl,
    fontWeight: 'bold',
    color: COLORS.textPrimary,
    marginBottom: SPACING.xs,
  },
  notesSubtitle: {
    fontSize: FONT_SIZE.md,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xl,
  },
  notesInputContainer: {
    backgroundColor: COLORS.white,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.xl,
    ...SHADOW.md,
  },
  notesInput: {
    padding: SPACING.lg,
    fontSize: FONT_SIZE.md,
    color: COLORS.textPrimary,
    minHeight: 200,
  },
  notesActions: {
    gap: SPACING.md,
  },
});

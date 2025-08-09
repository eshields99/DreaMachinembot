import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  ScrollView,
  Alert,
  StatusBar,
  ActivityIndicator,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useAuth } from '../contexts/AuthContext';

export default function LandingScreen({ navigation }) {
  const { user, isLoading: authLoading, loginWithTelegram } = useAuth();
  const [isLoggingIn, setIsLoggingIn] = useState(false);

  useEffect(() => {
    // Auto-navigate to dashboard if user is already logged in
    if (user && !authLoading) {
      navigation.navigate('Dashboard');
    }
  }, [user, authLoading, navigation]);

  const handleTelegramLogin = async () => {
    setIsLoggingIn(true);
    try {
      const success = await loginWithTelegram();
      if (success) {
        navigation.navigate('Dashboard');
      } else {
        Alert.alert(
          'Login Failed',
          'Please make sure you have the @dreamgenie_art_bot on Telegram and try again.',
          [{ text: 'OK' }]
        );
      }
    } catch (error) {
      console.error('Login error:', error);
      Alert.alert(
        'Error',
        'Something went wrong during login. Please try again.',
        [{ text: 'OK' }]
      );
    } finally {
      setIsLoggingIn(false);
    }
  };

  if (authLoading) {
    return (
      <SafeAreaView style={styles.container}>
        <LinearGradient colors={['#000000', '#1a1a1a']} style={styles.gradient}>
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#007AFF" />
            <Text style={styles.loadingText}>Loading...</Text>
          </View>
        </LinearGradient>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#000000" />
      <LinearGradient
        colors={['#000000', '#1a1a1a']}
        style={styles.gradient}
      >
        <ScrollView contentContainerStyle={styles.scrollContainer}>
          {/* Header */}
          <View style={styles.header}>
            <View style={styles.logoContainer}>
              <Text style={styles.logoEmoji}>🎨</Text>
              <Text style={styles.logoText}>Dream Machine</Text>
            </View>
          </View>

          {/* Hero Section */}
          <View style={styles.heroSection}>
            <Text style={styles.heroTitle}>
              Your AI Art Gallery{'\n'}
              <Text style={styles.heroTitleAccent}>Awaits</Text>
            </Text>
            <Text style={styles.heroSubtitle}>
              Connect with Telegram to see all your AI-generated masterpieces in one beautiful gallery.
            </Text>
            
            <TouchableOpacity
              style={styles.telegramButton}
              onPress={handleTelegramLogin}
              disabled={isLoggingIn}
            >
              <View style={styles.telegramButtonContent}>
                {isLoggingIn ? (
                  <ActivityIndicator size="small" color="#FFFFFF" />
                ) : (
                  <>
                    <Text style={styles.telegramIcon}>📱</Text>
                    <Text style={styles.telegramButtonText}>
                      Login with Telegram
                    </Text>
                  </>
                )}
              </View>
            </TouchableOpacity>
            
            <Text style={styles.infoText}>
              🤖 New to our bot? Search @dreamgenie_art_bot on Telegram
            </Text>
          </View>

          {/* Features Section */}
          <View style={styles.featuresSection}>
            <Text style={styles.featuresTitle}>What You'll Get</Text>
            <View style={styles.featuresGrid}>
              <View style={styles.featureItem}>
                <Text style={styles.featureEmoji}>🖼️</Text>
                <Text style={styles.featureTitle}>Your Complete Gallery</Text>
                <Text style={styles.featureDescription}>
                  See all your AI generations from Telegram in one beautiful iOS gallery
                </Text>
              </View>
              
              <View style={styles.featureItem}>
                <Text style={styles.featureEmoji}>💫</Text>
                <Text style={styles.featureTitle}>Manage Subscriptions</Text>
                <Text style={styles.featureDescription}>
                  Upgrade to unlimited generations and manage your account seamlessly
                </Text>
              </View>
              
              <View style={styles.featureItem}>
                <Text style={styles.featureEmoji}>🔄</Text>
                <Text style={styles.featureTitle}>Instant Sync</Text>
                <Text style={styles.featureDescription}>
                  New generations appear automatically - your bot and app work as one
                </Text>
              </View>
              
              <View style={styles.featureItem}>
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.featureIcon}
                >
                  <Text style={styles.featureEmoji}>🎨</Text>
                </LinearGradient>
                <Text style={styles.featureTitle}>AI Creates Magic</Text>
                <Text style={styles.featureDescription}>
                  Our advanced AI transforms your ideas into stunning artwork in seconds
                </Text>
              </View>
              
              <View style={styles.featureItem}>
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.featureIcon}
                >
                  <Text style={styles.featureEmoji}>📱</Text>
                </LinearGradient>
                <Text style={styles.featureTitle}>Save & Share</Text>
                <Text style={styles.featureDescription}>
                  Download your creations and share them with the world
                </Text>
              </View>
            </View>
          </View>
        </ScrollView>
      </LinearGradient>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000000',
  },
  gradient: {
    flex: 1,
  },
  scrollContainer: {
    flexGrow: 1,
    paddingBottom: 40,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 20,
    paddingBottom: 20,
  },
  logoContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  logoGradient: {
    width: 40,
    height: 40,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  logoEmoji: {
    fontSize: 28,
    marginRight: 12,
  },
  logoText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: 'white',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: 'white',
    fontSize: 16,
    marginTop: 16,
  },
  signInButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#1f1f1f',
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#374151',
  },
  signInButtonText: {
    color: 'white',
    fontSize: 14,
    fontWeight: '500',
  },
  heroSection: {
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 60,
    paddingBottom: 80,
  },
  heroTitle: {
    fontSize: 42,
    fontWeight: 'bold',
    color: 'white',
    textAlign: 'center',
    marginBottom: 24,
    lineHeight: 50,
  },
  heroTitleAccent: {
    color: '#007AFF',
  },
  heroSubtitle: {
    fontSize: 18,
    color: '#9CA3AF',
    textAlign: 'center',
    lineHeight: 26,
    paddingHorizontal: 20,
    marginBottom: 40,
  },
  telegramButton: {
    backgroundColor: '#007AFF',
    borderRadius: 16,
    paddingVertical: 16,
    paddingHorizontal: 32,
    marginBottom: 24,
    shadowColor: '#007AFF',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  telegramButtonContent: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
  },
  telegramIcon: {
    fontSize: 20,
    marginRight: 12,
  },
  telegramButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: '600',
  },
  infoText: {
    fontSize: 16,
    color: '#6B7280',
    textAlign: 'center',
    lineHeight: 22,
    lineHeight: 56,
  },
  gradientText: {
    borderRadius: 4,
  },
  heroTitleGradient: {
    fontSize: 48,
    fontWeight: 'bold',
    color: 'white',
  },
  heroSubtitle: {
    fontSize: 18,
    color: '#9ca3af',
    textAlign: 'center',
    lineHeight: 28,
    marginBottom: 32,
    paddingHorizontal: 20,
  },
  getStartedButton: {
    width: '80%',
    marginBottom: 16,
  },
  buttonGradient: {
    paddingHorizontal: 32,
    paddingVertical: 16,
    borderRadius: 16,
    alignItems: 'center',
  },
  getStartedButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: '600',
  },
  freeText: {
    fontSize: 14,
    color: '#9ca3af',
    textAlign: 'center',
  },
  featuresSection: {
    paddingHorizontal: 20,
    paddingTop: 40,
  },
  featuresTitle: {
    fontSize: 32,
    fontWeight: 'bold',
    color: 'white',
    textAlign: 'center',
    marginBottom: 48,
  },
  featuresGrid: {
    gap: 32,
  },
  featureItem: {
    alignItems: 'center',
    paddingHorizontal: 20,
  },
  featureIcon: {
    width: 64,
    height: 64,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  featureEmoji: {
    fontSize: 28,
    color: 'white',
  },
  featureTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: 'white',
    marginBottom: 8,
    textAlign: 'center',
  },
  featureDescription: {
    fontSize: 16,
    color: '#9ca3af',
    textAlign: 'center',
    lineHeight: 24,
  },
});
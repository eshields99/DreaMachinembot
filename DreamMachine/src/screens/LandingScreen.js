import React, { useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  ScrollView,
  Alert,
  StatusBar,
  Linking,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import ApiService from '../services/api';

export default function LandingScreen({ navigation }) {
  const [isLoading, setIsLoading] = useState(false);

  const handleGetStarted = async () => {
    setIsLoading(true);
    try {
      // Check if user is already authenticated
      const user = await ApiService.getCurrentUser();
      if (user) {
        navigation.navigate('Dashboard');
        setIsLoading(false);
        return;
      }
      
      // Redirect to web authentication
      const loginUrl = ApiService.getLoginUrl();
      await Linking.openURL(loginUrl);
      
      Alert.alert(
        'Authentication',
        'Please complete sign-in in your browser, then return to the app.',
        [
          {
            text: 'I\'ve signed in',
            onPress: async () => {
              try {
                const userData = await ApiService.getCurrentUser();
                if (userData) {
                  navigation.navigate('Dashboard');
                } else {
                  Alert.alert('Error', 'Please complete sign-in and try again.');
                }
              } catch (error) {
                Alert.alert('Error', 'Authentication failed. Please try again.');
              }
              setIsLoading(false);
            }
          },
          {
            text: 'Cancel',
            onPress: () => setIsLoading(false),
            style: 'cancel'
          }
        ]
      );
    } catch (error) {
      console.error('Authentication error:', error);
      Alert.alert('Error', 'Failed to start sign-in process. Please try again.');
      setIsLoading(false);
    }
  };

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
              <LinearGradient
                colors={['#6366f1', '#8b5cf6']}
                style={styles.logoGradient}
              >
                <Text style={styles.logoEmoji}>✨</Text>
              </LinearGradient>
              <Text style={styles.logoText}>Dream Machine</Text>
            </View>
            <TouchableOpacity
              style={styles.signInButton}
              onPress={handleGetStarted}
            >
              <Text style={styles.signInButtonText}>Sign In</Text>
            </TouchableOpacity>
          </View>

          {/* Hero Section */}
          <View style={styles.heroSection}>
            <Text style={styles.heroTitle}>
              Create Amazing{'\n'}
              <LinearGradient
                colors={['#6366f1', '#8b5cf6']}
                start={{ x: 0, y: 0 }}
                end={{ x: 1, y: 0 }}
                style={styles.gradientText}
              >
                <Text style={styles.heroTitleGradient}>AI Art</Text>
              </LinearGradient>
            </Text>
            <Text style={styles.heroSubtitle}>
              Transform your ideas into stunning artwork with the power of AI. 
              Get 5 free generations, then unlock unlimited creativity.
            </Text>
            
            <TouchableOpacity
              style={styles.getStartedButton}
              onPress={handleGetStarted}
              disabled={isLoading}
            >
              <LinearGradient
                colors={['#6366f1', '#8b5cf6']}
                style={styles.buttonGradient}
              >
                <Text style={styles.getStartedButtonText}>
                  {isLoading ? 'Loading...' : 'Get Started Free'}
                </Text>
              </LinearGradient>
            </TouchableOpacity>
            
            <Text style={styles.freeText}>
              5 free generations • No credit card required
            </Text>
          </View>

          {/* Features Section */}
          <View style={styles.featuresSection}>
            <Text style={styles.featuresTitle}>How It Works</Text>
            <View style={styles.featuresGrid}>
              <View style={styles.featureItem}>
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.featureIcon}
                >
                  <Text style={styles.featureEmoji}>💭</Text>
                </LinearGradient>
                <Text style={styles.featureTitle}>Describe Your Vision</Text>
                <Text style={styles.featureDescription}>
                  Simply describe what you want to create or upload an image to edit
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
    fontSize: 18,
    color: 'white',
  },
  logoText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: 'white',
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
    fontSize: 48,
    fontWeight: 'bold',
    color: 'white',
    textAlign: 'center',
    marginBottom: 24,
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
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
  Linking,
  RefreshControl,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import ApiService from '../services/api';

export default function DashboardScreen({ navigation }) {
  const [artworks, setArtworks] = useState([]);
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const isPro = user?.subscriptionStatus === 'active';
  const generationsUsed = user?.freeGenerationsUsed || 0;
  const generationsLeft = Math.max(0, 5 - generationsUsed);

  const loadUserData = async () => {
    try {
      const userData = await ApiService.getCurrentUser();
      setUser(userData);
    } catch (error) {
      console.error('Failed to load user:', error);
      // If user not authenticated, redirect to landing
      if (error.message.includes('401')) {
        navigation.navigate('Landing');
      }
    }
  };

  const loadArtworks = async () => {
    try {
      const artworkData = await ApiService.getUserArtworks();
      setArtworks(artworkData || []);
    } catch (error) {
      console.error('Failed to load artworks:', error);
      Alert.alert('Error', 'Failed to load your artworks. Please try again.');
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await Promise.all([loadUserData(), loadArtworks()]);
    setRefreshing(false);
  };

  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true);
      await Promise.all([loadUserData(), loadArtworks()]);
      setIsLoading(false);
    };
    
    loadData();
  }, []);

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Logout', 
          style: 'destructive', 
          onPress: async () => {
            try {
              // Open logout URL in browser to clear session
              await Linking.openURL(ApiService.getLogoutUrl());
              navigation.navigate('Landing');
            } catch (error) {
              console.error('Logout error:', error);
              navigation.navigate('Landing'); // Fallback
            }
          }
        }
      ]
    );
  };

  const handleOpenTelegramBot = () => {
    const telegramUrl = 'https://t.me/Dreamachinetestbot';
    Linking.openURL(telegramUrl).catch(() => {
      Alert.alert('Error', 'Could not open Telegram bot. Please try again.');
    });
  };

  const handleUpgrade = () => {
    Alert.alert('Coming Soon', 'Upgrade feature will be available soon!');
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#111111" />
      
      {/* Header */}
      <View style={styles.header}>
        <View style={styles.headerLeft}>
          <LinearGradient
            colors={['#6366f1', '#8b5cf6']}
            style={styles.logoGradient}
          >
            <Text style={styles.logoEmoji}>✨</Text>
          </LinearGradient>
          <Text style={styles.logoText}>Dream Machine</Text>
        </View>
        
        <View style={styles.headerRight}>
          {!isPro && (
            <View style={styles.generationsContainer}>
              <Text style={styles.generationsText}>
                {generationsLeft} free left
              </Text>
              <TouchableOpacity
                style={styles.upgradeButton}
                onPress={handleUpgrade}
              >
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.upgradeButtonGradient}
                >
                  <Text style={styles.upgradeButtonText}>Upgrade</Text>
                </LinearGradient>
              </TouchableOpacity>
            </View>
          )}
          
          {isPro && (
            <View style={styles.proContainer}>
              <LinearGradient
                colors={['#6366f1', '#8b5cf6']}
                style={styles.proBadge}
              >
                <Text style={styles.proBadgeText}>PRO</Text>
              </LinearGradient>
              <Text style={styles.unlimitedText}>Unlimited</Text>
            </View>
          )}
          
          <View style={styles.userContainer}>
            <Text style={styles.userName}>
              {user?.firstName || user?.email || 'User'}
            </Text>
            <TouchableOpacity onPress={handleLogout}>
              <Text style={styles.logoutText}>Logout</Text>
            </TouchableOpacity>
          </View>
        </View>
      </View>

      <ScrollView 
        style={styles.content} 
        contentContainerStyle={styles.scrollContainer}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={onRefresh}
            tintColor="#6366f1"
            colors={['#6366f1']}
          />
        }
      >
        {/* Create New Art Section */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Create New Art</Text>
          <View style={styles.createCard}>
            <Text style={styles.createDescription}>
              To create new artwork, use our Telegram bot. Send a text prompt to generate 
              new images, or send a photo with a caption to edit existing images.
            </Text>
            <View style={styles.createActions}>
              <TouchableOpacity
                style={styles.telegramButton}
                onPress={handleOpenTelegramBot}
              >
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.telegramButtonGradient}
                >
                  <Text style={styles.telegramButtonText}>Open Telegram Bot</Text>
                </LinearGradient>
              </TouchableOpacity>
              <Text style={styles.automaticText}>
                All your creations will appear here automatically
              </Text>
            </View>
          </View>
        </View>

        {/* Gallery Section */}
        <View style={styles.section}>
          <View style={styles.galleryHeader}>
            <Text style={styles.sectionTitle}>Your Gallery</Text>
            <Text style={styles.artworkCount}>
              {artworks.length} {artworks.length === 1 ? 'artwork' : 'artworks'}
            </Text>
          </View>
          
          {isLoading ? (
            <View style={styles.loadingContainer}>
              <Text style={styles.loadingText}>Loading...</Text>
            </View>
          ) : artworks.length === 0 ? (
            <View style={styles.emptyGallery}>
              <View style={styles.emptyIcon}>
                <Text style={styles.emptyEmoji}>🎨</Text>
              </View>
              <Text style={styles.emptyTitle}>No artwork yet</Text>
              <Text style={styles.emptyDescription}>
                Start creating amazing AI art with our Telegram bot
              </Text>
              <TouchableOpacity
                style={styles.emptyButton}
                onPress={handleOpenTelegramBot}
              >
                <LinearGradient
                  colors={['#6366f1', '#8b5cf6']}
                  style={styles.emptyButtonGradient}
                >
                  <Text style={styles.emptyButtonText}>Get Started</Text>
                </LinearGradient>
              </TouchableOpacity>
            </View>
          ) : (
            <View style={styles.artworkGrid}>
              {artworks.map((artwork) => (
                <View key={artwork.id} style={styles.artworkCard}>
                  <LinearGradient
                    colors={['#6366f1', '#8b5cf6']}
                    style={styles.artworkPlaceholder}
                  >
                    <Text style={styles.artworkPlaceholderText}>🎨</Text>
                  </LinearGradient>
                  <Text style={styles.artworkPrompt} numberOfLines={2}>
                    {artwork.prompt}
                  </Text>
                  <Text style={styles.artworkType}>
                    {artwork.type === 'generated' ? 'Generated' : 'Edited'}
                  </Text>
                </View>
              ))}
            </View>
          )}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000000',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 16,
    backgroundColor: '#111111',
    borderBottomWidth: 1,
    borderBottomColor: '#27272a',
  },
  headerLeft: {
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
  headerRight: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  generationsContainer: {
    alignItems: 'center',
  },
  generationsText: {
    fontSize: 12,
    color: '#9ca3af',
    marginBottom: 4,
  },
  upgradeButton: {
    borderRadius: 8,
  },
  upgradeButtonGradient: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  upgradeButtonText: {
    color: 'white',
    fontSize: 12,
    fontWeight: '500',
  },
  proContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  proBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  proBadgeText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  unlimitedText: {
    fontSize: 12,
    color: '#9ca3af',
  },
  userContainer: {
    alignItems: 'center',
  },
  userName: {
    fontSize: 14,
    color: 'white',
    marginBottom: 2,
  },
  logoutText: {
    fontSize: 12,
    color: '#9ca3af',
  },
  content: {
    flex: 1,
  },
  scrollContainer: {
    paddingVertical: 24,
  },
  section: {
    marginBottom: 32,
    paddingHorizontal: 16,
  },
  sectionTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 16,
  },
  createCard: {
    backgroundColor: '#111111',
    borderWidth: 1,
    borderColor: '#27272a',
    borderRadius: 16,
    padding: 16,
  },
  createDescription: {
    fontSize: 16,
    color: '#9ca3af',
    lineHeight: 24,
    marginBottom: 16,
  },
  createActions: {
    alignItems: 'center',
  },
  telegramButton: {
    width: '100%',
    marginBottom: 12,
  },
  telegramButtonGradient: {
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: 'center',
  },
  telegramButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: '600',
  },
  automaticText: {
    fontSize: 14,
    color: '#9ca3af',
    textAlign: 'center',
  },
  galleryHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  artworkCount: {
    fontSize: 14,
    color: '#9ca3af',
  },
  loadingContainer: {
    padding: 48,
    alignItems: 'center',
  },
  loadingText: {
    color: '#9ca3af',
    fontSize: 16,
  },
  emptyGallery: {
    backgroundColor: '#111111',
    borderWidth: 1,
    borderColor: '#27272a',
    borderRadius: 16,
    padding: 48,
    alignItems: 'center',
  },
  emptyIcon: {
    width: 64,
    height: 64,
    backgroundColor: '#27272a',
    borderRadius: 32,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  emptyEmoji: {
    fontSize: 28,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: 'white',
    marginBottom: 8,
  },
  emptyDescription: {
    fontSize: 16,
    color: '#9ca3af',
    textAlign: 'center',
    marginBottom: 24,
  },
  emptyButton: {
    width: '80%',
  },
  emptyButtonGradient: {
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: 'center',
  },
  emptyButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: '600',
  },
  artworkGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
    justifyContent: 'space-between',
  },
  artworkCard: {
    width: '48%',
    backgroundColor: '#111111',
    borderWidth: 1,
    borderColor: '#27272a',
    borderRadius: 12,
    padding: 12,
  },
  artworkPlaceholder: {
    width: '100%',
    height: 120,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  artworkPlaceholderText: {
    fontSize: 32,
    color: 'white',
  },
  artworkPrompt: {
    fontSize: 14,
    fontWeight: '500',
    color: 'white',
    marginBottom: 4,
    lineHeight: 20,
  },
  artworkType: {
    fontSize: 12,
    color: '#9ca3af',
  },
});
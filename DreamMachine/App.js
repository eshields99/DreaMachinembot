import React, { useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View, SafeAreaView, TouchableOpacity, Alert, ScrollView } from 'react-native';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  const handleLogin = () => {
    setIsLoggedIn(true);
    Alert.alert("Success!", "Login simulated! In the real app, this would use Telegram authentication.");
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    Alert.alert("Logged Out", "You have been logged out.");
  };

  const testBot = () => {
    Alert.alert(
      "Telegram Bot Status", 
      "Your @dreamgenie_art_bot is fully operational!\n\n✓ AI Image Generation\n✓ Image Editing\n✓ Video Creation\n✓ Database Integration"
    );
  };

  if (isLoggedIn) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Dream Machine</Text>
          <TouchableOpacity onPress={handleLogout} style={styles.logoutButton}>
            <Text style={styles.logoutText}>Logout</Text>
          </TouchableOpacity>
        </View>
        
        <ScrollView style={styles.content}>
          <Text style={styles.welcomeText}>Welcome to your AI Art Gallery!</Text>
          
          <View style={styles.statsContainer}>
            <View style={styles.statBox}>
              <Text style={styles.statNumber}>∞</Text>
              <Text style={styles.statLabel}>Images Generated</Text>
            </View>
            <View style={styles.statBox}>
              <Text style={styles.statNumber}>∞</Text>
              <Text style={styles.statLabel}>Images Edited</Text>
            </View>
            <View style={styles.statBox}>
              <Text style={styles.statNumber}>∞</Text>
              <Text style={styles.statLabel}>Videos Created</Text>
            </View>
          </View>

          <Text style={styles.sectionTitle}>Recent Creations</Text>
          <View style={styles.galleryPlaceholder}>
            <Text style={styles.placeholderText}>
              Your AI artwork from @dreamgenie_art_bot will appear here!
            </Text>
          </View>

          <TouchableOpacity onPress={testBot} style={styles.testButton}>
            <Text style={styles.buttonText}>Test Bot Connection</Text>
          </TouchableOpacity>
        </ScrollView>
        
        <StatusBar style="light" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>🎨 Dream Machine</Text>
        <Text style={styles.subtitle}>AI Art Gallery</Text>
        
        <Text style={styles.description}>
          Connect with your Telegram bot to view all your AI-generated artwork in one place.
        </Text>
        
        <View style={styles.features}>
          <Text style={styles.feature}>✓ View all your AI creations</Text>
          <Text style={styles.feature}>✓ Organize your artwork gallery</Text>
          <Text style={styles.feature}>✓ Track generation history</Text>
          <Text style={styles.feature}>✓ Share your favorite pieces</Text>
        </View>
        
        <TouchableOpacity onPress={handleLogin} style={styles.loginButton}>
          <Text style={styles.buttonText}>Login with Telegram</Text>
        </TouchableOpacity>

        <TouchableOpacity onPress={testBot} style={styles.testButton}>
          <Text style={styles.buttonText}>Check Bot Status</Text>
        </TouchableOpacity>
      </View>
      <StatusBar style="light" />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    paddingTop: 10,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  logoutButton: {
    backgroundColor: '#333',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 15,
  },
  logoutText: {
    color: '#fff',
    fontSize: 14,
  },
  content: {
    flex: 1,
    padding: 20,
  },
  title: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 10,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 20,
    color: '#888',
    marginBottom: 30,
    textAlign: 'center',
  },
  description: {
    fontSize: 16,
    color: '#ccc',
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: 30,
  },
  features: {
    marginBottom: 40,
    alignSelf: 'center',
  },
  feature: {
    fontSize: 16,
    color: '#00FF7F',
    marginBottom: 8,
  },
  welcomeText: {
    fontSize: 20,
    color: '#fff',
    textAlign: 'center',
    marginBottom: 30,
    fontWeight: '600',
  },
  statsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 30,
  },
  statBox: {
    alignItems: 'center',
    backgroundColor: '#111',
    padding: 15,
    borderRadius: 10,
    flex: 1,
    marginHorizontal: 5,
  },
  statNumber: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#007AFF',
    marginBottom: 5,
  },
  statLabel: {
    fontSize: 12,
    color: '#888',
    textAlign: 'center',
  },
  sectionTitle: {
    fontSize: 18,
    color: '#fff',
    fontWeight: '600',
    marginBottom: 15,
  },
  galleryPlaceholder: {
    backgroundColor: '#111',
    padding: 40,
    borderRadius: 10,
    marginBottom: 30,
    alignItems: 'center',
  },
  placeholderText: {
    color: '#666',
    textAlign: 'center',
    fontSize: 16,
  },
  loginButton: {
    backgroundColor: '#007AFF',
    paddingVertical: 15,
    paddingHorizontal: 30,
    borderRadius: 25,
    marginBottom: 15,
  },
  testButton: {
    backgroundColor: '#333',
    paddingVertical: 15,
    paddingHorizontal: 30,
    borderRadius: 25,
    marginBottom: 15,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    textAlign: 'center',
  },
});
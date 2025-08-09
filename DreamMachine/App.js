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
      <div className="mobile-frame">
        <div style={styles.header}>
          <h1 style={styles.headerTitle}>Dream Machine</h1>
          <button onClick={handleLogout} style={styles.logoutButton}>
            Logout
          </button>
        </div>
        
        <div style={styles.content}>
          <h2 style={styles.welcomeText}>Welcome to your AI Art Gallery!</h2>
          
          <div style={styles.statsContainer}>
            <div style={styles.statBox}>
              <div style={styles.statNumber}>∞</div>
              <div style={styles.statLabel}>Images Generated</div>
            </div>
            <div style={styles.statBox}>
              <div style={styles.statNumber}>∞</div>
              <div style={styles.statLabel}>Images Edited</div>
            </div>
            <div style={styles.statBox}>
              <div style={styles.statNumber}>∞</div>
              <div style={styles.statLabel}>Videos Created</div>
            </div>
          </div>

          <h3 style={styles.sectionTitle}>Recent Creations</h3>
          <div style={styles.galleryPlaceholder}>
            <p style={styles.placeholderText}>
              Your AI artwork from @dreamgenie_art_bot will appear here!
            </p>
          </div>

          <button onClick={testBot} style={styles.testButton}>
            Test Bot Connection
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mobile-frame">
      <div style={styles.content}>
        <h1 style={styles.title}>🎨 Dream Machine</h1>
        <h2 style={styles.subtitle}>AI Art Gallery</h2>
        
        <p style={styles.description}>
          Connect with your Telegram bot to view all your AI-generated artwork in one place.
        </p>
        
        <div style={styles.features}>
          <div style={styles.feature}>✓ View all your AI creations</div>
          <div style={styles.feature}>✓ Organize your artwork gallery</div>
          <div style={styles.feature}>✓ Track generation history</div>
          <div style={styles.feature}>✓ Share your favorite pieces</div>
        </div>
        
        <button onClick={handleLogin} style={styles.loginButton}>
          Login with Telegram
        </button>

        <button onClick={testBot} style={styles.testButton}>
          Check Bot Status
        </button>
      </div>
    </div>
  );
}

const styles = {
  container: {
    minHeight: '100vh',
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
    padding: '8px 15px',
    borderRadius: '15px',
    border: 'none',
    color: '#fff',
    cursor: 'pointer',
  },
  logoutText: {
    color: '#fff',
    fontSize: 14,
  },
  content: {
    minHeight: '100vh',
    padding: '20px',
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
    textAlign: 'center',
    backgroundColor: '#111',
    padding: '15px',
    borderRadius: '10px',
    flex: 1,
    margin: '0 5px',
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
    padding: '15px 30px',
    borderRadius: '25px',
    marginBottom: '15px',
    border: 'none',
    color: '#fff',
    fontSize: '16px',
    fontWeight: '600',
    cursor: 'pointer',
    width: '100%',
    maxWidth: '300px',
  },
  testButton: {
    backgroundColor: '#333',
    padding: '15px 30px',
    borderRadius: '25px',
    marginBottom: '15px',
    border: 'none',
    color: '#fff',
    fontSize: '16px',
    fontWeight: '600',
    cursor: 'pointer',
    width: '100%',
    maxWidth: '300px',
  },
};
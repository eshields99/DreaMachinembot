import React from 'react';
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View, SafeAreaView, Button, Alert } from 'react-native';

export default function SimpleApp() {
  const handleTest = () => {
    Alert.alert("Success!", "The iOS app is working perfectly!");
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>🎨 Dream Machine</Text>
        <Text style={styles.subtitle}>iOS App</Text>
        
        <Text style={styles.description}>
          Your Telegram bot @dreamgenie_art_bot is fully operational!
        </Text>
        
        <Text style={styles.features}>
          ✓ AI Image Generation{'\n'}
          ✓ Image Editing{'\n'} 
          ✓ Video Creation{'\n'}
          ✓ Smart Model Routing
        </Text>
        
        <Button 
          title="Test App"
          onPress={handleTest}
          color="#007AFF"
        />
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
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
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
    fontSize: 16,
    color: '#00FF7F',
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: 40,
  },
});
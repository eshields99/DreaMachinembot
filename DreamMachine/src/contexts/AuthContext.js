import React, { createContext, useContext, useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Linking from 'expo-linking';
import * as WebBrowser from 'expo-web-browser';

const AuthContext = createContext({});

// Your bot configuration - this should match your actual Replit domain
const BOT_USERNAME = 'dreamgenie_art_bot';
const WEB_APP_URL = 'https://workspace-ab18a1da-f234-4a6e-98a9-c36c42fdb7e5.replit.app';

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [artworks, setArtworks] = useState([]);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const storedUser = await AsyncStorage.getItem('user');
      if (storedUser) {
        const userData = JSON.parse(storedUser);
        setUser(userData);
        await fetchUserArtworks(userData.id);
      }
    } catch (error) {
      console.error('Auth check error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const loginWithTelegram = async () => {
    try {
      setIsLoading(true);
      
      // Open the web app's Telegram login page directly
      const loginUrl = `${WEB_APP_URL}/login`;
      
      // Open Telegram auth in browser - this will redirect to your web app's login page
      const result = await WebBrowser.openAuthSessionAsync(
        loginUrl,
        `${WEB_APP_URL}/`  // Redirect back to home after login
      );

      if (result.type === 'success') {
        // After successful web login, try to fetch user data
        // The web app should set the session cookie
        const response = await fetch(`${WEB_APP_URL}/api/auth/user`, {
          method: 'GET',
          credentials: 'include', // Include cookies
        });

        if (response.ok) {
          const userData = await response.json();
          
          // Store user data locally
          await AsyncStorage.setItem('user', JSON.stringify(userData));
          setUser(userData);
          
          // Fetch user's artworks
          await fetchUserArtworks(userData.id);
          
          return true;
        }
      }
      
      return false;
    } catch (error) {
      console.error('Telegram auth error:', error);
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const fetchUserArtworks = async (userId) => {
    try {
      // Use the same authentication method as the web app for now
      const response = await fetch(`${WEB_APP_URL}/api/user/artworks`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include', // Include cookies for session auth
      });

      if (response.ok) {
        const artworksData = await response.json();
        setArtworks(artworksData);
      } else {
        console.error('Failed to fetch artworks:', response.status);
        setArtworks([]); // Set empty array on error
      }
    } catch (error) {
      console.error('Fetch artworks error:', error);
      setArtworks([]); // Set empty array on error
    }
  };

  const logout = async () => {
    try {
      await AsyncStorage.removeItem('user');
      setUser(null);
      setArtworks([]);
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const value = {
    user,
    isLoading,
    artworks,
    loginWithTelegram,
    logout,
    fetchUserArtworks: () => user ? fetchUserArtworks(user.id) : null,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
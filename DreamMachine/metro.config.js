const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// Enable CSS support for web
config.resolver.platforms = [...config.resolver.platforms, 'native', 'android', 'ios'];

// Ensure proper handling of gradients and react-native-gesture-handler
config.resolver.alias = {
  ...config.resolver.alias,
};

module.exports = config;
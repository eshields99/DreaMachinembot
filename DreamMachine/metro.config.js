const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// Include web platform for preview
config.resolver.platforms = ['ios', 'android', 'native', 'web'];

module.exports = config;
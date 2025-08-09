const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// Remove web platform to avoid bundling issues
config.resolver.platforms = ['ios', 'android', 'native'];

module.exports = config;
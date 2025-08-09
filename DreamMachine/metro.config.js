const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// Clear cache and reset configuration
config.resetCache = true;
config.resolver.platforms = ['ios', 'android', 'native'];

module.exports = config;
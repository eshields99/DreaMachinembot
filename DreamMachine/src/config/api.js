// API Configuration for Dream Machine Mobile App
import Constants from 'expo-constants';

// Get the current environment
const ENV = {
  dev: {
    apiUrl: 'http://localhost:3000/api',
    webUrl: 'http://localhost:3000',
  },
  staging: {
    apiUrl: 'https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev/api',
    webUrl: 'https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev',
  },
  prod: {
    apiUrl: 'https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev/api',
    webUrl: 'https://d41a9054-904e-440e-a062-f26113ed636f-00-3533qbz6gnm69.janeway.replit.dev',
  }
};

// Function to get environment
function getEnvVars(env = Constants.releaseChannel) {
  // If releaseChannel is undefined, we're in dev mode
  if (__DEV__) {
    return ENV.dev;
  } else if (env === 'staging') {
    return ENV.staging;
  } else {
    return ENV.prod;
  }
}

export default getEnvVars();
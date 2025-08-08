// API Service for Dream Machine Mobile App
import config from '../config/api';

class ApiService {
  constructor() {
    this.baseURL = config.apiUrl;
    this.webURL = config.webUrl;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    try {
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API Request failed:', error);
      throw error;
    }
  }

  // Auth methods
  async getCurrentUser() {
    return this.request('/auth/user');
  }

  async getUserArtworks() {
    return this.request('/user/artworks');
  }

  async createPaymentIntent(amount) {
    return this.request('/create-payment-intent', {
      method: 'POST',
      body: JSON.stringify({ amount }),
    });
  }

  // Get login URL for web auth
  getLoginUrl() {
    return `${this.webURL}/api/login`;
  }

  // Get logout URL 
  getLogoutUrl() {
    return `${this.webURL}/api/logout`;
  }

  // Health check
  async checkHealth() {
    return this.request('/health');
  }
}

export default new ApiService();
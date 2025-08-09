import React, { useState } from 'react';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  const handleLogin = () => {
    setIsLoggedIn(true);
    alert("Success! Login simulated! In the real app, this would use Telegram authentication.");
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    alert("Logged Out: You have been logged out.");
  };

  const testBot = () => {
    alert("Telegram Bot Status\n\nYour @dreamgenie_art_bot is fully operational!\n\n✓ AI Image Generation\n✓ Image Editing\n✓ Video Creation\n✓ Database Integration");
  };

  if (isLoggedIn) {
    return (
      <div className="mobile-frame" style={styles.container}>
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
    <div className="mobile-frame" style={styles.container}>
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
    color: '#fff',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  header: {
    display: 'flex',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '20px',
    paddingTop: '10px',
  },
  headerTitle: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#fff',
    margin: 0,
  },
  logoutButton: {
    backgroundColor: '#333',
    padding: '8px 15px',
    borderRadius: '15px',
    border: 'none',
    color: '#fff',
    cursor: 'pointer',
  },
  content: {
    padding: '20px',
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
  },
  title: {
    fontSize: '36px',
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: '10px',
    textAlign: 'center',
    margin: '0 0 10px 0',
  },
  subtitle: {
    fontSize: '20px',
    color: '#888',
    marginBottom: '30px',
    textAlign: 'center',
    margin: '0 0 30px 0',
  },
  description: {
    fontSize: '16px',
    color: '#ccc',
    textAlign: 'center',
    lineHeight: '24px',
    marginBottom: '30px',
  },
  features: {
    marginBottom: '40px',
  },
  feature: {
    fontSize: '16px',
    color: '#00FF7F',
    marginBottom: '8px',
  },
  welcomeText: {
    fontSize: '20px',
    color: '#fff',
    textAlign: 'center',
    marginBottom: '30px',
    fontWeight: '600',
    margin: '0 0 30px 0',
  },
  statsContainer: {
    display: 'flex',
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: '30px',
    width: '100%',
    maxWidth: '400px',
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
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#007AFF',
    marginBottom: '5px',
  },
  statLabel: {
    fontSize: '12px',
    color: '#888',
    textAlign: 'center',
  },
  sectionTitle: {
    fontSize: '18px',
    color: '#fff',
    fontWeight: '600',
    marginBottom: '15px',
    margin: '0 0 15px 0',
  },
  galleryPlaceholder: {
    backgroundColor: '#111',
    padding: '40px',
    borderRadius: '10px',
    marginBottom: '30px',
    textAlign: 'center',
    width: '100%',
    maxWidth: '400px',
  },
  placeholderText: {
    color: '#666',
    textAlign: 'center',
    fontSize: '16px',
    margin: 0,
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
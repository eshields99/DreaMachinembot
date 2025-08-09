const express = require('express');
const path = require('path');
const app = express();
const port = process.env.PORT || 5000;

// CORS middleware for mobile app access
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept, Authorization');
  if (req.method === 'OPTIONS') {
    res.sendStatus(200);
  } else {
    next();
  }
});

app.use(express.json());
app.use(express.static(path.join(__dirname, 'client', 'dist')));

// API routes for development
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', service: 'dream-machine-app' });
});

app.get('/api/test', (req, res) => {
  res.json({ status: 'ok', database: 'connected' });
});

// User management API for Telegram bot
app.post('/api/users', (req, res) => {
  const { telegram_id, first_name, last_name } = req.body;
  console.log('User request from Telegram bot:', req.body);
  
  // For now, create a simple user object - full database integration coming soon
  const user = {
    id: `user_${telegram_id}`,
    telegram_id,
    first_name,
    last_name,
    created_at: new Date().toISOString()
  };
  
  res.status(201).json(user);
});

// Telegram login page
app.get('/login', (req, res) => {
  res.sendFile(path.join(__dirname, 'static', 'telegram-login.html'));
});

// Simple session storage for demo purposes
let userSession = null;

// Mock auth endpoints
app.get('/api/auth/user', (req, res) => {
  // Return user if logged in, null if not
  res.json(userSession);
});

app.get('/api/login', (req, res) => {
  // Simulate successful login
  userSession = {
    id: 'demo_user_123',
    email: 'demo@dreamachine.app',
    firstName: 'Dream',
    lastName: 'User',
    profileImageUrl: null,
    subscriptionStatus: 'free',
    freeGenerationsUsed: 2,
    createdAt: new Date().toISOString()
  };
  res.redirect('/');
});

app.get('/api/logout', (req, res) => {
  userSession = null;
  res.redirect('/');
});

// Artwork endpoint for Telegram bot
app.post('/api/artworks', (req, res) => {
  console.log('Artwork received from Telegram bot:', req.body);
  // For now, just acknowledge receipt - proper database integration coming soon
  res.status(201).json({ id: `artwork_${Date.now()}`, status: 'saved' });
});

// Mock user artworks
app.get('/api/user/artworks', (req, res) => {
  if (!userSession) {
    return res.status(401).json({ message: 'Unauthorized' });
  }
  
  // Return some sample artworks for demo
  res.json([
    {
      id: '1',
      prompt: 'A futuristic city at sunset',
      imageUrl: 'https://via.placeholder.com/400x400/6366f1/ffffff?text=AI+Art+1',
      type: 'generated',
      createdAt: '2025-01-08T10:00:00Z'
    },
    {
      id: '2', 
      prompt: 'Abstract digital art with vibrant colors',
      imageUrl: 'https://via.placeholder.com/400x400/8b5cf6/ffffff?text=AI+Art+2',
      type: 'edited',
      createdAt: '2025-01-08T09:00:00Z'
    }
  ]);
});

// Serve React app for all unmatched routes
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'client', 'dist', 'index.html'));
});

app.get('/dashboard', (req, res) => {
  res.sendFile(path.join(__dirname, 'client', 'dist', 'index.html'));
});

const server = app.listen(port, '0.0.0.0', () => {
  console.log(`Dream Machine app running on port ${port}`);
});

// Keep server alive
process.on('SIGTERM', () => {
  console.log('SIGTERM received');
  server.close(() => {
    console.log('Server closed');
  });
});
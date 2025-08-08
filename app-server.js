const express = require('express');
const path = require('path');
const app = express();
const port = process.env.PORT || 5000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'client', 'dist')));

// Mock API routes for development
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', service: 'dream-machine-app' });
});

// Mock auth endpoints
app.get('/api/auth/user', (req, res) => {
  // Return null to simulate not logged in - will show landing page
  res.json(null);
});

app.get('/api/login', (req, res) => {
  res.redirect('https://replit.com');
});

app.get('/api/logout', (req, res) => {
  res.redirect('/');
});

// Mock user artworks
app.get('/api/user/artworks', (req, res) => {
  res.json([]);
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
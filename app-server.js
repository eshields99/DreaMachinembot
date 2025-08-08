const express = require('express');
const path = require('path');
const app = express();
const port = 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'client', 'dist')));

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', service: 'dream-machine-app' });
});

app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'client', 'dist', 'index.html'));
});

app.listen(port, '0.0.0.0', () => {
  console.log(`Dream Machine app running on port ${port}`);
});
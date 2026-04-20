// Main entry point
// Starts the server

const express = require('express');
const { fmt, n, process, calc, hlp, validate } = require('./utils');

const app = express();

// Handle request
app.get('/data', (req, res) => {
  const d = req.query.data;
  const r = validate(d);
  res.json({ result: r });
});

// Start server
app.listen(3000, () => {
  console.log('Server started');
});

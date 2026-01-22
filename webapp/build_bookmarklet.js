/**
 * Build compressed bookmarklet from bookmarklet.js
 *
 * Usage: node build_bookmarklet.js
 */

const fs = require('fs');
const path = require('path');

// Read the bookmarklet source
const source = fs.readFileSync(path.join(__dirname, 'bookmarklet.js'), 'utf8');

// Extract the IIFE content
const match = source.match(/\(function\(\)\s*\{([\s\S]*)\}\)\(\);/);
if (!match) {
  console.error('Error: Could not find IIFE pattern in bookmarklet.js');
  process.exit(1);
}

const functionBody = match[1];

// Minify (simple version - removes comments and extra whitespace)
let minified = functionBody
  .replace(/\/\*\*[\s\S]*?\*\//g, '') // Remove /** */ comments
  .replace(/\/\/.*$/gm, '') // Remove // comments
  .replace(/\s+/g, ' ') // Collapse whitespace
  .replace(/\s*([{}();,:])\s*/g, '$1') // Remove spaces around operators
  .replace(/\s*=\s*/g, '=') // Remove spaces around =
  .replace(/\s*\+\s*/g, '+') // Remove spaces around +
  .trim();

// Wrap in IIFE
const wrapped = `(function(){${minified}})()`;

// URL encode
const encoded = 'javascript:' + encodeURIComponent(wrapped)
  .replace(/'/g, '%27')
  .replace(/"/g, '%22');

console.log('Compressed bookmarklet:');
console.log('Length:', encoded.length, 'characters');
console.log('\n' + encoded + '\n');

// Write to file
fs.writeFileSync(path.join(__dirname, 'bookmarklet.min.txt'), encoded);
console.log('✓ Saved to bookmarklet.min.txt');

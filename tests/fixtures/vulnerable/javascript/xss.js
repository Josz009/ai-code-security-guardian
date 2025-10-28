/**
 * Test fixture: JavaScript XSS vulnerabilities
 */

// VULNERABLE: DOM-based XSS via innerHTML
function displayUserComment(comment) {
    const div = document.getElementById('comment-section');
    div.innerHTML = comment; // XSS vulnerability
}

// VULNERABLE: XSS via direct DOM manipulation
function showMessage(message) {
    document.getElementById('message').innerHTML = message;
}

// VULNERABLE: eval with user input
function executeUserCode(userCode) {
    eval(userCode); // Code injection
}

// VULNERABLE: SQL injection in Node.js
function getUserData(userId) {
    const query = `SELECT * FROM users WHERE id = ${userId}`;
    db.query(query, (err, results) => {
        console.log(results);
    });
}

// VULNERABLE: Command injection
const { exec } = require('child_process');

function processFile(filename) {
    exec(`cat ${filename}`, (error, stdout, stderr) => {
        console.log(stdout);
    });
}

// VULNERABLE: Hardcoded JWT secret
const jwt = require('jsonwebtoken');

const JWT_SECRET = 'my-secret-key-12345';

function createToken(userId) {
    return jwt.sign({ userId }, JWT_SECRET);
}

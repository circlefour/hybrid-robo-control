// Node server for collaborative tilt/shake control
const express = require('express');
const path = require('path');
const { createServer } = require('node:http');
const { Server } = require('socket.io');
const livereload = require("livereload");
const connectLivereload = require("connect-livereload");
const net = require('net');

// ---------------------------
// TCP bridge to Python
// ---------------------------
const pyBridge = net.createConnection({ host: '127.0.0.1', port: 4000 }, () => {
    console.log("Connected to Python bridge");
});
pyBridge.on('error', (err) => console.error('Python bridge error:', err));

// ---------------------------
// Express / Socket.IO setup
// ---------------------------
const app = express();
const server = createServer(app);
const io = new Server(server);

const livereloadServer = livereload.createServer();
livereloadServer.watch(path.join(__dirname, "public"));

app.use(express.static(path.join(__dirname, "public")));
app.use(connectLivereload());

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public/index.html'));
});

// ---------------------------
// Client data aggregation
// ---------------------------
const clients = new Map();
let cSum = 0;
let cCount = 0;
let newData = false;
const OUTPUT_INTERVAL_MS = 50;

io.on('connection', socket => {
    console.log('User connected:', socket.id);
    clients.set(socket.id, { x:0, y:0, z:0, avg:0, lastUpdate: Date.now() });
    cCount++;

    socket.on('shake', data => {
        if (!clients.has(socket.id)) return;
        const client = clients.get(socket.id);
        const oldAvg = client.avg;

        client.x = data.x;
        client.y = data.y;
        client.z = data.z;
        client.avg = data.avg;
        client.lastUpdate = Date.now();

        cSum = cSum - oldAvg + client.avg;
        newData = true;
    });

    socket.on('disconnect', () => {
        console.log('User disconnected:', socket.id);
        if (!clients.has(socket.id)) return;
        const client = clients.get(socket.id);
        cSum -= client.avg;
        cCount--;
        clients.delete(socket.id);
    });
});

// ---------------------------
// Averaging and Python output
// ---------------------------
function processNewData() {
    if (cCount === 0) return null;
    const avg = cSum / cCount;
    return avg;
}

setInterval(() => {
    if (newData) {
        const avg = processNewData();
        if (avg !== null) {
            // send to Python bridge
            const msg = JSON.stringify({ avg, cCount }) + '\n';
            pyBridge.write(msg);
        }
        newData = false;
    }
}, OUTPUT_INTERVAL_MS);

// ---------------------------
// Start server
// ---------------------------
const PORT = process.env.PORT || 3000;
server.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

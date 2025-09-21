import socket, json

server = socket.socket()
server.bind(('0.0.0.0', 4000))
server.listen(1)
print("Waiting for Node connection...")
conn, addr = server.accept()
print(f"Node connected: {addr}")

buffer = ""
while True:
	data = conn.recv(1024).decode()
	if not data:
		break
	buffer += data
	while "\n" in buffer:
		line, buffer = buffer.split("\n", 1)
		msg = json.loads(line)
		avg = msg['avg']
		beta = msg["avgBeta"]
		gamma = msg["avgGamma"]
		count = msg['cCount']
		print(f"avg accel: {avg:.2f} avg beta: {beta:.2f} avg gamma: {gamma:.2f} from {count} clients")
        # later: map avg -> servo angles


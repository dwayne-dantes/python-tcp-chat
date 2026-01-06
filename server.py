import socket
from modules import Client, Server
from select import select


server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server_sock.bind(("localhost", 8080))

server_sock.listen(10)
print("Server running on http://localhost:8080")
server_sock.settimeout(1) 
ser = Server()
clients = ser.client_socks


try:
    while True:
        readable, _, _ = select(
                [server_sock] + clients,  
                [],
                []
            )

        for sock in readable:
            if sock is server_sock:
                try:
                    client_sock, addr = server_sock.accept()
                    client = Client.create_client(client_sock)
                    ser.client_socks.append(client_sock)
                    ser.clients_reverse[client_sock] = client
                    print("New connection:", addr)

                except socket.timeout:
                    continue 
            else:
                client_ob = ser.find_client(sock)
                client_ob.reader()
                message = client_ob.parse()
                if client_ob.state and message:
                    for m in message:
                        ser.response_handler(client_ob, m)


except KeyboardInterrupt:
    print("\nServer stopped by user")

finally:
    server_sock.close()

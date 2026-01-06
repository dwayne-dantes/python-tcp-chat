import socket
from threading import Thread
from modules import recv_loop, send, Client



sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(("localhost", 8080))
client = Client.create_client(sock)

shared = {
    "connected": True,
    "state": "INIT"
}
recv_thread = Thread(target=recv_loop, args=(shared, client), daemon=True)
recv_thread.start()


while shared.get("connected"):
        
    if shared.get("state") == "INIT":
        client_id = input("Client id: ").strip()
        if client_id == "q":
            connected = False
            sock.close()
            break
        message_type = (2).to_bytes(1, "big")
        body = {"client_id": f"{client_id}"}
        send(message_type, body, sock)
        shared["state"] = "wait"


    elif shared.get("state") == "register_done":
        choice = str(input("1.send message\n2.ask for online users\n3.ask for all users"
                "\n4.exit\n"))

        if choice == "4":
            connected = False
            sock.close()
            break

        elif choice == "1":
            message = input("Message: ")
            reciever = str(input("to: "))
            message_type = (1).to_bytes(1, "big")
            body = {"to":reciever,"from":"client2","message":message}
            send(message_type, body, sock)
        
        elif choice == "2":
            message_type = (3).to_bytes(1, "big")
            body = {"request": "online_users"}
            send(message_type, body, sock)

        elif choice == "3":
            message_type = (3).to_bytes(1, "big")
            body = {"request": "users"}
            send(message_type, body, sock)
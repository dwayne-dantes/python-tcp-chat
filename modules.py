from json import loads, dumps


class Client:
    def __init__(self, socket):
        self.user_id = ""
        self.socket = socket
        self.buffer = b""
        self.state = True


    def parse(self):
        
        messages = []
        while True:
            
            value = self.buffer[:4]
            length = int.from_bytes(value, "big")
            rest = self.buffer[4:]
            
            message_type_binary = rest[:1]
            message_type = int.from_bytes(message_type_binary, "big")
            rest = rest[1:]

            if len(self.buffer) >= length + 4:
                body = rest[:length]
                json_str = body.decode('utf-8')
                data_dict = loads(json_str)
                messages.append([message_type, data_dict])
                self.buffer = self.buffer[length + 5:]
            else:
                break
            
        return messages


    def reader(self):
            
        data = self.socket.recv(1024)
        if not data:
            self.state = False
        self.buffer += data
    
        
    @classmethod
    def create_client(cls, socket):
        return cls (socket) 
    

class Server:
    def __init__(self):
        self.clients = {}
        self.clients_reverse = {}
        self.client_socks = []    

    def response_handler(self, client, data):
        data_dict = data[1]
        message_type = data[0]

        if str(message_type) == "1":
            message = data_dict.get("message")
            reciever = data_dict.get("to")
            reciever_client = self.clients.get(reciever)
            body = {}
            
            if reciever_client:
                body["sender"] = client.user_id
                body["message"] = message

            elif reciever == client.user_id:
                reciever_client = client
                body["sender"] = client.user_id
                body["message"] = message

            else:
                reciever_client = client
                body["sender"] = "Server"
                body["message"] = f"'{reciever}' user doesnt exist"

            send(message_type, body, reciever_client.socket)


        elif str(message_type) == "2":
            register_id = data_dict.get("client_id")
            value = True
            for user_id in self.clients.keys():
                if user_id == register_id:
                    value = False
            
            if value:
                self.add_client(register_id, client)
                body = {"sender": "Server", "message": "Register is successfull!"}
            else:
                body = {"sender": "Server", "message": "Error, userid already exist!"}         
                message_type = "5"

            send(message_type, body, client.socket)


        elif str(message_type) == "3":

            request = data_dict.get("request")
            if request == "users":
                users = self.clients.keys()
                result = ""
                for user in users:
                    result = result + "," + user
                result = result[1:]
                body = {"sender": "Server", "message":result}
                send(message_type, body, client.socket)
                

            elif request == "online_users":

                result = ""
                for user_id, user in self.clients.items():
                    if user.state:
                        result = result + "," + user_id
                result = result[1:]
                body = {"sender": "Server", "message":result}
                send(message_type, body, client.socket)


    def add_client(self, user_id, client):
        self.clients[user_id] = client
        client.user_id = user_id
    
    def find_client(self, sock):
        try:
            client = self.clients_reverse.get(sock)
            return client
        except KeyError:
            print("Key error")


def recv_loop(shared, client):
    while shared["connected"]:
        if not client.state:
            shared["connected"] = False
        client.reader()
        data = client.parse()
        for i in data:
            message_type = str(i[0])
            data_dicts= i[1]
            if message_type == "1":
                shared["state"] = "send"
            elif message_type == "2":
                shared["state"] = "register_done"
            elif message_type == "5":
                shared["state"] = "error"
            
            print(data_dicts.get("sender") + ":", data_dicts.get("message"))

def send(message_type, body, sock):
    json_str = dumps(body)
    data_bytes = json_str.encode('utf-8') 
    length_prefix = len(data_bytes).to_bytes(4, "big")
    if type(message_type) != bytes:
        message_type = int(message_type).to_bytes(1, "big")
    data = length_prefix + message_type + data_bytes
    sock.sendall(data)

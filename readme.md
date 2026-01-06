# Python Select Chat

A terminal-based chat application built with Python using low-level TCP sockets and select for non-blocking I/O.

## Features
- Terminal-based client and server
- TCP socket communication
- Non-blocking socket monitoring using select
- Dedicated daemon thread for receiving and parsing messages
- Targeted messaging between clients (no global broadcast)
- Online user tracking
- Unit tests for message parsing and handler logic

## Tech Stack
- Python 3
- socket (standard library)
- select
- threading
- pytest
- pytest-mock

## Architecture
- Server and client are separate programs
- Code is structured using `Client` and `Server` classes
- The server uses `select` to monitor socket readability
- A daemon thread handles receiving, parsing, and printing incoming data
- The main loop manages:
  - Client registration
  - Online user list
  - Message routing between specific clients
- Client class is responsible for reading and parsing messages
- Server class contains a handler method for routing messages

## Testing
- Unit tests written with pytest
- Mocks used to simulate socket input and server behavior
- Tests cover:
  - Client message parsing
  - Server handler logic

## Getting Started

### Run Server
```bash
python3 server.py
```
### Run Client
```bash
python3 client.py
```

#!/usr/bin/env python3

import selectors
import socket
import traceback
import libserver


class AppServer():

    def __init__(self, host, port):
        self.sel = selectors.DefaultSelector()
        self.host, self.port = host, port
        self.lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Avoid bind() exception: OSError: [Errno 48] Address already in use
        self.lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.lsock.bind((host, port))
        self.lsock.listen()
        print(f"Listening on {(self.host, self.port)}")
        self.lsock.setblocking(False)
        self.sel.register(self.lsock, selectors.EVENT_READ, data=None)
        self.running_trhead = True
        self.mesages_queue = list()

    def accept_wrapper(self, sock):
        conn, addr = sock.accept()  # Should be ready to read
        print(f"Accepted connection from {addr}")
        conn.setblocking(False)
        message = libserver.Message(self.sel, conn, addr)
        self.sel.register(conn, selectors.EVENT_READ, data=message)


    def action(self):
        events = self.sel.select(timeout=None)
        for key, mask in events:
            if key.data is None:
                self.accept_wrapper(key.fileobj)
            else:
                message = key.data
                try:
                    message.process_events(mask)
                    if message.message_ready:
                        self.mesages_queue.append(message.get_message())
                except Exception:
                    print(f"Main: Error: Exception for {message.addr}:\n"
                          f"{traceback.format_exc()}"
                          )
                    message.close()
    def close(self):
        self.sel.close()


if __name__ == "__main__":
    server = AppServer('127.0.0.1', 65432)
    try:
        while True:
            server.action()
    except KeyboardInterrupt:
        print("Caught keyboard interrupt, exiting")
    finally:
        server.close()
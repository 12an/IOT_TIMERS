import selectors
from  datetime import time as tm
import proto_message_pb2 as ProtoMessage

class Message:
    def __init__(self, selector, sock, addr):
        self.selector = selector
        self.sock = sock
        self.addr = addr
        self._recv_buffer = b""
        self._send_buffer = b""
        self._protobuff_len = None
        self.protobuffheader = None
        self.request = None
        self.response_created = False
        self.message_received = dict()
        self.message_ready = False

    def _set_selector_events_mask(self, mode):
        """Set selector to listen for events: mode is 'r', 'w', or 'rw'."""
        if mode == "r":
            events = selectors.EVENT_READ
        elif mode == "w":
            events = selectors.EVENT_WRITE
        elif mode == "rw":
            events = selectors.EVENT_READ | selectors.EVENT_WRITE
        else:
            raise ValueError(f"Invalid events mask mode {mode!r}.")
        self.selector.modify(self.sock, events, data=self)

    def _read(self):
        try:
            # Should be ready to read
            data = self.sock.recv(4096)
        except BlockingIOError:
            # Resource temporarily unavailable (errno EWOULDBLOCK)
            pass
        else:
            if data:
                self._recv_buffer += data
            else:
                raise RuntimeError("Peer closed.")

    def _write(self):
        if self._send_buffer:
            try:
                # Should be ready to write
                sent = self.sock.send(self._send_buffer)
            except BlockingIOError:
                # Resource temporarily unavailable (errno EWOULDBLOCK)
                pass
            else:
                self._send_buffer = self._send_buffer[sent:]
                # Close when the buffer is drained. The response has been sent.
                if sent and not self._send_buffer:
                    self.close()

    def process_events(self, mask):
        if mask & selectors.EVENT_READ:
            self.read()
        if mask & selectors.EVENT_WRITE:
            self.write()

    def read(self):
        self._read()

        if self._protobuff_len is None:
            self.process_protoheader()

        if self._protobuff_len is not None:
            if self.protobuffheader is None:
                self.process_protobuffheader()


    def write(self):
        if self.request:
            if not self.response_created:
                self.create_response()

        self._write()

    def close(self):
        try:
            self.selector.unregister(self.sock)
        except Exception as e:
            print(
                f"Error: selector.unregister() exception for "
                f"{self.addr}: {e!r}"
            )

        try:
            self.sock.close()
        except OSError as e:
            print(f"Error: socket.close() exception for {self.addr}: {e!r}")
        finally:
            # Delete reference to socket object for garbage collection
            self.sock = None

    def process_protoheader(self):
        hdrlen = 4
        if len(self._recv_buffer) >= hdrlen:
            decoding = self._recv_buffer[:hdrlen].decode("utf-8")
            #by 2 because one bythe is fill with 0, i.e 08 0a
            self._protobuff_len = int(decoding, 16) * 2
            self._recv_buffer = self._recv_buffer[hdrlen:]

    def process_protobuffheader(self):
        hdrlen = self._protobuff_len
        if len(self._recv_buffer) >= hdrlen:
            self.protobuffheader = True
            data = self._recv_buffer[:hdrlen].decode("utf-8")
            self._recv_buffer = self._recv_buffer[hdrlen:]
            self.request = ProtoMessage.Device()
            self.request.ParseFromString(bytes.fromhex(data))
            device_id = str(self.request.device_ID)
            self.message_received = {"Name":"Timer_" + device_id,
                                     "Running_Time": tm(self.request.hour,
                                                     self.request.minute,
                                                     self.request.second)
                                     }
            self.message_ready = True
            # Set selector to listen for write events, we're done reading.
            self._set_selector_events_mask("w")

    def get_message(self):
        self.message_ready = False
        return self.message_received

    def create_response(self):
        self.response_created = True
        self._send_buffer = bytes("k", 'utf-8')
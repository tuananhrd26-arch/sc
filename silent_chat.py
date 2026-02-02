import socket
import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from tkinter import messagebox
import sys

PORT = 5000
BUFFER = 1024


class SilentChat:
    def __init__(self, is_server, host):
        self.root = tk.Tk()
        self.root.title("Silent Chat")
        self.root.geometry("260x210")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.text = ScrolledText(self.root, state="disabled", wrap="word")
        self.text.place(x=5, y=5, width=250, height=150)

        self.entry = tk.Entry(self.root)
        self.entry.place(x=5, y=165, width=190, height=25)
        self.entry.bind("<Return>", self.send)

        self.btn = tk.Button(self.root, text="Send", command=self.send)
        self.btn.place(x=200, y=165, width=55, height=25)

        self.entry.focus()

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        try:
            if is_server:
                self.sock.bind((host, PORT))
                self.sock.listen(1)
                self.log("Waiting for connection...")
                self.conn, _ = self.sock.accept()
                self.log("Connected!")
            else:
                self.sock.connect((host, PORT))
                self.conn = self.sock
                self.log("Connected to server!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            sys.exit()

        self.running = True
        threading.Thread(target=self.receive_loop, daemon=True).start()
        self.root.mainloop()

    def log(self, msg):
        self.text.config(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.config(state="disabled")

    def send(self, event=None):
        msg = self.entry.get().strip()
        if msg:
            try:
                self.conn.send(msg.encode())
                self.log("You: " + msg)
                self.entry.delete(0, "end")
            except:
                self.log("⚠ Connection lost")

    def receive_loop(self):
        while self.running:
            try:
                msg = self.conn.recv(BUFFER).decode()
                if msg:
                    self.log("Peer: " + msg)
            except:
                break

    def on_close(self):
        self.running = False
        try:
            self.conn.close()
            self.sock.close()
        except:
            pass
        self.root.destroy()


def main():
    mode = input("Server or Client? (s/c): ").lower()
    if mode == "s":
        SilentChat(True, "0.0.0.0")
    else:
        ip = input("Server IP: ")
        SilentChat(False, ip)


if __name__ == "__main__":
    main()

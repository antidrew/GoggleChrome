import socket
import ssl
from urllib.parse import urljoin


class URL:
    def __init__(self, address):
        self.scheme, rest = address.split("://", 1)
        assert self.scheme in ["http", "https"], "Only http and https work"
        self.host, _, path = rest.partition("/")
        self.path = "/" + path.split("#")[0]
        self.port = 443 if self.scheme == "https" else 80
        if ":" in self.host:
            self.host, port = self.host.split(":", 1)
            self.port = int(port)

    def __str__(self):
        port = "" if self.port in [80, 443] else f":{self.port}"
        return f"{self.scheme}://{self.host}{port}{self.path}"

    def join(self, link):
        return URL(urljoin(str(self), link))

    def request(self):
        s = socket.create_connection((self.host, self.port), timeout=10)
        if self.scheme == "https":
            s = ssl.create_default_context().wrap_socket(s, server_hostname=self.host)

        s.sendall((
            f"GET {self.path} HTTP/1.0\r\n"
            f"Host: {self.host}\r\n"
            "Connection: close\r\n"
            "User-Agent: goggle-chrome\r\n"
            "\r\n"
        ).encode())

        response = s.makefile("r", encoding="utf8", errors="replace", newline="\r\n")
        response.readline()  # HTTP/1.0 200 OK
        headers = {}
        while (line := response.readline()) not in ["\r\n", ""]:
            name, value = line.split(":", 1)
            headers[name.lower()] = value.strip()

        if "location" in headers:  # the page moved
            return self.join(headers["location"]).request()
        return self, response.read()

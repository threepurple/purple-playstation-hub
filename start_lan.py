"""Start the Purple PlayStation Hub FastAPI server for a home Wi-Fi LAN."""
from __future__ import annotations

import os
import socket
import sys


def lan_ip() -> str:
    """Find the IPv4 address used for outbound routing without sending data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))  # TEST-NET; UDP connect only selects a route.
        address = sock.getsockname()[0]
        if address and not address.startswith("127."):
            return address
    except OSError:
        pass
    finally:
        sock.close()
    return "127.0.0.1"


def main() -> None:
    try:
        import uvicorn
    except ImportError:
        print("Faltam dependências. No terminal, execute: python -m pip install -r requirements.txt")
        raise SystemExit(1)

    host_ip = lan_ip()
    port = int(os.getenv("PORT", "8000"))
    print("Purple PlayStation Hub — servidor LAN")
    print(f"No computador anfitrião, abra: http://127.0.0.1:{port}")
    if host_ip == "127.0.0.1":
        print("Não consegui detectar o IP do Wi-Fi. Confira a conexão e o IP local do computador.")
    else:
        print(f"Na TV/computador e nos celulares da mesma rede Wi-Fi, abra: http://{host_ip}:{port}")
    print("Mantenha esta janela aberta enquanto joga. Use só em uma rede privada de confiança.\n")
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)


if __name__ == "__main__":
    main()

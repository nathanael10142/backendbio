import socket

def test_tcp():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('0.0.0.0', 7660))
    server.listen(1)
    print("[*] TEST TCP : En attente sur le port 7660...")
    
    try:
        conn, addr = server.accept()
        print(f"[!] CONNEXION RÉUSSIE : {addr}")
        data = conn.recv(1024)
        print(f"[DATA] : {data}")
        conn.close()
    except Exception as e:
        print(f"Erreur : {e}")

test_tcp()
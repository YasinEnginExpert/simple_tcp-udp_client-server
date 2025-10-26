import socket
import time
import threading
import os


UDP_IP = "127.0.0.1"
UDP_PORT = 10000
seq_num = 0
timedelta = 0

# Mesaj türleri
KeepAlive = "Hello!"
ACK = "OK"

# INFO türleri
Success = "✓"
fail = "X"

# Simulasyon saatimiz
_sim_time = 0.0
_sim_lock = threading.Lock()
_clock_running = True


def sim_clock(tick=0.01, speed=1.0):
    """
    - Arka planda çalişan simule saat.
    - tick: gerçek saniye cinsinden uyku süresi (örn 0.01s)
    - speed: her tick'te eklenecek simule saniye
      (örn speed=2 -> sim zaman 2x hiz)
    """
    global _sim_time
    while _clock_running:
        time.sleep(tick)
        with _sim_lock:
            _sim_time += tick * speed


def get_sim_time():
    with _sim_lock:
        return _sim_time


def fmt_sim_time(s):
    # s: saniye cinsinden float -> HH:MM:SS.mmm
    hours = int(s // 3600) % 24
    minutes = int((s % 3600) // 60)
    seconds = int(s % 60)
    ms = int((s - int(s)) * 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02}.{ms:03}"


# Başlat: daemon thread, program kapanınca otomatik sonlanır
clock_thread = threading.Thread(target=sim_clock, args=(0.01, 1.0),
                                daemon=True)
clock_thread.start()

print(f"UDP target IP : {UDP_IP}")
print(f"UDP target port : {UDP_PORT}")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("", 0))

while True:
    msg = input("Type your message and press Enter\nCommands:"
                "[exit] to quit, [clear] to clear screen :")
    if msg.lower() in ["exit", "quit", "q", "cik"]:
        print("\nProgram will now terminate")
        break
    elif msg.lower() in ["clear", "clr", "temizle"]:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"UDP Target IP   : {UDP_IP}")
        print(f"UDP Target Port : {UDP_PORT}\n")
        continue

    seq_num += 1
    sock.sendto(msg.encode("utf-8"), (UDP_IP, UDP_PORT))
    send_ts = get_sim_time()

    sock.settimeout(2)  # Iki saniye boyunca cevap beklenir.
    try:
        data, addr = sock.recvfrom(1024)
        recv_ts = get_sim_time()
        timedelta = recv_ts - send_ts
        print(
            f"SEQ={seq_num} | MES={data.decode()} | "
            f"DEST={UDP_IP}:{sock.getsockname()[1]} | "
            f"SRC={UDP_IP}:{UDP_PORT} | INF={Success} | "
            f"SENT={fmt_sim_time(send_ts)} | "
            f"RECV={fmt_sim_time(recv_ts)} | "
            f"Δ={timedelta*1000:.2f} ms"
        )

    except socket.timeout:
        recv_ts = get_sim_time()
        timedelta = recv_ts - send_ts
        print(
            f"SEQ={seq_num} | MES=N/A | "
            f"DEST={UDP_IP}:{sock.getsockname()[1]} | "
            f"SRC={UDP_IP}:{UDP_PORT} | INF={fail} | "
            f"SENT={fmt_sim_time(send_ts)} | "
            f"RECV={fmt_sim_time(recv_ts)} | "
            f"Δ={timedelta*1000:.2f} ms"
        )

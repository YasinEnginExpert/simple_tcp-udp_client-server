import socket
import random
import time
import threading

# Mesaj türleri
ACK = "ACK"
Success = "✓"
Fail = "X"

UDP_IP = "127.0.0.1"
UDP_PORT = 10000

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
seq_num = 0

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

print(f"Listening on {UDP_IP}:{UDP_PORT} ...\n")

while True:
    data, addr = sock.recvfrom(1024)
    if data.decode("utf-8").strip().lower() == "serverquite":
        print("\nServer requested termination. Closing client...")
        break
    edata = data.decode("utf-8")
    modifdata = edata.capitalize()

    recv_ts = get_sim_time()
    seq_num += 1  # count all messages

    # Simulate random packet loss => sadece göstermelik
    if random.random() > 0.5:
        print(f"SEQ={seq_num} | MES={modifdata} | "
              f"DEST={UDP_IP}:{UDP_PORT} | SRC={addr[0]}:{addr[1]} | "
              f"INF={Fail} | SENT=---------| RECV={fmt_sim_time(recv_ts)} ")
        continue

    # ACK gönderilmeden önce küçük gecikme simülasyonu (realistic delay)
    delay = random.uniform(0.02, 0.10)
    time.sleep(delay)

    sock.sendto((ACK + " : " + modifdata).encode("utf-8"), addr)
    send_ts = get_sim_time()
    delta = send_ts - recv_ts

    print(f"SEQ={seq_num} | MES={modifdata} | "
          f"DEST={UDP_IP}:{UDP_PORT} | "
          f"SRC={addr[0]}:{addr[1]} | INF={Success} | "
          f"SENT={fmt_sim_time(send_ts)} | "
          f"RECV={fmt_sim_time(recv_ts)} | "
          f"ΔProc={delta*1000:.2f} ms"
          )

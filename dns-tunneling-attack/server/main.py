from threading import Thread
from objects.QueriesManager import QueriesManager

host = '172.23.0.23'
port = 53

# server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# server_socket.bind((host, port))

# hacker_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# hacker_socket.bind((host, 3000))
# hacker_socket.listen(1)
# hacker, _ = hacker_socket.accept()

try:
    query_manager = QueriesManager()
    mainthread = Thread(target=query_manager.start, args=(host, port))
    mainthread.start()
    
except KeyboardInterrupt:
    print("Server stoped.")

finally:
    query_manager.close()
    # server_socket.close()
    # hacker.close()
    # hacker_socket.close()
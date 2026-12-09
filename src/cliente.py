import socket
import threading


SERVER_IP = "172.25.112.1" 
SERVER_PORT = 5555
MESSAGE_ENDING = "\n"
ENCODING = "utf-8"


def send_message(connection, message):
    """Envia uma mensagem de texto terminada pelo separador do protocolo."""
    connection.sendall((message + MESSAGE_ENDING).encode(ENCODING))


def receive_messages(connection, stop_event):
    try:
        with connection.makefile("r", encoding=ENCODING) as server_stream:
         for message in server_stream:
              message = message.rstrip("\r\n")
              if message:
                 print(f"\nServidor: {message}")

        if not stop_event.is_set():
            print("\nO servidor encerrou a conexão.")
    except OSError as error:
        if not stop_event.is_set():
            print(f"\nErro ao receber mensagens do servidor: {error}")
    finally:
        stop_event.set()


def main():
    player_name = input("Digite seu nome: ").strip()
    if not player_name:
      print("O nome não pode ficar vazio.")
      return

    try:
        connection = socket.create_connection(
            (SERVER_IP, SERVER_PORT), timeout=10
        )
        connection.settimeout(None)
    except OSError as error:
        print(f"Não foi possível conectar ao servidor: {error}")
        return

    stop_event = threading.Event()
    receiver = threading.Thread(
        target=receive_messages,
        args=(connection, stop_event),
        daemon=True,
    )

    try:
        send_message(connection, player_name)
        receiver.start()
        print("Conectado. Digite uma letra, uma palavra, DICA ou SAIR.")

        while not stop_event.is_set():
         try:
                command = input("> ").strip()
         except (EOFError, KeyboardInterrupt):
                command = "SAIR"
                print()

         if stop_event.is_set():
                break

         normalized_command = command.upper()
         if normalized_command == "SAIR":
                send_message(connection, "SAIR")
                break
         elif normalized_command == "DICA":
                send_message(connection, "DICA")
         elif len(command) == 1 and command.isalpha():
                send_message(connection, f"LETRA;{normalized_command}")
         elif normalized_command.startswith("LETRA;"):
                letter = command.partition(";")[2].strip()
                if len(letter) == 1 and letter.isalpha():
                    send_message(connection, f"LETRA;{letter.upper()}")
                else:
                    print("Use LETRA;<letra> com uma única letra.")
         elif normalized_command.startswith("PALAVRA;"):
                answer = command.partition(";")[2].strip()
                if answer:
                    send_message(connection, f"PALAVRA;{answer}")
                else:
                    print("Use PALAVRA;<resposta> com uma resposta.")
         else:
                if command:
                    send_message(connection, f"PALAVRA;{command}")
                else:
                    print("Digite uma letra, uma palavra, DICA ou SAIR.")
    except OSError as error:
        print(f"Erro na comunicação com o servidor: {error}")
    finally:
        stop_event.set()
        try:
            connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        connection.close()


if __name__ == "__main__":
    main()

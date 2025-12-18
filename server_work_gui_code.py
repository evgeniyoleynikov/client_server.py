import asyncio
import os
import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
import threading

HTML_FILE1 = "page1.html"
HTML_FILE2 = "page2.html"
HTML_FILE_NOTHING = "nothing_found.html"
stop_server = None
main_loop = None


#для начала напишем логику поведения сервера
async def handle_client(reader:asyncio.StreamReader,writer:asyncio.StreamWriter):
    try:
        data = await reader.read(1024)
        message = data.decode()
        request_line = message.splitlines()[0]
        method, path, _ = request_line.split();
        #print(f"method: {method}, path: {path}");
        mm_out.insert(tk.END, f"method: {method}, path: {path}\n");
        if path == "/hello": #у нас запрсили hello
            #print(f"path: {path}");
            if os.path.isfile(HTML_FILE1):
                with open(HTML_FILE1, "r") as f:
                    html = f.read()
                    #print(f"html: {html}")
                    #mm_out.insert(tk.END, f"html: {html}\n");
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html\r\n"
                f"Content-Length: {len(html.encode("utf-8"))}\r\n"
                "\r\n"
                f"{html}"
            )

        elif path == "/world": #у нас запросили вторую страничку
            if os.path.isfile(HTML_FILE2):
                with open(HTML_FILE2, "r") as f:
                    html = f.read()

            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html\r\n"
                f"Content-Length: {len(html.encode("utf-8"))}\r\n"
                "\r\n"
                f"{html}"
            )

        else:
            #это если прислали что-либо другое, отличное от страниц
            if os.path.isfile(HTML_FILE_NOTHING):
                with open(HTML_FILE_NOTHING, "r") as f:
                    html = f.read()

            response = (
                "HTTP/1.1 404 Not Found\r\n"
                "Content-Type: text/html\r\n"
                f"Content-Length: {len(html.encode("utf-8"))}\r\n"
                "\r\n"
                f"{html}"
            )
        mm_out.insert(tk.END, f"response: {response}\n");
        writer.write(response.encode("utf-8"))
        await writer.drain()


    except Exception as e:
        print(f"Ошибка при работе сервера {e}")
    finally:
        writer.close()
        await writer.wait_closed();

async def main():
    global stop_server, main_loop
    user_port = port.get();
    #проверим на правильность ввода порта
    try:
        user_port = int(user_port);
    except ValueError:
        mm_out.insert(tk.END, "Порт введен неправильно. "
                              "По умлчанию используем значение 8080\n")
        user_port = 8080;
        port.set(user_port);

    mm_out.insert(tk.END, f"port: {user_port}\n");
    main_loop = asyncio.get_running_loop()
    stop_server = asyncio.Event()
    server = await asyncio.start_server(handle_client, host="127.0.0.1", port=user_port);
    addr = server.sockets[0].getsockname()
    mm_out.insert(tk.END, f"Сервер запущен и работает по адресу: {addr}\n")
    bt_start.config(state=tk.DISABLED)
    bt_stop.config(state=tk.NORMAL)
    #print(f"Сервер запущен и работает по адресу: {addr}")

    server_worker=asyncio.create_task(server.serve_forever())

    await stop_server.wait()
    server.close();
    await server.wait_closed();
    server_worker.cancel()
    stop_server.clear()
    mm_out.insert(tk.END, "Сервер завершил свою работу...\n")
    bt_start.config(state=tk.NORMAL)
    bt_stop.config(state=tk.DISABLED)
#-----------------------------------------------------------------------------------
def start_http_server():
    asyncio.run(main())


def stop_http_server():
    if main_loop and stop_server:
        main_loop.call_soon_threadsafe(stop_server.set)


def start_server_thread():
    threading.Thread(target=start_http_server, daemon=True).start()

#-----------------------------------------------------------------------------------
#теперь сконструируем несложный интерфейс
root = tk.Tk()
root.resizable(False, False)
root.title("Асинхронный сервер")
frame = tk.Frame(root)
frame.pack()
#Теперь две кнопки окно для считывания порта
bt_start = tk.Button(frame, text="Старт сервера", state=tk.NORMAL, command=start_server_thread)
bt_start.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

bt_stop = tk.Button(frame, text = "Стоп сервер", state=tk.DISABLED, command=stop_http_server)
bt_stop.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
#теперь метка для порта
lb_port = tk.Label(frame, text="Порт: ")
lb_port.grid(row = 0, column = 2, padx = 10, pady = 10)
#теперь елемент для ввода текста
port = tk.StringVar(value="8080")
ed_port = tk.Entry(frame, textvariable = port)
ed_port.grid(row = 0, column = 3, padx = 10, pady = 10)
#Теперь тут у нас будет для вывода сообщений и отладочной информации по работе сервера
mm_out = tk.scrolledtext.ScrolledText(frame, width = 100, height = 100)
mm_out.grid(row = 1, columnspan=4, padx = 10, pady = 10)
mm_out.delete("1.0", tk.END)


#-----------------------------------------------------------------------------------
#Теперь запустим оконную программу
root.mainloop()
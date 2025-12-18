import asyncio;
import tkinter as tk;
from tkinter.scrolledtext import ScrolledText;
import threading
import webview

#асинхронная функция для Get- запроса
async def get_http(host:str, port: int,  path:str="/")->str:
    reader, writer = await asyncio.open_connection(host=host, port=port);
    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"Connection: close\r\n"
        "\r\n"
    )
    writer.write(request.encode("utf-8"))
    await writer.drain()

    response_data=[];
    while True:
        piece = await reader.read(1024);
        if not piece:
            break;
        response_data.append(piece);

    writer.close();
    await writer.wait_closed();
    raw_response = b"".join(response_data);
    decoded = raw_response.decode("utf-8", errors="replace");
    print(f"decoded: {decoded}");
    return decoded;

#отримання тела ответа от сервера
def extract_html(response:str)->str:
    parts = response.split("\r\n\r\n", maxsplit=1);
    if len(parts) == 2:
        return parts[1];
    return response;



#основная асинхронная функция
def main():
    #получение http - ответа
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    print("Клиент готов поработать!!!");
    while True:
        try:
            port = int(input("Укажите порт: "));
        except:
            print("Ошибка, буду использвать порт 9000")
            port = 9000;
        #теперь путь
        path = input("Введите путь к файлу:/").strip();
        if len(path) == 0:
            print("Путь не может быть пустым...")
            continue;
        if not path.startswith("/"):
            path = "/"+path;

        try:
            response = loop.run_until_complete(get_http("localhost", port, path=path));
            body = extract_html(response);
            print(body);
            webview.create_window(
                title="Html",
                html=body,
                width=800,
                height=600,

            )

        except Exception as e:
            print(f"Ошибка при отправке запроса...{e}");
            continue;


#запуск для проверки работы
if __name__ == "__main__":
    main_window = webview.create_window(
        'Клиент 1.0',
        html='<h1>Готов к работе</h1><p>Используйте консоль для работы браузера.</p>'
    )
    serv_thread = threading.Thread(target=main, daemon=True);
    serv_thread.start();

    webview.start()




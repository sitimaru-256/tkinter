import tkinter as tk
import serial.tools.list_ports
import serial

root = tk.Tk()
root.state('zoomed')
root.title("制御パネル")

canvas = tk.Canvas(root, bg="#444444", width=1920, height=1080)
canvas.pack()
canvas.create_rectangle(50, 44, 450, 888, fill="#222222", width=0)

font_style = ("Bahnschrift Light Condensed", 35)

texts = ["B7","B6","B5","B4","B3","B2","B1","N","P1","P2","P3","P4"]

for i, text in enumerate(texts):
    label = tk.Label(root, fg="#ffffff",bg="#222222", text=text, font=font_style)
    label.place(x=250, y=80 + i * 70, anchor="center")

canvas.create_rectangle(50, 46, 450, 115, outline="#ffffff", width=5, tag="cursor")

font_style = ("Noto Sans JP DemiLight", 50)
label = tk.Label(root, fg="#ffffff",bg="#444444", text="モーター回転数", font=font_style)
label.place(x=800, y=200, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="直流電圧利用率", font=font_style)
label.place(x=800, y=400, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="変調波周波数", font=font_style)
label.place(x=800, y=600, anchor="center")

font_style = ("Verdana", 70)
label = tk.Label(root, fg="#ffffff",bg="#444444", text="rpm", font=font_style)
label.place(x=1500, y=200, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="%", font=font_style)
label.place(x=1500, y=400, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="Hz", font=font_style)
label.place(x=1500, y=600, anchor="center")

def key_event(e):
    key = e.keysym
    x1, y1, x2, y2 = canvas.coords("cursor")
    if key == "w" and y1>60:
        y1 -= 70
        y2 -= 70
    if key == "s" and y1<780:
        y1 += 70
        y2 += 70
    canvas.coords("cursor", x1, y1, x2, y2)

def refresh_serial_ports():
    global port_val
    ports = serial.tools.list_ports.comports()
    port_names = [port.device for port in ports]
    port_val.set('')
    port_menu["menu"].delete(0, tk.END)
    for port_name in port_names:
        port_menu["menu"].add_command(label=port_name, command=tk._setit(port_val, port_name))

port_val = tk.StringVar(root)
port_menu = tk.OptionMenu(root, port_val, '')
port_menu.place(x=0, y=0)
port_menu["menu"].configure(postcommand=refresh_serial_ports)

root.bind("<KeyPress>", key_event)

root.mainloop()

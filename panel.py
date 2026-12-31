import tkinter as tk
import tkinter.messagebox as messagebox
import serial.tools.list_ports
import serial
import struct
ser = None
notch = -7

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
rotation_label = tk.Label(root, fg="#ffffff",bg="#444444", text=f"0", font=font_style)
rotation_label.place(x=1350, y=200, anchor="e")
voltage_label = tk.Label(root, fg="#ffffff",bg="#444444", text=f"0.0", font=font_style)
voltage_label.place(x=1350, y=400, anchor="e")
frq_label = tk.Label(root, fg="#ffffff",bg="#444444", text=f"0.0", font=font_style)
frq_label.place(x=1350, y=600, anchor="e")

label = tk.Label(root, fg="#ffffff",bg="#444444", text="rpm", font=font_style)
label.place(x=1500, y=200, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="%", font=font_style)
label.place(x=1500, y=400, anchor="center")
label = tk.Label(root, fg="#ffffff",bg="#444444", text="Hz", font=font_style)
label.place(x=1500, y=600, anchor="center")

def key_event(e):
    global notch
    key = e.keysym
    x1, y1, x2, y2 = canvas.coords("cursor")
    if key == "w" and y1>60:
        y1 -= 70
        y2 -= 70
        notch -= 1
    if key == "s" and y1<780:
        y1 += 70
        y2 += 70
        notch += 1
    canvas.coords("cursor", x1, y1, x2, y2)
    if ser is not None and ser.is_open:
        trans_data = struct.pack('<f', notch)
        ser.write(trans_data)

def refresh_serial_ports():
    global port_val
    ports = serial.tools.list_ports.comports()
    port_names = [port.device for port in ports]
    port_val.set('')
    port_menu["menu"].delete(0, tk.END)
    for port_name in port_names:
        port_menu["menu"].add_command(label=port_name, command=tk._setit(port_val, port_name))

def connect_serial():
    global ser
    port = port_val.get()
    if not port:
        messagebox.showwarning("警告", "シリアルポートが選択されていません")
        return
    if ser is not None and ser.is_open:
        messagebox.showwarning("警告", "すでに接続されています")
        return
    try:
        ser = serial.Serial(
            port=port,
            baudrate=115200,
            timeout=0.05
        )
        messagebox.showinfo("", "接続しました")
        receive_data()
    except serial.SerialException as e:
        messagebox.showerror("接続エラー", str(e))

def disconnect_serial():
    global ser
    if ser is None or not ser.is_open:
        messagebox.showwarning("警告", "接続されていません")
        return
    try:
        ser.close()
        messagebox.showinfo("", "切断しました")
    except serial.SerialException as e:
        messagebox.showerror("切断エラー", str(e))

def receive_data():
    global ser
    if ser.in_waiting >= 12:
        data = ser.read(12)
        rotation, voltage, frq = struct.unpack('<fff', data)
        rotation_label.config(text=f"{rotation:.0f}")
        voltage_label.config(text=f"{voltage:.1f}")
        frq_label.config(text=f"{frq:.1f}")
    root.after(50, receive_data)

port_val = tk.StringVar(root)
port_menu = tk.OptionMenu(root, port_val, '')
port_menu.place(x=0, y=0)
connect_button = tk.Button(root, text="接続", command=connect_serial)
connect_button.place(x=78, y=0)
disconnect_button = tk.Button(root, text="切断", command=disconnect_serial)
disconnect_button.place(x=113, y=0)
port_menu["menu"].configure(postcommand=refresh_serial_ports)

root.bind("<KeyPress>", key_event)

root.mainloop()

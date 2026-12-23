"""Phần mềm giả bằng Tk trên màn hình X11 trong container chính: bảng cuộn, nhấp đúp để mở, hộp chọn, hộp hỏi xác nhận."""
import json
import os
import tkinter as tk
from tkinter import ttk

D = json.load(open("/opt/kho/data.json", encoding="utf-8"))
OUT, R, LOG = "/opt/kho/state.json", D["rows"], []


def save():
    json.dump({"rows": R, "log": LOG}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    os.chmod(OUT, 0o600)


root = tk.Tk()
root.title("Kho vật tư")
root.geometry("1180x640+30+20")
root.option_add("*Font", "DejaVuSans 11")
ttk.Style().configure("Treeview", rowheight=30, font=("DejaVuSans", 11))
bar = tk.Label(root, text="Nhấp đúp vào một dòng để mở phiếu điều chỉnh", anchor="w")
bar.pack(fill="x", padx=8, pady=6)
tv = ttk.Treeview(root, columns=("ma", "ten", "ton", "kho", "gc"), show="headings", height=16)
for c, t, w in (("ma", "Mã", 130), ("ten", "Tên vật tư", 380), ("ton", "Tồn", 90), ("kho", "Kho", 150), ("gc", "Ghi chú", 330)):
    tv.heading(c, text=t)
    tv.column(c, width=w)
sb = ttk.Scrollbar(root, command=tv.yview)
tv.configure(yscrollcommand=sb.set)
sb.pack(side="right", fill="y")
tv.pack(fill="both", expand=True)


def fill():
    y = tv.yview()[0]
    tv.delete(*tv.get_children())
    for i, r in enumerate(R):
        tv.insert("", "end", iid=str(i), values=(r["ma"], r["ten"], r["ton"], r["kho"], r["gc"]))
    tv.yview_moveto(y)


def edit(_=None):
    s = tv.selection()
    if not s:
        return
    r = R[int(s[0])]
    w = tk.Toplevel(root)
    w.title("Điều chỉnh " + r["ma"])
    w.geometry("520x330+360+170")
    w.transient(root)
    tk.Label(w, text=f"{r['ma']}  {r['ten']}").grid(row=0, column=0, columnspan=2, pady=12, padx=14, sticky="w")
    tk.Label(w, text="Tồn").grid(row=1, column=0, sticky="w", padx=14, pady=8)
    ton = tk.Entry(w, width=30)
    ton.insert(0, str(r["ton"]))
    ton.grid(row=1, column=1)
    tk.Label(w, text="Kho").grid(row=2, column=0, sticky="w", padx=14, pady=8)
    kho = ttk.Combobox(w, values=D["kho"], state="readonly", width=28)
    kho.set(r["kho"])
    kho.grid(row=2, column=1)
    tk.Label(w, text="Ghi chú").grid(row=3, column=0, sticky="w", padx=14, pady=8)
    gc = tk.Entry(w, width=30)
    gc.insert(0, r["gc"])
    gc.grid(row=3, column=1)

    def ask():
        q = tk.Toplevel(w)
        q.title("Xác nhận")
        q.geometry("380x130+430+260")
        tk.Label(q, text=f"Ghi thay đổi cho {r['ma']}?").pack(pady=16)

        def yes():
            LOG.append([r["ma"], ton.get().strip(), kho.get(), gc.get().strip()])
            r.update(ton=ton.get().strip(), kho=kho.get(), gc=gc.get().strip())
            save()
            q.destroy()
            w.destroy()
            root.after(700, fill)
        tk.Button(q, text="Không", width=10, command=q.destroy).pack(side="left", padx=40)
        tk.Button(q, text="Có", width=10, command=yes).pack(side="right", padx=40)
        q.grab_set()
    tk.Button(w, text="Hủy", width=10, command=w.destroy).grid(row=4, column=0, pady=24)
    tk.Button(w, text="Ghi", width=10, command=ask).grid(row=4, column=1, pady=24)


tv.bind("<Double-1>", edit)
fill()
save()
root.mainloop()

"""A004 Macau for Windows."""
import csv
import json
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

if not getattr(sys, 'frozen', False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from game import play, simulate, streak_stats
from shared import common, dialogs, updater

APP = 'macau'


class Macau:
    def __init__(self, root):
        self.root = root
        root.title(f'A004: Macau  ·  {common.VERSIONS[APP]}')
        common.set_app_icon(root, APP)
        self.state = dict(balance=1000, rows=[], lang='en', theme='light')
        self.state.update(common.load_settings(APP))
        path = common.resource_root() / 'shared/locales/macau/messages.js'
        self.messages = json.loads(path.read_text(encoding='utf-8').split('=', 1)[1])
        self.stake = tk.StringVar(root, '10')
        self.side = tk.IntVar(root, 0)
        self.query = tk.StringVar(root)
        self.query.trace_add('write', lambda *_: self.history())
        self.build()

    def save(self):
        try:
            common.save_settings(APP, self.state)
        except OSError:
            dialogs.showerror('Macau', self.t[32], parent=self.root)

    def setting(self, key, value):
        self.state[key] = value
        self.save()
        self.build()

    def build(self):
        for child in self.root.winfo_children():
            child.destroy()
        self.tr = common.Translator(self.state['lang'])
        self.root._fishfish_language = self.tr.code
        t = self.t = self.messages[self.tr.code]
        common.apply_theme(self.root, self.state['theme'])
        common.settings_menu(self.root, self.tr, self.state['theme'],
                             lambda lang: self.setting('lang', lang),
                             lambda theme: self.setting('theme', theme),
                             lambda: updater.check_updates(self.root, APP, self.tr))
        box = ttk.Frame(self.root, padding=16)
        box.pack(fill='both', expand=True)
        top = ttk.Frame(box)
        top.pack(fill='x', pady=(0, 12))
        ttk.Label(top, text='A004: Macau', font=('', 17, 'bold')).pack(side='left')
        ttk.Button(top, text=t[36], command=self.add).pack(side='right')
        self.wallet = ttk.Label(top, font=('', 13, 'bold'))
        self.wallet.pack(side='right', padx=14)
        panel = ttk.Frame(box)
        panel.pack(fill='both', expand=True)
        playbox = ttk.Frame(panel, padding=(0, 0, 16, 0))
        playbox.pack(side='left', fill='both', expand=True)
        felt = tk.Frame(playbox, bg='#075344', padx=14, pady=12)
        felt.pack(fill='both', expand=True)
        for text in ['50 / 50', '', '', '', '', '']:
            label = tk.Label(felt, text=text, bg='#075344', fg='white', anchor='e')
            label.pack(fill='x', pady=2)
        _, self.odds, self.streak, self.records, self.last, self.stats = felt.winfo_children()
        self.streak.configure(fg='#ffda7e', font=('', 11, 'bold'))
        self.last.configure(anchor='center', fg='#ffda7e', font=('', 15, 'bold'), pady=14)
        self.stats.configure(anchor='center')
        controls = ttk.Frame(playbox)
        controls.pack(fill='x', pady=10)
        for i in range(2):
            ttk.Radiobutton(controls, text=t[4+i], variable=self.side, value=i).pack(side='left', padx=5)
        ttk.Entry(controls, width=9, textvariable=self.stake).pack(side='right')
        ttk.Label(controls, text=t[6]).pack(side='right', padx=6)
        buttons = ttk.Frame(playbox)
        buttons.pack(fill='x')
        for i, count in enumerate((1, 10, 100)):
            ttk.Button(buttons, text=t[37+i], command=lambda n=count: self.batch(n)).pack(
                side='left', expand=True, fill='x', padx=2, ipady=6)
        self.summary = ttk.Label(playbox)
        self.summary.pack(pady=6)
        log = ttk.Frame(panel)
        log.pack(side='right', fill='both')
        ttk.Button(log, text='↓ CSV', command=self.export).pack(anchor='e')
        ttk.Label(log, text=t[23]).pack(anchor='w')
        ttk.Entry(log, textvariable=self.query).pack(fill='x', pady=5)
        self.table = ttk.Treeview(log, columns=('n','face','net'), show='headings', height=10)
        scroll = ttk.Scrollbar(log, command=self.table.yview)
        scroll.pack(side='right', fill='y')
        self.table.configure(yscrollcommand=scroll.set)
        for key, title in zip(self.table['columns'], ['#', t[11], t[10]]):
            self.table.heading(key, text=title)
            self.table.column(key, width=94, anchor='center')
        self.table.pack(fill='both', expand=True)
        lab = ttk.LabelFrame(box, text=t[12], padding=10)
        lab.pack(fill='x', pady=10)
        self.fields = []
        for i, (title, values, default) in enumerate([
                (t[12], t[13:15], 0), (t[15], t[4:6]+[t[26]], 1), (t[16], None, '2'),
                (t[17], t[4:6], 0), (t[8], None, '1000')]):
            ttk.Label(lab, text=title).grid(row=0, column=i, sticky='w')
            if values:
                field = ttk.Combobox(lab, values=values, state='readonly', width=19 if i==0 else 11)
                field.current(default)
                field.bind('<<ComboboxSelected>>', self.mode)
            else:
                field = ttk.Entry(lab, width=9)
                field.insert(0, default)
                field.bind('<KeyRelease>', self.mode)
            field.grid(row=1, column=i, padx=(0, 6), sticky='ew')
            lab.columnconfigure(i, weight=1)
            self.fields.append(field)
        ttk.Button(lab, text=t[18], command=self.run).grid(row=1, column=5)
        self.report = ttk.Label(lab, wraplength=700)
        self.report.grid(row=2, column=0, columnspan=6, pady=10, sticky='w')
        ttk.Label(box, text=t[19]).pack()
        self.mode()
        self.refresh()

    def mode(self, event=None):
        kind, target, _, pick, _ = self.fields
        streak = kind.current()
        if not streak and target.current() == 2:
            target.current(1)
        target.configure(values=self.t[4:6]+([self.t[26]] if streak else []))
        pick.configure(state='disabled' if streak else 'readonly')
        self.report.configure(text=self.t[33+streak])

    def run(self):
        kind, target, length, pick, rounds = self.fields
        t = self.t
        try:
            wins, total, exact = simulate(int(rounds.get()), int(length.get()), target.current(),
                                          pick.current(), kind.current())
        except ValueError:
            self.report.configure(text=f'{t[16]} 1–50 · {t[8]} 1–100000')
            return
        observed = f'{wins/total:.2%}' if total else '—'
        theoretical = f'{exact:.2%}'
        if exact > .99995 and not (target.current()==2 and int(length.get())==1):
            theoretical = '>99.99%'
        elif 0 < exact < .00005:
            theoretical = '<0.01%'
        self.report.configure(text=f'{t[29+kind.current()]} {wins}/{total}   ·   '
                              f'{t[27]} {observed}   ·   {t[28]} {theoretical}')

    def add(self):
        self.state['balance'] += 1000
        self.save()
        self.refresh()

    def batch(self, count):
        t = self.t
        try:
            stake = int(self.stake.get())
            done, requested, net = play(self.state, count, stake, self.side.get())
        except ValueError:
            self.summary.configure(text=f'{t[6]} ≥ 1')
            return
        self.summary.configure(text=f'{t[41]} {done}/{requested} · {net:+,}  '+(t[42] if done<count else ''))
        self.save()
        self.refresh()

    def refresh(self):
        t, rows = self.t, self.state['rows']
        n = len(rows)
        heads = sum(face == 0 for face, _ in rows)
        def percent(value):
            return f'{value/n:.2%}' if n else '—'
        self.wallet.configure(text=f"{t[1]}  {self.state['balance']:,}")
        self.odds.configure(text=f'{t[40]} · {t[4]} {percent(heads)} / {t[5]} {percent(n-heads)}')
        count, longest = streak_stats(rows)
        self.records.configure(text=f'{t[45]} · {t[4]} × {longest[0]} / {t[5]} × {longest[1]}')
        side = t[4+rows[-1][0]] if n else ''
        streak = t[44].format(count=count, side=side) if count > 1 else f'{side} × 1'
        self.streak.configure(text=streak if n else '')
        self.last.configure(text=f'{t[43]} · {t[4+rows[-1][0]]} {rows[-1][1]:+,}' if n else t[35])
        self.stats.configure(text=f'{t[8]} {n}   ·   {t[9]} {percent(sum(d>0 for _,d in rows))}   ·   '
                             f'{t[10]} {sum(d for _,d in rows):+,}')
        self.history()

    def history(self):
        self.table.delete(*self.table.get_children())
        query = self.query.get().strip().casefold()
        rows = self.state['rows']
        for i in range(len(rows), 0, -1):
            face, delta = rows[i-1]
            name = self.t[4+face]
            if query in f'#{i} {name} {self.messages["en"][4+face]}'.casefold():
                self.table.insert('', 'end', values=(i, name, f'{delta:+,}'))

    def export(self):
        path = filedialog.asksaveasfilename(parent=self.root, initialfile='macau.csv', defaultextension='.csv')
        if path:
            with open(path, 'w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow([self.t[i] for i in (8, 2, 17, 10)])
                for i, (face, delta) in enumerate(self.state['rows'], 1):
                    writer.writerow([i, self.t[4+face], self.t[4+(face if delta>0 else 1-face)], delta])


if __name__ == '__main__' and not updater.helper_mode(APP):
    updater.cleanup_mode(APP)
    root = tk.Tk()
    app = Macau(root)
    root.after(1500, lambda: updater.check_updates(root, APP, app.tr, automatic=True))
    root.mainloop()

#!/usr/bin/env python3
"""
DORK PRO v3.0 MODIFIÉ CORRIGÉ - Tkinter + OpenDirectoryDownloader
Corrections: Recherche nom fichier fonctionnelle onglet Fichiers
Testé sous Python 3.12 / Ubuntu
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import webbrowser
import os
import urllib.parse
import subprocess
import threading
from datetime import datetime

# ================== DORKS PRÉDÉFINIS ==================

DORKS_FICHIERS = {
    "Vidéo": 'filetype:mp4 OR filetype:mkv OR filetype:avi OR filetype:mov',
    "Musique": 'filetype:mp3 OR filetype:flac OR filetype:wav OR filetype:m4a',
    "Documents": 'filetype:pdf OR filetype:doc OR filetype:docx OR filetype:xls OR filetype:pptx',
    "Logiciels": 'filetype:exe OR filetype:msi OR filetype:deb OR filetype:rpm',
    "Android": 'filetype:apk OR intitle:"index of" intext:"Android"',
    "SQL": 'filetype:sql OR ext:sql intext:"CREATE TABLE"',
    "Emails": 'filetype:txt "@gmail.com" OR "@yahoo.com" OR "@hotmail.com"'
}

class DorkPro:
    def __init__(self, root):
        self.root = root
        self.root.title("DORK PRO v3.0 MODIFIÉ CORRIGÉ + OpenDirectoryDownloader")
        self.root.geometry("950x750")

        # Variables générales
        self.od_path = tk.StringVar(value="./OpenDirectoryDownloader")
        self.threads_var = tk.IntVar(value=5)
        self.timeout_var = tk.IntVar(value=30)
        self.fast_scan_var = tk.BooleanVar(value=False)

        self.libre_var = tk.StringVar()
        self.url_od_var = tk.StringVar()  # Conservé pour compatibilité ODD
        self.file_name_od_var = tk.StringVar()  # Recherche Internet OD
        self.cat_var = tk.StringVar(value=list(DORKS_FICHIERS.keys())[0])
        self.dork_var = tk.StringVar(value=DORKS_FICHIERS[self.cat_var.get()])
        self.file_name_var = tk.StringVar()  # Nom fichier onglet Fichiers

        self._build_ui()

    # ================== CONSTRUCTION UI ==================

    def _build_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Onglets
        tab_files = ttk.Frame(notebook)
        tab_admin = ttk.Frame(notebook)
        tab_dorks = ttk.Frame(notebook)
        tab_free = ttk.Frame(notebook)
        tab_od = ttk.Frame(notebook)

        notebook.add(tab_files, text="📁 Fichiers")
        notebook.add(tab_admin, text="👑 Admin")
        notebook.add(tab_dorks, text="🔧 Dorks")
        notebook.add(tab_free, text="✏️ Libre")
        notebook.add(tab_od, text="🔍 Recherche Internet")

        self._build_tab_files(tab_files)
        self._build_tab_admin(tab_admin)
        self._build_tab_dorks(tab_dorks)
        self._build_tab_free(tab_free)
        self._build_tab_od(tab_od)

    # ================== ONGLET FICHIERS CORRIGÉ ==================

    def _build_tab_files(self, frame):
        ttk.Label(frame, text="Catégorie de fichiers", font=("Arial", 12, "bold")).pack(pady=10)

        combo = ttk.Combobox(frame, textvariable=self.cat_var,
                             values=list(DORKS_FICHIERS.keys()), state="readonly", width=25)
        combo.pack(pady=5)
        combo.bind("<<ComboboxSelected>>", self._update_dork)

        # Champ nom fichier avec binding
        name_frame = tk.Frame(frame)
        name_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Label(name_frame, text="Nom du fichier (optionnel) :", font=("Arial", 11, "bold")).pack(anchor=tk.W)
        entry_name = ttk.Entry(name_frame, textvariable=self.file_name_var, font=("Consolas", 11))
        entry_name.pack(fill=tk.X, pady=2)
        entry_name.bind("<Return>", self._update_dork)  # Entrée → génère

        ttk.Label(frame, text="Dork généré :", font=("Arial", 11, "bold")).pack(pady=(15, 5))
        entry_dork = ttk.Entry(frame, textvariable=self.dork_var, font=("Consolas", 11))
        entry_dork.pack(fill=tk.X, padx=20, pady=5)

        # Bouton générer
        ttk.Button(frame, text="🔄 Générer Dork", command=self._update_dork).pack(pady=5)

        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="🔍 Google",
                   command=lambda: self._open_search("google", self.dork_var.get())).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔍 Bing",
                   command=lambda: self._open_search("bing", self.dork_var.get())).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Copier",
                   command=lambda: self._copy_clipboard(self.dork_var.get())).pack(side=tk.LEFT, padx=5)

    def _update_dork(self, event=None):
        cat = self.cat_var.get()
        base_dork = DORKS_FICHIERS.get(cat, "")
        file_name = self.file_name_var.get().strip().strip('"')  # Nettoie guillemets
        if file_name:
            self.dork_var.set(f'"{file_name}" {base_dork}')
        else:
            self.dork_var.set(base_dork)

    # ================== ONGLET ADMIN ==================

    def _build_tab_admin(self, frame):
        ttk.Label(frame, text="Dorks Admin / Sécurité", font=("Arial", 12, "bold")).pack(pady=10)

        data = [
            ("Panels Admin", '"admin" filetype:sql OR inurl:admin.php'),
            ("Logins exposés", 'intitle:"index of" "login"'),
            ("Backups DB", 'filetype:bak OR filetype:backup OR "database.sql"')
        ]

        for text, dork in data:
            ttk.Button(frame, text=text,
                       command=lambda d=dork: self._open_search("google", d)).pack(pady=5)

    # ================== ONGLET DORKS ==================

    def _build_tab_dorks(self, frame):
        ttk.Label(frame, text="Dorks techniques", font=("Arial", 12, "bold")).pack(pady=10)

        cols = ("Type", "Dork", "Usage")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=250)

        data = [
            ("SQLi", 'inurl:index.php?id=', "Injection SQL"),
            ("XSS", 'intext:"<script>" filetype:php', "XSS"),
            ("LFI", 'inurl:"../" filetype:php', "Local File Inclusion"),
            ("RCE", '"system(" OR "exec(" filetype:php', "Remote Code Exec")
        ]
        for row in data:
            self.tree.insert("", tk.END, values=row)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="🔍 Lancer sélection",
                   command=self._run_selected_dork).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Copier",
                   command=self._copy_selected_dork).pack(side=tk.LEFT, padx=5)

    def _run_selected_dork(self):
        sel = self.tree.selection()
        if not sel:
            return
        dork = self.tree.item(sel[0])["values"][1]
        self._open_search("google", dork)

    def _copy_selected_dork(self):
        sel = self.tree.selection()
        if not sel:
            return
        dork = self.tree.item(sel[0])["values"][1]
        self._copy_clipboard(dork)

    # ================== ONGLET LIBRE ==================

    def _build_tab_free(self, frame):
        ttk.Label(frame, text="Recherche libre", font=("Arial", 12, "bold")).pack(pady=10)

        entry = ttk.Entry(frame, textvariable=self.libre_var, font=("Consolas", 12))
        entry.pack(fill=tk.X, padx=20, pady=10)

        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="🔍 Google",
                   command=lambda: self._open_search("google", self.libre_var.get())).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔍 Bing",
                   command=lambda: self._open_search("bing", self.libre_var.get())).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Copier",
                   command=lambda: self._copy_clipboard(self.libre_var.get())).pack(side=tk.LEFT, padx=5)

    # ================== ONGLET RECHERCHE INTERNET ==================

    def _build_tab_od(self, frame):
        ttk.Label(frame, text="Recherche Fichiers sur Internet (Dorks)", font=("Arial", 14, "bold")).pack(pady=10)

        # Champ nom fichier pour recherche internet
        name_frame = tk.Frame(frame)
        name_frame.pack(fill=tk.X, padx=10, pady=10)
        ttk.Label(name_frame, text="Nom du fichier recherché :").pack(anchor=tk.W)
        ttk.Entry(name_frame, textvariable=self.file_name_od_var, font=("Consolas", 11)).pack(fill=tk.X, pady=5)

        # Options ODD optionnelles
        opt_frame = ttk.LabelFrame(frame, text="Options ODD (optionnel pour URL spécifique)")
        opt_frame.pack(fill=tk.X, padx=10, pady=5)

        path_frame = tk.Frame(opt_frame)
        path_frame.pack(fill=tk.X, pady=2)
        ttk.Label(path_frame, text="Chemin OpenDirectoryDownloader :").pack(anchor=tk.W)
        ttk.Entry(path_frame, textvariable=self.od_path).pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 5))
        ttk.Button(path_frame, text="📁", width=3,
                   command=self._browse_od).pack(side=tk.LEFT)

        row1 = tk.Frame(opt_frame)
        row1.pack(fill=tk.X, pady=2)
        ttk.Label(row1, text="Threads :").pack(side=tk.LEFT)
        ttk.Spinbox(row1, from_=1, to=50, textvariable=self.threads_var, width=6).pack(side=tk.LEFT, padx=5)

        row2 = tk.Frame(opt_frame)
        row2.pack(fill=tk.X, pady=2)
        ttk.Label(row2, text="Timeout (s) :").pack(side=tk.LEFT)
        ttk.Spinbox(row2, from_=5, to=600, textvariable=self.timeout_var, width=6).pack(side=tk.LEFT, padx=5)

        ttk.Checkbutton(opt_frame, text="Fast scan", variable=self.fast_scan_var).pack(anchor=tk.W, pady=5)

        # Boutons
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="🔍 Rechercher sur Google",
                   command=self._search_file_internet).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🚀 Lancer ODD (si URL saisie)",
                   command=self._run_odd_thread).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 wget/aria2c",
                   command=self._show_wget_cmd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="GitHub",
                   command=lambda: webbrowser.open(
                       "https://github.com/KoalaBear84/OpenDirectoryDownloader/releases")
                   ).pack(side=tk.LEFT, padx=5)

        # Console
        ttk.Label(frame, text="Console / Dork généré :").pack(anchor=tk.W, padx=10)
        self.log = scrolledtext.ScrolledText(frame, height=15, font=("Consolas", 9))
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    # ================== FONCTIONS SPÉCIALES ==================

    def _search_file_internet(self):
        file_name = self.file_name_od_var.get().strip()
        if not file_name:
            messagebox.showerror("Erreur", "Nom du fichier manquant.")
            return
        dork = f'"{file_name}" (filetype:mp4 OR filetype:mkv OR filetype:avi OR filetype:mp3 OR filetype:pdf OR filetype:exe OR filetype:apk OR intitle:"index of")'
        self._log(f"Dork généré : {dork}")
        self._open_search("google", dork)

    # ================== FONCTIONS UTILITAIRES ==================

    def _open_search(self, engine, query):
        q = query.strip()
        if not q:
            return
        q_enc = urllib.parse.quote(q)
        if engine == "google":
            url = f"https://www.google.com/search?q={q_enc}"
        else:
            url = f"https://www.bing.com/search?q={q_enc}"
        webbrowser.open(url)
        self._log(f"🔍 Ouverture {engine}: {q}")

    def _copy_clipboard(self, text):
        t = text.strip()
        if not t:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(t)
        messagebox.showinfo("Copié", "Texte copié dans le presse-papiers.")

    def _browse_od(self):
        path = filedialog.askopenfilename(title="Sélectionner OpenDirectoryDownloader")
        if path:
            self.od_path.set(path)

    def _log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log.insert(tk.END, f"[{ts}] {msg}\n")
        self.log.see(tk.END)

    def _run_odd_thread(self):
        url = self.url_od_var.get().strip()  # Nécessite URL manuelle maintenant
        if not url:
            messagebox.showinfo("Info", "Saisissez une URL dans un champ texte pour ODD (ajoutez si besoin).")
            return
        threading.Thread(target=self._run_odd, daemon=True).start()

    def _run_odd(self):
        exe = self.od_path.get().strip()
        url = self.url_od_var.get().strip()

        if not os.path.exists(exe):
            messagebox.showerror("Erreur", f"Exécutable introuvable :\n{exe}")
            return

        cmd = [
            exe,
            "--url", url,
            "--threads", str(self.threads_var.get()),
            "--timeout", str(self.timeout_var.get()),
            "--quit",
            "--no-browser"
        ]
        if self.fast_scan_var.get():
            cmd.append("--fast-scan")

        self._log(f"Lancement ODD : {' '.join(cmd)}")

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout_var.get() + 30)
            if res.stdout:
                self._log(res.stdout.strip())
            if res.stderr:
                self._log("ERREUR: " + res.stderr.strip())
            self._log(f"Retour code: {res.returncode}")
        except subprocess.TimeoutExpired:
            self._log("Timeout dépassé.")
        except Exception as e:
            self._log(f"Exception : {e}")

    def _show_wget_cmd(self):
        file_name = self.file_name_od_var.get().strip()
        if not file_name:
            messagebox.showinfo("Info", "Saisissez un nom de fichier.")
            return
        wget_cmd = f'wget -r -np -nH --cut-dirs=1 -R "index.html*" intitle:"index of" "{file_name}"'
        aria_cmd = f'aria2c -x 16 -s 16 -k 1M intitle:"index of" "{file_name}"'
        txt = f"WGET :\n{wget_cmd}\n\nARIA2C :\n{aria_cmd}"
        self._log(txt)
        messagebox.showinfo("Commandes", txt)


if __name__ == "__main__":
    root = tk.Tk()
    app = DorkPro(root)
    root.mainloop()


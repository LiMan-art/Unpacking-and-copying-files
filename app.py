import os
import shutil
import zipfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class ElderFriendlyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Поиск, распаковка и перекидывание файлов")
        self.root.geometry("1000x960")
        self.root.minsize(940, 880)
        self.root.configure(bg="#EEF2F6")

        # Цвета (высокий контраст)
        self.bg_main = "#EEF2F6"
        self.bg_card = "#FFFFFF"
        self.border_color = "#90A4AE"
        self.text_dark = "#1F2937"
        self.text_muted = "#4B5563"
        self.blue = "#1565C0"
        self.blue_dark = "#0D47A1"
        self.green = "#2E7D32"
        self.green_dark = "#1B5E20"
        self.teal = "#00695C"
        self.teal_dark = "#004D40"

        # Крупные шрифты
        self.font_label = ("Segoe UI", 15, "bold")
        self.font_entry = ("Segoe UI", 15)
        self.font_button = ("Segoe UI", 16, "bold")
        self.font_header = ("Segoe UI", 16, "bold")
        self.font_table = ("Segoe UI", 14)
        self.font_hint = ("Segoe UI", 12)

        # Папки вкладки 1 (Поиск и распаковка)
        self.search_dir = ""
        self.save_dir = r"D:\Книги"

        # Если диск D существует — сразу создаём папку D:\Книги
        try:
            if os.path.exists("D:\\"):
                os.makedirs(self.save_dir, exist_ok=True)
        except OSError:
            pass

        # Папки вкладки 2 (Перекинуть в электронную книгу)
        self.transfer_source_dir = ""   # откуда (папка)
        self.transfer_ebook_dir = ""    # куда (папка электронной книги)

        # Демо-база для вкладки поиска (если папка не выбрана)
        self.demo_database = [
            {"author": "Иванов Иван Иванович", "title": "Документация по дому", "file": "ivanov_docs.zip"},
            {"author": "Иванов Иван Иванович", "title": "Фотографии семьи", "file": "ivanov_photo.rar"},
            {"author": "Петров Пётр Петрович", "title": "Отчёт за 2025 год", "file": "petrov_report.zip"},
            {"author": "Сидорова Анна Сергеевна", "title": "Рецепты и кулинария", "file": "sidorova_recipes.7z"},
            {"author": "Смирнов Алексей Викторович", "title": "Инструкции к технике", "file": "smirnov_manual.zip"},
        ]

        self.current_results = []
        self.all_transfer_files = []   # все файлы из выбранной папки (без вложенных)
        self.transfer_files = []       # отфильтрованные (показанные сейчас)

        self._setup_styles()
        self._build_ui()
        self._update_search_paths_label()
        self._update_transfer_paths_label()
        self.switch_tab("search")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Big.Treeview",
            font=self.font_table,
            rowheight=42,
            background="white",
            fieldbackground="white",
            foreground=self.text_dark,
            borderwidth=0,
        )
        style.configure(
            "Big.Treeview.Heading",
            font=("Segoe UI", 14, "bold"),
            background="#E2E8F0",
            foreground=self.text_dark,
            padding=(10, 10),
            relief="flat",
        )
        style.map(
            "Big.Treeview",
            background=[("selected", "#1565C0")],
            foreground=[("selected", "white")],
        )

    def _create_card(self, parent):
        return tk.Frame(
            parent,
            bg=self.bg_card,
            highlightbackground=self.border_color,
            highlightcolor=self.blue,
            highlightthickness=2,
            bd=0,
        )

    def _short_path(self, path, max_len=36):
        if not path:
            return "не выбрана"
        if len(path) <= max_len:
            return path
        return path[:16] + "..." + path[-17:]

    def _format_size(self, size_bytes):
        if size_bytes < 1024:
            return f"{size_bytes} Б"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} КБ"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} МБ"

    # ================= ВКЛАДКИ =================
    def _build_ui(self):
        tab_bar = tk.Frame(self.root, bg="#DCE6F0", padx=20, pady=10)
        tab_bar.pack(fill="x")

        self.btn_tab_search = tk.Button(
            tab_bar,
            text="🔍  Поиск и распаковка",
            font=("Segoe UI", 15, "bold"),
            relief="flat",
            cursor="hand2",
            padx=22,
            pady=12,
            command=lambda: self.switch_tab("search"),
        )
        self.btn_tab_search.pack(side="left", padx=(0, 12))

        self.btn_tab_transfer = tk.Button(
            tab_bar,
            text="📤  Перекинуть в электронную книгу",
            font=("Segoe UI", 15, "bold"),
            relief="flat",
            cursor="hand2",
            padx=22,
            pady=12,
            command=lambda: self.switch_tab("transfer"),
        )
        self.btn_tab_transfer.pack(side="left")

        self.content_area = tk.Frame(self.root, bg=self.bg_main)
        self.content_area.pack(fill="both", expand=True)

        self.tab_search_frame = tk.Frame(self.content_area, bg=self.bg_main)
        self.tab_transfer_frame = tk.Frame(self.content_area, bg=self.bg_main)

        self._build_search_tab(self.tab_search_frame)
        self._build_transfer_tab(self.tab_transfer_frame)

    def switch_tab(self, name):
        if name == "search":
            self.tab_transfer_frame.pack_forget()
            self.tab_search_frame.pack(fill="both", expand=True)
            self.btn_tab_search.config(bg=self.blue, fg="white", activebackground=self.blue_dark)
            self.btn_tab_transfer.config(bg="#FFFFFF", fg=self.text_dark, activebackground="#CFD8DC")
        else:
            self.tab_search_frame.pack_forget()
            self.tab_transfer_frame.pack(fill="both", expand=True)
            self.btn_tab_transfer.config(bg=self.teal, fg="white", activebackground=self.teal_dark)
            self.btn_tab_search.config(bg="#FFFFFF", fg=self.text_dark, activebackground="#CFD8DC")
            self.load_transfer_files()

    # ================= ВКЛАДКА 1: ПОИСК И РАСПАКОВКА =================
    def _build_search_tab(self, parent):
        main = tk.Frame(parent, bg=self.bg_main, padx=32, pady=18)
        main.pack(fill="both", expand=True)

        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(4, weight=1)

        # СТРОКА 0: Заголовок + шестерёнка
        header_bar = tk.Frame(main, bg=self.bg_main)
        header_bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(
            header_bar, text="Поиск архивов", bg=self.bg_main,
            fg=self.text_dark, font=("Segoe UI", 18, "bold")
        ).pack(side="left")

        tk.Button(
            header_bar,
            text="⚙  Настройки папок",
            bg="#FFFFFF",
            fg=self.text_dark,
            activebackground="#E2E8F0",
            font=("Segoe UI Symbol", 14, "bold"),
            relief="solid",
            bd=2,
            cursor="hand2",
            padx=14,
            pady=6,
            command=self.open_search_settings,
        ).pack(side="right")

        # СТРОКА 1: Пути
        self.lbl_search_paths = tk.Label(
            main, text="", bg="#E3EDF7", fg="#1E3A5F",
            font=("Segoe UI", 12), anchor="w", padx=14, pady=8,
            relief="solid", bd=1
        )
        self.lbl_search_paths.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 14))

        # СТРОКА 2: Автор / Название
        top_card = self._create_card(main)
        top_card.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        top_card.columnconfigure(0, weight=1, uniform="half")
        top_card.columnconfigure(1, weight=1, uniform="half")

        tk.Label(
            top_card, text="Автор:", bg=self.bg_card, fg=self.text_dark,
            font=self.font_label, anchor="w"
        ).grid(row=0, column=0, sticky="w", padx=(20, 15), pady=(12, 4))

        self.entry_author = tk.Entry(
            top_card, font=self.font_entry, bg="#FAFAFA", fg=self.text_dark,
            relief="solid", bd=2
        )
        self.entry_author.grid(row=1, column=0, sticky="ew", padx=(20, 15), pady=(0, 14), ipady=9)

        tk.Label(
            top_card, text="Название:", bg=self.bg_card, fg=self.text_dark,
            font=self.font_label, anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=(15, 20), pady=(12, 4))

        self.entry_title = tk.Entry(
            top_card, font=self.font_entry, bg="#FAFAFA", fg=self.text_dark,
            relief="solid", bd=2
        )
        self.entry_title.grid(row=1, column=1, sticky="ew", padx=(15, 20), pady=(0, 14), ipady=9)

        self.entry_author.bind("<Return>", lambda e: self.on_search())
        self.entry_title.bind("<Return>", lambda e: self.on_search())

        # СТРОКА 3: ПОИСК
        tk.Button(
            main,
            text="ПОИСК",
            bg=self.blue,
            fg="white",
            activebackground=self.blue_dark,
            activeforeground="white",
            font=self.font_button,
            relief="flat",
            cursor="hand2",
            command=self.on_search,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 14), ipady=11)

        # СТРОКА 4: Найдено
        result_card = self._create_card(main)
        result_card.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=(0, 14))
        result_card.columnconfigure(0, weight=1)
        result_card.rowconfigure(1, weight=1)

        header_frame = tk.Frame(result_card, bg=self.bg_card)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(12, 6))

        tk.Label(
            header_frame, text="Найдено:", bg=self.bg_card, fg=self.text_dark,
            font=self.font_header
        ).pack(side="left")

        self.lbl_count = tk.Label(
            header_frame, text="0 файлов", bg=self.bg_card, fg=self.text_muted,
            font=("Segoe UI", 14)
        )
        self.lbl_count.pack(side="right")

        table_frame = tk.Frame(result_card, bg=self.bg_card)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=20)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
        self.tree = ttk.Treeview(
            table_frame,
            columns=("author", "title", "file"),
            show="headings",
            style="Big.Treeview",
            selectmode="browse",
            yscrollcommand=scrollbar.set,
        )
        scrollbar.config(command=self.tree.yview)

        self.tree.heading("author", text="Автор / Папка", anchor="w")
        self.tree.heading("title", text="Название", anchor="w")
        self.tree.heading("file", text="Файл", anchor="w")

        self.tree.column("author", width=230, minwidth=150, anchor="w")
        self.tree.column("title", width=310, minwidth=200, anchor="w")
        self.tree.column("file", width=200, minwidth=140, anchor="w")

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.on_unpack())

        tk.Label(
            result_card,
            text="Выберите строку и нажмите «Распаковать»",
            bg=self.bg_card, fg=self.text_muted, font=self.font_hint, anchor="w"
        ).grid(row=2, column=0, sticky="w", padx=20, pady=(6, 10))

        # СТРОКА 5: Распаковать
        tk.Button(
            main,
            text="Распаковать",
            bg=self.green,
            fg="white",
            activebackground=self.green_dark,
            activeforeground="white",
            font=self.font_button,
            relief="flat",
            cursor="hand2",
            command=self.on_unpack,
        ).grid(row=5, column=0, columnspan=2, sticky="ew", ipady=11)

    # ================= ВКЛАДКА 2: ПЕРЕКИНУТЬ В ЭЛЕКТРОННУЮ КНИГУ =================
    def _build_transfer_tab(self, parent):
        main = tk.Frame(parent, bg=self.bg_main, padx=32, pady=18)
        main.pack(fill="both", expand=True)

        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        # СТРОКА 0: Заголовок + шестерёнка
        header_bar = tk.Frame(main, bg=self.bg_main)
        header_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        tk.Label(
            header_bar,
            text="Перекинуть в электронную книгу",
            bg=self.bg_main,
            fg=self.text_dark,
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        tk.Button(
            header_bar,
            text="⚙  Настройки (откуда / куда)",
            bg="#FFFFFF",
            fg=self.text_dark,
            activebackground="#E2E8F0",
            font=("Segoe UI Symbol", 14, "bold"),
            relief="solid",
            bd=2,
            cursor="hand2",
            padx=14,
            pady=6,
            command=self.open_transfer_settings,
        ).pack(side="right")

        # СТРОКА 1: Пути
        self.lbl_transfer_paths = tk.Label(
            main,
            text="",
            bg="#E0F2F1",
            fg="#004D40",
            font=("Segoe UI", 12),
            anchor="w",
            padx=14,
            pady=8,
            relief="solid",
            bd=1,
        )
        self.lbl_transfer_paths.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        # СТРОКА 2: Подсказка
        hint_card = tk.Frame(
            main, bg="#FFF8E1", highlightbackground="#FFB300",
            highlightthickness=2, padx=16, pady=8
        )
        hint_card.grid(row=2, column=0, sticky="ew", pady=(0, 12))

        tk.Label(
            hint_card,
            text="В настройках «⚙» укажите папку «Откуда» и папку электронной книги. "
                 "Показываются только файлы из выбранной папки (без вложенных папок).",
            bg="#FFF8E1",
            fg="#5D4037",
            font=("Segoe UI", 12),
            wraplength=840,
            justify="left",
            anchor="w",
        ).pack(fill="x")

        # СТРОКА 3: Список файлов + строка поиска
        list_card = self._create_card(main)
        list_card.grid(row=3, column=0, sticky="nsew", pady=(0, 14))
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(2, weight=1)

        list_header = tk.Frame(list_card, bg=self.bg_card)
        list_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(12, 6))

        tk.Label(
            list_header,
            text="Файлы для перекидывания (откуда):",
            bg=self.bg_card,
            fg=self.text_dark,
            font=self.font_header,
        ).pack(side="left")

        self.lbl_transfer_count = tk.Label(
            list_header, text="0 файлов", bg=self.bg_card, fg=self.text_muted,
            font=("Segoe UI", 14)
        )
        self.lbl_transfer_count.pack(side="right")

        # ---- СТРОКА ПОИСКА ПО ФАЙЛАМ ----
        search_row = tk.Frame(list_card, bg=self.bg_card)
        search_row.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        tk.Label(
            search_row, text="Поиск файла:", bg=self.bg_card, fg=self.text_dark,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left", padx=(0, 10))

        self.entry_transfer_search = tk.Entry(
            search_row, font=("Segoe UI", 15), bg="#FAFAFA", fg=self.text_dark,
            relief="solid", bd=2
        )
        self.entry_transfer_search.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        self.entry_transfer_search.bind("<KeyRelease>", lambda e: self.filter_transfer_list())
        self.entry_transfer_search.bind("<Return>", lambda e: self.filter_transfer_list())

        def clear_search():
            self.entry_transfer_search.delete(0, tk.END)
            self.filter_transfer_list()

        tk.Button(
            search_row, text="✖ Очистить", bg="#CFD8DC", fg=self.text_dark,
            activebackground="#B0BEC5", font=("Segoe UI", 13, "bold"),
            relief="flat", padx=12, pady=7, cursor="hand2",
            command=clear_search
        ).pack(side="right")

        # ---- ТАБЛИЦА ФАЙЛОВ ----
        t_frame = tk.Frame(list_card, bg=self.bg_card)
        t_frame.grid(row=2, column=0, sticky="nsew", padx=20)

        t_scroll = ttk.Scrollbar(t_frame, orient="vertical")
        self.transfer_tree = ttk.Treeview(
            t_frame,
            columns=("name", "size", "ext"),
            show="headings",
            style="Big.Treeview",
            selectmode="extended",
            yscrollcommand=t_scroll.set,
        )
        t_scroll.config(command=self.transfer_tree.yview)

        self.transfer_tree.heading("name", text="Имя файла", anchor="w")
        self.transfer_tree.heading("size", text="Размер", anchor="w")
        self.transfer_tree.heading("ext", text="Формат", anchor="w")

        self.transfer_tree.column("name", width=500, minwidth=260, anchor="w")
        self.transfer_tree.column("size", width=130, minwidth=90, anchor="w")
        self.transfer_tree.column("ext", width=130, minwidth=80, anchor="w")

        self.transfer_tree.pack(side="left", fill="both", expand=True)
        t_scroll.pack(side="right", fill="y")
        self.transfer_tree.bind("<Double-1>", lambda e: self.on_transfer())

        tk.Label(
            list_card,
            text="Кликните по нужному файлу (или выберите несколько с Ctrl) и нажмите «Перекинуть»",
            bg=self.bg_card,
            fg=self.text_muted,
            font=self.font_hint,
            anchor="w",
        ).grid(row=3, column=0, sticky="w", padx=20, pady=(6, 10))

        # СТРОКА 4: Кнопки внизу
        bottom_btns = tk.Frame(main, bg=self.bg_main)
        bottom_btns.grid(row=4, column=0, sticky="ew")

        tk.Button(
            bottom_btns,
            text="🔄 Обновить список",
            bg="#CFD8DC",
            fg=self.text_dark,
            activebackground="#B0BEC5",
            font=("Segoe UI", 14, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=11,
            command=self.load_transfer_files,
        ).pack(side="left", padx=(0, 12))

        tk.Button(
            bottom_btns,
            text="📤 Перекинуть в электронную книгу",
            bg=self.teal,
            fg="white",
            activebackground=self.teal_dark,
            activeforeground="white",
            font=self.font_button,
            relief="flat",
            cursor="hand2",
            command=self.on_transfer,
        ).pack(side="left", fill="x", expand=True, ipady=11)

    # ================= ОБНОВЛЕНИЕ СТРОК ПУТЕЙ =================
    def _update_search_paths_label(self):
        if hasattr(self, "lbl_search_paths"):
            s = self._short_path(self.search_dir, 32)
            d = self._short_path(self.save_dir, 32)
            self.lbl_search_paths.config(
                text=f"🔍 Ищем в: {s}   |   💾 Сохраняем в: {d}"
            )

    def _update_transfer_paths_label(self):
        if hasattr(self, "lbl_transfer_paths"):
            src = self._short_path(self.transfer_source_dir, 32)
            ebook = self._short_path(self.transfer_ebook_dir, 32)
            self.lbl_transfer_paths.config(
                text=f"📂 Откуда: {src}   |   📖 Электронная книга (куда): {ebook}"
            )

    # ================= НАСТРОЙКИ ВКЛАДКИ 1 =================
    def open_search_settings(self):
        win = tk.Toplevel(self.root)
        win.title("⚙ Настройки папок поиска и распаковки")
        win.geometry("760x520")
        win.configure(bg=self.bg_main)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        var_search = tk.StringVar(value=self.search_dir)
        var_save = tk.StringVar(value=self.save_dir)

        container = tk.Frame(win, bg=self.bg_main, padx=28, pady=22)
        container.pack(fill="both", expand=True)

        tk.Label(
            container, text="⚙  Где искать и куда сохранять",
            bg=self.bg_main, fg=self.text_dark, font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(0, 16))

        card1 = self._create_card(container)
        card1.pack(fill="x", pady=(0, 14))
        tk.Label(
            card1, text="1. Где искать файлы (папка-источник):",
            bg=self.bg_card, fg=self.text_dark, font=self.font_label, anchor="w"
        ).pack(fill="x", padx=18, pady=(12, 6))

        row1 = tk.Frame(card1, bg=self.bg_card)
        row1.pack(fill="x", padx=18, pady=(0, 14))
        tk.Entry(
            row1, textvariable=var_search, font=("Segoe UI", 13),
            bg="#FAFAFA", fg=self.text_dark, relief="solid", bd=2
        ).pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        def choose_search():
            folder = filedialog.askdirectory(title="Выберите папку, где искать файлы")
            if folder:
                var_search.set(folder)

        tk.Button(
            row1, text="📁 Выбрать...", bg="#E2E8F0", fg=self.text_dark,
            font=("Segoe UI", 13, "bold"), relief="flat", padx=14, pady=8,
            cursor="hand2", command=choose_search
        ).pack(side="right")

        card2 = self._create_card(container)
        card2.pack(fill="x", pady=(0, 18))
        tk.Label(
            card2, text="2. Куда сохранять распакованные файлы:",
            bg=self.bg_card, fg=self.text_dark, font=self.font_label, anchor="w"
        ).pack(fill="x", padx=18, pady=(12, 6))

        row2 = tk.Frame(card2, bg=self.bg_card)
        row2.pack(fill="x", padx=18, pady=(0, 14))
        tk.Entry(
            row2, textvariable=var_save, font=("Segoe UI", 13),
            bg="#FAFAFA", fg=self.text_dark, relief="solid", bd=2
        ).pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        def choose_save():
            folder = filedialog.askdirectory(title="Выберите папку, куда сохранять файлы")
            if folder:
                var_save.set(folder)

        tk.Button(
            row2, text="📁 Выбрать...", bg="#E2E8F0", fg=self.text_dark,
            font=("Segoe UI", 13, "bold"), relief="flat", padx=14, pady=8,
            cursor="hand2", command=choose_save
        ).pack(side="right")

        bottom = tk.Frame(container, bg=self.bg_main)
        bottom.pack(fill="x", pady=(8, 0))

        def save_and_close():
            self.search_dir = var_search.get().strip()
            self.save_dir = var_save.get().strip()
            self._update_search_paths_label()
            win.destroy()

        tk.Button(
            bottom, text="Сохранить и закрыть",
            bg=self.green, fg="white", activebackground=self.green_dark,
            font=self.font_button, relief="flat", cursor="hand2",
            command=save_and_close
        ).pack(side="right", ipadx=20, ipady=10)

        tk.Button(
            bottom, text="Отмена", bg="#CFD8DC", fg=self.text_dark,
            font=("Segoe UI", 15, "bold"), relief="flat", cursor="hand2",
            command=win.destroy
        ).pack(side="right", padx=(0, 12), ipadx=18, ipady=10)

    # ================= НАСТРОЙКИ ВКЛАДКИ 2 =================
    def open_transfer_settings(self):
        win = tk.Toplevel(self.root)
        win.title("⚙ Настройки перекидывания (откуда и куда — электронная книга)")
        win.geometry("780x560")
        win.configure(bg=self.bg_main)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        var_src = tk.StringVar(value=self.transfer_source_dir)
        var_ebook = tk.StringVar(value=self.transfer_ebook_dir)

        container = tk.Frame(win, bg=self.bg_main, padx=28, pady=22)
        container.pack(fill="both", expand=True)

        tk.Label(
            container,
            text="⚙  Откуда и куда перекидывать",
            bg=self.bg_main,
            fg=self.text_dark,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 14))

        # Блок 1: Откуда (папка)
        card1 = self._create_card(container)
        card1.pack(fill="x", pady=(0, 14))

        tk.Label(
            card1,
            text="1. Откуда перекидывать (папка с файлами):",
            bg=self.bg_card,
            fg=self.text_dark,
            font=self.font_label,
            anchor="w",
        ).pack(fill="x", padx=18, pady=(12, 4))

        tk.Label(
            card1,
            text="Выберите папку — ниже на вкладке появятся файлы только из этой папки "
                 "(вложенные папки не учитываются). Там же есть строка поиска.",
            bg=self.bg_card,
            fg=self.text_muted,
            font=("Segoe UI", 12),
            wraplength=700,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 8))

        row1 = tk.Frame(card1, bg=self.bg_card)
        row1.pack(fill="x", padx=18, pady=(0, 14))

        tk.Entry(
            row1, textvariable=var_src, font=("Segoe UI", 13),
            bg="#FAFAFA", fg=self.text_dark, relief="solid", bd=2
        ).pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        def choose_src():
            folder = filedialog.askdirectory(title="Выберите ПАПКУ, откуда перекидывать файлы")
            if folder:
                var_src.set(folder)

        tk.Button(
            row1, text="📁 Выбрать папку...", bg="#E2E8F0", fg=self.text_dark,
            font=("Segoe UI", 13, "bold"), relief="flat", padx=14, pady=8,
            cursor="hand2", command=choose_src
        ).pack(side="right")

        # Блок 2: Куда — Электронная книга
        card2 = self._create_card(container)
        card2.pack(fill="x", pady=(0, 16))

        tk.Label(
            card2,
            text="2. Куда перекидывать — Электронная книга:",
            bg=self.bg_card,
            fg=self.text_dark,
            font=self.font_label,
            anchor="w",
        ).pack(fill="x", padx=18, pady=(12, 4))

        tk.Label(
            card2,
            text="Подключите книгу по USB в режиме USB-накопителя (Mass Storage) и выберите папку книги.",
            bg=self.bg_card,
            fg=self.text_muted,
            font=("Segoe UI", 12),
            wraplength=700,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 8))

        row2 = tk.Frame(card2, bg=self.bg_card)
        row2.pack(fill="x", padx=18, pady=(0, 14))

        tk.Entry(
            row2, textvariable=var_ebook, font=("Segoe UI", 13),
            bg="#FAFAFA", fg=self.text_dark, relief="solid", bd=2
        ).pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        def choose_ebook():
            folder = filedialog.askdirectory(
                title="Выберите папку ЭЛЕКТРОННОЙ КНИГИ (куда копировать)"
            )
            if folder:
                var_ebook.set(folder)

        tk.Button(
            row2, text="📖 Выбрать книгу...", bg="#E0F2F1", fg="#004D40",
            font=("Segoe UI", 13, "bold"), relief="flat", padx=14, pady=8,
            cursor="hand2", command=choose_ebook
        ).pack(side="right")

        bottom = tk.Frame(container, bg=self.bg_main)
        bottom.pack(fill="x", pady=(8, 0))

        def save_and_close():
            self.transfer_source_dir = var_src.get().strip()
            self.transfer_ebook_dir = var_ebook.get().strip()
            self._update_transfer_paths_label()
            self.load_transfer_files()
            win.destroy()

        tk.Button(
            bottom,
            text="Сохранить и закрыть",
            bg=self.teal,
            fg="white",
            activebackground=self.teal_dark,
            activeforeground="white",
            font=self.font_button,
            relief="flat",
            cursor="hand2",
            command=save_and_close,
        ).pack(side="right", ipadx=20, ipady=10)

        tk.Button(
            bottom,
            text="Отмена",
            bg="#CFD8DC",
            fg=self.text_dark,
            font=("Segoe UI", 15, "bold"),
            relief="flat",
            cursor="hand2",
            command=win.destroy,
        ).pack(side="right", padx=(0, 12), ipadx=18, ipady=10)

    # ================= ЛОГИКА ПОИСКА И РАСПАКОВКИ =================
    def on_search(self):
        author_q = self.entry_author.get().strip().lower()
        title_q = self.entry_title.get().strip().lower()

        for row in self.tree.get_children():
            self.tree.delete(row)
        self.current_results.clear()

        if self.search_dir and os.path.isdir(self.search_dir):
            for root_dir, _, files in os.walk(self.search_dir):
                for fname in files:
                    full_path = os.path.join(root_dir, fname)
                    rel_folder = os.path.basename(root_dir)
                    if (author_q in fname.lower() or author_q in rel_folder.lower() or not author_q) and \
                       (title_q in fname.lower() or not title_q):
                        item = {
                            "author": rel_folder,
                            "title": os.path.splitext(fname)[0],
                            "file": fname,
                            "full_path": full_path,
                        }
                        self.current_results.append(item)
                        self.tree.insert("", "end", values=(item["author"], item["title"], item["file"]))
        else:
            for item in self.demo_database:
                if author_q in item["author"].lower() and title_q in item["title"].lower():
                    self.current_results.append(item)
                    self.tree.insert("", "end", values=(item["author"], item["title"], item["file"]))

        count = len(self.current_results)
        if count == 0:
            self.lbl_count.config(text="Ничего не найдено", fg="#C62828")
            self.tree.insert("", "end", values=("—", "По вашему запросу ничего не найдено", "—"))
        else:
            self.lbl_count.config(text=f"Найдено файлов: {count}", fg=self.green)
            first = self.tree.get_children()[0]
            self.tree.selection_set(first)
            self.tree.focus(first)

    def on_unpack(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "Файл не выбран",
                "Пожалуйста, нажмите на нужную строку в списке,\nа затем нажмите кнопку «Распаковать»."
            )
            return

        values = self.tree.item(selection[0], "values")
        if values[0] == "—":
            return

        if not self.save_dir:
            folder = filedialog.askdirectory(title="Куда сохранить распакованный файл?")
            if not folder:
                return
            self.save_dir = folder
            self._update_search_paths_label()

        os.makedirs(self.save_dir, exist_ok=True)
        index = self.tree.index(selection[0])
        item = self.current_results[index]

        full_path = item.get("full_path")
        if full_path and os.path.isfile(full_path) and full_path.lower().endswith(".zip"):
            try:
                # Распаковка напрямую в папку сохранения (без создания новой папки)
                with zipfile.ZipFile(full_path, "r") as zf:
                    zf.extractall(self.save_dir)
                messagebox.showinfo(
                    "Готово",
                    f"Файлы успешно распакованы напрямую в папку:\n\n{self.save_dir}"
                )
                return
            except Exception as e:
                messagebox.showerror("Ошибка распаковки", f"Не удалось распаковать архив:\n{e}")
                return

        messagebox.showinfo(
            "Распаковка",
            f"Файл: {item['file']}\n"
            f"Автор / Папка: {item['author']}\n"
            f"Название: {item['title']}\n\n"
            f"Файлы будут распакованы в:\n{self.save_dir}"
        )

    # ================= ЛОГИКА ПЕРЕКИДЫВАНИЯ В КНИГУ =================
    def load_transfer_files(self):
        """Читает ТОЛЬКО файлы, лежащие непосредственно в выбранной папке (без вложенных)."""
        self.all_transfer_files.clear()

        src = self.transfer_source_dir
        if not src or not os.path.isdir(src):
            self.filter_transfer_list()
            return

        try:
            entries = list(os.scandir(src))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось прочитать папку:\n{e}")
            self.filter_transfer_list()
            return

        files_only = []
        for entry in entries:
            try:
                if entry.is_file():
                    files_only.append(entry)
            except OSError:
                continue

        files_only.sort(key=lambda e: e.name.lower())

        for entry in files_only:
            try:
                size_b = entry.stat().st_size
            except OSError:
                size_b = 0
            ext = os.path.splitext(entry.name)[1].lower().replace(".", "").upper() or "ФАЙЛ"
            self.all_transfer_files.append({
                "name": entry.name,
                "size": self._format_size(size_b),
                "ext": ext,
                "full_path": entry.path,
            })

        self.filter_transfer_list()

    def filter_transfer_list(self):
        """Применяет строку поиска к списку файлов «Откуда»."""
        query = ""
        if hasattr(self, "entry_transfer_search"):
            query = self.entry_transfer_search.get().strip().lower()

        for row in self.transfer_tree.get_children():
            self.transfer_tree.delete(row)
        self.transfer_files.clear()

        src = self.transfer_source_dir
        if not src or not os.path.isdir(src):
            self.lbl_transfer_count.config(text="Папка «Откуда» не выбрана", fg="#C62828")
            self.transfer_tree.insert(
                "", "end",
                values=("Нажмите «⚙ Настройки (откуда / куда)» и выберите папку", "—", "—")
            )
            return

        for item in self.all_transfer_files:
            haystack = f"{item['name']} {item['ext']}".lower()
            if query in haystack:
                self.transfer_files.append(item)
                self.transfer_tree.insert(
                    "", "end",
                    values=(item["name"], item["size"], item["ext"])
                )

        total = len(self.all_transfer_files)
        shown = len(self.transfer_files)

        if total == 0:
            self.lbl_transfer_count.config(text="Файлов нет", fg="#C62828")
            self.transfer_tree.insert(
                "", "end",
                values=("В выбранной папке нет файлов (папки не показываются)", "—", "—")
            )
        elif shown == 0:
            self.lbl_transfer_count.config(text=f"Ничего не найдено (всего {total})", fg="#C62828")
            self.transfer_tree.insert(
                "", "end",
                values=(f"По запросу «{query}» файлов не найдено", "—", "—")
            )
        else:
            if query:
                self.lbl_transfer_count.config(
                    text=f"Показано: {shown} из {total}", fg=self.teal
                )
            else:
                self.lbl_transfer_count.config(text=f"Файлов найдено: {total}", fg=self.teal)

    def _get_unique_dest_path(self, dest_dir, filename):
        base, ext = os.path.splitext(filename)
        candidate = os.path.join(dest_dir, filename)
        counter = 1
        while os.path.exists(candidate):
            candidate = os.path.join(dest_dir, f"{base} ({counter}){ext}")
            counter += 1
        return candidate

    def on_transfer(self):
        if not self.transfer_source_dir or not os.path.isdir(self.transfer_source_dir):
            messagebox.showwarning(
                "Не указано «Откуда»",
                "Сначала нажмите «⚙ Настройки (откуда / куда)» и выберите папку-источник."
            )
            return

        if not self.transfer_ebook_dir:
            messagebox.showwarning(
                "Не указана электронная книга",
                "Нажмите «⚙ Настройки (откуда / куда)» и укажите папку электронной книги, "
                "подключённой по USB."
            )
            return

        selection = self.transfer_tree.selection()
        if not selection:
            messagebox.showwarning(
                "Файлы не выбраны",
                "Нажмите на нужный файл в списке (или выберите несколько с зажатым Ctrl), "
                "а затем нажмите «📤 Перекинуть в электронную книгу»."
            )
            return

        selected_indices = [self.transfer_tree.index(s) for s in selection]
        selected_files = [
            self.transfer_files[i] for i in selected_indices
            if 0 <= i < len(self.transfer_files)
        ]

        if not selected_files:
            return

        try:
            os.makedirs(self.transfer_ebook_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror(
                "Ошибка электронной книги",
                f"Не удалось открыть папку электронной книги:\n{self.transfer_ebook_dir}\n\n{e}"
            )
            return

        copied = []
        errors = []

        for item in selected_files:
            try:
                dest_path = self._get_unique_dest_path(self.transfer_ebook_dir, item["name"])
                shutil.copy2(item["full_path"], dest_path)
                copied.append(os.path.basename(dest_path))
            except Exception as e:
                errors.append(f"{item['name']} — {e}")

        if copied:
            msg = (
                f"Успешно перекинуто файлов: {len(copied)}\n\n"
                f"Куда (электронная книга):\n{self.transfer_ebook_dir}\n\n"
                "Теперь можно безопасно отключить книгу от компьютера."
            )
            if errors:
                msg += "\n\nНе удалось скопировать:\n" + "\n".join(errors[:5])
            messagebox.showinfo("Перекинуто в электронную книгу", msg)
        else:
            messagebox.showerror(
                "Ошибка",
                "Не удалось перекинуть файлы:\n" + "\n".join(errors[:5])
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = ElderFriendlyApp(root)
    root.mainloop()

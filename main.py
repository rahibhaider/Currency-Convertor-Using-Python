import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import requests

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


API_KEY = os.getenv("EXCHANGE_API_KEY", "1c5204c15afd29ec96d69b35")
BASE_API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair"


class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.windowed_geometry = "680x560"
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda event: self.show_windowed())
        self.root.configure(bg="#282c34")

        self.bg_color = "#061512"
        self.panel_color = "#10221f"
        self.accent_color = "#2dd4bf"
        self.result_color = "#facc15"
        self.root.configure(bg=self.bg_color)
        self.background_label = None
        self.background_source = None
        self.background_photo = None
        self.background_size = None
        self.setup_background()

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TLabel", font=("Helvetica", 14), background=self.bg_color, foreground="white")
        self.style.configure("Header.TLabel", font=("Helvetica", 26, "bold"), background=self.bg_color, foreground=self.accent_color)
        self.style.configure("Card.TLabel", font=("Helvetica", 14, "bold"), background=self.panel_color, foreground="white")
        self.style.configure("Result.TLabel", font=("Helvetica", 17, "bold"), background="#061512", foreground=self.result_color, padding=12)
        self.style.configure("TEntry", font=("Helvetica", 14), padding=6, fieldbackground="#f8fafc")
        self.style.configure("TCombobox", font=("Helvetica", 14), padding=6, fieldbackground="#f8fafc")
        self.style.configure("TButton", font=("Helvetica", 14, "bold"), background=self.accent_color, foreground="black", padding=8)
        self.style.configure("Window.TButton", font=("Helvetica", 12, "bold"), background="#123d36", foreground="white", padding=3)

        self.currencies = {
            "AED": "United Arab Emirates Dirham", "AFN": "Afghan Afghani", "ALL": "Albanian Lek",
            "AMD": "Armenian Dram", "ANG": "Netherlands Antillean Guilder", "AOA": "Angolan Kwanza",
            "ARS": "Argentine Peso", "AUD": "Australian Dollar", "AWG": "Aruban Florin",
            "AZN": "Azerbaijani Manat", "BAM": "Bosnia and Herzegovina Convertible Mark",
            "BBD": "Barbadian Dollar", "BDT": "Bangladeshi Taka", "BGN": "Bulgarian Lev",
            "BHD": "Bahraini Dinar", "BIF": "Burundian Franc", "BMD": "Bermudian Dollar",
            "BND": "Brunei Dollar", "BOB": "Bolivian Boliviano", "BRL": "Brazilian Real",
            "BSD": "Bahamian Dollar", "BTN": "Bhutanese Ngultrum", "BWP": "Botswana Pula",
            "BYN": "Belarusian Ruble", "BZD": "Belize Dollar", "CAD": "Canadian Dollar",
            "CDF": "Congolese Franc", "CHF": "Swiss Franc", "CLP": "Chilean Peso",
            "CNY": "Chinese Yuan", "COP": "Colombian Peso", "CRC": "Costa Rican Colon",
            "CUP": "Cuban Peso", "CVE": "Cape Verdean Escudo", "CZK": "Czech Koruna",
            "DJF": "Djiboutian Franc", "DKK": "Danish Krone", "DOP": "Dominican Peso",
            "DZD": "Algerian Dinar", "EGP": "Egyptian Pound", "ERN": "Eritrean Nakfa",
            "ETB": "Ethiopian Birr", "EUR": "Euro", "FJD": "Fijian Dollar",
            "FKP": "Falkland Islands Pound", "FOK": "Faroese Krona", "GBP": "British Pound Sterling",
            "GEL": "Georgian Lari", "GGP": "Guernsey Pound", "GHS": "Ghanaian Cedi",
            "GIP": "Gibraltar Pound", "GMD": "Gambian Dalasi", "GNF": "Guinean Franc",
            "GTQ": "Guatemalan Quetzal", "GYD": "Guyanese Dollar", "HKD": "Hong Kong Dollar",
            "HNL": "Honduran Lempira", "HRK": "Croatian Kuna", "HTG": "Haitian Gourde",
            "HUF": "Hungarian Forint", "IDR": "Indonesian Rupiah", "ILS": "Israeli New Shekel",
            "IMP": "Isle of Man Pound", "INR": "Indian Rupee", "IQD": "Iraqi Dinar",
            "IRR": "Iranian Rial", "ISK": "Icelandic Krona", "JEP": "Jersey Pound",
            "JMD": "Jamaican Dollar", "JOD": "Jordanian Dinar", "JPY": "Japanese Yen",
            "KES": "Kenyan Shilling", "KGS": "Kyrgyzstani Som", "KHR": "Cambodian Riel",
            "KID": "Kiribati Dollar", "KMF": "Comorian Franc", "KRW": "South Korean Won",
            "KWD": "Kuwaiti Dinar", "KYD": "Cayman Islands Dollar", "KZT": "Kazakhstani Tenge",
            "LAK": "Lao Kip", "LBP": "Lebanese Pound", "LKR": "Sri Lankan Rupee",
            "LRD": "Liberian Dollar", "LSL": "Lesotho Loti", "LYD": "Libyan Dinar",
            "MAD": "Moroccan Dirham", "MDL": "Moldovan Leu", "MGA": "Malagasy Ariary",
            "MKD": "Macedonian Denar", "MMK": "Myanmar Kyat", "MNT": "Mongolian Tugrik",
            "MOP": "Macanese Pataca", "MRU": "Mauritanian Ouguiya", "MUR": "Mauritian Rupee",
            "MVR": "Maldivian Rufiyaa", "MWK": "Malawian Kwacha", "MXN": "Mexican Peso",
            "MYR": "Malaysian Ringgit", "MZN": "Mozambican Metical", "NAD": "Namibian Dollar",
            "NGN": "Nigerian Naira", "NIO": "Nicaraguan Cordoba", "NOK": "Norwegian Krone",
            "NPR": "Nepalese Rupee", "NZD": "New Zealand Dollar", "OMR": "Omani Rial",
            "PAB": "Panamanian Balboa", "PEN": "Peruvian Sol", "PGK": "Papua New Guinean Kina",
            "PHP": "Philippine Peso", "PKR": "Pakistani Rupee", "PLN": "Polish Zloty",
            "PYG": "Paraguayan Guarani", "QAR": "Qatari Riyal", "RON": "Romanian Leu",
            "RSD": "Serbian Dinar", "RUB": "Russian Ruble", "RWF": "Rwandan Franc",
            "SAR": "Saudi Riyal", "SBD": "Solomon Islands Dollar", "SCR": "Seychellois Rupee",
            "SDG": "Sudanese Pound", "SEK": "Swedish Krona", "SGD": "Singapore Dollar",
            "SHP": "Saint Helena Pound", "SLE": "Sierra Leonean Leone", "SOS": "Somali Shilling",
            "SRD": "Surinamese Dollar", "SSP": "South Sudanese Pound", "STN": "Sao Tome and Principe Dobra",
            "SYP": "Syrian Pound", "SZL": "Eswatini Lilangeni", "THB": "Thai Baht",
            "TJS": "Tajikistani Somoni", "TMT": "Turkmenistani Manat", "TND": "Tunisian Dinar",
            "TOP": "Tongan Pa'anga", "TRY": "Turkish Lira", "TTD": "Trinidad and Tobago Dollar",
            "TVD": "Tuvaluan Dollar", "TWD": "New Taiwan Dollar", "TZS": "Tanzanian Shilling",
            "UAH": "Ukrainian Hryvnia", "UGX": "Ugandan Shilling", "USD": "United States Dollar",
            "UYU": "Uruguayan Peso", "UZS": "Uzbekistani Som", "VES": "Venezuelan Bolivar",
            "VND": "Vietnamese Dong", "VUV": "Vanuatu Vatu", "WST": "Samoan Tala",
            "XAF": "Central African CFA Franc", "XCD": "East Caribbean Dollar", "XCG": "Caribbean Guilder",
            "XDR": "Special Drawing Rights", "XOF": "West African CFA Franc", "XPF": "CFP Franc",
            "YER": "Yemeni Rial", "ZAR": "South African Rand", "ZMW": "Zambian Kwacha",
            "ZWL": "Zimbabwean Dollar",
        }
        self.currency_symbols = {
            "AED": "د.إ", "AFN": "؋", "ALL": "L", "AMD": "֏", "ANG": "ƒ", "AOA": "Kz",
            "ARS": "$", "AUD": "$", "AWG": "ƒ", "AZN": "₼", "BAM": "KM", "BBD": "$",
            "BDT": "৳", "BGN": "лв", "BHD": ".د.ب", "BIF": "FBu", "BMD": "$", "BND": "$",
            "BOB": "Bs.", "BRL": "R$", "BSD": "$", "BTN": "Nu.", "BWP": "P", "BYN": "Br",
            "BZD": "$", "CAD": "$", "CDF": "FC", "CHF": "Fr", "CLP": "$", "CNY": "¥",
            "COP": "$", "CRC": "₡", "CUP": "$", "CVE": "$", "CZK": "Kč", "DJF": "Fdj",
            "DKK": "kr", "DOP": "$", "DZD": "دج", "EGP": "£", "ERN": "Nfk", "ETB": "Br",
            "EUR": "€", "FJD": "$", "FKP": "£", "FOK": "kr", "GBP": "£", "GEL": "₾",
            "GGP": "£", "GHS": "₵", "GIP": "£", "GMD": "D", "GNF": "FG", "GTQ": "Q",
            "GYD": "$", "HKD": "$", "HNL": "L", "HRK": "kn", "HTG": "G", "HUF": "Ft",
            "IDR": "Rp", "ILS": "₪", "IMP": "£", "INR": "₹", "IQD": "ع.د", "IRR": "﷼",
            "ISK": "kr", "JEP": "£", "JMD": "$", "JOD": "د.ا", "JPY": "¥", "KES": "KSh",
            "KGS": "с", "KHR": "៛", "KID": "$", "KMF": "CF", "KRW": "₩", "KWD": "د.ك",
            "KYD": "$", "KZT": "₸", "LAK": "₭", "LBP": "ل.ل", "LKR": "Rs", "LRD": "$",
            "LSL": "L", "LYD": "ل.د", "MAD": "د.م.", "MDL": "L", "MGA": "Ar", "MKD": "ден",
            "MMK": "K", "MNT": "₮", "MOP": "P", "MRU": "UM", "MUR": "₨", "MVR": "Rf",
            "MWK": "MK", "MXN": "$", "MYR": "RM", "MZN": "MT", "NAD": "$", "NGN": "₦",
            "NIO": "C$", "NOK": "kr", "NPR": "रू", "NZD": "$", "OMR": "ر.ع.", "PAB": "B/.",
            "PEN": "S/", "PGK": "K", "PHP": "₱", "PKR": "₨", "PLN": "zł", "PYG": "₲",
            "QAR": "ر.ق", "RON": "lei", "RSD": "дин", "RUB": "₽", "RWF": "FRw", "SAR": "﷼",
            "SBD": "$", "SCR": "₨", "SDG": "ج.س.", "SEK": "kr", "SGD": "$", "SHP": "£",
            "SLE": "Le", "SOS": "Sh", "SRD": "$", "SSP": "£", "STN": "Db", "SYP": "£",
            "SZL": "L", "THB": "฿", "TJS": "ЅМ", "TMT": "m", "TND": "د.ت", "TOP": "T$",
            "TRY": "₺", "TTD": "$", "TVD": "$", "TWD": "$", "TZS": "Sh", "UAH": "₴",
            "UGX": "USh", "USD": "$", "UYU": "$", "UZS": "so'm", "VES": "Bs.", "VND": "₫",
            "VUV": "VT", "WST": "T", "XAF": "FCFA", "XCD": "$", "XCG": "Cg", "XDR": "SDR",
            "XOF": "CFA", "XPF": "F", "YER": "﷼", "ZAR": "R", "ZMW": "ZK", "ZWL": "$",
        }
        self.currency_flags = {
            "AED": "🇦🇪", "AFN": "🇦🇫", "ALL": "🇦🇱", "AMD": "🇦🇲", "ANG": "🇨🇼",
            "AOA": "🇦🇴", "ARS": "🇦🇷", "AUD": "🇦🇺", "AWG": "🇦🇼", "AZN": "🇦🇿",
            "BAM": "🇧🇦", "BBD": "🇧🇧", "BDT": "🇧🇩", "BGN": "🇧🇬", "BHD": "🇧🇭",
            "BIF": "🇧🇮", "BMD": "🇧🇲", "BND": "🇧🇳", "BOB": "🇧🇴", "BRL": "🇧🇷",
            "BSD": "🇧🇸", "BTN": "🇧🇹", "BWP": "🇧🇼", "BYN": "🇧🇾", "BZD": "🇧🇿",
            "CAD": "🇨🇦", "CDF": "🇨🇩", "CHF": "🇨🇭", "CLP": "🇨🇱", "CNY": "🇨🇳",
            "COP": "🇨🇴", "CRC": "🇨🇷", "CUP": "🇨🇺", "CVE": "🇨🇻", "CZK": "🇨🇿",
            "DJF": "🇩🇯", "DKK": "🇩🇰", "DOP": "🇩🇴", "DZD": "🇩🇿", "EGP": "🇪🇬",
            "ERN": "🇪🇷", "ETB": "🇪🇹", "EUR": "🇪🇺", "FJD": "🇫🇯", "FKP": "🇫🇰",
            "FOK": "🇫🇴", "GBP": "🇬🇧", "GEL": "🇬🇪", "GGP": "🇬🇬", "GHS": "🇬🇭",
            "GIP": "🇬🇮", "GMD": "🇬🇲", "GNF": "🇬🇳", "GTQ": "🇬🇹", "GYD": "🇬🇾",
            "HKD": "🇭🇰", "HNL": "🇭🇳", "HRK": "🇭🇷", "HTG": "🇭🇹", "HUF": "🇭🇺",
            "IDR": "🇮🇩", "ILS": "🇮🇱", "IMP": "🇮🇲", "INR": "🇮🇳", "IQD": "🇮🇶",
            "IRR": "🇮🇷", "ISK": "🇮🇸", "JEP": "🇯🇪", "JMD": "🇯🇲", "JOD": "🇯🇴",
            "JPY": "🇯🇵", "KES": "🇰🇪", "KGS": "🇰🇬", "KHR": "🇰🇭", "KID": "🇰🇮",
            "KMF": "🇰🇲", "KRW": "🇰🇷", "KWD": "🇰🇼", "KYD": "🇰🇾", "KZT": "🇰🇿",
            "LAK": "🇱🇦", "LBP": "🇱🇧", "LKR": "🇱🇰", "LRD": "🇱🇷", "LSL": "🇱🇸",
            "LYD": "🇱🇾", "MAD": "🇲🇦", "MDL": "🇲🇩", "MGA": "🇲🇬", "MKD": "🇲🇰",
            "MMK": "🇲🇲", "MNT": "🇲🇳", "MOP": "🇲🇴", "MRU": "🇲🇷", "MUR": "🇲🇺",
            "MVR": "🇲🇻", "MWK": "🇲🇼", "MXN": "🇲🇽", "MYR": "🇲🇾", "MZN": "🇲🇿",
            "NAD": "🇳🇦", "NGN": "🇳🇬", "NIO": "🇳🇮", "NOK": "🇳🇴", "NPR": "🇳🇵",
            "NZD": "🇳🇿", "OMR": "🇴🇲", "PAB": "🇵🇦", "PEN": "🇵🇪", "PGK": "🇵🇬",
            "PHP": "🇵🇭", "PKR": "🇵🇰", "PLN": "🇵🇱", "PYG": "🇵🇾", "QAR": "🇶🇦",
            "RON": "🇷🇴", "RSD": "🇷🇸", "RUB": "🇷🇺", "RWF": "🇷🇼", "SAR": "🇸🇦",
            "SBD": "🇸🇧", "SCR": "🇸🇨", "SDG": "🇸🇩", "SEK": "🇸🇪", "SGD": "🇸🇬",
            "SHP": "🇸🇭", "SLE": "🇸🇱", "SOS": "🇸🇴", "SRD": "🇸🇷", "SSP": "🇸🇸",
            "STN": "🇸🇹", "SYP": "🇸🇾", "SZL": "🇸🇿", "THB": "🇹🇭", "TJS": "🇹🇯",
            "TMT": "🇹🇲", "TND": "🇹🇳", "TOP": "🇹🇴", "TRY": "🇹🇷", "TTD": "🇹🇹",
            "TVD": "🇹🇻", "TWD": "🇹🇼", "TZS": "🇹🇿", "UAH": "🇺🇦", "UGX": "🇺🇬",
            "USD": "🇺🇸", "UYU": "🇺🇾", "UZS": "🇺🇿", "VES": "🇻🇪", "VND": "🇻🇳",
            "VUV": "🇻🇺", "WST": "🇼🇸", "XAF": "🌍", "XCD": "🌎", "XCG": "🇨🇼",
            "XDR": "🌐", "XOF": "🌍", "XPF": "🇵🇫", "YER": "🇾🇪", "ZAR": "🇿🇦",
            "ZMW": "🇿🇲", "ZWL": "🇿🇼",
        }
        self.currency_options = self.format_currency_options()

        self.create_widgets()

    def setup_background(self):
        background_path = os.path.join(os.path.dirname(__file__), "assets", "currency-background.png")
        if not os.path.exists(background_path):
            return

        self.background_label = tk.Label(self.root, bg=self.bg_color, bd=0)
        self.background_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.background_label.lower()

        if Image is None:
            try:
                self.background_photo = tk.PhotoImage(file=background_path)
                self.background_label.config(image=self.background_photo)
            except tk.TclError:
                self.background_label.destroy()
                self.background_label = None
            return

        self.background_source = Image.open(background_path)
        self.root.bind("<Configure>", self.resize_background, add="+")
        self.root.after(100, self.resize_background)

    def resize_background(self, event=None):
        if not self.background_source or not self.background_label:
            return

        width = self.root.winfo_width()
        height = self.root.winfo_height()
        if width <= 1 or height <= 1 or self.background_size == (width, height):
            return

        self.background_size = (width, height)
        source_width, source_height = self.background_source.size
        scale = max(width / source_width, height / source_height)
        resized_width = int(source_width * scale)
        resized_height = int(source_height * scale)

        resample_filter = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
        resized = self.background_source.resize((resized_width, resized_height), resample_filter)
        left = (resized_width - width) // 2
        top = (resized_height - height) // 2
        cropped = resized.crop((left, top, left + width, top + height))

        self.background_photo = ImageTk.PhotoImage(cropped)
        self.background_label.config(image=self.background_photo)
        self.background_label.lower()

    def create_widgets(self):
        header_frame = tk.Frame(self.root, bg=self.bg_color)
        header_frame.pack(fill="x", pady=18, padx=18)
        header_frame.grid_columnconfigure(0, minsize=36)
        header_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(header_frame, text="Currency Converter", style="Header.TLabel").grid(row=0, column=1)
        self.screen_button = ttk.Button(header_frame, text="▢", width=3, style="Window.TButton", command=self.toggle_fullscreen)
        self.screen_button.grid(row=0, column=2, sticky="e")

        card = tk.Frame(self.root, bg=self.panel_color, highlightbackground=self.accent_color, highlightthickness=1)
        card.pack(pady=25, padx=40)

        frame = tk.Frame(card, bg=self.panel_color)
        frame.pack(padx=44, pady=34)
        frame.grid_columnconfigure(1, minsize=420)

        ttk.Label(frame, text="From", style="Card.TLabel").grid(row=0, column=0, padx=12, pady=8, sticky="w")
        self.from_currency_var = tk.StringVar()
        self.from_currency = ttk.Combobox(frame, textvariable=self.from_currency_var, font=("Helvetica", 14), width=34)
        self.from_currency["values"] = self.currency_options
        self.from_currency.set(self.format_currency_option("USD"))
        self.from_currency.grid(row=0, column=1, padx=12, pady=8, sticky="ew")
        self.from_currency_var.trace_add("write", lambda *args: self.filter_currency_options("from"))
        self.from_suggestions = tk.Listbox(
            frame,
            height=4,
            font=("Helvetica", 12),
            bg="#f8fafc",
            fg="#111827",
            selectbackground=self.accent_color,
            selectforeground="#111827",
            activestyle="none",
        )
        self.from_suggestions.grid(row=1, column=1, padx=12, pady=(0, 8), sticky="ew")
        self.from_suggestions.grid_remove()
        self.from_suggestions.bind("<<ListboxSelect>>", lambda event: self.select_suggestion("from"))

        ttk.Label(frame, text="To", style="Card.TLabel").grid(row=2, column=0, padx=12, pady=8, sticky="w")
        self.to_currency_var = tk.StringVar()
        self.to_currency = ttk.Combobox(frame, textvariable=self.to_currency_var, font=("Helvetica", 14), width=34)
        self.to_currency["values"] = self.currency_options
        self.to_currency.set(self.format_currency_option("NPR"))
        self.to_currency.grid(row=2, column=1, padx=12, pady=8, sticky="ew")
        self.to_currency_var.trace_add("write", lambda *args: self.filter_currency_options("to"))
        self.to_suggestions = tk.Listbox(
            frame,
            height=4,
            font=("Helvetica", 12),
            bg="#f8fafc",
            fg="#111827",
            selectbackground=self.accent_color,
            selectforeground="#111827",
            activestyle="none",
        )
        self.to_suggestions.grid(row=3, column=1, padx=12, pady=(0, 8), sticky="ew")
        self.to_suggestions.grid_remove()
        self.to_suggestions.bind("<<ListboxSelect>>", lambda event: self.select_suggestion("to"))

        ttk.Label(frame, text="Amount", style="Card.TLabel").grid(row=4, column=0, padx=12, pady=(18, 8), sticky="w")
        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(frame, font=("Helvetica", 16), justify="center", textvariable=self.amount_var, width=16)
        self.amount_entry.grid(row=4, column=1, padx=12, pady=(18, 8), sticky="w")
        self.amount_var.trace_add("write", self.validate_number_input)
        self.amount_entry.insert(0, "1")

        self.convert_button = ttk.Button(frame, text="Convert", command=self.convert_currency)
        self.convert_button.grid(row=5, column=0, columnspan=2, pady=(18, 14))

        self.result_label = ttk.Label(self.root, text="1.0 USD = 139.62 NPR", style="Result.TLabel")
        self.result_label.pack(pady=10)

    def format_currency_options(self):
        return [self.format_currency_option(code) for code in sorted(self.currencies)]

    def format_currency_option(self, code):
        name = self.currencies[code]
        return f"{code} {self.currency_symbols.get(code, '')} {self.currency_flags.get(code, '')} - {name}"

    def get_currency_code(self, currency_option):
        return currency_option.split()[0]

    def toggle_fullscreen(self):
        if self.root.attributes("-fullscreen"):
            self.show_windowed()
        else:
            self.show_fullscreen()

    def show_fullscreen(self):
        self.root.attributes("-fullscreen", True)
        self.screen_button.config(text="▢")

    def show_windowed(self):
        self.root.attributes("-fullscreen", False)
        self.root.geometry(self.windowed_geometry)
        self.root.resizable(False, False)
        self.screen_button.config(text="□")

    def filter_currency_options(self, currency_type):
        combobox = self.from_currency if currency_type == "from" else self.to_currency
        suggestions = self.from_suggestions if currency_type == "from" else self.to_suggestions
        search_text = combobox.get().strip().lower()

        filtered_options = [
            option for option in self.currency_options
            if search_text in option.lower()
        ]

        combobox["values"] = filtered_options
        self.update_suggestions(suggestions, filtered_options, search_text)

    def update_suggestions(self, suggestions, filtered_options, search_text):
        suggestions.delete(0, tk.END)
        if not search_text or not filtered_options:
            suggestions.grid_remove()
            return

        for option in filtered_options[:6]:
            suggestions.insert(tk.END, option)
        suggestions.grid()

    def select_suggestion(self, currency_type):
        suggestions = self.from_suggestions if currency_type == "from" else self.to_suggestions
        combobox = self.from_currency if currency_type == "from" else self.to_currency

        selection = suggestions.curselection()
        if not selection:
            return

        selected_currency = suggestions.get(selection[0])
        combobox.set(selected_currency)
        suggestions.grid_remove()

    def validate_number_input(self, *args):
        """Restricts input to valid decimal numbers."""
        value = self.amount_var.get()
        try:
            if value:
                float(value)
        except ValueError:
            self.amount_var.set(value[:-1])

    def convert_currency(self):
        """Performs currency conversion."""
        from_currency = self.from_currency.get()
        to_currency = self.to_currency.get()

        if not from_currency or not to_currency:
            messagebox.showerror("Invalid Currency", "Please select both currencies.")
            return

        from_cur = self.get_currency_code(from_currency)
        to_cur = self.get_currency_code(to_currency)
        amount = self.amount_var.get()

        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid amount.")
            return

        threading.Thread(target=self.fetch_conversion, args=(from_cur, to_cur, amount), daemon=True).start()

    def fetch_conversion(self, from_cur, to_cur, amount):
        """Fetches conversion rates from API and updates UI."""
        try:
            response = requests.get(f"{BASE_API_URL}/{from_cur}/{to_cur}", timeout=5)
            data = response.json()

            rate = data.get("conversion_rate")
            if not rate:
                raise ValueError("Invalid API response")

            converted_amount = round(amount * rate, 2)
            self.result_label.config(text=f"{amount} {from_cur} = {converted_amount} {to_cur}")

        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()

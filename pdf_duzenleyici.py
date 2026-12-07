import tkinter as tk
from tkinter import filedialog, messagebox
import os
import re

try:
    import pymupdf as fitz
except ImportError:
    import fitz  # Eski PyMuPDF sürümleri için yedek


def turkce_font_bul():
    """İşletim sistemine göre Türkçe karakter destekli font yolunu bulur."""
    aday_fontlar = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for yol in aday_fontlar:
        if os.path.exists(yol):
            return yol
    return None


class PDFDuzenleyiciApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Çevrimdışı PDF Bul, Değiştir ve Gizle")
        self.root.geometry("520x670")
        self.root.configure(padx=20, pady=20)

        self.pdf_yolu = ""
        self.bulunan_kelimeler = []

        # --- 1. DOSYA YÜKLEME ---
        tk.Label(root, text="1. PDF Dosyasını Seçin", font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 5))
        self.btn_dosya = tk.Button(
            root,
            text="📁 PDF Dosyası Seç",
            command=self.dosya_sec,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=5,
        )
        self.btn_dosya.pack(fill="x", pady=4)

        self.lbl_dosya = tk.Label(root, text="Henüz dosya seçilmedi", fg="gray", font=("Arial", 9))
        self.lbl_dosya.pack(anchor="w", pady=(0, 12))

        # --- 2. BUL VE DEĞİŞTİR ---
        frame_degistir = tk.LabelFrame(root, text="2. Bul ve Değiştir (Kalıcı)", font=("Arial", 10, "bold"), padx=15, pady=12)
        frame_degistir.pack(fill="x", pady=8)

        tk.Label(frame_degistir, text="Aranan Kelime:").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_eski = tk.Entry(frame_degistir, width=30)
        self.ent_eski.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(frame_degistir, text="Yeni Metin (Silmek için boş bırakın):").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_yeni = tk.Entry(frame_degistir, width=30)
        self.ent_yeni.grid(row=1, column=1, padx=10, pady=5)

        self.btn_degistir = tk.Button(
            frame_degistir,
            text="✏️ Bul ve Değiştir",
            command=self.metin_degistir,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=4,
        )
        self.btn_degistir.grid(row=2, column=0, columnspan=2, pady=(12, 2))

        # --- 3. OTOMATİK SOYİSİM / KELİME ANALİZİ VE SİLME ---
        frame_sil = tk.LabelFrame(
            root,
            text="3. Otomatik Soyisim Analizi ve Toplu Gizleme (Soyağacı / Liste PDF)",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=12,
        )
        frame_sil.pack(fill="both", expand=True, pady=10)

        self.btn_analiz = tk.Button(
            frame_sil,
            text="🔍 PDF'i Analiz Et ve Soyisimleri Listele",
            command=self.analiz_et,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=4,
        )
        self.btn_analiz.pack(fill="x", pady=(0, 8))

        liste_cerceve = tk.Frame(frame_sil)
        liste_cerceve.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(liste_cerceve)
        scrollbar.pack(side="right", fill="y")

        self.liste_kutusu = tk.Listbox(
            liste_cerceve,
            selectmode=tk.MULTIPLE,
            height=9,
            yscrollcommand=scrollbar.set,
        )
        self.liste_kutusu.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.liste_kutusu.yview)

        buton_cerceve = tk.Frame(frame_sil)
        buton_cerceve.pack(fill="x", pady=(8, 0))

        self.btn_secilenleri_sil = tk.Button(
            buton_cerceve,
            text="🗑️ Seçilenleri Sil",
            command=self.secilenleri_sil,
            bg="#E91E63",
            fg="white",
            font=("Arial", 9, "bold"),
            state="disabled",
            pady=5,
        )
        self.btn_secilenleri_sil.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_tumunu_sil = tk.Button(
            buton_cerceve,
            text="🗑️ Listedeki Tümünü Sil",
            command=self.tumunu_sil,
            bg="#f44336",
            fg="white",
            font=("Arial", 9, "bold"),
            state="disabled",
            pady=5,
        )
        self.btn_tumunu_sil.pack(side="right", fill="x", expand=True, padx=(5, 0))

    def dosya_sec(self):
        yol = filedialog.askopenfilename(title="PDF Dosyası Seç", filetypes=[("PDF Dosyaları", "*.pdf")])
        if yol:
            self.pdf_yolu = yol
            self.lbl_dosya.config(text=f"Seçilen: {os.path.basename(yol)}", fg="black")
            self.liste_kutusu.delete(0, tk.END)
            self.bulunan_kelimeler = []
            self.btn_secilenleri_sil.config(state="disabled")
            self.btn_tumunu_sil.config(state="disabled")

    def metin_degistir(self):
        if not self.pdf_yolu:
            messagebox.showwarning("Uyarı", "Lütfen önce bir PDF dosyası yükleyin.")
            return

        eski_kelime = self.ent_eski.get().strip()
        yeni_kelime = self.ent_yeni.get().strip()

        if not eski_kelime:
            messagebox.showwarning("Uyarı", "Lütfen değiştirmek istediğiniz kelimeyi yazın.")
            return

        isim_koku, uzanti = os.path.splitext(self.pdf_yolu)
        cikti_yolu = f"{isim_koku}_Duzenlenmis{uzanti}"
        font_yolu = turkce_font_bul()

        try:
            doc = fitz.open(self.pdf_yolu)
            toplam_degisim = 0

            for page in doc:
                eslesmeler = page.search_for(eski_kelime)
                if eslesmeler:
                    toplam_degisim += len(eslesmeler)
                    for rect in eslesmeler:
                        page.add_redact_annot(rect, fill=(1, 1, 1))
                    page.apply_redactions()

                    if yeni_kelime:
                        for rect in eslesmeler:
                            fs = rect.height * 0.78
                            baslangic = fitz.Point(rect.x0, rect.y1 - (rect.height * 0.18))
                            if font_yolu:
                                page.insert_text(
                                    baslangic,
                                    yeni_kelime,
                                    fontsize=fs,
                                    fontname="tr_font",
                                    fontfile=font_yolu,
                                    color=(0, 0, 0),
                                )
                            else:
                                page.insert_text(
                                    baslangic,
                                    yeni_kelime,
                                    fontsize=fs,
                                    fontname="helv",
                                    color=(0, 0, 0),
                                )

            if toplam_degisim > 0:
                doc.save(cikti_yolu, garbage=3, deflate=True)
                messagebox.showinfo(
                    "Başarılı",
                    f"Toplam {toplam_degisim} adet '{eski_kelime}' işlendi.\n\nYeni dosya: {os.path.basename(cikti_yolu)}",
                )
            else:
                messagebox.showinfo("Bulunamadı", f"PDF içinde '{eski_kelime}' kelimesi bulunamadı.")
            doc.close()
        except Exception as e:
            messagebox.showerror("Hata", f"İşlem sırasında bir hata oluştu:\n{e}")

    def analiz_et(self):
        if not self.pdf_yolu:
            messagebox.showwarning("Uyarı", "Lütfen önce bir PDF dosyası yükleyin.")
            return

        olasi_soyisimler = set()
        try:
            doc = fitz.open(self.pdf_yolu)
            for page in doc:
                metin = page.get_text("text")
                for satir in metin.split("\n"):
                    satir = satir.strip()
                    if not satir or satir in ["d.", "ö.", "e.", "e"] or satir.isdigit():
                        continue
                    satir = re.sub(r"(?:^|\s)(d\.|ö\.|e\.|[0-9]+)(?=\s|$)", "", satir).strip()
                    kelimeler = satir.split()
                    if len(kelimeler) >= 2:
                        son_kelime = re.sub(r"[^\w\s]", "", kelimeler[-1])
                        if len(son_kelime) >= 3:
                            olasi_soyisimler.add(son_kelime)
            doc.close()

            self.bulunan_kelimeler = sorted(list(olasi_soyisimler), key=lambda x: x.lower())
            self.liste_kutusu.delete(0, tk.END)
            for isim in self.bulunan_kelimeler:
                self.liste_kutusu.insert(tk.END, isim)

            if self.bulunan_kelimeler:
                self.btn_secilenleri_sil.config(state="normal")
                self.btn_tumunu_sil.config(state="normal")
                messagebox.showinfo("Analiz Tamamlandı", f"{len(self.bulunan_kelimeler)} adet olası soyisim tespit edildi.")
            else:
                messagebox.showinfo("Sonuç", "Otomatik soyisim tespit edilemedi.")
        except Exception as e:
            messagebox.showerror("Hata", f"Analiz sırasında hata oluştu:\n{e}")

    def _kelime_listesini_sil(self, silinecekler):
        if not silinecekler:
            messagebox.showwarning("Uyarı", "Silinecek kelime seçilmedi.")
            return

        isim_koku, uzanti = os.path.splitext(self.pdf_yolu)
        cikti_yolu = f"{isim_koku}_Temizlenmis{uzanti}"

        try:
            doc = fitz.open(self.pdf_yolu)
            toplam_silinen = 0
            for kelime in silinecekler:
                for page in doc:
                    eslesmeler = page.search_for(kelime)
                    if eslesmeler:
                        toplam_silinen += len(eslesmeler)
                        for rect in eslesmeler:
                            page.add_redact_annot(rect, fill=(1, 1, 1))
                        page.apply_redactions()

            if toplam_silinen > 0:
                doc.save(cikti_yolu, garbage=3, deflate=True)
                messagebox.showinfo(
                    "Tamamlandı",
                    f"Toplam {toplam_silinen} eşleşme kalıcı olarak silindi.\n\nYeni dosya: {os.path.basename(cikti_yolu)}",
                )
            else:
                messagebox.showinfo("Bilgi", "Seçilen kelimeler PDF içinde bulunamadı.")
            doc.close()
        except Exception as e:
            messagebox.showerror("Hata", f"Silme işlemi sırasında hata oluştu:\n{e}")

    def secilenleri_sil(self):
        indeksler = self.liste_kutusu.curselection()
        secilenler = [self.liste_kutusu.get(i) for i in indeksler]
        self._kelime_listesini_sil(secilenler)

    def tumunu_sil(self):
        self._kelime_listesini_sil(self.bulunan_kelimeler)


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFDuzenleyiciApp(root)
    root.mainloop()

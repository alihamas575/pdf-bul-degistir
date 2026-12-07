# Çevrimdışı PDF Bul, Değiştir ve Gizle

PDF dosyalarındaki metinleri **tamamen çevrimdışı (offline)** olarak kalıcı biçimde silmek (redaksiyon) veya Türkçe karakter destekli yeni metinlerle değiştirmek için geliştirilmiş, masaüstü arayüzlü (Tkinter) Python uygulamasıdır.

Özellikle Gramps gibi soyağacı programlarından alınan PDF raporlarında soyisim gizlemek veya herhangi bir PDF dosyasında toplu "Bul ve Değiştir" yapmak için tasarlanmıştır.

## Özellikler

- **%100 Çevrimdışı ve Güvenli:** Dosyalarınız hiçbir bulut sunucusuna yüklenmez; tüm işlemler kendi bilgisayarınızda gerçekleşir.
- **Gerçek Metin Silme (Redaksiyon):** PyMuPDF'nin `apply_redactions()` motorunu kullanarak metni yalnızca üzerini boyayarak değil, PDF'in veri katmanından kalıcı olarak siler.
- **Türkçe Karakter Desteği:** Sistem fontlarını (Arial / DejaVuSans) kullanarak `ç, ğ, ı, İ, ö, ş, ü` karakterlerini bozulmadan yazar.
- **Otomatik Soyisim Analizi:** Soyağacı veya isim listesi içeren PDF'lerdeki olası soyisimleri otomatik tespit eder; ister seçtiklerinizi ister tümünü tek tıkla temizler.
- **Orijinal Dosyayı Korur:** İşlem sonucunda her zaman yeni bir PDF (`_Duzenlenmis.pdf` veya `_Temizlenmis.pdf`) oluşturur, ana dosyanıza dokunmaz.

## Kurulum

### 1. Gereksinimler
- Python 3.8 veya üzeri

### 2. Projeyi İndirin ve Bağımlılıkları Yükleyin
```bash
git clone https://github.com/alihamas575/pdf-bul-degistir.git
cd pdf-bul-degistir
pip install -r requirements.txt
```

### 3. Uygulamayı Çalıştırın
```bash
python pdf_duzenleyici.py
```

## Kullanım

1. **PDF Dosyası Seç** butonuna tıklayarak işlem yapmak istediğiniz dosyayı seçin.
2. **Bul ve Değiştir** bölümüne aranan kelimeyi ve yerine yazılacak yeni metni girin (sadece silmek için yeni metin alanını boş bırakın).
3. Soyağacı gibi listelerde toplu soyisim temizliği için **PDF'i Analiz Et** butonuna basın, listeden istediklerinizi seçin veya **Listedeki Tümünü Sil** butonunu kullanın.

## Tek Dosya (.exe) Olarak Paketleme (Opsiyonel)

Python kurulu olmayan Windows bilgisayarlarda doğrudan çalıştırılabilir `.exe` dosyası üretmek için:

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --name "PDF_Bul_Degistir" pdf_duzenleyici.py
```

Oluşturulan `.exe` dosyası `dist/` klasörü içinde yer alacaktır.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır. Özgürce kullanabilir, değiştirebilir ve paylaşabilirsiniz.

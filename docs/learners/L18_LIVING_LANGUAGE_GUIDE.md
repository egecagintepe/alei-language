# Alei Academy — Living Language öğrenci rehberi

**Durum:** L18 deneysel öğrenci materyali. Çalışma standardı v1.1.0. Bu rehber bir yeterlilik sertifikası, onaylanmış v1.2 standardı veya bağımsız dil doğrulaması değildir.

## 1. Önce konuş, sonra kuralı öğren

- Alei! — Merhaba!
- Sai süli le? — İyi misin?
- Mei süli. — İyiyim.
- Mei saelen sain. — Seni seviyorum.
- Mei naelen nemin. — Su istiyorum.

Bu örnekler kaynak standardın çekirdek biçimleridir. Resmî sözlükten ve kaynak derslerinden başlayın; L18 deneysel sözlüğüne geçtiğinizde yeni köklerin statüsünü dikkate alın.

## 2. Yazım ve telaffuz

Kaynak: [v1.0 §2](../../standard/adsiz_dil_acik_anlam_standardi_v1_0.md). Alei 28 harfli Latin temelli bir yazı sistemi kullanır.

| Ünlü | a | e | ı | i | o | ö | u | ü |
|---|---|---|---|---|---|---|---|---|
| IPA | /a/ | /e/ | /ɯ/ | /i/ | /o/ | /ø/ | /u/ | /y/ |

| Ünsüz | b | d | f | g | h | j | k | l | m | n | ñ | ŋ | p | r | s | ş | t | v | y | z |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IPA | b | d | f | g | h | ʒ | k | l | m | n | ɲ | ŋ | p | ɾ | s | ʃ | t | v | j | z |

- Türkçedeki gibi **i/ı** ayrı sesler; büyük harfleri **İ/I**. Örneğin deneysel il parçacığı cümle başında İl olur.
- ñ, İspanyolcadaki ñ'ye; ŋ, İngilizce sing kelimesinin son sesine karşılık gelir. Kaynakta ny/ng sade yazımı mesajlaşma için tanımlanır; resmî yazımda ñ/ŋ korunur.
- ai, ei, ae, au tek ünlü kayışı; diğer yan yana ünlüler ayrı çekirdeklerdir. Üç bitişik ünlü veya ünsüz yoktur.
- Sondan ikinci hece genel vurgu kuralıdır: no-RE-li, a-RE-mi. Tek hece doğal vurgusunu taşır.
- Alei selamının vurgu yazımı kaynak kuralı ve eski README arasında farklıdır. [Issue #11](https://github.com/egecagintepe/alei-language/issues/11) açık; ayrı istisna kabul edilmiş değildir.
- Açık-anlam parçaları tireyle yazılır, tire ses değildir. Yeni deneysel hae/vau kapsam belirteçleri yazıdaki grupları konuşmada işaretlemeye adaydır.

```bash
python -m alei_language.cli l18-pronunciation Mayena
```

Çıktı yazıdaki ünlü çekirdekleri ve tahmini vurguyu verir. Tam heceleme, ses kaydı, fonetik kalite veya TTS üretmez.

## 3. Çekirdek dilbilgisi

| İşlev | Örnek | Anlam |
|---|---|---|
| Zamir | Mei / Sai / Eli | Ben / sen / o (cinsiyetsiz) |
| Çoğul | Meina / Saina / Elina | Biz / siz / onlar |
| Türetme | Sael → Saelen | Sevgi bağı → sevmek |
| Nesne | Tüvan → tüvanan | Kitap → kitabı |
| Çoğul nesne | Lera → lerana → leranan | Kişi → kişiler → kişileri |
| Geçmiş | Mei da sileven tüvanan. | Kitabı okudum. |
| Gelecek | Mei va sileven tüvanan. | Kitabı okuyacağım. |
| Olumsuz | Mei ne da sileven tüvanan. | Kitabı okumadım. |
| Soru | Sai da sileven tüvanan le? | Kitabı okudun mu? |
| Sahiplik | Mei ri lem | Benim evim |
| Konum | Mei lem lo. | Evdeyim. |
| Hareket | Mei va avelen lem ta. | Eve gideceğim. |

Nötr sıra özne-fiil-nesne; nesne odaklı SOV da kaynakta izinlidir. Türetme ekleri her kökte otomatik geçerli değildir; sözlükteki kayıt ve lisanslı deneysel türetimler esas alınır. Sayılar, sıfatlar, bağlaçlar ve ke ile eylem içerikleri için kaynak derslerini tamamlayın.

## 4. Dört öğrenme basamağı

1. **Temel (8 ders):** kaynak selam, duygu, zaman, ihtiyaç, hareket, mesaj, soru, miktar. Bu derslerin metni v1.0 örneklerini korur; eski yardım yazımları da kaynak olduğu için değişmeden kalabilir. Güncel tercih Mirav/Miraven.
2. **Kelime (15 ders):** aile, yemek, ev, giysi, ulaşım, sağlık, takvim, doğa, araçlar, iş, dijital hayat, duygu, eylem, toplum, duyu. Her derste 8 aday kök, 8 bağlam ve 24 kontrollü varyant vardır.
3. **Konuşma (10 ders):** kahvaltı, alışveriş, yolculuk, sağlık görüşmesi, okul, proje, dijital güvenlik, dostluk, ev işleri ve doğada yürüyüş.
4. **Uzun okuma (3 ders):** Nehirdeki mektup (30 satır), Gecenin ışığı (12 satır), Bilgi, güven ve bilim (12 satır). Satırları sırayla okuyun; her birini bağımsız cümle yerine metin içindeki bağlamıyla değerlendirin.

Bu basamaklar CEFR düzeyi değildir. Günde bir ders ya da belirli bir sürede akıcılık garantisi verilmez. Önce Alei → Türkçe, ardından Türkçe → Alei yönünde çalışmak önerilen başlangıç yöntemidir; gerçek öğrenme sonuçları ölçülmedi.

## 5. Örnek ders: Aile

**Deneysel:** Mayena anne, Bavren baba, Neyara ebeveyn, Şirema kardeş, Haveda büyükanne/büyükbaba, Ravina akraba, Peyla bebek, Vamira misafir ağırlayan ev sahibi.

```text
Mei da liren mei ri mayenan.
Annemi gördüm.
I saw my mother.

Mei ne da liren mei ri mayenan.
Annemi görmedim.
I did not see my mother.

Mei da liren mei ri mayenan le?
Annemi gördüm mü?
Did I see my mother?

Mei va liren mei ri mayenan.
Annemi göreceğim.
I will see my mother.
```

Bir kelimenin aynı cümledeki zaman, olumsuzluk ve soru farklarını gör; bu kontrollü alıştırmalar özgün dört bağımsız anlatım örneği olarak sayılmaz.

## 6. Öğrenme araçları

Çevrimdışı [Living Language sayfası](../site/living.html), repo yerel kopyasında doğrudan tarayıcıyla açılır; internet bağlantısı gerekmez. 884 sözlük satırı ve 36 dersin veri paketi sayfayla birlikte gelir. Aramada resmî, tarihsel ve deneysel kayıtlar ayırt edilir. İngilizce eski kaynak etiketleri tam çeviri değil; yeni İngilizce glosslar AI önerisidir.

```bash
python -m alei_language.cli l18-dictionary mother --language en
python -m alei_language.cli l18-dictionary anne --official-only
python -m alei_language.cli l18-academy
python -m alei_language.cli l18-lesson vocab-family --reveal
python -m alei_language.cli l18-lesson text-story --direction alei-to-tr --reveal
python -m alei_language.cli l18-quiz vocab-family --seed 12 --count 8
python -m alei_language.cli l18-check vocab-family L18-LEX-001 'Mei da liren mei ri mayenan.'
```

Yanıt kontrolü yalnızca referans biçimiyle eşleşmeyi ölçer. Başka doğru ifadeler olabilir. Bilinmeyen kelime için kesin anlam uydurma; sözlüğü, biçimbilgisi ve açık-anlam çözümünü ayrı kullan.

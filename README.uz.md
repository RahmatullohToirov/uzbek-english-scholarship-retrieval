# Stipendiyalarni oʻzbek va ingliz tillarida qidirish

[Interaktiv tajriba](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q02/uz/uz/0) · [English](README.md) · [Maʼlumotlar](data/README.md) · [Natijalar](results/summary.md)

Oʻzbek tilida berilgan savolga ingliz tilidagi stipendiya tavsiflaridan mos javob topish qanchalik oson? Ushbu tajriba 24 ta dastur va ikki tilda yozilgan 32 ta savol asosida uchta qidiruv usulini solishtiradi. Savol va tavsif tillari alohida tanlanadi.

**Dastlabki natija.** Oʻzbekcha savollar va inglizcha tavsiflarda E5 modeli nDCG@10 boʻyicha 0,809 ball oldi. Har ikki matn oʻzbekcha boʻlganda uchta belgidan iborat ketma-ketliklar bilan ishlaydigan BM25 usuli eng yuqori natijani koʻrsatdi (0,972).

## Yozuvni oʻzgartirsak, natija qanday boʻladi?

Oʻzbekcha tavsiflar lotin yozuvida qoldi. Bir xil savollar kirill yozuvida berilganda E5 natijasi 0,860 dan 0,678 ga tushdi. Savollar oddiy qoidalar yordamida yana lotin yozuviga oʻgirilganda natija 0,856 ga yetdi. Inglizcha tavsiflarda esa biror yozuvning ustunligini aniqlash uchun dalil yetarli boʻlmadi.

[Natijalarni solishtirish](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) · [Tajriba tafsilotlari](experiments/orthography.md) · [Barcha natijalar](experiments/scripts/summary.md)

## Ishga tushirish

Loyiha papkasida Python 3.11 yordamida quyidagi buyruqlarni bajaring. Saqlangan natijalarni tekshirish uchun modelni yuklab olish shart emas.

```bash
python3 -m benchmark search --corpus uz "Shvetsiyada magistratura kontraktini qaysi grant qoplaydi?"
python3 -m benchmark evaluate --replay results/e5.tsv
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv
python3 -m benchmark search --corpus uz --latinize "Оксфордда магистратурага қандай грантлар бор?"
python3 -m unittest discover -s tests
```

E5 modelini oʻrnatish va yangi savol bilan sinash tartibi [asosiy qoʻllanmada](README.md#run-the-neural-model) keltirilgan.

## Maʼlumotlar va cheklovlar

Har bir [tavsif](data/corpus.tsv) uchun rasmiy manba berilgan. [Savollar jadvalida](data/intents.tsv) mos dasturlar va tanlash sabablari koʻrsatilgan. Matnlar, savollar va moslik belgilari sunʼiy intellekt yordamida tayyorlangan. Ular ikki tilni biladigan mustaqil mutaxassislar tomonidan hali tekshirilmagan.

Oʻzbekcha savollar lotin va kirill yozuvida, dastur tavsiflari esa faqat lotin yozuvida berilgan. Dastur shartlari oʻzgarishi mumkin. Ariza topshirishdan oldin maʼlumotni rasmiy manbadan tekshiring.

# Stipendiyalarni oʻzbek va ingliz tillarida qidirish

[Stipendiya qidirish](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#search) · [Interaktiv tajriba](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q02/uz/uz/0) · [English](README.md) · [Soʻnggi nashrni yuklab olish](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/releases/latest) · [Maʼlumotlar](data/README.md) · [Natijalar](results/summary.md)

[Yangi sinovda](experiments/contrasts.md) 20 juft savol bor. Har bir juftlikda bitta talab oʻzgaradi. Oʻzbekcha savollar va inglizcha tavsiflar bilan E5 modeli 20 juftlikdan 17 tasida har ikki savol uchun kerakli dasturni muqobilidan yuqoriga qoʻydi. 14 juftlikda esa ikkala javob ham 72 ta dastur orasida birinchi oʻrinni oldi. [40 ta savolni koʻrish](experiments/contrasts/questions.tsv).

Oʻzbek tilida berilgan savolga ingliz tilidagi stipendiya tavsiflaridan mos javob topish qanchalik oson? Ushbu tajriba 72 ta dastur va ikki tilda yozilgan 96 ta savol asosida uchta qidiruv usulini solishtiradi. Savol va tavsif tillari alohida tanlanadi.

**Dastlabki natija.** Oʻzbekcha savollar va inglizcha tavsiflarda E5 modeli nDCG@10 boʻyicha 0,763 ball oldi. Har ikki matn oʻzbekcha boʻlganda uchta belgidan iborat ketma-ketliklar bilan ishlaydigan BM25 usuli eng yuqori natijani koʻrsatdi (0,957).

[Rasmiy manbalar roʻyxati](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#sources) orqali dasturlarni mamlakat, nom yoki mavzu boʻyicha topish mumkin. Ikkinchi toʻplamga 48 ta dastur va 64 ta savol qoʻshildi. Dastlabki 30 ta savol boʻyicha [alohida solishtirish](experiments/growth.md) ham bor.

## Ikki tildagi tavsiflarni birlashtirsak nima boʻladi?

[Qidiruv sahifasida](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#search) oʻz savolingizni yozib koʻring. Masalan, *Оксфордда қисман бандлик асосида магистратура*. BM25 qidiruvi brauzerning oʻzida ishlaydi. Kirill yozuvini lotin yozuviga oʻgirishni oʻchirib, natijalarni solishtirish mumkin.

[Masofaviy taʼlim haqidagi savolda](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q06/uz/en+uz/0) inglizcha tavsif birinchi kelganda E5 modelida ETH Zurich birinchi oʻringa chiqdi. Oʻzbekcha tavsif oldinga oʻtkazilganda esa noutbuk va internet uchun yordam beradigan Edinburg dasturi birinchi oʻringa chiqdi.

Lotin yozuvidagi 96 ta oʻzbekcha savoldan 16 tasida tavsiflar tartibi oʻzgarganda birinchi natija ham oʻzgardi. Ikkala tartibda hisoblangan ballarning oʻrtachasidan foydalanilganda E5 uchun nDCG@10 koʻrsatkichi 0,865 boʻldi. Faqat oʻzbekcha tavsiflar bilan bu koʻrsatkich 0,826 edi. [Ikkinchi kompyuterda](experiments/stability.md) shu 16 ta savolning 15 tasida natija yana oʻzgardi. [Tajriba usuli](experiments/bilingual.md) va [toʻliq natijalar](experiments/bilingual/summary.md) bilan tanishing.

## Yozuvni oʻzgartirsak, natija qanday boʻladi?

Oʻzbekcha tavsiflar lotin yozuvida qoldi. Bir xil savollar kirill yozuvida berilganda E5 natijasi 0,826 dan 0,583 ga tushdi. Savollar oddiy qoidalar yordamida yana lotin yozuviga oʻgirilganda natija 0,825 ga yetdi. Inglizcha tavsiflarda ham kirilldan lotinga oʻgirish natijani 0,646 dan 0,764 ga oshirdi. Bu natijalar faqat ushbu savollar toʻplamiga tegishli.

[Natijalarni solishtirish](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) · [Tajriba tafsilotlari](experiments/orthography.md) · [Barcha natijalar](experiments/scripts/summary.md)

**Ballar teng boʻlsa, tartib muhimmi?** Oʻzbekcha savollar va inglizcha tavsiflar uchun soʻzga asoslangan BM25 usulida teng ball olgan hujjatlarni identifikator boʻyicha oʻsish tartibida joylashtirsak, nDCG@10 qiymati **0,109**, kamayish tartibida esa **0,135** boʻldi. Barcha mumkin boʻlgan tartiblar boʻyicha oʻrtacha qiymat **0,126**. [Tajriba natijalari](experiments/ties.md).

## Ishga tushirish

Loyiha papkasida Python 3.11 yordamida quyidagi buyruqlarni bajaring. Saqlangan natijalarni tekshirish uchun modelni yuklab olish shart emas.

```bash
python3 -m benchmark search --corpus uz "Shvetsiyada magistratura kontraktini qaysi grant qoplaydi?"
python3 -m benchmark evaluate --replay results/e5.tsv
python3 -m benchmark.ties
python3 -m benchmark.bilingual --replay experiments/bilingual/e5.tsv
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv
python3 -m benchmark search --corpus en+uz --latinize "Оксфордда магистратурага қандай грантлар бор?"
python3 -m unittest discover -s tests
```

E5 modelini oʻrnatish va yangi savol bilan sinash tartibi [asosiy qoʻllanmada](README.md#run-the-neural-model) keltirilgan.

## Maʼlumotlar va cheklovlar

Har bir [tavsif](data/corpus.tsv) uchun rasmiy manba berilgan. [Savollar jadvalida](data/intents.tsv) mos dasturlar va tanlash sabablari koʻrsatilgan. Ikki tilni biladigan mustaqil mutaxassislar tavsiflar, savollar va moslik belgilarini hali tekshirmagan.

Oʻzbekcha savollar lotin va kirill yozuvida, dastur tavsiflari esa faqat lotin yozuvida berilgan. Dastur shartlari oʻzgarishi mumkin. Ariza topshirishdan oldin maʼlumotni rasmiy manbadan tekshiring.

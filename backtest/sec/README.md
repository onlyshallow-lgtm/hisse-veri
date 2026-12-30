# SEC bilanco testi (31 Aralik 2026)

Kaynak: SEC Financial Statement Data Sets, 2010q1-2026q1 (yalnizca ilk ceyrek paketleri).
Sira: parse.sh -> fund.py -> newsys.py -> stress.py / surv.py / post.py

Ocak 2017 - Kasim 2026, yillik getiri, 12 hisse, 12 ay tut, 12 baslangic ayinin ortalamasi:

| Yontem | Getiri |
|---|---|
| Sermaye disiplini (hisse sayisi ve varlik buyumesi dusuk) | 16,4 |
| S&P 500 fonu (SPY) | 14,2 |
| Sitenin puani | 13,1 |
| Rastgele | 12,1 |
| Yeni sistem onerisi (karlilik, ucuzluk, ivme, fiyat, eleme) | 10,5 |

Karar: yeni sistem onerisi gecme sartini saglamadi. Sermaye disiplini on yontemin en iyisi, SPY'ye karsi t=0,8; kanit sayilmaz.
2017 oncesi guvenilir degil: fiyati olmayan uyeler ilk 12'nin cogunu olusturuyor (surv.py).

Duzeltme (31 Aralik): birkac raporda hisse sayisi bin kat farkli yazilmis; piyasa degerleri duzeltildi, rakamlar yeniden hesaplandi.

# Genis tarama (31 Aralik 2026)

- tech.py: 30 teknik gosterge x 3 vade x 2 uc = 180 deneme, S&P 500, 2008-2026. |t| >= 3 olan yok.
- timing.py: 10 aylik ortalama kurali 1927-2026: 9,6 / en derin dusus -43; piyasa 10,2 / -84.
- scan.py + holdout.py (Open Source Asset Pricing, Ekim 2026): 165 olcut, secim 2014'e kadar. 22'si gecti. 2015-2025 sinavinda birlikte 13,5 / piyasa 13,3, beta 1,19, alfa -1,4 (t -0,7); tek basina t >= 2 olan yok.
- En kotu dilim ("uzak dur") 18 olcut: 2015-2025 sinavinda 2,4 / piyasa 13,3, 16/18 geride. En kucuk %20 haric 5,8.
- filt.py: S&P 500 icinde kirmizi bayrakli hisseleri cikarmak fayda saglamadi (13,6 / 14,0).

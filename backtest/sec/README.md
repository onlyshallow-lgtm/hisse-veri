# SEC bilanco testi (31 Aralik 2026)

Kaynak: SEC Financial Statement Data Sets, 2010q1-2026q1 (yalnizca ilk ceyrek paketleri).
Sira: parse.sh -> fund.py -> newsys.py -> stress.py / surv.py / post.py

Ocak 2017 - Kasim 2026, yillik getiri, 12 hisse, 12 ay tut, 12 baslangic ayinin ortalamasi:

| Yontem | Getiri |
|---|---|
| Sermaye disiplini (hisse sayisi ve varlik buyumesi dusuk) | 16,9 |
| S&P 500 fonu (SPY) | 14,2 |
| Sitenin puani | 13,0 |
| Rastgele | 12,1 |
| Yeni sistem onerisi (karlilik, ucuzluk, ivme, fiyat, eleme) | 10,7 |

Karar: yeni sistem onerisi gecme sartini saglamadi. Sermaye disiplini on yontemin en iyisi, SPY'ye karsi t=0,8; kanit sayilmaz.
2017 oncesi guvenilir degil: fiyati olmayan uyeler ilk 12'nin cogunu olusturuyor (surv.py).

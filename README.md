# mini-recon-tool

Nmap'ni Python orqali ishga tushirib, natijani tahlil qiladigan va
ochiq portlar bo'yicha "keyingi qadam" tavsiyalari bilan Markdown
hisobot yaratadigan kichik recon tool.

## Nima qiladi
1. Berilgan IP yoki hostname'ni Nmap bilan skanerlaydi (`-sV -F`)
2. Natijani XML'dan o'qib, ochiq portlar, servis va versiyani ajratadi
3. Har bir port uchun keyingi tekshiruv bo'yicha eslatma beradi
4. `report.md` hisobotini yaratadi

## Ishlatish
```bash
python3 recon.py <target>
```

Talablar: Python 3, Nmap (`sudo apt install nmap`)

## Namunaviy natija
| Port | Servis | Versiya | Keyingi qadam |
|------|--------|---------|---------------|
| 22 | ssh | OpenSSH 7.6p1 | SSH: versiyadagi zaifliklarni qidiring |
| 80 | http | Apache httpd 2.4.29 | HTTP: yashirin papkalarni tekshiring |

## Kelajakdagi rejalar
- [ ] Xatolarni boshqarish (try/except)
- [ ] Har bir target uchun alohida hisobot
- [ ] To'liq port skanerlash (`--full`)

## Ogohlantirish
Faqat ruxsat berilgan muhitda ishlating (HTB, TryHackMe, o'z VM'ingiz).
Ruxsatsiz tizimlarni skanerlash qonunga xilofdir.

## Muallif
[Ismingiz], kiberxavfsizlik o'rganuvchisi
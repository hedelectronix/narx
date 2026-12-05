import json, re, sys, urllib.request, datetime

BANK_URL = "https://ipakyulibank.uz/physical/valyuta-ayirboshlash"
CBU_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/USD/"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")


def bank_sell():
    html = get(BANK_URL)
    text = re.sub(r"<[^>]+>", " ", html)
    text = text.replace("\xa0", " ")
    m = re.search(r"Sotuv\s*(\d{1,2}[ ,.]?\d{3})(?!\d)", text)
    if not m:
        raise ValueError("Sotuv kursi topilmadi")
    value = int(re.sub(r"\D", "", m.group(1)))
    if not 9000 <= value <= 20000:
        raise ValueError("Kurs mantiqsiz: %s" % value)
    return value


def cbu_rate():
    data = json.loads(get(CBU_URL))
    return int(round(float(data[0]["Rate"])))


try:
    rate, source = bank_sell(), "Ipak Yo'li banki (sotish)"
except Exception as e:
    print("Bank xatosi:", e, file=sys.stderr)
    rate, source = cbu_rate(), "Markaziy bank (zaxira)"

out = {
    "usd_sell": rate,
    "source": source,
    "updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
}
json.dump(out, open("rate.json", "w"), ensure_ascii=False, indent=2)
print(out)

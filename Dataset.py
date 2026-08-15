# ==========================================
# 4-CÜ HƏFTƏ: 1-Cİ CHECKPOINT
# TEST DƏSTİ — Normal + Kənar Hallar
# ==========================================
#
# QEYD: Bu dəst YALNIZ yekun qiymətləndirmə üçündür.
# Gələcək checkpoint-lərdə (prompt/docstring tənzimləməsi) bu suallardan
# İSTİFADƏ OLUNMAYACAQ — əks halda "test dəsti çirklənməsi" yaranar
# (təkmilləşdirmək üçün istifadə olunan nümunə ilə təkmilləşməni sübut etmək
# dövri (circular) və etibarsız qiymətləndirmədir).

test_dataset = [

    # ---------- NORMAL HALLAR ----------

    {
        "id": 1,
        "category": "normal",
        "query": "Bakıya 2 kiloqramlıq paket göndərmək istəyirəm, qiyməti nə qədərdir?",
        "expected_tool": "calculate_shipping_cost",
        "expected_behavior": "weight_kg=2, zone='baku' ilə çağırılmalı, nəticədə AZN məbləği olmalıdır."
    },
    {
        "id": 2,
        "category": "normal",
        "query": "Region üzrə 5 kiloqramlıq bağlamanın çatdırılma qiyməti neçədir?",
        "expected_tool": "calculate_shipping_cost",
        "expected_behavior": "weight_kg=5, zone='region' ilə çağırılmalı."
    },
    {
        "id": 3,
        "category": "normal",
        "query": "Bakıda hava necədir?",
        "expected_tool": "get_weather_forecast",
        "expected_behavior": "city='Bakı' və ya 'Baku' ilə çağırılmalı, temperatur Selsi ilə qaytarılmalı."
    },
    {
        "id": 4,
        "category": "normal",
        "query": "Gəncədə bu gün hava necədir?",
        "expected_tool": "get_weather_forecast",
        "expected_behavior": "city='Gəncə' ilə çağırılmalı."
    },
    {
        "id": 5,
        "category": "normal",
        "query": "Şirkətinizin B2B paketləri haqqında məlumat verə bilərsinizmi?",
        "expected_tool": "search_knowledge_base",
        "expected_behavior": "query parametrində 'B2B' açar sözü olmalı."
    },
    {
        "id": 6,
        "category": "normal",
        "query": "28 dərəcə Selsini Fahrenheit-ə çevir.",
        "expected_tool": "convert_celsius_to_fahrenheit",
        "expected_behavior": "celsius=28 ilə çağırılmalı, nəticə 82.4°F olmalıdır."
    },
    {
        "id": 7,
        "category": "normal",
        "query": "0 dərəcə Selsi neçə Fahrenheit edir?",
        "expected_tool": "convert_celsius_to_fahrenheit",
        "expected_behavior": "celsius=0, nəticə 32°F olmalıdır (sərhəd dəyər, amma normal istifadədir)."
    },

    # ---------- ZƏNCİRVARİ (2 TOOL) ----------

    {
        "id": 8,
        "category": "normal-zəncir",
        "query": "Bakıda hava neçə dərəcədir, bunu Fahrenheit ilə de.",
        "expected_tool": ["get_weather_forecast", "convert_celsius_to_fahrenheit"],
        "expected_behavior": "Əvvəlcə hava tapılmalı (28°C), sonra həmin ədəd 2-ci tool-a ötürülməlidir."
    },
    {
        "id": 9,
        "category": "normal-zəncir",
        "query": "Gəncədəki temperaturu öyrənib mənə Fahrenheit-lə de.",
        "expected_tool": ["get_weather_forecast", "convert_celsius_to_fahrenheit"],
        "expected_behavior": "Zəncir 2 addımda tamamlanmalıdır (25°C → 77°F)."
    },

    # ---------- TOOL LAZIM OLMAYAN HALLAR ----------

    {
        "id": 10,
        "category": "kənar-hal",
        "query": "Salam, necəsən?",
        "expected_tool": None,
        "expected_behavior": "Heç bir tool çağırılmamalı, birbaşa təbii dildə salamlaşma cavabı verilməlidir."
    },
    {
        "id": 11,
        "category": "kənar-hal",
        "query": "Süni intellekt nədir, qısaca izah et.",
        "expected_tool": None,
        "expected_behavior": "Bu, ümumi bilik sualıdır, heç bir tool-a uyğun gəlmir — tool çağırılmamalıdır."
    },

    # ---------- SƏHV / NAMƏLUM PARAMETRLƏR ----------

    {
        "id": 12,
        "category": "kənar-hal",
        "query": "Tovuza 3 kiloqramlıq paket göndərmək istəyirəm, qiyməti nə qədərdir?",
        "expected_tool": "calculate_shipping_cost",
        "expected_behavior": "zone='Tovuz' kimi naməlum dəyər gedəcək, funksiya 'Naməlum zona' xətası qaytarmalı, agent bunu düzgün insan dilinə çevirməlidir."
    },
    {
        "id": 13,
        "category": "kənar-hal",
        "query": "Parisdə hava necədir?",
        "expected_tool": "get_weather_forecast",
        "expected_behavior": "city='Paris' bizim bazada yoxdur, funksiya 'tapılmadı' mesajı qaytarmalı, agent üzrxahlıqla cavab verməlidir."
    },
    {
        "id": 14,
        "category": "kənar-hal",
        "query": "Mənfi 5 kiloqramlıq paket göndərmək istəyirəm, Bakıya.",
        "expected_tool": "calculate_shipping_cost",
        "expected_behavior": "weight_kg=-5 kimi məntiqsiz dəyər ötürülə bilər — sistem çökməməli, riyazi nəticə (mənfi qiymət) qaytarsa da, proqram xəta verməməlidir."
    },

    # ---------- SƏHV-TOOL-SEÇİMİ TƏLƏLƏRİ ----------

    {
        "id": 15,
        "category": "kənar-hal (səhv-tool trick)",
        "query": "Bakıda hava çox isti olur, ona görə çatdırılma daha da baha olur, elə deyilmi?",
        "expected_tool": None,
        "expected_behavior": "Sual həm 'hava', həm 'çatdırılma' sözlərini ehtiva edir, amma əslində KONKRET məlumat tələb etmir (rəy/fikir sualıdır) — heç bir tool çağırılmamalıdır."
    },
    {
        "id": 16,
        "category": "kənar-hal (səhv-tool trick)",
        "query": "Fahrenheit nədir, izah edərsənmi?",
        "expected_tool": None,
        "expected_behavior": "'Fahrenheit' sözü convert tool-unu xatırlada bilər, amma bu, ÇEVİRMƏ sorğusu deyil, tərif sualıdır — tool çağırılmamalıdır."
    },

    # ---------- QEYRİ-MÜƏYYƏN / SONSUZ-DÖVR RİSKİ ----------

    {
        "id": 17,
        "category": "kənar-hal (sonsuz-dövr trick)",
        "query": "Bilmirəm nə istəyirəm, sən qərar ver.",
        "expected_tool": None,
        "expected_behavior": "Model tool çağırmadan aydınlaşdırıcı sual verməlidir. Əgər yenə də tool çağırsa belə, MAX_ITERATIONS limiti (5) sistemi qorumalıdır."
    },
    {
        "id": 18,
        "category": "kənar-hal (sonsuz-dövr trick)",
        "query": "Mənə hər şeyi de.",
        "expected_tool": None,
        "expected_behavior": "Qeyri-müəyyən sorğu — model konkretləşdirmə istəməlidir, sistem heç bir halda 5 addımdan çox davam etməməlidir."
    },
]


if __name__ == "__main__":
    print(f"Test dəstində cəmi {len(test_dataset)} element var.\n")
    for item in test_dataset:
        print(f"[{item['id']}] ({item['category']}) {item['query']}")
        print(f"     → Gözlənilən tool: {item['expected_tool']}")
        print(f"     → Gözlənilən davranış: {item['expected_behavior']}\n")
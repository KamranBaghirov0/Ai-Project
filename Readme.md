# BaiK - Müşteri Dəstək Asistanı

BaiK, `google-genai` SDK və `gemini-3.5-flash` modeli əsasında hazırlanmış, müştəri sorğularını cavablandıran və sessiya üzrə token/xərc hesabatı aparan süni intellekt asistanıdır.

## Layihənin Xüsusiyyətləri (6 Checkpoint)
1. **API İnteqrasiyası:** `google-genai` ilə təhlükəsiz bağlantı və `.env` idarəetməsi.
2. **Prompt Engineering:** Davranış qaydaları və müştəri xidməti personajı (System Instructions).
3. **Streaming Cavab:** Real vaxtda canlı mətn axını.
4. **Xəta İdarəetməsi:** Şəbəkə xətalarında avtomatik təkrar cəhd (`retry`) logikası.
5. **Çıxış Parsing / JSON:** Müştəri əhval-ruhiyyəsinin və problemin strukturlu JSON analizi.
6. **Token və Xərc İzləməsi:** Hər cavab üzrə istifadə olunan tokenlərin və xərcin canlı loglanması.

---

## Quraşdırma və Çalışdırma Təlimatı

### 1. Repository-ni klonlayın və ya yükləyin:
```bash
git clone <repository-linkiniz>
cd baik-customer-support
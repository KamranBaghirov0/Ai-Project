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

## 2-ci Həftə: RAG Sistemi və Vektor Bazası (FAISS)

Bu həftə layihəyə PDF sənədlərini oxuyub analiz edə bilən RAG (Retrieval-Augmented Generation) arxitekturası əlavə edildi. B2B məhsul standartlarına uyğun olaraq aşağıdakı yeniliklər tətbiq olunub:

- **Sənədlərin emalı (Chunking):** `PyPDFLoader` və `RecursiveCharacterTextSplitter` istifadə edilərək sənədlər kiçik mətn parçalarına bölündü.
- **Vektorlaşdırma:** HuggingFace `all-MiniLM-L6-v2` modeli vasitəsilə mətnlər vektorlara çevrildi və `FAISS` lokal bazasında (`faiss_index`) saxlanıldı.
- **Müasir Model İnteqrasiyası:** Ən yeni `google-genai` SDK vasitəsilə `gemini-3.5-flash` modelinə keçid edildi.
- **Hallüsinasiya Nəzarəti:** Sistemə sənəddə olmayan məlumatlar üçün uydurma etməmək (Hallucination) və "Bu barədə məlumatım yoxdur" deyə cavab vermək təlimatı (Prompt Engineering) verildi.
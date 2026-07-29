# BaiK - Müşteri Dəstək Asistanı

BaiK, `google-genai` SDK və `gemini-3.5-flash` modeli əsasında hazırlanmış, müştəri sorğularını cavablandıran və sessiya üzrə token/xərc hesabatı aparan süni intellekt asistanıdır.

## Layihənin Xüsusiyyətləri (6 Checkpoint)
1. **API İnteqrasiyası:** `google-genai` ilə təhlükəsiz bağlantı və `.env` idarəetməsi.
2. **Prompt Engineering:** Davranış qaydaları və müştəri xidməti personajı (System Instructions).
3. **Streaming Cavab:** Real vaxtda canlı mətn axını.
4. **Xəta İdarəetməsi:** Şəbəkə xətalarında avtomatik təkrar cəhd (`retry`) logikası.
5. **Çıxış Parsing / JSON:** Müştəri əhval-ruhiyyəsinin və problemin strukturlu JSON analizi.
6. **Token və Xərc İzləməsi:** Hər cavab üzrə istifadə olunan tokenlərin və xərcin canlı loglanması.

## 2-ci Həftə: B2B RAG Pipeline və FAISS Vektor Bazası:(6 Chechpoint)
1. **Sənədlərin Yüklənməsi və Chunking:** PyPDFLoader və RecursiveCharacterTextSplitter vasitəsilə PDF oxunub mətn parçalarına bölündü.
2. **Vektorlaşdırma və Embedding:** HuggingFace all-MiniLM-L6-v2 modeli ilə mətnlər riyazi vektorlara çevrildi.
3. **Vektor Bazası (FAISS Indexing):** Vektorlar FAISS bazasında saxlanıldı və lokal faiss_index qovluğuna indeksləndi.
4. **Ən Son SDK və Model İnteqrasiyası:** Ən yeni google-genai SDK-ya keçid edildi və gemini-3.5-flash modeli qoşuldu.
5. **Prompt Engineering və Hallüsinasiya Nəzarəti:** Sənəddən kənar suallara "Bu barədə məlumatım yoxdur" cavab məhdudiyyəti tətbiq edildi.
6. **Sistem Testləri və GitHub Arxivləşdirməsi:** Müsbət/mənfi sınaqlar tamamlandı, fayllar və baza main qoluna yükləndi.

---

## Quraşdırma və Çalışdırma Təlimatı

### 1. Repository-ni klonlayın və ya yükləyin:
```bash
git clone <repository-linkiniz>
cd baik-customer-support
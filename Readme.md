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
```
2-ci Həftə: B2B RAG Pipeline və FAISS Vektor Bazası
Bu həftə ərzində layihə çərçivəsində B2B standartlarına uyğun, tam işlək RAG (Retrieval-Augmented Generation) sistemi sıfırdan qurulmuş və aşağıdakı 6 əsas tapşırıq icra olunmuşdur:

Sənədlərin Yüklənməsi və Mətnlərin Parçalanması (Chunking): PyPDFLoader vasitəsilə PDF sənədi oxundu və RecursiveCharacterTextSplitter istifadə edilərək optimal ölçüdə kiçik mətn parçalarına bölündü.

Vektorlaşdırma və Embedding: Mətn parçalarını riyazi vektorlara çevirmək üçün HuggingFace-in all-MiniLM-L6-v2 embedding modeli sistemə inteqrasiya olundu.

Vektor Bazası və Lokal Saxlama (FAISS Indexing): Generasiya olunmuş vektorlar FAISS bazasında saxlanıldı və təkrar istifadə üçün lokal faiss_index qovluğuna indeksləndi.

Ən Son SDK və Model İnteqrasiyası: Keçmiş API xətalarını aradan qaldırmaq üçün ən yeni google-genai SDK-sına keçid edildi və pipeline gemini-3.5-flash modeli ilə əlaqələndirildi.

Prompt Engineering və Hallüsinasiyanın Qarşısının Alınması: Sistemə yalnız sənəddəki kontekstə əsasən cavab vermək təlimatı verildi. Sənəddə olmayan suallar üçün modelin uydurma cavab (hallucination) verməməsi və birbaşa "Bu barədə məlumatım yoxdur" deyə cavab verməsi təmin edildi.

Sistem Testləri və GitHub Arxivləşdirməsi: Pipeline həm sənəd daxilindəki (müsbət), həm də sənəddən kənar (mənfi) suallarla tam sınaqdan keçirildi, layihə faylları və vektor bazası main qoluna uğurla yükləndi.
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

## Həftə 3: AI Agent və Tool Calling

**Görülən işlər və Checkpoint-lər:**

*   **1. Tool/Funksiya Tərifləri (15 bal):** 
    Aydın sxemə malik (ad, təsvir və parametrlər) xüsusi funksiyalar (məs: `calculate_shipping_cost`, `get_weather_forecast`, `search_knowledge_base`) yaradıldı və docstring-lərlə LLM üçün anlaşıqlı formaya salındı.
*   **2. Düzgün Tool Seçimi (25 bal):** 
    LLM-in istifadəçi sorğusunun məzmununu analiz edərək ən uyğun aləti seçməsi təmin edildi və müxtəlif mürəkkəblikdə ifadə formaları ilə test olundu.
*   **3. Tool İcrası və Təbii Dildə Cavab (20 bal):** 
    Seçilmiş alət arxa planda icra edildi və alınan xam nəticələr (data) LLM-ə geri qaytarılaraq istifadəçiyə səlis, təbii dildə yekun cavab formalaşdırıldı.
*   **4. Zəncirvari Tool İstifadəsı (20 bal):** 
    Agentin bir neçə aləti ardıcıl istifadə edə bilməsi (məsələn, əvvəlcə havanı tapıb, sonra başqa funksiya ilə onu fərqli ölçü vahidinə çevirməsi) məntiqi quruldu.
*   **5. Sonsuz Dövrə Qarşı Qoruma (15 bal):** 
    Agentin nəzarətsiz şəkildə dayanmadan tool çağırmasının qarşısını almaq üçün sistemə maksimum təkrarlanma (loop) limiti əlavə edildi.
*   **6. Debug və Loglama (5 bal):** 
    Agentin düşüncə tərzi (reasoning) və hansı addımda hansı aləti çağırdığını izləmək üçün konsolda aydın loglama sistemi (trace) quruldu.


    ## Həftə 4: Sistemin Qiymətləndirilməsi (Evaluation) və Optimallaşdırılması

**Görülən işlər və Checkpoint-lər:**

*   **1. Test Dəstinin Yaradılması (15 bal):** 
    Sistemin həm standart, həm də gözlənilməz hallarda necə davrandığını yoxlamaq üçün normal və kənar (edge) halları əhatə edən 15-20 sual/gözlənilən-cavab cütlüyündən ibarət məlumat bazası (test dəsti) formalaşdırıldı.
*   **2. Avtomatlaşdırılmış Qiymətləndirmə Skripti (25 bal):** 
    Nəticələri avtomatik yoxlamaq üçün skript yazıldı. Spesifik cavablar üçün dəqiq uyğunluq (exact match), açıq-uclu cavablar üçün isə süni intellektin özünün yoxlayıcı kimi çıxış etdiyi (LLM-as-judge) skorlama tətbiq olundu.
*   **3. Metriklərin İzlənməsi (15 bal):** 
    Sistemin effektivliyini və resurs sərfiyyatını ölçmək üçün testlər zamanı əsas göstəricilər (accuracy/pass-rate, orta cavabvermə müddəti və orta token xərci) izlənildi və hesablandı.
*   **4. Kök-Səbəb Analizi (Root Cause Analysis) (20 bal):** 
    Sistemdə baş verən ən azı 3 uğursuzluq halı (məsələn, zəif retrieval, qeyri-dəqiq prompt və ya sualın qeyri-müəyyənliyi) sənədləşdirildi və onların yaranma səbəbləri analiz edildi.
*   **5. Optimizasiya və Müqayisə (20 bal):** 
    Müəyyən edilmiş uğursuzluq kateqoriyalarından ən azı birini aradan qaldırmaq üçün "few-shot" prompt optimallaşdırması həyata keçirildi. Dəyişiklikdən əvvəlki və sonrakı vəziyyətlərin performansı müqayisə edildi.
*   **6. Yekun Hesabat (5 bal):** 
    Tətbiq edilən bütün qiymətləndirmə metodologiyasını, çıxarılan dərsləri və əldə olunan optimallaşdırma nəticələrini xülasələyən yazılı hesabat sənədləşdirildi.

---

## Quraşdırma və Çalışdırma Təlimatı

### 1. Repository-ni klonlayın və ya yükləyin:
```bash
git clone <repository-linkiniz>
cd baik-customer-support
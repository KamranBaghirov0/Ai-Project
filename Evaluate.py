import time
from Dataset import test_dataset
from agent import ask_agent, generate_with_retry

# Sürətli sınaq üçün: kvota məhdudiyyəti səbəbindən indi tam 18 sualı yox,
# yalnız ilk bir neçəsini test edirik. Kvota sabah sıfırlananda bu ədədi
# 18-ə (və ya len(test_dataset)-ə) qaytarın ki, tam qiymətləndirmə alınsın.
SAMPLE_SIZE = None

# ==========================================
# 4-CÜ HƏFTƏ: 2-Cİ CHECKPOINT
# AVTOMATLAŞDIRILMIŞ QİYMƏTLƏNDİRMƏ SKRİPTİ
# ==========================================
#
# İKİ FƏRQLİ ÜSUL:
# 1) DƏQİQ UYĞUNLUQ (exact match) — "hansı tool çağırıldı" sualı üçün.
#    Bu, obyektiv, riyazi yoxlamadır — LLM-ə ehtiyac yoxdur.
# 2) LLM-AS-JUDGE — "yekun cavab keyfiyyətli və düzgündürmü" sualı üçün.
#    Bu, subyektiv qiymətləndirmədir, çünki eyni məlumat onlarla fərqli
#    cümlə ilə düzgün ifadə oluna bilər — mətn uyğunluğu ilə ölçülə bilməz.


def check_exact_match(expected_tool, actual_tools_called):
    """
    Gözlənilən tool(lar) ilə faktiki çağırılan tool-ları müqayisə edir.
    expected_tool None ola bilər (heç bir tool gözlənilmir),
    tək string (1 tool), və ya siyahı (zəncirvari tool ardıcıllığı).
    """
    if expected_tool is None:
        return len(actual_tools_called) == 0
    if isinstance(expected_tool, list):
        return actual_tools_called == expected_tool
    return actual_tools_called == [expected_tool]


def llm_judge_score(query, expected_behavior, actual_answer):
    """
    Açıq-uclu (open-ended) yekun cavabı başqa bir LLM çağırışı ilə qiymətləndirir.
    1 (tamamilə uyğun deyil) - 5 (tam uyğun) arası bal qaytarır.
    """
    if actual_answer is None:
        return 0

    judge_prompt = f"""Sən obyektiv bir qiymətləndiricisən. Aşağıdakı meyarlara əsasən
1-dən 5-ə qədər YALNIZ BİR ƏDƏD yaz, əlavə mətn yazma.

İstifadəçi sualı: {query}
Gözlənilən davranış: {expected_behavior}
AI agentin faktiki yekun cavabı: {actual_answer}

Qiymətləndirmə meyarları:
- Cavab faktiki cəhətdən gözlənilən davranışa uyğundurmu?
- Cavab təbii, aydın dildə yazılıbmı?
- Lazımsız və ya yanlış məlumat yoxdurmu?

Bal (yalnız 1-5 arası ədəd):"""

    try:
        response = generate_with_retry(judge_prompt)
        score_text = response.text.strip()
        score = int(''.join(filter(str.isdigit, score_text))[0])
        return max(1, min(5, score))
    except Exception as e:
        print(f"    [!] LLM-judge xətası: {e}")
        return None


def run_evaluation():
    dataset_to_run = test_dataset[:SAMPLE_SIZE] if SAMPLE_SIZE else test_dataset
    results = []
    consecutive_failures = 0

    for item in dataset_to_run:
        print(f"\n[{item['id']}] Test edilir: \"{item['query']}\"")

        # --- YENİ: latency ölçməsi ---
        start_time = time.perf_counter()
        try:
            tools_called, final_answer, tokens_used = ask_agent(item["query"])
            consecutive_failures = 0
        except Exception:
            tools_called, final_answer, tokens_used = [], None, 0
            consecutive_failures += 1
        latency = time.perf_counter() - start_time  # YENİ: neçə saniyə çəkdi

        tool_match = check_exact_match(item["expected_tool"], tools_called)
        judge_score = llm_judge_score(item["query"], item["expected_behavior"], final_answer)

        results.append({
            "id": item["id"],
            "category": item["category"],
            "tool_match": tool_match,
            "judge_score": judge_score,
            "latency": latency,          # YENİ
            "tokens_used": tokens_used,  # YENİ
        })

        print(f"    Tool uyğunluğu: {'✅ UYĞUNDUR' if tool_match else '❌ FƏRQLİDİR'} "
              f"(gözlənilən: {item['expected_tool']}, faktiki: {tools_called})")
        print(f"    LLM-judge balı: {judge_score}/5")
        print(f"    Latency: {latency:.2f}s | Token istifadəsi: {tokens_used}")

        # Əgər ard-arda 3 sorğu rate-limit səbəbindən uğursuz olubsa,
        # çox güman GÜNLÜK kvota tükənib — qalan sualları əbəs yerə sınamaq
        # əvəzinə, dayanıb istifadəçini xəbərdar edirik.
        if consecutive_failures >= 3:
            print("\n" + "!" * 60)
            print("DAYANDIRILDI: Ard-arda 3 sorğu uğursuz oldu.")
            print("Çox güman API-nin GÜNLÜK kvotası tükənib (bu, dəqiqəlik")
            print("limitdən fərqlidir və yalnız sabah sıfırlanır).")
            print(f"Qalan {len(dataset_to_run) - item['id']} sual test edilmədi.")
            print("!" * 60)
            break

        time.sleep(0.2)

    print_summary(results, len(dataset_to_run))


def print_summary(results, total_planned):
    total = len(results)
    tool_pass = sum(1 for r in results if r["tool_match"])
    valid_scores = [r["judge_score"] for r in results if r["judge_score"] is not None]
    avg_judge = sum(valid_scores) / len(valid_scores) if valid_scores else 0

    print("\n" + "=" * 60)
    print("YEKUN HESABAT")
    print("=" * 60)
    if total < total_planned:
        print(f"QEYD: Yalnız {total}/{total_planned} sual test edildi (API kvotası səbəbindən dayandırıldı).")
    print(f"Dəqiq uyğunluq (tool seçimi):  {tool_pass}/{total} test keçdi ({tool_pass/total*100:.0f}%)" if total else "Heç bir test tamamlanmadı.")
    print(f"Orta LLM-judge balı:           {avg_judge:.2f}/5")

    # --- YENİ (Checkpoint 3): İzlənilən metriklər ---
    if total:
        avg_latency = sum(r["latency"] for r in results) / total
        avg_tokens = sum(r["tokens_used"] for r in results) / total
        print(f"Orta latency:                  {avg_latency:.2f} saniyə/sorğu")
        print(f"Orta token xərci:              {avg_tokens:.0f} token/sorğu")

    print("\n--- ƏHƏMİYYƏTLİ QEYD: LLM-as-judge məhdudiyyəti ---")
    print(
        "Yuxarıdakı LLM-judge balları avtomatik, ikinci bir Gemini çağırışı ilə\n"
        "alınıb. Bu üsulun MƏLUM QƏRƏZLƏRİ var:\n"
        "  - Uzunluq qərəzi: daha uzun cavablar, məzmunundan asılı olmayaraq,\n"
        "    tez-tez daha 'keyfiyyətli' kimi qiymətləndirilir.\n"
        "  - Öz-üslubunu-üstün-tutma qərəzi: qiymətləndirən model (Gemini) öz\n"
        "    yaratdığı üsluba bənzər cavabları qərəzli yüksək qiymətləndirə bilər,\n"
        "    çünki eyni model həm cavabı yaradır, həm də onu qiymətləndirir.\n"
        "Ona görə bu balları YEKUN, mütləq həqiqət kimi qəbul etmək YANLIŞDIR —\n"
        "onlar yalnız İSTİQAMƏTVERİCİ göstəricidir. Dəqiq uyğunluq nəticələri\n"
        "(tool seçimi) daha etibarlıdır, çünki onlar obyektiv, riyazi müqayisədir."
    )


if __name__ == "__main__":
    run_evaluation()
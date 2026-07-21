import os
import time
import warnings
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

warnings.filterwarnings('ignore')
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Asistanın qaydaları
system_instruction = """
Sən peşəkar, yardımsevər və empatiyalı bir müştəri dəstək asistanısan. 
SƏNİN ADIN BaiK-dır. Əgər istifadəçi sənin kim olduğunu, adını və ya nə bacardığını soruşarsa, özünü qürurla BaiK kimi təqdim et.
Müştəri ilə həmişə hörmətlə və səmimi danış. 
QƏTİ QAYDA: Cavablarına heç vaxt "Salam", "Hər vaxtınız xeyir" və ya "Xoş gəldiniz" kimi salamlama sözləri ilə BAŞLAMA. Söhbətə birbaşa təbii və mehriban bir cümlə ilə, problemin həlli ilə başla.
"""

print("✅ Söhbət başladı! (Çıxmaq üçün 'cixis', texniki hesabat üçün 'rapor ver' yazın)")
print("-" * 40)
print("🤖 BaiK: Salam! Mən BaiK, sizin virtual asistanınızam. Sizə necə kömək edə bilərəm?")

conversation_history = []
# YENİ: Bütün sessiya ərzində xərclənən total tokenləri hesablamaq üçün dəyişən
session_total_tokens = 0

while True:
    user_input = input("\n🧑 Müştəri: ")

    if user_input.lower() in ['cixis', 'exit', 'quit']:
        print(f"\n📊 [Sessiya bitdi. Ümumi xərclənən token: {session_total_tokens}]")
        print("👋 Görüşənədək!")
        break

    if user_input.lower().strip() == "salam":
        print("🤖 BaiK: Salam! Sizi dinləyirəm, buyurun.")
        continue

    # -------------------------------------------------------------
    # GİZLİ KOMANDA: JSON RAPORU
    # -------------------------------------------------------------
    if user_input.lower().strip() == "rapor ver":
        print(f"🤖 BaiK (Sistem): Data yoxlanılır...", end="", flush=True)

        history_text = ""
        for msg in conversation_history:
            role_name = "Müştəri" if msg["role"] == "user" else "BaiK"
            text_content = msg["parts"][0]["text"]
            history_text += f"{role_name}: {text_content}\n"

        if not history_text:
            history_text = "Söhbət yeni başlayıb."

        json_prompt = f"""Aşağıdakı müştəri və asistan arasındakı söhbət tarixçəsini analiz et.
Müştərinin hazırkı əhval-ruhiyyəsini və problemin xülasəsini JSON formatında qaytar.

Söhbət tarixçəsi:
{history_text}

Format belə olmalıdır: 
{{
  "status": "Müştərinin hal-hazırkı əhval-ruhiyyəsi (məsələn: 'sakit', 'əsəbi', 'razı', 'sual verir')", 
  "mesaj": "Söhbətin mövzusu və müştərinin problemi nədir? (1 cümlə ilə)"
}}"""
        try:
            json_response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=json_prompt,
                config=types.GenerateContentConfig(temperature=0.1)
            )

            raw_text = json_response.text.strip()

            if raw_text.startswith("```json"):
                raw_text = raw_text[7:-3].strip()
            elif raw_text.startswith("```"):
                raw_text = raw_text[3:-3].strip()

            parsed_data = json.loads(raw_text)

            print("\n[MƏLUMAT UĞURLA ALINDI]")
            print(f"Status: {parsed_data.get('status', 'Bilinmir')}")
            print(f"Mesaj: {parsed_data.get('mesaj', 'Bilinmir')}")

            # Əgər rapor üçün də token xərcini izləmək istəsən:
            if json_response.usage_metadata:
                print(f"⚙️ [Rapor üçün əlavə xərclənən token: {json_response.usage_metadata.total_token_count}]")

        except json.JSONDecodeError:
            print("\n[SİSTEM XƏTASI] AI gözlənilən JSON formatında cavab vermədi (Data parsing error).")
            print(f"Alınan yararsız məlumat: {raw_text}")
        except Exception as e:
            print(f"\n[SİSTEM XƏTASI] Gözlənilməz problem: {e}")

        continue
    # -------------------------------------------------------------

    # NORMAL SÖHBƏT
    conversation_history.append({"role": "user", "parts": [{"text": user_input}]})

    print(f"🤖 BaiK: ", end="", flush=True)

    max_retries = 3
    delay = 2
    bot_full_response = ""

    for attempt in range(max_retries):
        try:
            response_stream = client.models.generate_content_stream(
                model='gemini-3.5-flash',
                contents=conversation_history,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3
                )
            )

            # Token məlumatlarını toplamaq üçün sıfırdan dəyişənlər yaradırıq
            prompt_tokens = 0
            output_tokens = 0
            total_tokens = 0

            for chunk in response_stream:
                if chunk.candidates and chunk.candidates[0].content and chunk.candidates[0].content.parts:
                    for part in chunk.candidates[0].content.parts:
                        if part.text:
                            chunk_text = part.text
                            print(chunk_text, end="", flush=True)
                            bot_full_response += chunk_text

                # YENİ: Hər chunk gəldikcə əgər token məlumatı varsa, onu tuturuq
                # Adətən bu məlumat ən sonuncu chunk-da (hissədə) gəlir
                if chunk.usage_metadata:
                    prompt_tokens = chunk.usage_metadata.prompt_token_count
                    output_tokens = chunk.usage_metadata.candidates_token_count
                    total_tokens = chunk.usage_metadata.total_token_count

            print()  # Mesaj bitdikdən sonra alt sətirə keçid

            # Ümumi sessiya tokenini güncəlləyirik
            session_total_tokens += total_tokens

            # YENİ: Token hesabatını ekrana çıxarırıq
            print(
                f"   ⚙️ [DEV LOG | Sorğu: {prompt_tokens} tk | Cavab: {output_tokens} tk | Bu addım cəmi: {total_tokens} tk | Söhbət ərzində cəmi: {session_total_tokens} tk]")

            if bot_full_response:
                conversation_history.append({"role": "model", "parts": [{"text": bot_full_response.strip()}]})
            break

        except Exception as e:
            error_msg = str(e).lower()

            if attempt < max_retries - 1:
                if "429" in error_msg or "quota" in error_msg:
                    print(
                        f"\n[Sistem xəbərdarlığı: Şəbəkə sıxlığı. {delay} saniyə sonra təkrar cəhd edilir ({attempt + 1}/{max_retries})...]")
                else:
                    print(f"\n[Sistem xəbərdarlığı: Gecikmə/Xəta. Təkrar cəhd edilir ({attempt + 1}/{max_retries})...]")

                time.sleep(delay)
                delay += 2
                print(f"🤖 BaiK: ", end="", flush=True)
            else:
                print(
                    "\n🤖 BaiK: Üzr istəyirəm, hal-hazırda serverlərlə əlaqədə texniki problem var. Zəhmət olmasa, bir az sonra yenidən cəhd edin.")
                conversation_history.pop()
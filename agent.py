import os
import time
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# LOGGER QURULUŞU — 6-CI CHECKPOINT ÜÇÜN ƏLAVƏ EDİLDİ
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("agent")


# ==========================================
# TOOL TƏRİFLƏRİ
# ==========================================

def calculate_shipping_cost(weight_kg: float, zone: str) -> str:
    """
    Məhsulun kiloqramla çəkisinə və çatdırılma zonasına əsasən kuryer xidmətinin qiymətini hesablayır.

    Args:
        weight_kg: Məhsulun çəkisi (məsələn, 1.5, 2.0).
        zone: Çatdırılma zonası ('baku' və ya 'region').
    """
    zone_lower = zone.lower().strip()
    if zone_lower == "baku":
        cost = 5.0 + (weight_kg * 1.5)
        return f"Bakı daxili çatdırılma qiyməti: {cost} AZN"
    elif zone_lower == "region":
        cost = 10.0 + (weight_kg * 2.5)
        return f"Regionlara çatdırılma qiyməti: {cost} AZN"
    else:
        return "Xəta: Naməlum zona. Zəhmət olmasa 'baku' və ya 'region' seçin."


def normalize_az_text(text: str) -> str:
    """
    Azərbaycan hərflərini Latın əlifbasına uyğunlaşdırır ki, "ı" (nöqtəsiz)
    və "i" (nöqtəli) kimi vizual oxşar amma texniki fərqli simvollar
    səbəbindən uyğunluq tapılmaması problemi (Checkpoint 4-də aşkarlanan bug)
    aradan qalxsın.
    """
    replacements = {
        "ı": "i", "İ": "i", "ə": "e", "ö": "o", "ü": "u",
        "ç": "c", "ş": "s", "ğ": "g"
    }
    result = text.lower()
    for az_char, latin_char in replacements.items():
        result = result.replace(az_char, latin_char)
    return result


def get_weather_forecast(city: str) -> str:
    """
    Göstərilən şəhər üzrə cari hava şəraitini və temperaturu (Selsi ilə) qaytarır.

    Args:
        city: Hava proqnozu yoxlanılacaq şəhərin adı (məsələn, 'Bakı', 'Gəncə').
    """
    city_normalized = normalize_az_text(city.strip())  # DÜZƏLİŞ: "Bakı" və "Baku" indi eyni nəticə verir
    if "baki" in city_normalized or "baku" in city_normalized:
        return "Bakıda hava günəşlidir, temperatur 28°C-dir."
    elif "ganja" in city_normalized or "gence" in city_normalized:
        return "Gəncədə hava buludludur, temperatur 25°C-dir."
    else:
        return f"Üzr istəyirəm, {city} şəhəri üzrə hava məlumatı tapılmadı."


def search_knowledge_base(query: str) -> str:
    """
    Şirkətin daxili məhsul kataloqunda və ya sənədlərində açar sözlər üzrə axtarış aparır.

    Args:
        query: Axtarış sorğusu və ya açar söz.
    """
    return f"'{query}' sorğusu üzrə daxili bazada tapıldı: Standart B2B Xidmət Paketi (Qiymət: 150 AZN/ay, Zəmanət: 1 il)."


def convert_celsius_to_fahrenheit(celsius: float) -> str:
    """
    Verilmiş Selsi dərəcəsini Fahrenheit-ə çevirir.
    YALNIZ istifadəçi konkret olaraq Fahrenheit-ə çevrilməni istədikdə çağırılmalıdır.

    Args:
        celsius: Selsi ilə temperatur ədədi (məsələn, 25.0, 28.0).
    """
    fahrenheit = (celsius * 9 / 5) + 32
    return f"{celsius}°C = {fahrenheit}°F"


agent_tools = [
    calculate_shipping_cost,
    get_weather_forecast,
    search_knowledge_base,
    convert_celsius_to_fahrenheit
]

available_functions = {
    "calculate_shipping_cost": calculate_shipping_cost,
    "get_weather_forecast": get_weather_forecast,
    "search_knowledge_base": search_knowledge_base,
    "convert_celsius_to_fahrenheit": convert_celsius_to_fahrenheit
}

logger.info("Tool-lar təyin edildi və hazırdır (4 ədəd, zəncirvari istifadə üçün hazır)!")

client = genai.Client()

MAX_ITERATIONS = 5


# ==========================================
# 4-CÜ HƏFTƏ: 5-Cİ CHECKPOINT
# FEW-SHOT PROMPT OPTİMALLAŞDIRMASI
# (Uğursuzluq #1-i — Bakı/Baku Unicode uyğunsuzluğunu — prompt
#  səviyyəsində əlavə qorumaq üçün)
# ==========================================
FEW_SHOT_SYSTEM_INSTRUCTION = """Sən tool-lardan istifadə edən köməkçi agentsən.

VACİB QAYDA: get_weather_forecast tool-unu çağırarkən, istifadəçi şəhəri
Azərbaycan hərfləri ilə (ə, ı, ö, ü, ç, ş, ğ) yazsa belə, city parametrini
HƏMİŞƏ standart Latın yazılışı ilə ötür (məsələn "Baku", "Ganja").

Nümunələr:
- İstifadəçi: "Bakıda hava necədir?" → çağır: get_weather_forecast(city="Baku")
- İstifadəçi: "Gəncədə temperatur nə qədərdir?" → çağır: get_weather_forecast(city="Ganja")
- İstifadəçi: "Bakı" sözünü fərqli yazsa belə (Bakı, BAKI, bakı) → yenə "Baku" istifadə et

Bu qayda YALNIZ tool çağırışındakı city parametrinə aiddir — istifadəçiyə
verdiyin CAVABDA şəhər adını normal Azərbaycan dilində yaz (məsələn "Bakıda")."""


def generate_with_retry(contents, tools=None, max_retries=1):
    config_kwargs = {"temperature": 0.0}
    if tools is not None:
        config_kwargs["tools"] = tools
        config_kwargs["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
        config_kwargs["system_instruction"] = FEW_SHOT_SYSTEM_INSTRUCTION  # YENİ: checkpoint 5
    return client.models.generate_content(
        model='gemini-3.5-flash',
        contents=contents,
        config=types.GenerateContentConfig(**config_kwargs)
    )


# ==========================================
# 6-CI CHECKPOINT: REASONING/TOOL-ÇAĞIRIŞ İZİNİN
# AYDIN LOGLANMASI
# ==========================================

def ask_agent(user_query: str):
    logger.info(f"YENİ SORĞU: \"{user_query}\"")

    contents = [
        types.Content(role="user", parts=[types.Part(text=user_query)])
    ]

    iteration = 0
    tools_called = []
    total_tokens = 0  # YENİ: checkpoint 3 üçün token izləməsi  # YENİ: avtomatik qiymətləndirmə üçün çağırılan tool-ların izi

    while iteration < MAX_ITERATIONS:
        iteration += 1
        logger.info(f"--- Addım {iteration} ---")

        if iteration > 1:
            time.sleep(13)  # DÜZƏLİŞ: zəncir daxilindəki addımlar arasında da limitə uyğun gözləmə

        try:
            response = generate_with_retry(contents, tools=agent_tools)
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                total_tokens += response.usage_metadata.total_token_count or 0
        except Exception as e:
            logger.warning(f"API sorğusu uğursuz oldu (server tərəfindən müvəqqəti problem ola bilər): {e}")
            return tools_called, None, total_tokens

        function_call_part = None
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.function_call:
                    function_call_part = part
                    break

        if function_call_part is None:
            logger.info("QƏRAR: Əlavə tool lazım deyil, yekun cavab hazırlanır.")
            logger.info(f"YEKUN CAVAB: {response.text}")
            return tools_called, response.text, total_tokens  # YENİ: proqramla yoxlamaq üçün qaytarırıq

        function_name = function_call_part.function_call.name
        function_args = dict(function_call_part.function_call.args)

        logger.info(f"QƏRAR: Model '{function_name}' tool-unu seçdi | parametrlər: {function_args}")
        tools_called.append(function_name)  # YENİ: hər çağırılan tool-u qeyd edirik

        function_to_call = available_functions.get(function_name)
        if function_to_call is None:
            logger.warning(f"'{function_name}' adlı funksiya tapılmadı.")
            return tools_called, None, total_tokens

        try:
            function_result = function_to_call(**function_args)
            logger.info(f"İCRA: {function_name}() → nəticə: \"{function_result}\"")
        except Exception as e:
            logger.warning(f"Tool icrası zamanı xəta baş verdi: {e}")
            return tools_called, None, total_tokens

        contents.append(response.candidates[0].content)
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result}
                )]
            )
        )

    logger.warning(f"DAYANDIRILDI: Maksimum iterasiya limitinə ({MAX_ITERATIONS}) çatıldı, xərc nəzarəti işə düşdü.")
    return tools_called, None, total_tokens


if __name__ == "__main__":
    logger.info("=== 4-cü Checkpoint Testləri Başlayır ===")

    ask_agent("Bakıya 3.5 kiloqramlıq bir paket göndərmək istəyirəm, neçəyə başa gələr?")
    ask_agent("Bakıda hava neçə dərəcədir, bunu mənə Fahrenheit ilə de.")
    ask_agent("Necəsən, günün necə keçir?")
    ask_agent("Bilmirəm nə istəyirəm, sən qərar ver.")
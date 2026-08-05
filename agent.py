import os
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


def get_weather_forecast(city: str) -> str:
    """
    Göstərilən şəhər üzrə cari hava şəraitini və temperaturu (Selsi ilə) qaytarır.

    Args:
        city: Hava proqnozu yoxlanılacaq şəhərin adı (məsələn, 'Bakı', 'Gəncə').
    """
    city_lower = city.lower().strip()
    if "baki" in city_lower or "baku" in city_lower:
        return "Bakıda hava günəşlidir, temperatur 28°C-dir."
    elif "ganja" in city_lower or "gəncə" in city_lower:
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
# 6-CI CHECKPOINT: REASONING/TOOL-ÇAĞIRIŞ İZİNİN
# AYDIN LOGLANMASI
# ==========================================

def ask_agent(user_query: str):
    logger.info(f"YENİ SORĞU: \"{user_query}\"")

    contents = [
        types.Content(role="user", parts=[types.Part(text=user_query)])
    ]

    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1
        logger.info(f"--- Addım {iteration} ---")

        try:
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=agent_tools,
                    temperature=0.0,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
                )
            )
        except Exception as e:
            logger.warning(f"API sorğusu uğursuz oldu (server tərəfindən müvəqqəti problem ola bilər): {e}")
            return

        function_call_part = None
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.function_call:
                    function_call_part = part
                    break

        if function_call_part is None:
            logger.info("QƏRAR: Əlavə tool lazım deyil, yekun cavab hazırlanır.")
            logger.info(f"YEKUN CAVAB: {response.text}")
            return

        function_name = function_call_part.function_call.name
        function_args = dict(function_call_part.function_call.args)

        logger.info(f"QƏRAR: Model '{function_name}' tool-unu seçdi | parametrlər: {function_args}")

        function_to_call = available_functions.get(function_name)
        if function_to_call is None:
            logger.warning(f"'{function_name}' adlı funksiya tapılmadı.")
            return

        try:
            function_result = function_to_call(**function_args)
            logger.info(f"İCRA: {function_name}() → nəticə: \"{function_result}\"")
        except Exception as e:
            logger.warning(f"Tool icrası zamanı xəta baş verdi: {e}")
            return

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


if __name__ == "__main__":
    logger.info("=== 4-cü Checkpoint Testləri Başlayır ===")

    ask_agent("Bakıya 3.5 kiloqramlıq bir paket göndərmək istəyirəm, neçəyə başa gələr?")
    ask_agent("Bakıda hava neçə dərəcədir, bunu mənə Fahrenheit ilə de.")
    ask_agent("Necəsən, günün necə keçir?")
    ask_agent("Bilmirəm nə istəyirəm, sən qərar ver.")
"""청운(靑雲) AI 사주 풀이 및 나만의 사주 카드 백엔드 서버."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values, load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from saju_calculator import (
    ELEMENT_META,
    ELEMENT_ORDER,
    calculate_compatibility,
    calculate_daily_iljin,
    calculate_saju,
)

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH)

app = FastAPI(title="청운(靑雲) AI 사주 풀이 API")


class SajuRequest(BaseModel):
    user_name: str = Field("", max_length=20, description="이름 (선택 입력)")
    target_year: int = Field(2027, ge=1950, le=2100, description="운세 기준 연도")
    birth_date: str = Field(..., description="생년월일 (YYYY-MM-DD)")
    calendar_type: str = Field("양력", description="양력 또는 음력")
    is_leap_month: bool = Field(False, description="음력 윤달 여부")
    birth_time: str = Field("사시", description="12시진 (자시~해시)")
    time_unknown: bool = Field(False, description="태어난 시간 모름 여부")
    gender: str = Field("여성", description="여성 또는 남성")


class ChatMessage(BaseModel):
    role: str = Field(..., description="user 또는 assistant")
    content: str = Field(..., description="대화 내용")


class AskRequest(SajuRequest):
    question: str = Field(..., min_length=1, max_length=500, description="사용자 심층 질문")
    history: list[ChatMessage] = Field(default_factory=list, description="이전 대화 기록")


class CompatibilityRequest(BaseModel):
    person_a: SajuRequest
    person_b: SajuRequest
    relation_type: str = Field("연인 · 썸", description="관계 유형")


def _get_env_config() -> tuple[str, str]:
    """실행 중 .env를 수정해도 바로 반영되도록 키와 모델명을 읽어옴."""
    file_vals = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
    api_key = (file_vals.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()
    model = (file_vals.get("GEMINI_MODEL") or os.getenv("GEMINI_MODEL") or "gemini-flash-latest").strip()
    if api_key in {"", "your_gemini_api_key_here", "YOUR_API_KEY"}:
        api_key = ""
    return api_key, model


def _build_fallback_ai_content(saju: dict[str, Any]) -> dict[str, Any]:
    """Gemini API 키가 미설정이거나 호출 실패 시 만세력 기반 기본 한국어 풀이 생성."""
    day_p = saju["pillars"]["day"]
    day_ganji = day_p["ganji_display"]
    day_el = day_p["stem"]["element"]
    day_el_ko = ELEMENT_META[day_el]["label"]
    pcts = saju["elements"]["percentages"]
    top_el = max(ELEMENT_ORDER, key=lambda e: pcts[e])
    top_el_ko = ELEMENT_META[top_el]["label"]

    personality_map = {
        "wood": "곧게 뻗어 나가는 나무처럼 성장 욕구와 창의력이 뛰어납니다. 새로운 가능성을 빠르게 포착하고, 주변 사람들에게 따뜻한 활력을 전하는 성향입니다.",
        "fire": "밝게 타오르는 불빛처럼 열정과 표현력이 풍부합니다. 직관적인 판단력과 추진력이 돋보이며, 사람들의 마음을 자연스럽게 이끄는 매력이 있습니다.",
        "earth": "넓은 대지처럼 묵직한 신뢰감과 포용력을 지니고 있습니다. 흔들림 없는 중심을 바탕으로 사람과 일을 조화롭게 중재하며 꾸준히 결실을 쌓아갑니다.",
        "metal": "단단하게 정제된 보석처럼 결단력과 원칙이 분명합니다. 복잡한 상황에서도 본질을 날카롭게 짚어내며, 맡은 일을 끝까지 완성하는 책임감이 강합니다.",
        "water": "깊은 바다처럼 통찰력이 깊고 유연한 사고를 지녔습니다. 평소에는 차분하지만 결정적인 순간에 지혜로운 전략으로 흐름을 주도하는 성향입니다.",
    }

    ym = saju["target_year_meta"]
    fy = ym["full_label"]
    fdesc = ym["elements_desc"]

    fortune_map = {
        "wood": f"{fy}의 {fdesc} 기운이 목(木)의 재능을 결실로 이끌어 주는 해입니다. 상반기에는 아이디어를 구체화하고, 하반기에는 협업과 실무에서 눈에 띄는 성과를 거둘 수 있습니다.",
        "fire": f"{fy}은 {fdesc} 기운이 어우러져 안정적인 성취를 이루는 해입니다. 속도를 조절하며 핵심 목표에 집중하면 명예와 실속을 함께 얻을 수 있습니다.",
        "earth": f"{fy}의 {fdesc} 기운이 기반을 한층 단단하게 다져주는 해입니다. 꾸준한 준비가 실질적인 기회로 이어지며, 귀인의 도움으로 안정적인 도약을 이룹니다.",
        "metal": f"{fy}은 {fdesc}의 흐름 속에서 실력과 가치가 한층 빛나는 해입니다. 변화를 유연하게 받아들이고 새로운 역할을 맡으면 하반기에 값진 결실을 맺습니다.",
        "water": f"{fy}은 {fdesc} 기운과 수(水)의 지혜가 균형을 이루는 해입니다. 상반기에는 배움과 기획에 집중하고, 하반기부터 새로운 도전을 실행에 옮기면 좋은 흐름을 탑니다.",
    }

    quote_map = {
        "wood": "푸른 새벽빛을 품고 묵묵히 숲을 이루는 성장의 별",
        "fire": "어둠을 밝히는 따뜻한 등불처럼 길을 여는 열정의 빛",
        "earth": "깊은 뿌리와 넓은 품으로 세상을 지탱하는 단단한 대지",
        "metal": "고요한 결단으로 본질을 꿰뚫는 맑고 단단한 빛",
        "water": "고요한 밤바다에 비친 금빛 달처럼 흔들림 없이 흐르는 지혜",
    }

    return {
        "pillar_epithet": saju["default_epithet"],
        "personality_summary": f"{day_ganji} 일주의 기운을 타고나 {personality_map[day_el]} 특히 {top_el_ko} 기운이 두드러져 자신만의 강점이 분명합니다.",
        "yearly_fortune": fortune_map[day_el],
        "card_quote": quote_map[day_el],
        "keywords": [
            f"#{day_p['ganji_ko']}일주",
            f"#{ELEMENT_META[top_el]['ko']}기운발달",
            f"#{day_el_ko.split('(')[0]}의지혜",
            f"#{ym['year']}{ym['ganji_ko']}년",
        ],
    }


async def _call_gemini_json(prompt: str, api_key: str, model: str, max_tokens: int = 2048) -> dict[str, Any]:
    """Gemini API에 JSON 응답을 요청하고 404/429/503 시 대체 모델로 자동 재시도."""
    candidate_models = []
    for m in [model, "gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3-flash-preview", "gemini-3.5-flash"]:
        if m and m not in candidate_models:
            candidate_models.append(m)

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.75,
            "maxOutputTokens": max_tokens,
            "responseMimeType": "application/json",
        },
    }

    last_exc: Exception | None = None
    data: dict[str, Any] = {}
    async with httpx.AsyncClient(timeout=35.0) as client:
        for candidate in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{candidate}:generateContent"
            try:
                resp = await client.post(url, headers={"x-goog-api-key": api_key}, json=payload)
                if resp.status_code in {404, 429, 503}:
                    last_exc = httpx.HTTPStatusError(
                        f"HTTP {resp.status_code} ({candidate})", request=resp.request, response=resp
                    )
                    continue
                resp.raise_for_status()
                data = resp.json()
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                continue

    if last_exc is not None or not data:
        raise last_exc or RuntimeError("Gemini API 응답을 받지 못했습니다.")

    text = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
        .strip()
    )
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:].strip()
    return json.loads(text)


async def _generate_gemini_saju(saju: dict[str, Any], api_key: str, model: str) -> dict[str, Any]:
    """Gemini API를 호출해 사주 핵심 성격, 기준 연도 올해의 운세, 사주 카드 한 줄 문구 생성."""
    p = saju["pillars"]
    els = saju["elements"]["percentages"]
    inp = saju["input"]
    ym = saju["target_year_meta"]

    prompt = f"""당신은 전통 한국 명리학에 정통하고 따뜻하며 품격 있는 문체를 구사하는 AI 사주 상담가 '청운(靑雲)'입니다.
아래의 정확한 만세력 계산 결과를 바탕으로 사주 풀이와 나만의 사주 카드 문구를 한국어로 작성해 주세요.

[사주 정보]
- 입력 정보: {inp['meta_summary']} (양력 환산: {inp['solar_date']})
- 운세 기준 연도: {ym['full_label']} ({ym['elements_desc']})
- 년주(年柱): {p['year']['ganji_display']} (천간: {p['year']['stem']['badge']}, 지지: {p['year']['branch']['badge']})
- 월주(月柱): {p['month']['ganji_display']} (천간: {p['month']['stem']['badge']}, 지지: {p['month']['branch']['badge']})
- 일주(日柱 · 나): {p['day']['ganji_display']} (천간: {p['day']['stem']['badge']}, 지지: {p['day']['branch']['badge']})
- 시주(時柱): {p['hour']['ganji_display']}{"" if not p['hour']['known'] else f" (천간: {p['hour']['stem']['badge']}, 지지: {p['hour']['branch']['badge']})"}
- 오행 비율: 목(木) {els['wood']}%, 화(火) {els['fire']}%, 토(土) {els['earth']}%, 금(金) {els['metal']}%, 수(水) {els['water']}% ({saju['elements']['balance_badge']})

[출력 형식]
반드시 아래 키만 포함하는 순수 JSON 객체로 응답하세요. 마크다운 코드블록 없이 JSON만 반환하세요.
{{
  "pillar_epithet": "일주의 물상을 담은 시적인 별칭 (공백 포함 6~12자, 예: 깊은 바다의 용)",
  "personality_summary": "일간과 오행 분포를 반영한 핵심 성격 요약 (자연스러운 존댓말 2~3문장, 120~170자)",
  "yearly_fortune": "{ym['full_label']}의 {ym['elements_desc']} 기운과 이 사주의 조화를 풀이한 {ym['year']}년 운세 (자연스러운 존댓말 2~3문장, 120~170자)",
  "card_quote": "나만의 사주 카드에 들어갈 감성적이고 품격 있는 한 줄 문구 (큰따옴표 없이 22~42자)",
  "keywords": ["#키워드1", "#키워드2", "#키워드3", "#{ym['year']}도약"]
}}
"""

    parsed = await _call_gemini_json(prompt, api_key, model, max_tokens=1024)

    keywords = parsed.get("keywords", [])
    if not isinstance(keywords, list) or len(keywords) == 0:
        keywords = ["#청운사주", "#오행조화", "#지혜로운삶", f"#{ym['year']}도약"]
    cleaned_keywords = [
        (kw if str(kw).startswith("#") else f"#{kw}").strip()
        for kw in keywords[:4]
    ]

    quote = str(parsed.get("card_quote", "")).strip().strip('“”"\'')

    return {
        "pillar_epithet": str(parsed.get("pillar_epithet") or saju["default_epithet"]).strip(),
        "personality_summary": str(parsed.get("personality_summary", "")).strip(),
        "yearly_fortune": str(parsed.get("yearly_fortune", "")).strip(),
        "card_quote": quote,
        "keywords": cleaned_keywords,
    }


MONTHS_2027_GANJI = [
    (1, "신축(辛丑)"),
    (2, "임인(壬寅)"),
    (3, "계묘(癸卯)"),
    (4, "갑진(甲辰)"),
    (5, "을사(乙巳)"),
    (6, "병오(丙午)"),
    (7, "정미(丁未)"),
    (8, "무신(戊申)"),
    (9, "기유(己酉)"),
    (10, "경술(庚戌)"),
    (11, "신해(辛亥)"),
    (12, "임자(壬子)"),
]

ELEMENT_COLORS = {
    "wood": [
        {"name": "포레스트 그린", "hex": "#2E7D5B", "element": "목(木)", "reason": "성장과 집중력을 높이고 막힌 흐름을 부드럽게 틔워 줍니다."},
        {"name": "세이지 민트", "hex": "#72DAA6", "element": "목(木)", "reason": "새로운 아이디어와 유연한 대인관계를 돕는 생기의 색입니다."},
    ],
    "fire": [
        {"name": "버건디 코랄", "hex": "#C85A53", "element": "화(火)", "reason": "열정과 추진력을 깨워 중요한 순간 자신감을 높여 줍니다."},
        {"name": "선셋 앰버", "hex": "#E07A5F", "element": "화(火)", "reason": "따뜻한 인상을 더해 주변의 호감과 귀인운을 끌어당깁니다."},
    ],
    "earth": [
        {"name": "웜 골드 오커", "hex": "#D4A34A", "element": "토(土)", "reason": "흔들리는 마음을 잡아주고 재물과 성취의 기반을 단단히 합니다."},
        {"name": "샌드 베이지", "hex": "#CBB692", "element": "토(土)", "reason": "차분한 안정감을 주어 중요한 결정과 학습 효율을 높입니다."},
    ],
    "metal": [
        {"name": "퓨어 아이보리", "hex": "#EAE6DF", "element": "금(金)", "reason": "머리를 맑게 정리하고 정확한 판단력과 결단력을 길러 줍니다."},
        {"name": "실버 스틸", "hex": "#A8B8CC", "element": "금(金)", "reason": "불필요한 소모를 줄이고 핵심 목표에 집중하도록 돕습니다."},
    ],
    "water": [
        {"name": "딥 네이비", "hex": "#1D3557", "element": "수(水)", "reason": "깊은 통찰과 침착함을 길러 시험과 협상에서 강점을 발휘합니다."},
        {"name": "미스트 블루", "hex": "#6BA3D6", "element": "수(水)", "reason": "지혜와 유연성을 더해 변화하는 환경에 자연스럽게 적응합니다."},
    ],
}


def _build_fallback_detail_content(saju: dict[str, Any]) -> dict[str, Any]:
    """Gemini 호출 실패 또는 키 미설정 시 만세력 용신·대운·신살 기반 2027년 상세 풀이 기본값 생성."""
    day_ganji = saju["day_pillar_display"]
    ys = saju["yongsin"]
    yongsin_key = ys["yongsin"]["key"]
    heesin_key = ys["heesin"]["key"]
    gisin_key = ys["gisin"]["key"]
    cur_daeun = saju["daeun"]["current_cycle"]
    shinsal_names = ", ".join(s["name"] for s in saju["shinsal"])

    lucky_colors = ELEMENT_COLORS[yongsin_key][:2] + [ELEMENT_COLORS[heesin_key][0]]
    avoid_color = {
        "name": ELEMENT_COLORS[gisin_key][0]["name"],
        "hex": ELEMENT_COLORS[gisin_key][0]["hex"],
        "element": ELEMENT_META[gisin_key]["label"],
        "reason": f"사주에서 기신(忌神)에 해당하는 {ELEMENT_META[gisin_key]['label']} 기운이 과도해질 수 있어 포인트 색으로만 절제하는 것이 좋습니다.",
    }

    ym = saju["target_year_meta"]
    ty = ym["year"]
    fy = ym["full_label"]
    fdesc = ym["elements_desc"]

    monthly = []
    for m, ganji in ym["months_ganji"]:
        grade = "길월" if m in {3, 5, 9, 11} else ("주의" if m in {1, 7} else "무난")
        monthly.append({
            "month": m,
            "ganji": ganji,
            "grade": grade,
            "keyword": "기회 포착" if grade == "길월" else ("내실 다지기" if grade == "주의" else "안정 성장"),
            "summary": (
                f"{m}월({ganji})은 꾸준한 노력이 결실로 이어지는 흐름입니다. 중요한 일정이나 목표를 차분히 추진해 보세요."
                if grade != "주의"
                else f"{m}월({ganji})은 무리한 확장보다 컨디션 관리와 계획 점검에 집중하면 손실을 막고 다음 도약을 준비할 수 있습니다."
            ),
        })

    name_saju = saju.get("name_saju")
    name_reading = None
    if name_saju:
        if name_saju["has_yongsin"]:
            harmony_desc = (
                f"‘{name_saju['name']}’ 이름의 발음오행({name_saju['flow_text']})에 사주의 용신인 {ys['yongsin']['label']} 기운이 "
                f"직접 담겨 있어, 이름이 불릴 때마다 사주의 부족한 기운을 채워주고 귀인운과 성취운을 자연스럽게 끌어올립니다."
            )
        elif name_saju["has_heesin"]:
            harmony_desc = (
                f"‘{name_saju['name']}’ 이름의 발음오행({name_saju['flow_text']})이 용신을 돕는 희신 {ys['heesin']['label']} 기운과 맞물려 "
                f"사주의 흐름을 부드럽게 순환시키며, 대인관계와 실무에서 신뢰감을 높여 줍니다."
            )
        else:
            harmony_desc = (
                f"‘{name_saju['name']}’ 이름의 발음오행({name_saju['flow_text']})은 또렷한 개성과 주체적인 에너지를 지니고 있습니다. "
                f"2027년 용신인 {ys['yongsin']['label']} 컬러나 소품을 곁들이면 이름의 장점이 더욱 조화롭게 빛납니다."
            )

        name_reading = {
            "summary": harmony_desc,
            "social_image": (
                f"주변 사람들에게 ‘{name_saju['name']}’이라는 이름은 차분하면서도 신뢰가 가는 인상으로 각인되며, "
                f"협업이나 면접·발표처럼 자신의 이름을 내거는 자리에서 호감과 존재감을 높여 줍니다."
            ),
            "tip_2027": (
                f"{fy}에는 명함·프로필·서명 등 이름을 드러내는 곳에 용신 {ys['yongsin']['label']} 계열 색감을 살짝 더하거나, "
                f"자신의 이름으로 작은 프로젝트나 기록을 남기면 명예와 복이 함께 커집니다."
            ),
        }

    ca = saju["career_aptitude"]
    default_top_jobs = [
        {
            "title": job_name,
            "category": ELEMENT_META[yongsin_key]["label"] + " 유망 분야",
            "reason": f"{ca['dominant_group']} 성향의 강점과 용신 {ELEMENT_META[yongsin_key]['label']} 기운이 맞물려 장기적으로 실력과 보상이 함께 쌓이는 직무입니다.",
        }
        for job_name in ca["default_jobs"]
    ]

    return {
        "career_guide": {
            "type_title": ca["type_title"],
            "summary": (
                f"{day_ganji} 일주에 {ca['dominant_group']} 기운이 두드러져 자신만의 기준과 실행력으로 성과를 만들어 내는 커리어 성향입니다. "
                f"특히 용신인 {ys['yongsin']['label']} 분야({ca['suitable_industries']})에서 일할 때 인정과 재물운이 자연스럽게 따라옵니다."
            ),
            "top_jobs": default_top_jobs,
            "work_env": "자율성과 책임이 명확하게 주어지고, 자신의 성과가 투명하게 평가받는 수평적·전문적 환경에서 가장 큰 능력을 발휘합니다.",
            "avoid_style": "단순 반복만 계속되거나 권한 없이 지시만 따라야 하는 경직된 환경에서는 쉽게 지칠 수 있으므로 성장 여지가 있는 역할을 선택하세요.",
        },
        "name_reading": name_reading,
        "yearly_deep": {
            "overview": (
                f"{day_ganji} 일주에게 {fy}은 {fdesc} 기운이 어우러져 "
                f"내면의 잠재력을 현실의 성과로 끌어올리는 의미 있는 해입니다. 특히 {ys['strength']} 명식에서 용신인 {ys['yongsin']['label']} 기운을 "
                f"중심에 두고 현재 지나고 있는 {cur_daeun['age_range']} {cur_daeun['ganji_display']} 대운의 흐름과 호흡을 맞추면, "
                f"그동안 막혀 있던 일들이 차분히 풀리며 삶의 기반이 한층 단단해집니다."
            ),
            "first_half": (
                "1~6월 상반기는 기초 체력과 계획을 정교하게 다지는 시기입니다. 새로운 제안이나 배움의 기회가 들어오면 성급히 결론 내리기보다 "
                "조건과 실속을 꼼꼼히 살피고, 나만의 전문성과 루틴을 안정적으로 세워 두는 것이 하반기 도약의 핵심 열쇠가 됩니다."
            ),
            "second_half": (
                "7~12월 하반기는 상반기에 심어 둔 씨앗이 눈에 보이는 결과로 맺어지는 수확의 구간입니다. 특히 가을(9~11월) 무렵에는 "
                "주변의 인정과 귀인의 도움이 자연스럽게 따르므로, 미뤄 왔던 도전·시험·이직·계약 등 중요한 결단을 자신 있게 실행해 보세요."
            ),
            "key_opportunity": (
                f"사주에 자리한 {shinsal_names}의 장점과 {ym['year_label']}의 기운이 맞물려, 사람과 실무 모두에서 신뢰를 얻고 "
                f"한 단계 높은 역할이나 수입 기반을 확보할 수 있는 절호의 기회가 열립니다."
            ),
            "key_caution": (
                f"기신인 {ELEMENT_META[gisin_key]['label']} 기운이 과열되거나 여름철(6~7월) 일정이 몰릴 때 감정적 피로와 성급한 판단이 생길 수 있습니다. "
                f"무리한 확장이나 검증되지 않은 단기 유혹은 한 박자 쉬어 가는 여유로 걸러내세요."
            ),
            "closing_advice": (
                f"{ty}년은 남과 속도를 비교하기보다 나만의 리듬으로 꾸준히 쌓아 올릴 때 가장 큰 복이 들어오는 해입니다. "
                f"스스로의 기준을 믿고 작은 약속부터 성실히 지켜 나가면, 연말에는 분명 뿌듯한 결실과 따뜻한 인연이 곁에 남아 있을 것입니다."
            ),
        },
        "daeun_insight": (
            f"현재 {cur_daeun['age_range']} {cur_daeun['ganji_display']} 대운({cur_daeun['stem_tengod']}·{cur_daeun['branch_tengod']})의 흐름 속에 있습니다. "
            f"{ys['strength']} 명식에서 용신인 {ys['yongsin']['label']} 기운을 살리고, 사주에 자리한 {shinsal_names}의 장점을 {fy}의 에너지와 결합하면 장기적인 도약의 발판을 만들 수 있습니다."
        ),
        "areas": {
            "wealth": {
                "score": 82,
                "label": "안정 상승",
                "summary": f"{day_ganji} 일주에게 {fy}은 꾸준한 현금 흐름과 실속이 쌓이는 해입니다. 단기 투기보다 본업과 장기 자산 정리에서 좋은 결과가 따릅니다.",
                "opportunity": "본업 성과에 따른 수입 증가와 장기 적립·우량 자산에서 안정적인 수익 흐름이 열립니다.",
                "caution": "지인의 권유나 검증되지 않은 단기 고수익 제안에는 충동적으로 움직이지 않도록 주의하세요.",
                "action_tip": "상반기 안에 고정 지출을 점검하고, 용신 기운에 맞는 장기 저축·자기계발 예산을 따로 분리해 두세요.",
            },
            "love": {
                "score": 79,
                "label": "따뜻한 인연",
                "summary": f"{fy}의 기운이 대인관계를 부드럽게 풀어 줍니다. 진솔한 대화를 나누면 신뢰가 깊어지고, 새로운 모임에서도 결이 맞는 귀인을 만날 가능성이 높습니다.",
                "opportunity": "배움의 자리나 일과 연결된 네트워크에서 가치관이 통하는 든든한 인연이 자연스럽게 다가옵니다.",
                "caution": "상대의 속마음을 혼자 넘겨짚거나 사소한 서운함을 쌓아두면 오해가 커질 수 있습니다.",
                "action_tip": "고마움과 기대를 부드러운 말로 바로 표현하고, 월 1~2회 새로운 모임이나 취미 활동에 참여해 보세요.",
            },
            "career": {
                "score": 85,
                "label": "성과·도약",
                "summary": "그동안 쌓아 온 실력이 공식적으로 인정받는 흐름입니다. 상반기에 기획과 기반을 다지고 하반기에 주도적으로 프로젝트를 이끌면 승진이나 이직운이 열립니다.",
                "opportunity": "책임 있는 역할이나 전문성을 증명할 핵심 과제가 주어지며, 윗사람과 동료의 신뢰를 얻기 좋습니다.",
                "caution": "완벽주의로 혼자 모든 일을 떠안으면 하반기 체력 저하와 번아웃이 올 수 있습니다.",
                "action_tip": "성과를 문서와 수치로 꼼꼼히 기록해 두고, 3분기 이후 이직·승진·협상 카드로 적극 활용하세요.",
            },
            "health": {
                "score": 76,
                "label": "균형 관리",
                "summary": f"용신인 {ELEMENT_META[yongsin_key]['label']} 기운을 보충하는 생활 리듬이 중요합니다. 수면 시간과 수분 섭취를 일정하게 유지하고 가벼운 유산소 운동으로 활력을 지켜 주세요.",
                "opportunity": "규칙적인 아침 루틴과 식습관 교정을 시작하면 상반기 안에 체력과 집중력이 눈에 띄게 회복됩니다.",
                "caution": f"{ym['year_label']} 여름철(6~7월)에는 과로와 수면 부족으로 피로가 누적되기 쉽습니다.",
                "action_tip": "주 3회 30분 걷기나 스트레칭을 고정 일정으로 두고, 취침 1시간 전 디지털 기기를 내려놓아 보세요.",
            },
        },
        "exam": {
            "score": 86,
            "grade": "합격 기운 상승",
            "best_months": "4월, 9월, 11월",
            "summary": f"{fy}은 {day_ganji} 일주의 집중력과 끈기가 빛을 발하는 해입니다. 자격증·임용·공채·입시 등 목표가 분명한 시험에서 꾸준한 누적 학습이 합격으로 이어집니다.",
            "study_strategy": "벼락치기보다 매일 같은 시간대에 핵심 기출을 반복하는 루틴이 가장 효과적입니다. 오답 노트를 시각화해 정리하면 실전 실수를 크게 줄일 수 있습니다.",
            "caution": "시험 직전에 새로운 교재나 공부법으로 급하게 바꾸면 오히려 자신감이 흔들릴 수 있습니다.",
            "exam_day_tip": f"시험 당일에는 용신 기운을 돕는 {lucky_colors[0]['name']} 계열 소품이나 필기구를 챙기고, 시험 시작 전 3분간 깊게 호흡하며 페이스를 유지해 보세요.",
        },
        "monthly": monthly,
        "lucky": {
            "colors": lucky_colors,
            "avoid_color": avoid_color,
            "numbers": [3, 8] if yongsin_key == "wood" else ([2, 7] if yongsin_key == "fire" else ([5, 0] if yongsin_key == "earth" else ([4, 9] if yongsin_key == "metal" else [1, 6]))),
            "direction": {"wood": "동쪽", "fire": "남쪽", "earth": "중앙·남서쪽", "metal": "서쪽", "water": "북쪽"}[yongsin_key],
            "item": f"용신 {ELEMENT_META[yongsin_key]['label']} 기운을 담은 {lucky_colors[0]['name']} 톤의 데일리 소품(다이어리·지갑·키링)",
            "habit": "아침 10분 일정 정리와 하루 한 번 짧은 산책으로 오행의 순환을 맑게 유지하기",
            "fashion": {
                "mood": {
                    "wood": "내추럴 모던 시크",
                    "fire": "웜 엘리건트 포인트",
                    "earth": "소프트 클래식 미니멀",
                    "metal": "클린 테일러드 모던",
                    "water": "유연한 드레이프 시크",
                }[yongsin_key],
                "outfit": (
                    f"{lucky_colors[0]['name']} 톤의 상의나 아우터에 {lucky_colors[1]['name']}·뉴트럴 컬러 하의를 매치해 "
                    f"2027년 용신 {ELEMENT_META[yongsin_key]['label']} 기운이 자연스럽게 감돌도록 연출해 보세요."
                ),
                "fabric_fit": {
                    "wood": "통기성 좋은 코튼·린넨 소재와 직선적으로 길어 보이는 여유로운 세미 오버핏",
                    "fire": "은은한 광택이 도는 실크·새틴 포인트와 시선을 위로 끌어올리는 화사한 V넥·칼라 핏",
                    "earth": "포근하고 탄탄한 캐시미어·니트·스웨이드 소재와 안정감 있는 스탠다드 테일러드 핏",
                    "metal": "각이 깔끔하게 살아나는 울·트위드·포플린 소재와 군더더기 없는 구조적 핏",
                    "water": "몸선을 따라 부드럽게 흐르는 텐셀·레이온·레이어드 실루엣과 차분한 롱 기장",
                }[yongsin_key],
                "accessory": {
                    "wood": "원목·그린 원석 포인트 주얼리, 세로 스트라이프 스카프나 슬림 가죽 벨트",
                    "fire": "로즈골드·샴페인 골드 주얼리, 포인트 컬러 카드지갑이나 따뜻한 톤의 안경테",
                    "earth": "옐로골드 시계, 베이지·브라운 가죽 토트백, 차분한 스퀘어 프레임 소품",
                    "metal": "실버·화이트골드 주얼리, 메탈 스트랩 시계, 깔끔한 구조의 미니멀 가방",
                    "water": "진주·실버 드롭 주얼리, 딥 네이비 스카프, 물결 곡선 디자인의 액세서리",
                }[yongsin_key],
                "special_day_look": (
                    f"면접·시험·중요한 미팅 날에는 단정한 기본 착장에 {lucky_colors[0]['name']} 컬러의 이너·넥타이·스카프·가방 중 "
                    f"한 가지를 포인트로 더하면 신뢰감과 합격·성사운이 함께 살아납니다."
                ),
            },
        },
    }


def _build_saju_context_text(saju: dict[str, Any]) -> str:
    """만세력 전체 정보(8글자·십성·오행·용신·대운·신살)를 Gemini 프롬프트용 텍스트로 정리."""
    p = saju["pillars"]
    els = saju["elements"]["percentages"]
    inp = saju["input"]
    ys = saju["yongsin"]
    de = saju["daeun"]
    cur = de["current_cycle"]
    shinsal_str = ", ".join(f"{s['name']}({s['hanja']})" for s in saju["shinsal"])
    name_saju = saju.get("name_saju")
    name_line = (
        f"\n- 이름 및 발음오행(음령오행): {name_saju['name']} ({name_saju['flow_text']}, 사주 조화 {name_saju['harmony_score']}점 · {name_saju['harmony_label']})"
        if name_saju
        else ""
    )

    return f"""[사주 명식]
- 입력 정보: {inp['meta_summary']} (양력 환산: {inp['solar_date']})
- 년주: {p['year']['ganji_display']} ({p['year']['stem']['badge']}, {p['year']['branch']['badge']})
- 월주: {p['month']['ganji_display']} ({p['month']['stem']['badge']}, {p['month']['branch']['badge']})
- 일주(나): {p['day']['ganji_display']} ({p['day']['stem']['badge']}, {p['day']['branch']['badge']})
- 시주: {p['hour']['ganji_display']}{"" if not p['hour']['known'] else f" ({p['hour']['stem']['badge']}, {p['hour']['branch']['badge']})"}
- 오행 비율: 목(木) {els['wood']}%, 화(火) {els['fire']}%, 토(土) {els['earth']}%, 금(金) {els['metal']}%, 수(水) {els['water']}% ({saju['elements']['balance_badge']})
- 신강/신약 및 용신: {ys['strength']} | 용신: {ys['yongsin']['label']} | 희신: {ys['heesin']['label']} | 기신: {ys['gisin']['label']}
- 10년 대운: {de['direction']} {de['start_age']}세 시작 | 2027년 현재({de['current_korean_age']}세): {cur['age_range']} {cur['ganji_display']} 대운 ({cur['stem_tengod']}·{cur['branch_tengod']})
- 주요 신살: {shinsal_str}{name_line}"""


async def _call_gemini_text(prompt: str, api_key: str, model: str, max_tokens: int = 1024) -> str:
    """Gemini API에 일반 한국어 텍스트 응답 요청 (1:1 심층 상담용)."""
    candidate_models = []
    for m in [model, "gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3-flash-preview", "gemini-3.5-flash"]:
        if m and m not in candidate_models:
            candidate_models.append(m)

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.75,
            "maxOutputTokens": max_tokens,
        },
    }

    last_exc: Exception | None = None
    data: dict[str, Any] = {}
    async with httpx.AsyncClient(timeout=30.0) as client:
        for candidate in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{candidate}:generateContent"
            try:
                resp = await client.post(url, headers={"x-goog-api-key": api_key}, json=payload)
                if resp.status_code in {404, 429, 503}:
                    last_exc = httpx.HTTPStatusError(
                        f"HTTP {resp.status_code} ({candidate})", request=resp.request, response=resp
                    )
                    continue
                resp.raise_for_status()
                data = resp.json()
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                continue

    if last_exc is not None or not data:
        raise last_exc or RuntimeError("Gemini API 응답을 받지 못했습니다.")

    return (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
        .strip()
    )


async def _generate_gemini_detail(saju: dict[str, Any], api_key: str, model: str) -> dict[str, Any]:
    """Gemini API를 병렬 호출해 기준 연도 심층 영역별·시험운·행운컬러·대운해설과 1~12월 월별 사주를 생성."""
    ym = saju["target_year_meta"]
    ty = ym["year"]
    fy = ym["full_label"]
    months_desc = ", ".join([f"{m}월={g}" for m, g in ym["months_ganji"]])
    base_info = _build_saju_context_text(saju)

    name_prompt_block = (
        f"""  "name_reading": {{
    "summary": "입력된 이름의 발음오행과 사주(일간·용신)의 궁합·조화 심층 풀이 (존댓말 2~3문장, 110~160자)",
    "social_image": "이 이름이 주변 사람들에게 주는 인상·매력·불러오는 복 (존댓말 1~2문장, 75~115자)",
    "tip_2027": "{fy}에 이 이름의 기운을 더 빛나게 쓰는 활용 팁 (존댓말 1~2문장, 75~115자)"
  }},
"""
        if saju.get("name_saju")
        else ""
    )

    ca = saju["career_aptitude"]
    prompt_core = f"""당신은 전통 한국 명리학과 성명학(발음오행)·진로 적성에 정통한 AI 사주 상담가 '청운(靑雲)'입니다.
아래 만세력 전체 명식(용신·대운·신살{"·이름 발음오행" if saju.get("name_saju") else ""} 포함)을 바탕으로 **{fy}** ({ym['elements_desc']}) 심층 영역별 풀이(총평·핵심 기회·주의할 점·실천 팁), 시험·합격운, 적합한 직업·진로 추천, 현재 대운 해설, 행운 컬러와 패션·개운 가이드를 한국어 JSON으로 작성하세요.

{base_info}
- 직업 적성 만세력 근거: 발달 십성={ca['dominant_group']}, 용신 유망 분야={ca['suitable_industries']}, 적합도(직장 {ca['track_ratios']['organization']}% / 전문직 {ca['track_ratios']['specialist']}% / 사업·프리랜서 {ca['track_ratios']['business']}%)

반드시 아래 구조의 순수 JSON 객체만 반환하세요.
{{
{name_prompt_block}  "career_guide": {{
    "type_title": "이 사주의 천직 유형 한 줄 제목 (10~22자, 예: 전략 기획형 전문 리더)",
    "summary": "발달 십성·용신·신살을 근거로 한 직업 적성 총평 (존댓말 2~3문장, 110~160자)",
    "top_jobs": [
      {{ "title": "구체적인 현대 직업명 1", "category": "산업/분야(4~8자)", "reason": "이 사주에 잘 맞는 이유 (1문장, 45~75자)" }},
      {{ "title": "구체적인 현대 직업명 2", "category": "산업/분야", "reason": "이유 (1문장)" }},
      {{ "title": "구체적인 현대 직업명 3", "category": "산업/분야", "reason": "이유 (1문장)" }},
      {{ "title": "구체적인 현대 직업명 4", "category": "산업/분야", "reason": "이유 (1문장)" }},
      {{ "title": "구체적인 현대 직업명 5", "category": "산업/분야", "reason": "이유 (1문장)" }}
    ],
    "work_env": "가장 능력을 잘 발휘하는 업무 환경·조직 문화 (존댓말 1~2문장, 60~95자)",
    "avoid_style": "피하면 좋은 업무 방식이나 직무 유형 (존댓말 1~2문장, 60~95자)"
  }},
  "yearly_deep": {{
    "overview": "{fy}의 {ym['elements_desc']} 기운과 이 사주의 일주·용신·대운이 만나 어떤 한 해를 만드는지 깊이 있는 총운 해설 (존댓말 3~4문장, 200~280자)",
    "first_half": "{ty}년 상반기(1~6월) 흐름과 집중해야 할 포인트 (존댓말 2~3문장, 110~160자)",
    "second_half": "{ty}년 하반기(7~12월) 흐름과 결실·전환 타이밍 (존댓말 2~3문장, 110~160자)",
    "key_opportunity": "{ty}년에 가장 크게 열리는 핵심 기회 (존댓말 1~2문장, 80~120자)",
    "key_caution": "{ty}년에 꼭 피해야 할 변수나 주의점 (존댓말 1~2문장, 80~120자)",
    "closing_advice": "청운(靑雲)이 전하는 {ty}년 핵심 인생 조언 (따뜻한 존댓말 2문장, 95~140자)"
  }},
  "daeun_insight": "현재 10년 대운과 용신·신살이 {fy}과 만나 어떤 인생 흐름을 만드는지 심층 해설 (존댓말 2~3문장, 120~170자)",
  "areas": {{
    "wealth": {{ "score": 0~100정수, "label": "4~7자 상태", "summary": "{ty}년 재물운 총평 (1~2문장)", "opportunity": "핵심 기회 (1문장)", "caution": "주의할 함정 (1문장)", "action_tip": "{ty}년 실천 액션 팁 (1문장)" }},
    "love": {{ "score": 0~100정수, "label": "4~7자 상태", "summary": "{ty}년 애정·대인운 총평 (1~2문장)", "opportunity": "핵심 기회 (1문장)", "caution": "주의할 함정 (1문장)", "action_tip": "{ty}년 실천 액션 팁 (1문장)" }},
    "career": {{ "score": 0~100정수, "label": "4~7자 상태", "summary": "{ty}년 직장·사업운 총평 (1~2문장)", "opportunity": "핵심 기회 (1문장)", "caution": "주의할 함정 (1문장)", "action_tip": "{ty}년 실천 액션 팁 (1문장)" }},
    "health": {{ "score": 0~100정수, "label": "4~7자 상태", "summary": "{ty}년 건강·컨디션운 총평 (1~2문장)", "opportunity": "핵심 기회 (1문장)", "caution": "주의할 함정 (1문장)", "action_tip": "{ty}년 실천 액션 팁 (1문장)" }}
  }},
  "exam": {{
    "score": 0~100정수,
    "grade": "합격운 등급(예: 합격 기운 상승)",
    "best_months": "시험에 가장 유리한 달 2~3개 (예: 4월, 9월, 11월)",
    "summary": "{fy} 시험·자격증·취업·입시 합격운 총평 (존댓말 2~3문장, 100~140자)",
    "study_strategy": "이 사주의 일간·용신·신살에 맞는 최적의 공부법과 집중 전략 (존댓말 2문장, 85~120자)",
    "caution": "시험 준비 중 피해야 할 함정이나 슬럼프 요인 (1문장, 50~85자)",
    "exam_day_tip": "시험 당일 집중력과 운을 높이는 실전 개운 팁 (존댓말 1~2문장, 65~100자)"
  }},
  "lucky": {{
    "colors": [
      {{ "name": "한국어 컬러명", "hex": "#RRGGBB", "element": "용신/희신 오행(예: 토(土))", "reason": "{ty}년에 잘 맞는 이유 (1문장, 40~65자)" }},
      {{ "name": "한국어 컬러명", "hex": "#RRGGBB", "element": "보완 오행", "reason": "이유 (1문장)" }},
      {{ "name": "한국어 컬러명", "hex": "#RRGGBB", "element": "보완 오행", "reason": "이유 (1문장)" }}
    ],
    "avoid_color": {{ "name": "한국어 컬러명", "hex": "#RRGGBB", "element": "기신 오행", "reason": "피하면 좋은 이유 (1문장, 40~65자)" }},
    "numbers": [정수1, 정수2],
    "direction": "{ty}년 행운의 방위 (예: 북쪽, 동남쪽)",
    "item": "{ty}년 추천 개운 아이템 (20~40자)",
    "habit": "{ty}년 운을 트이게 하는 일상 습관 (25~45자)",
    "fashion": {{
      "mood": "이 사주의 성별·용신·기질에 맞는 {ty}년 개운 패션 무드 (5~14자, 예: 소프트 클래식 미니멀)",
      "outfit": "행운과 복이 들어오는 상의·하의·아우터 컬러 매치 및 코디 제안 (존댓말 1~2문장, 60~100자)",
      "fabric_fit": "용신 오행을 보완하는 추천 소재와 실루엣/핏 (1문장, 40~70자)",
      "accessory": "복을 부르는 주얼리·가방·시계·소품 포인트 (1문장, 35~65자)",
      "special_day_look": "면접·시험·미팅·데이트 등 중요한 날의 추천 코디 전략 (1~2문장, 60~95자)"
    }}
  }}
}}
"""

    prompt_monthly = f"""당신은 전통 한국 명리학에 정통한 AI 사주 상담가 '청운(靑雲)'입니다.
아래 만세력 결과를 바탕으로 **{fy} 1월~12월 월별 사주**를 한국어 JSON으로 작성하세요.

{base_info}
- {ty}년 월별 간지: {months_desc}

반드시 아래 구조의 순수 JSON 객체만 반환하세요. 1월부터 12월까지 12개 항목을 빠짐없이 작성하세요.
{{
  "monthly": [
    {{ "month": 1, "ganji": "{ym['months_ganji'][0][1]}", "grade": "길월 또는 무난 또는 주의", "keyword": "3~6자 핵심키워드", "summary": "1월 운세 핵심 1~2문장 (50~75자)" }}
  ]
}}
"""

    core_res, monthly_res = await asyncio.gather(
        _call_gemini_json(prompt_core, api_key, model, max_tokens=4096),
        _call_gemini_json(prompt_monthly, api_key, model, max_tokens=2048),
        return_exceptions=True,
    )

    if isinstance(core_res, Exception) and isinstance(monthly_res, Exception):
        raise core_res

    fallback = _build_fallback_detail_content(saju)
    core_parsed = {} if isinstance(core_res, Exception) else core_res
    monthly_parsed = {} if isinstance(monthly_res, Exception) else monthly_res

    career_guide = core_parsed.get("career_guide")
    if not isinstance(career_guide, dict) or not isinstance(career_guide.get("top_jobs"), list) or len(career_guide["top_jobs"]) == 0:
        career_guide = fallback["career_guide"]

    name_reading = None
    if saju.get("name_saju"):
        nr = core_parsed.get("name_reading")
        name_reading = nr if (isinstance(nr, dict) and nr.get("summary")) else fallback["name_reading"]

    yearly_deep = core_parsed.get("yearly_deep")
    if not isinstance(yearly_deep, dict) or not yearly_deep.get("overview"):
        yearly_deep = fallback["yearly_deep"]
    daeun_insight = str(core_parsed.get("daeun_insight") or fallback["daeun_insight"]).strip()
    areas = core_parsed.get("areas") or fallback["areas"]
    exam = core_parsed.get("exam") or fallback["exam"]
    monthly = monthly_parsed.get("monthly")
    if not isinstance(monthly, list) or len(monthly) < 12:
        monthly = fallback["monthly"]
    lucky = core_parsed.get("lucky") or fallback["lucky"]
    if not isinstance(lucky.get("colors"), list) or len(lucky["colors"]) == 0:
        lucky["colors"] = fallback["lucky"]["colors"]
    if not isinstance(lucky.get("fashion"), dict):
        lucky["fashion"] = fallback["lucky"]["fashion"]

    return {
        "career_guide": career_guide,
        "name_reading": name_reading,
        "yearly_deep": yearly_deep,
        "daeun_insight": daeun_insight,
        "areas": areas,
        "exam": exam,
        "monthly": monthly[:12],
        "lucky": lucky,
    }


@app.get("/", response_class=HTMLResponse)
async def serve_index() -> FileResponse:
    index_path = BASE_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="index.html 파일을 찾을 수 없습니다.")
    return FileResponse(index_path, media_type="text/html; charset=utf-8")


@app.get("/app.js")
async def serve_app_js() -> FileResponse:
    js_path = BASE_DIR / "app.js"
    if not js_path.exists():
        raise HTTPException(status_code=404, detail="app.js 파일을 찾을 수 없습니다.")
    return FileResponse(js_path, media_type="application/javascript; charset=utf-8")


@app.get("/assets/{filename}")
async def serve_asset(filename: str) -> FileResponse:
    allowed = {
        "card_wood.jpg",
        "card_fire.jpg",
        "card_earth.jpg",
        "card_metal.jpg",
        "card_water.jpg",
        "fashion_female_wood.jpg",
        "fashion_female_fire.jpg",
        "fashion_female_earth.jpg",
        "fashion_female_metal.jpg",
        "fashion_female_water.jpg",
        "fashion_male_wood.jpg",
        "fashion_male_fire.jpg",
        "fashion_male_earth.jpg",
        "fashion_male_metal.jpg",
        "fashion_male_water.jpg",
    }
    if filename not in allowed:
        raise HTTPException(status_code=404, detail="요청하신 이미지 파일을 찾을 수 없습니다.")
    file_path = BASE_DIR / "assets" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="아트워크 이미지를 준비 중입니다.")
    return FileResponse(file_path, media_type="image/jpeg")


@app.get("/api/health")
async def health_check() -> dict[str, Any]:
    api_key, model = _get_env_config()
    return {
        "status": "ok",
        "gemini_configured": bool(api_key),
        "gemini_model": model,
    }


@app.post("/api/saju")
async def analyze_saju(req: SajuRequest) -> dict[str, Any]:
    try:
        saju = calculate_saju(
            birth_date_str=req.birth_date,
            calendar_type=req.calendar_type,
            birth_time=req.birth_time,
            time_unknown=req.time_unknown,
            gender=req.gender,
            is_leap_month=req.is_leap_month,
            user_name=req.user_name,
            target_year=req.target_year,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"만세력 계산 중 오류가 발생했습니다: {exc}") from exc

    api_key, model = _get_env_config()
    ai_source = "gemini"
    ai_notice = ""

    if api_key:
        try:
            ai_content = await _generate_gemini_saju(saju, api_key, model)
        except Exception as exc:
            ai_source = "fallback"
            ai_notice = f"Gemini API 호출 중 문제가 발생하여 기본 만세력 풀이를 표시합니다. (.env의 GEMINI_API_KEY를 확인해 주세요)"
            ai_content = _build_fallback_ai_content(saju)
            print(f"[Gemini API Error] {exc}")
    else:
        ai_source = "fallback"
        ai_notice = ".env 파일에 GEMINI_API_KEY를 입력하면 Gemini AI 맞춤 사주 풀이가 자동으로 생성됩니다."
        ai_content = _build_fallback_ai_content(saju)

    return {
        "saju": saju,
        "ai": ai_content,
        "ai_source": ai_source,
        "ai_notice": ai_notice,
    }


@app.post("/api/saju/detail")
async def analyze_saju_detail(req: SajuRequest) -> dict[str, Any]:
    try:
        saju = calculate_saju(
            birth_date_str=req.birth_date,
            calendar_type=req.calendar_type,
            birth_time=req.birth_time,
            time_unknown=req.time_unknown,
            gender=req.gender,
            is_leap_month=req.is_leap_month,
            user_name=req.user_name,
            target_year=req.target_year,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"만세력 계산 중 오류가 발생했습니다: {exc}") from exc

    api_key, model = _get_env_config()
    ai_source = "gemini"
    ai_notice = ""

    if api_key:
        try:
            detail = await _generate_gemini_detail(saju, api_key, model)
        except Exception as exc:
            ai_source = "fallback"
            ai_notice = "Gemini 상세 풀이 호출 중 문제가 발생하여 만세력 기반 기본 상세 풀이를 표시합니다."
            detail = _build_fallback_detail_content(saju)
            print(f"[Gemini Detail API Error] {exc}")
    else:
        ai_source = "fallback"
        ai_notice = ".env 파일에 GEMINI_API_KEY를 입력하면 Gemini AI 맞춤 상세 풀이가 생성됩니다."
        detail = _build_fallback_detail_content(saju)

    return {
        "saju": saju,
        "detail": detail,
        "ai_source": ai_source,
        "ai_notice": ai_notice,
    }


@app.post("/api/saju/ask")
async def ask_saju_question(req: AskRequest) -> dict[str, Any]:
    try:
        saju = calculate_saju(
            birth_date_str=req.birth_date,
            calendar_type=req.calendar_type,
            birth_time=req.birth_time,
            time_unknown=req.time_unknown,
            gender=req.gender,
            is_leap_month=req.is_leap_month,
            user_name=req.user_name,
            target_year=req.target_year,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"만세력 계산 중 오류가 발생했습니다: {exc}") from exc

    api_key, model = _get_env_config()
    context_text = _build_saju_context_text(saju)
    history_lines = []
    for msg in req.history[-6:]:
        speaker = "사용자" if msg.role == "user" else "청운(AI)"
        history_lines.append(f"{speaker}: {msg.content.strip()}")
    history_block = "\n".join(history_lines) if history_lines else "(첫 질문)"

    ym = saju["target_year_meta"]
    prompt = f"""당신은 전통 한국 명리학에 정통하고 따뜻하며 구체적인 조언을 주는 AI 사주 상담가 '청운(靑雲)'입니다.
반드시 아래의 정확한 만세력 명식(8글자·십성·오행·용신·10년 대운·신살)과 **{ym['full_label']}** ({ym['elements_desc']}) 기운을 근거로 삼아 사용자의 질문에 깊이 있고 구체적으로 답변해 주세요.

{context_text}

[이전 대화]
{history_block}

[사용자의 질문]
{req.question.strip()}

[답변 작성 원칙]
- 마크다운 기호(**, ## 등) 없이 읽기 편한 단락과 번호/불릿으로 깔끔한 한국어 존댓말 답변을 작성하세요.
- 반드시 사용자의 일주, 용신/기신, 현재 대운 또는 신살 중 관련된 명리학적 근거를 1~2가지 구체적으로 언급해 "왜 그런지" 설명해 주세요.
- {ym['year']}년 기준 유리한 시기(상반기/하반기 또는 월)와 실천 가능한 조언을 포함해 4~6문장 분량으로 정성스럽게 답변해 주세요.
"""

    if api_key:
        try:
            answer = await _call_gemini_text(prompt, api_key, model, max_tokens=1024)
            if answer:
                return {"answer": answer, "ai_source": "gemini", "ai_notice": ""}
        except Exception as exc:
            print(f"[Gemini Ask API Error] {exc}")

    ys = saju["yongsin"]
    cur_de = saju["daeun"]["current_cycle"]
    fallback_answer = (
        f"현재 일시적으로 AI 연결이 혼잡하여 만세력 근거 중심으로 핵심 답변을 드립니다.\n\n"
        f"{saju['day_pillar_display']} 일주에 {cur_de['age_range']} {cur_de['ganji_display']} 대운을 지나고 계시며, "
        f"{ys['strength']} 명식에서 용신인 {ys['yongsin']['label']} 기운을 살리는 방향이 가장 유리합니다. "
        f"2027년 정미년(丁未年)은 따뜻한 정화(丁火)와 미토(未土)가 기반을 다져주는 해이므로, "
        f"질문하신 고민에 대해서는 상반기에 충분히 정보를 모으고 준비한 뒤 하반기(9~11월)에 결단을 내리는 전략을 추천드립니다. "
        f"잠시 후 다시 질문해 주시면 Gemini AI의 더욱 세밀한 맞춤 상담을 받아보실 수 있습니다."
    )
    return {
        "answer": fallback_answer,
        "ai_source": "fallback",
        "ai_notice": "AI 연결이 잠시 혼잡하여 만세력 기본 상담으로 응답했습니다.",
    }


@app.post("/api/saju/daily")
async def analyze_daily_fortune(req: SajuRequest) -> dict[str, Any]:
    try:
        saju = calculate_saju(
            birth_date_str=req.birth_date,
            calendar_type=req.calendar_type,
            birth_time=req.birth_time,
            time_unknown=req.time_unknown,
            gender=req.gender,
            is_leap_month=req.is_leap_month,
            user_name=req.user_name,
            target_year=req.target_year,
        )
        iljin = calculate_daily_iljin(saju)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"오늘의 일진 계산 중 오류가 발생했습니다: {exc}") from exc

    fallback_daily = {
        "headline": f"{iljin['iljin_display']} · {iljin['stem_tengod']} 기운이 여는 차분한 하루",
        "summary": (
            f"오늘은 {iljin['iljin_display']}({iljin['stem_tengod']}·{iljin['branch_tengod']})의 흐름이 "
            f"{saju['day_pillar_display']} 일주와 만나는 날입니다. 무리하게 서두르기보다 핵심 일 한두 가지에 집중하면 "
            f"예상보다 매끄럽게 풀리며 기분 좋은 소식이 따릅니다."
        ),
        "money_work": "미뤄 둔 업무나 정산·일정 정리를 오전 중에 마무리하면 실수가 줄고 효율이 크게 올라갑니다.",
        "love_people": "먼저 따뜻한 안부나 감사를 건네면 관계가 부드러워지고 뜻밖의 호의를 얻기 좋습니다.",
        "caution": "감정이 앞서 즉흥적으로 결정을 내리거나 불필요한 지출을 하지 않도록 한 번만 더 확인하세요.",
    }

    api_key, model = _get_env_config()
    ai_source = "gemini"
    daily_ai = fallback_daily

    if api_key:
        prompt = f"""당신은 한국 명리학 AI 상담가 '청운(靑雲)'입니다.
아래 사주 명식과 **오늘({iljin['date_str']} {iljin['weekday']}요일)의 일진**을 대조해 오늘의 운세를 한국어 JSON으로 작성하세요.

- 내 사주: {saju['day_pillar_display']} 일주, 용신 {saju['yongsin']['yongsin']['label']}, 기신 {saju['yongsin']['gisin']['label']}
- 오늘의 일진: {iljin['iljin_display']} (천간 {iljin['stem_tengod']}, 지지 {iljin['branch_tengod']})
- 일진 작용: {', '.join(iljin['tags'])} (오늘 지수 {iljin['score']}점 · {iljin['grade']})

순수 JSON만 반환하세요:
{{
  "headline": "오늘 하루를 상징하는 한 줄 키워드 문구 (15~28자)",
  "summary": "오늘의 총운 풀이 (존댓말 2문장, 85~125자)",
  "money_work": "오늘의 재물·일·학업 운 (존댓말 1문장, 45~75자)",
  "love_people": "오늘의 애정·대인 운 (존댓말 1문장, 45~75자)",
  "caution": "오늘 조심할 점 (존댓말 1문장, 40~70자)"
}}
"""
        try:
            parsed = await _call_gemini_json(prompt, api_key, model, max_tokens=700)
            if isinstance(parsed, dict) and parsed.get("summary"):
                daily_ai = {
                    "headline": str(parsed.get("headline") or fallback_daily["headline"]).strip(),
                    "summary": str(parsed.get("summary") or fallback_daily["summary"]).strip(),
                    "money_work": str(parsed.get("money_work") or fallback_daily["money_work"]).strip(),
                    "love_people": str(parsed.get("love_people") or fallback_daily["love_people"]).strip(),
                    "caution": str(parsed.get("caution") or fallback_daily["caution"]).strip(),
                }
        except Exception as exc:
            ai_source = "fallback"
            print(f"[Gemini Daily API Error] {exc}")
    else:
        ai_source = "fallback"

    return {
        "iljin": iljin,
        "daily": daily_ai,
        "ai_source": ai_source,
    }


@app.post("/api/saju/compatibility")
async def analyze_compatibility(req: CompatibilityRequest) -> dict[str, Any]:
    try:
        saju_a = calculate_saju(
            birth_date_str=req.person_a.birth_date,
            calendar_type=req.person_a.calendar_type,
            birth_time=req.person_a.birth_time,
            time_unknown=req.person_a.time_unknown,
            gender=req.person_a.gender,
            is_leap_month=req.person_a.is_leap_month,
            user_name=req.person_a.user_name,
            target_year=req.person_a.target_year,
        )
        saju_b = calculate_saju(
            birth_date_str=req.person_b.birth_date,
            calendar_type=req.person_b.calendar_type,
            birth_time=req.person_b.birth_time,
            time_unknown=req.person_b.time_unknown,
            gender=req.person_b.gender,
            is_leap_month=req.person_b.is_leap_month,
            user_name=req.person_b.user_name,
            target_year=req.person_a.target_year,
        )
        compat = calculate_compatibility(saju_a, saju_b, req.relation_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"궁합 계산 중 오류가 발생했습니다: {exc}") from exc

    name_a = saju_a["input"]["user_name"] or "나"
    name_b = saju_b["input"]["user_name"] or "상대방"
    ym = saju_a["target_year_meta"]

    fallback_compat = {
        "one_line": f"서로의 부족한 오행을 따뜻하게 채워 주며 함께 빛나는 {req.relation_type} 인연",
        "summary": (
            f"{name_a}님({saju_a['day_pillar_display']} 일주)과 {name_b}님({saju_b['day_pillar_display']} 일주)은 "
            f"{', '.join(compat['tags'])}의 기운이 어우러진 {compat['grade']}({compat['score']}점)입니다. "
            f"서로 다른 강점이 자연스럽게 맞물려 함께할수록 안정감과 추진력이 커지는 관계입니다."
        ),
        "strength": "대화가 잘 통하고 서로의 빈틈을 자연스럽게 보완해 주어, 중요한 결정을 함께 내릴 때 시너지가 크게 납니다.",
        "caution": "표현 방식과 속도의 차이가 생길 때 서운함을 쌓아 두지 말고, 솔직하고 부드럽게 조율하는 습관이 중요합니다.",
        "advice": "서로의 다름을 고치려 하기보다 강점으로 인정하고, 정기적으로 마음을 나누는 시간을 가지면 오래도록 단단한 인연이 됩니다.",
        "year_flow": f"{ym['full_label']}에는 두 사람이 공통의 목표나 즐거운 추억을 함께 만들수록 신뢰가 한층 깊어지는 좋은 흐름입니다.",
    }

    api_key, model = _get_env_config()
    ai_source = "gemini"
    compat_ai = fallback_compat

    if api_key:
        prompt = f"""당신은 한국 명리학 궁합 전문 AI 상담가 '청운(靑雲)'입니다.
아래 두 사람의 만세력 명식과 궁합 계산 결과를 바탕으로 **{req.relation_type}** 사주 궁합을 한국어 JSON으로 깊이 있게 풀이해 주세요.

[첫 번째 사람: {name_a}]
- {saju_a['input']['meta_summary']} | 일주: {saju_a['day_pillar_display']} | 용신: {saju_a['yongsin']['yongsin']['label']} | 오행: {saju_a['elements']['percentages']}

[두 번째 사람: {name_b}]
- {saju_b['input']['meta_summary']} | 일주: {saju_b['day_pillar_display']} | 용신: {saju_b['yongsin']['yongsin']['label']} | 오행: {saju_b['elements']['percentages']}

[만세력 궁합 분석]
- 관계 유형: {req.relation_type}
- 궁합 지수: {compat['score']}점 ({compat['grade']})
- 핵심 인연 포인트: {', '.join(compat['tags'])}
- 기준 연도: {ym['full_label']}

순수 JSON만 반환하세요:
{{
  "one_line": "두 사람의 궁합을 상징하는 감성적인 한 줄 문구 (큰따옴표 없이 20~38자)",
  "summary": "두 사람의 사주 궁합 총평 (존댓말 2~3문장, 110~160자)",
  "strength": "서로에게 가장 큰 시너지와 끌리는 강점 (존댓말 2문장, 80~120자)",
  "caution": "갈등이 생길 수 있는 포인트와 주의할 점 (존댓말 1~2문장, 75~115자)",
  "advice": "관계가 더욱 깊어지는 현실 조언 (존댓말 1~2문장, 75~115자)",
  "year_flow": "{ym['full_label']} 기준 두 사람의 관계 운세 흐름 (존댓말 1~2문장, 75~115자)"
}}
"""
        try:
            parsed = await _call_gemini_json(prompt, api_key, model, max_tokens=1200)
            if isinstance(parsed, dict) and parsed.get("summary"):
                compat_ai = {
                    "one_line": str(parsed.get("one_line") or fallback_compat["one_line"]).strip().strip('“”"\''),
                    "summary": str(parsed.get("summary") or fallback_compat["summary"]).strip(),
                    "strength": str(parsed.get("strength") or fallback_compat["strength"]).strip(),
                    "caution": str(parsed.get("caution") or fallback_compat["caution"]).strip(),
                    "advice": str(parsed.get("advice") or fallback_compat["advice"]).strip(),
                    "year_flow": str(parsed.get("year_flow") or fallback_compat["year_flow"]).strip(),
                }
        except Exception as exc:
            ai_source = "fallback"
            print(f"[Gemini Compatibility API Error] {exc}")
    else:
        ai_source = "fallback"

    return {
        "person_a": {"name": name_a, "day_pillar": saju_a["day_pillar_display"], "yongsin": saju_a["yongsin"]["yongsin"]["label"], "meta": saju_a["input"]["meta_summary"]},
        "person_b": {"name": name_b, "day_pillar": saju_b["day_pillar_display"], "yongsin": saju_b["yongsin"]["yongsin"]["label"], "meta": saju_b["input"]["meta_summary"]},
        "compat": compat,
        "ai": compat_ai,
        "ai_source": ai_source,
    }


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("server:app", host=host, port=port, reload=False)

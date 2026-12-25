"""만세력(萬歲曆) 기반 사주팔자 8글자, 십성, 오행 비율 계산 모듈."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

from korean_lunar_calendar import KoreanLunarCalendar

# 천간 (Heavenly Stems)
STEMS = [
    {"ko": "갑", "hanja": "甲", "element": "wood", "element_ko": "목", "element_hanja": "木", "yinyang": 0},
    {"ko": "을", "hanja": "乙", "element": "wood", "element_ko": "목", "element_hanja": "木", "yinyang": 1},
    {"ko": "병", "hanja": "丙", "element": "fire", "element_ko": "화", "element_hanja": "火", "yinyang": 0},
    {"ko": "정", "hanja": "丁", "element": "fire", "element_ko": "화", "element_hanja": "火", "yinyang": 1},
    {"ko": "무", "hanja": "戊", "element": "earth", "element_ko": "토", "element_hanja": "土", "yinyang": 0},
    {"ko": "기", "hanja": "己", "element": "earth", "element_ko": "토", "element_hanja": "土", "yinyang": 1},
    {"ko": "경", "hanja": "庚", "element": "metal", "element_ko": "금", "element_hanja": "金", "yinyang": 0},
    {"ko": "신", "hanja": "辛", "element": "metal", "element_ko": "금", "element_hanja": "金", "yinyang": 1},
    {"ko": "임", "hanja": "壬", "element": "water", "element_ko": "수", "element_hanja": "水", "yinyang": 0},
    {"ko": "계", "hanja": "癸", "element": "water", "element_ko": "수", "element_hanja": "水", "yinyang": 1},
]

# 지지 (Earthly Branches) - main_stem은 지장간 정기(본기) 기준
BRANCHES = [
    {"ko": "자", "hanja": "子", "element": "water", "element_ko": "수", "element_hanja": "水", "main_stem": 9, "animal": "쥐"},
    {"ko": "축", "hanja": "丑", "element": "earth", "element_ko": "토", "element_hanja": "土", "main_stem": 5, "animal": "소"},
    {"ko": "인", "hanja": "寅", "element": "wood", "element_ko": "목", "element_hanja": "木", "main_stem": 0, "animal": "호랑이"},
    {"ko": "묘", "hanja": "卯", "element": "wood", "element_ko": "목", "element_hanja": "木", "main_stem": 1, "animal": "토끼"},
    {"ko": "진", "hanja": "辰", "element": "earth", "element_ko": "토", "element_hanja": "土", "main_stem": 4, "animal": "용"},
    {"ko": "사", "hanja": "巳", "element": "fire", "element_ko": "화", "element_hanja": "火", "main_stem": 2, "animal": "뱀"},
    {"ko": "오", "hanja": "午", "element": "fire", "element_ko": "화", "element_hanja": "火", "main_stem": 3, "animal": "말"},
    {"ko": "미", "hanja": "未", "element": "earth", "element_ko": "토", "element_hanja": "土", "main_stem": 5, "animal": "양"},
    {"ko": "신", "hanja": "申", "element": "metal", "element_ko": "금", "element_hanja": "金", "main_stem": 6, "animal": "원숭이"},
    {"ko": "유", "hanja": "酉", "element": "metal", "element_ko": "금", "element_hanja": "金", "main_stem": 7, "animal": "닭"},
    {"ko": "술", "hanja": "戌", "element": "earth", "element_ko": "토", "element_hanja": "土", "main_stem": 4, "animal": "개"},
    {"ko": "해", "hanja": "亥", "element": "water", "element_ko": "수", "element_hanja": "水", "main_stem": 8, "animal": "돼지"},
]

ELEMENT_ORDER = ["wood", "fire", "earth", "metal", "water"]
ELEMENT_INDEX = {e: i for i, e in enumerate(ELEMENT_ORDER)}
ELEMENT_META = {
    "wood": {"ko": "목", "hanja": "木", "label": "목(木)"},
    "fire": {"ko": "화", "hanja": "火", "label": "화(火)"},
    "earth": {"ko": "토", "hanja": "土", "label": "토(土)"},
    "metal": {"ko": "금", "hanja": "金", "label": "금(金)"},
    "water": {"ko": "수", "hanja": "水", "label": "수(水)"},
}

# 12시진 매핑 (KST 기준 대표 시각)
BIRTH_TIME_MAP: dict[str, tuple[int, int, int]] = {
    "자시": (0, 0, 30),
    "축시": (1, 2, 30),
    "인시": (2, 4, 30),
    "묘시": (3, 6, 30),
    "진시": (4, 8, 30),
    "사시": (5, 10, 30),
    "오시": (6, 12, 30),
    "미시": (7, 14, 30),
    "신시": (8, 16, 30),
    "유시": (9, 18, 30),
    "술시": (10, 20, 30),
    "해시": (11, 22, 30),
}

# 일간별 감성 별칭 접두어
STEM_IMAGE_MAP = {
    "갑": "푸른 숲의 큰나무",
    "을": "유연한 봄의 새싹",
    "병": "찬란한 하늘의 태양",
    "정": "따뜻한 밤의 등불",
    "무": "든든한 대지의 큰산",
    "기": "풍요로운 비옥한 들판",
    "경": "단단한 빛의 강철",
    "신": "맑게 빛나는 보석",
    "임": "깊은 바다의 물결",
    "계": "촉촉한 새벽의 이슬",
}


def _datetime_to_jd(dt_utc: datetime) -> float:
    """UTC datetime을 율리우스 일(Julian Day)로 변환."""
    year = dt_utc.year
    month = dt_utc.month
    day = dt_utc.day + (
        dt_utc.hour + (dt_utc.minute + dt_utc.second / 60.0) / 60.0
    ) / 24.0
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + (a // 4)
    return (
        math.floor(365.25 * (year + 4716))
        + math.floor(30.6001 * (month + 1))
        + day
        + b
        - 1524.5
    )


def _solar_longitude_deg(jd: float) -> float:
    """Jean Meeus 알고리즘으로 태양의 시황경(apparent ecliptic longitude, 0~360도) 계산."""
    t = (jd - 2451545.0) / 36525.0
    # 기하학적 평균 황경 (deg)
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    # 태양 평균 근점이각 (deg)
    m = (357.52911 + t * (35999.05029 - 0.0001537 * t)) % 360.0
    m_rad = math.radians(m)
    # 중심차 (Equation of center)
    c = (
        (1.914602 - t * (0.004817 + 0.000014 * t)) * math.sin(m_rad)
        + (0.019993 - 0.000101 * t) * math.sin(2 * m_rad)
        + 0.000289 * math.sin(3 * m_rad)
    )
    true_long = l0 + c
    # 장동 및 광행차 보정
    omega = math.radians(125.04 - 1934.136 * t)
    apparent_long = true_long - 0.00569 - 0.00478 * math.sin(omega)
    return apparent_long % 360.0


def _find_solar_term_jd(year: int, target_deg: float, approx_month: int, approx_day: int) -> float:
    """주어진 연도와 목표 태양 황경(절기)의 정확한 율리우스 일(UTC)을 뉴턴법으로 탐색."""
    jd = _datetime_to_jd(datetime(year, approx_month, approx_day, 0, 0, 0))
    for _ in range(12):
        lon = _solar_longitude_deg(jd)
        diff = (target_deg - lon + 180.0) % 360.0 - 180.0
        if abs(diff) < 1e-6:
            break
        # 태양은 하루 약 0.9856도 이동
        jd += diff / 0.98564736
    return jd


def _calc_ten_god(day_stem_idx: int, target_stem_idx: int) -> str:
    """일간(day_stem_idx) 기준으로 대상 천간(target_stem_idx)의 십성(十星) 계산."""
    day_stem = STEMS[day_stem_idx]
    target_stem = STEMS[target_stem_idx]

    day_el = ELEMENT_INDEX[day_stem["element"]]
    target_el = ELEMENT_INDEX[target_stem["element"]]
    same_polarity = day_stem["yinyang"] == target_stem["yinyang"]

    diff = (target_el - day_el) % 5
    if diff == 0:
        return "비견" if same_polarity else "겁재"
    if diff == 1:
        return "식신" if same_polarity else "상관"
    if diff == 2:
        return "편재" if same_polarity else "정재"
    if diff == 3:
        return "편관" if same_polarity else "정관"
    return "편인" if same_polarity else "정인"


def _compute_element_percentages(counts: dict[str, int]) -> dict[str, int]:
    """오행 카운트를 합계 100% 정수 비율로 변환 (최대 잔여법)."""
    total = sum(counts.values())
    if total == 0:
        return {e: 0 for e in ELEMENT_ORDER}

    raw = {e: (counts[e] * 100.0) / total for e in ELEMENT_ORDER}
    floored = {e: int(math.floor(raw[e])) for e in ELEMENT_ORDER}
    remainder = 100 - sum(floored.values())

    # 소수점 잔여가 큰 순서대로 1씩 배분
    order = sorted(ELEMENT_ORDER, key=lambda e: (raw[e] - floored[e], counts[e]), reverse=True)
    for i in range(remainder):
        floored[order[i]] += 1
    return floored


def _build_balance_badge(percentages: dict[str, int]) -> str:
    """오행 비율 분포에 따른 한국어 요약 배지 생성."""
    sorted_els = sorted(ELEMENT_ORDER, key=lambda e: percentages[e], reverse=True)
    top1, top2 = sorted_els[0], sorted_els[1]
    if percentages[top1] <= 25 and all(percentages[e] >= 12 for e in ELEMENT_ORDER):
        return "오행 균형 조화형"
    if percentages[top1] >= 38 and percentages[top1] - percentages[top2] >= 13:
        return f"{ELEMENT_META[top1]['label']} 중심 발달형"
    return f"{ELEMENT_META[top1]['label']} · {ELEMENT_META[top2]['label']} 발달형"


def _format_pillar_cell(stem_idx: int, branch_idx: int, day_stem_idx: int, is_day_pillar: bool = False) -> dict[str, Any]:
    stem = STEMS[stem_idx]
    branch = BRANCHES[branch_idx]
    stem_tengod = "일간(나)" if is_day_pillar else _calc_ten_god(day_stem_idx, stem_idx)
    branch_tengod = _calc_ten_god(day_stem_idx, branch["main_stem"])
    return {
        "known": True,
        "stem": {
            "ko": stem["ko"],
            "hanja": stem["hanja"],
            "display": f"{stem['ko']}({stem['hanja']})",
            "element": stem["element"],
            "element_ko": stem["element_ko"],
            "tengod": stem_tengod,
            "badge": f"{stem['element_ko']} · {stem_tengod}",
        },
        "branch": {
            "ko": branch["ko"],
            "hanja": branch["hanja"],
            "display": f"{branch['ko']}({branch['hanja']})",
            "element": branch["element"],
            "element_ko": branch["element_ko"],
            "tengod": branch_tengod,
            "badge": f"{branch['element_ko']} · {branch_tengod}",
        },
        "ganji_ko": f"{stem['ko']}{branch['ko']}",
        "ganji_hanja": f"{stem['hanja']}{branch['hanja']}",
        "ganji_display": f"{stem['ko']}{branch['ko']}({stem['hanja']}{branch['hanja']})",
    }


def _convert_to_solar_date(birth_date_str: str, calendar_type: str, is_leap_month: bool = False) -> tuple[date, str]:
    """양력/음력 생년월일을 양력 date 객체로 변환하고 표시용 메타 문자열 반환."""
    parts = birth_date_str.strip().split("-")
    if len(parts) != 3:
        raise ValueError("생년월일 형식이 올바르지 않습니다. (YYYY-MM-DD)")
    y, m, d = int(parts[0]), int(parts[1]), int(parts[2])

    if calendar_type == "음력":
        cal = KoreanLunarCalendar()
        used_leap = is_leap_month
        valid = cal.setLunarDate(y, m, d, is_leap_month)
        if not valid and is_leap_month:
            used_leap = False
            valid = cal.setLunarDate(y, m, d, False)
        if not valid:
            raise ValueError("입력하신 음력 날짜는 존재하지 않습니다. 날짜를 다시 확인해 주세요.")
        solar_date = date(cal.solarYear, cal.solarMonth, cal.solarDay)
        leap_tag = "(윤달)" if used_leap else ""
        input_label = f"음력{leap_tag} {y:04d}.{m:02d}.{d:02d}"
        return solar_date, input_label

    solar_date = date(y, m, d)
    input_label = f"양력 {y:04d}.{m:02d}.{d:02d}"
    return solar_date, input_label


# 신살(神殺) 조회 테이블
CHEONEUL_MAP = {
    0: {1, 7}, 4: {1, 7}, 6: {1, 7},  # 갑·무·경 -> 축·미
    1: {0, 8}, 5: {0, 8},              # 을·기 -> 자·신
    2: {11, 9}, 3: {11, 9},            # 병·정 -> 해·유
    7: {2, 6},                         # 신 -> 인·오
    8: {5, 3}, 9: {5, 3},              # 임·계 -> 사·묘
}

MUNCHANG_MAP = {
    0: 5, 1: 6, 2: 8, 3: 9, 4: 8, 5: 9, 6: 11, 7: 0, 8: 2, 9: 3,
}

# 삼합(三合) 기준 도화·역마·화개
SAMHAP_SHINSAL = {
    # 인(2)·오(6)·술(10)
    2: {"dohwa": 3, "yeokma": 8, "hwagae": 10},
    6: {"dohwa": 3, "yeokma": 8, "hwagae": 10},
    10: {"dohwa": 3, "yeokma": 8, "hwagae": 10},
    # 사(5)·유(9)·축(1)
    5: {"dohwa": 6, "yeokma": 11, "hwagae": 1},
    9: {"dohwa": 6, "yeokma": 11, "hwagae": 1},
    1: {"dohwa": 6, "yeokma": 11, "hwagae": 1},
    # 신(8)·자(0)·진(4)
    8: {"dohwa": 9, "yeokma": 2, "hwagae": 4},
    0: {"dohwa": 9, "yeokma": 2, "hwagae": 4},
    4: {"dohwa": 9, "yeokma": 2, "hwagae": 4},
    # 해(11)·묘(3)·미(7)
    11: {"dohwa": 0, "yeokma": 5, "hwagae": 7},
    3: {"dohwa": 0, "yeokma": 5, "hwagae": 7},
    7: {"dohwa": 0, "yeokma": 5, "hwagae": 7},
}

GOEGANG_PAIRS = {(6, 4), (6, 10), (8, 4), (8, 10)}  # 경진·경술·임진·임술


def _calculate_yongsin(day_stem_idx: int, month_branch_idx: int, counts: dict[str, int]) -> dict[str, Any]:
    """일간 강약(신강/신약/중화)을 판별해 용신(用神)·희신(喜神)·기신(忌神) 산출."""
    day_el = STEMS[day_stem_idx]["element"]
    day_el_idx = ELEMENT_INDEX[day_el]
    resource_el = ELEMENT_ORDER[(day_el_idx - 1) % 5]  # 인성 (나를 생하는 오행)
    output_el = ELEMENT_ORDER[(day_el_idx + 1) % 5]    # 식상 (내가 생하는 오행)
    wealth_el = ELEMENT_ORDER[(day_el_idx + 2) % 5]    # 재성 (내가 극하는 오행)
    power_el = ELEMENT_ORDER[(day_el_idx + 3) % 5]     # 관성 (나를 극하는 오행)

    month_el = BRANCHES[month_branch_idx]["element"]
    support_score = counts[day_el] + counts[resource_el] + (1.5 if month_el in {day_el, resource_el} else 0.0)
    drain_score = counts[output_el] + counts[wealth_el] + counts[power_el]

    if support_score >= drain_score + 1.5:
        strength = "신강(身强)"
        # 신강이면 설기(식상) 또는 극(재성/관성) 중 부족한 기운을 용신으로
        candidates = [output_el, wealth_el, power_el]
        yongsin = min(candidates, key=lambda e: counts[e])
        heesin = ELEMENT_ORDER[(ELEMENT_INDEX[yongsin] - 1) % 5] if yongsin != output_el else wealth_el
        gisin = max([day_el, resource_el], key=lambda e: counts[e])
        reason = (
            f"일간 {ELEMENT_META[day_el]['label']}과 이를 돕는 기운이 강한 신강 사주입니다. "
            f"에너지를 바깥으로 펼치고 결실로 이어주는 {ELEMENT_META[yongsin]['label']} 기운(용신)을 채우면 운의 흐름이 크게 트입니다."
        )
    elif drain_score >= support_score + 1.5:
        strength = "신약(身弱)"
        # 신약이면 인성 또는 비겁 중 부족한 기운을 용신으로
        yongsin = resource_el if counts[resource_el] <= counts[day_el] else day_el
        heesin = day_el if yongsin == resource_el else resource_el
        gisin = max([output_el, wealth_el, power_el], key=lambda e: counts[e])
        reason = (
            f"일간 {ELEMENT_META[day_el]['label']}의 에너지를 소모하는 기운이 많은 신약 사주입니다. "
            f"나의 뿌리와 체력을 채워주는 {ELEMENT_META[yongsin]['label']} 기운(용신)을 가까이하면 안정감과 귀인운이 커집니다."
        )
    else:
        strength = "중화(中和)"
        # 중화면 가장 부족한 오행을 조후·균형 용신으로
        yongsin = min(ELEMENT_ORDER, key=lambda e: counts[e])
        heesin = ELEMENT_ORDER[(ELEMENT_INDEX[yongsin] - 1) % 5]
        gisin = max(ELEMENT_ORDER, key=lambda e: counts[e])
        reason = (
            f"일간의 강약이 비교적 고른 중화 사주입니다. "
            f"사주에서 가장 비어 있는 {ELEMENT_META[yongsin]['label']} 기운(용신)을 보완하면 오행이 원활히 순환하며 큰 복을 부릅니다."
        )

    return {
        "strength": strength,
        "yongsin": {"key": yongsin, "label": ELEMENT_META[yongsin]["label"]},
        "heesin": {"key": heesin, "label": ELEMENT_META[heesin]["label"]},
        "gisin": {"key": gisin, "label": ELEMENT_META[gisin]["label"]},
        "reason": reason,
    }


def _calculate_shinsal(
    year_branch_idx: int,
    day_stem_idx: int,
    day_branch_idx: int,
    all_branch_indices: list[int],
) -> list[dict[str, str]]:
    """사주 내 주요 신살(천을귀인·문창귀인·도화·역마·화개·괴강) 판별."""
    branch_set = set(all_branch_indices)
    found: list[dict[str, str]] = []

    if branch_set & CHEONEUL_MAP.get(day_stem_idx, set()):
        found.append({
            "name": "천을귀인",
            "hanja": "天乙貴人",
            "category": "귀인",
            "description": "어려운 순간에 뜻밖의 귀인과 좋은 인연의 도움을 받아 위기를 기회로 바꾸는 최고의 길신입니다.",
        })

    if MUNCHANG_MAP.get(day_stem_idx) in branch_set:
        found.append({
            "name": "문창귀인",
            "hanja": "文昌貴人",
            "category": "학업·시험",
            "description": "총명함과 문장력, 학습 집중력이 뛰어나 자격증·입시·임용·승진 등 시험운에 매우 유리한 기운입니다.",
        })

    ref_bases = [SAMHAP_SHINSAL[year_branch_idx], SAMHAP_SHINSAL[day_branch_idx]]
    if any(b["dohwa"] in branch_set for b in ref_bases):
        found.append({
            "name": "도화살",
            "hanja": "桃花殺",
            "category": "매력·인기",
            "description": "사람들의 시선을 끄는 자연스러운 매력과 예술적 감각이 돋보여 대인관계와 퍼스널 브랜딩에 강점이 있습니다.",
        })

    if any(b["yeokma"] in branch_set for b in ref_bases):
        found.append({
            "name": "역마살",
            "hanja": "驛馬殺",
            "category": "이동·확장",
            "description": "변화와 이동 속에서 기회가 열리는 활동적인 기운으로, 이직·해외·출장·새로운 분야 도전에 유리합니다.",
        })

    if any(b["hwagae"] in branch_set for b in ref_bases):
        found.append({
            "name": "화개살",
            "hanja": "華蓋殺",
            "category": "깊이·예술",
            "description": "깊은 사색과 전문성, 섬세한 미적 감각을 지녀 연구·기획·창작·전문직 분야에서 두각을 나타냅니다.",
        })

    if (day_stem_idx, day_branch_idx) in GOEGANG_PAIRS:
        found.append({
            "name": "괴강살",
            "hanja": "魁罡殺",
            "category": "리더십",
            "description": "총명하고 결단력이 뚜렷하며 강한 추진력으로 큰 목표를 돌파하는 리더형 기질입니다.",
        })

    if not found:
        found.append({
            "name": "평온중화",
            "hanja": "平穩中和",
            "category": "균형",
            "description": "특정 살에 치우치지 않고 차분하고 안정적인 기운을 지녀 꾸준한 노력으로 신뢰와 성취를 쌓는 명식입니다.",
        })

    return found


def _calculate_daeun(
    jd: float,
    sun_lon: float,
    birth_year: int,
    year_stem_idx: int,
    month_stem_idx: int,
    month_branch_idx: int,
    day_stem_idx: int,
    gender: str,
    target_year: int = 2027,
) -> dict[str, Any]:
    """10년 주기 대운(大運) 순행/역행 및 대운수 계산."""
    is_yang_year = STEMS[year_stem_idx]["yinyang"] == 0
    is_male = gender == "남성"
    forward = (is_yang_year and is_male) or (not is_yang_year and not is_male)
    step = 1 if forward else -1

    # 가장 가까운 절기(태양황경 315 + 30*k 도)까지의 거리(일수)로 대운수 계산
    offset_in_term = (sun_lon - 315.0) % 30.0
    deg_to_jeolgi = (30.0 - offset_in_term) if forward else offset_in_term
    days_to_jeolgi = deg_to_jeolgi / 0.98564736
    start_age = max(1, min(10, int(round(days_to_jeolgi / 3.0))))

    current_korean_age = target_year - birth_year + 1
    cycles: list[dict[str, Any]] = []

    for i in range(1, 9):
        s_idx = (month_stem_idx + step * i) % 10
        b_idx = (month_branch_idx + step * i) % 12
        age_start = start_age + (i - 1) * 10
        age_end = age_start + 9
        stem = STEMS[s_idx]
        branch = BRANCHES[b_idx]
        is_current = age_start <= current_korean_age <= age_end
        cycles.append({
            "index": i,
            "age_start": age_start,
            "age_end": age_end,
            "age_range": f"{age_start}~{age_end}세",
            "ganji_display": f"{stem['ko']}{branch['ko']}({stem['hanja']}{branch['hanja']})",
            "stem_element": stem["element"],
            "branch_element": branch["element"],
            "stem_tengod": _calc_ten_god(day_stem_idx, s_idx),
            "branch_tengod": _calc_ten_god(day_stem_idx, branch["main_stem"]),
            "is_current": is_current,
        })

    current_cycle = next((c for c in cycles if c["is_current"]), cycles[0])
    return {
        "direction": "순행(順行)" if forward else "역행(逆行)",
        "start_age": start_age,
        "target_year": target_year,
        "current_korean_age": current_korean_age,
        "current_cycle": current_cycle,
        "cycles": cycles,
    }


# 한글 초성 -> 발음오행(훈민정음 음령오행) 매핑
CHOSUNG_LIST = [
    "ㄱ", "ㄲ", "ㄴ", "ㄷ", "ㄸ", "ㄹ", "ㅁ", "ㅂ", "ㅃ", "ㅅ",
    "ㅆ", "ㅇ", "ㅈ", "ㅉ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ",
]

CHOSUNG_ELEMENT = {
    "ㄱ": "wood", "ㄲ": "wood", "ㅋ": "wood",
    "ㄴ": "fire", "ㄷ": "fire", "ㄸ": "fire", "ㄹ": "fire", "ㅌ": "fire",
    "ㅇ": "earth", "ㅎ": "earth",
    "ㅅ": "metal", "ㅆ": "metal", "ㅈ": "metal", "ㅉ": "metal", "ㅊ": "metal",
    "ㅁ": "water", "ㅂ": "water", "ㅃ": "water", "ㅍ": "water",
}


def analyze_name_saju(user_name: str, yongsin: dict[str, Any]) -> dict[str, Any] | None:
    """한글 이름의 초성 발음오행(음령오행)을 분석하고 사주 용신·희신과의 조화도를 계산."""
    cleaned = "".join(ch for ch in (user_name or "").strip() if not ch.isspace())
    if not cleaned:
        return None

    chars_info: list[dict[str, str]] = []
    el_counts = {e: 0 for e in ELEMENT_ORDER}
    for ch in cleaned[:6]:
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            chosung = CHOSUNG_LIST[(code - 0xAC00) // 588]
            el = CHOSUNG_ELEMENT[chosung]
            el_counts[el] += 1
            chars_info.append({
                "char": ch,
                "chosung": chosung,
                "element": el,
                "element_label": ELEMENT_META[el]["label"],
            })
        else:
            chars_info.append({
                "char": ch,
                "chosung": "-",
                "element": "none",
                "element_label": "기타",
            })

    yong_key = yongsin["yongsin"]["key"]
    hee_key = yongsin["heesin"]["key"]
    gi_key = yongsin["gisin"]["key"]

    # 용신/희신 보완 및 상생 흐름 점수 계산
    score = 74
    has_yong = el_counts[yong_key] > 0
    has_hee = el_counts[hee_key] > 0
    has_gi = el_counts[gi_key] > 0

    if has_yong:
        score += 14
    if has_hee:
        score += 8
    if has_gi and not has_yong:
        score -= 6

    # 인접 글자 상생(목->화->토->금->수->목) 가산점
    sangsaeng_count = 0
    valid_els = [c["element"] for c in chars_info if c["element"] != "none"]
    for i in range(len(valid_els) - 1):
        e1 = ELEMENT_INDEX[valid_els[i]]
        e2 = ELEMENT_INDEX[valid_els[i + 1]]
        if (e1 + 1) % 5 == e2 or (e2 + 1) % 5 == e1:
            sangsaeng_count += 1
            score += 4

    score = max(62, min(98, score))

    if has_yong and has_hee:
        harmony_label = "용신·희신 완벽 조화"
    elif has_yong:
        harmony_label = "용신 보완 길명(吉名)"
    elif has_hee:
        harmony_label = "희신 조화 안정형"
    elif sangsaeng_count > 0:
        harmony_label = "발음 상생 부드러운 기운"
    else:
        harmony_label = "개성 뚜렷한 자립형"

    flow_text = " → ".join(f"{c['char']}({c['element_label']})" for c in chars_info)
    return {
        "name": cleaned,
        "chars": chars_info,
        "flow_text": flow_text,
        "counts": el_counts,
        "has_yongsin": has_yong,
        "has_heesin": has_hee,
        "harmony_score": score,
        "harmony_label": harmony_label,
    }


def get_year_fortune_meta(target_year: int) -> dict[str, Any]:
    """임의의 운세 기준 연도(예: 2026~2035)의 60갑자, 오행, 1~12월 월별 간지를 자동 계산."""
    y = max(1950, min(2100, int(target_year)))
    stem_idx = (y - 4) % 10
    branch_idx = (y - 4) % 12
    stem = STEMS[stem_idx]
    branch = BRANCHES[branch_idx]

    # 1월(축월)은 전년도의 12번째 사주월, 2~12월(인월~자월)은 해당 연도의 오호둔법 적용
    prev_stem_idx = (y - 5) % 10
    prev_in_stem = ((prev_stem_idx % 5) * 2 + 2) % 10
    m1_stem = STEMS[(prev_in_stem + 11) % 10]
    m1_branch = BRANCHES[1]  # 축(丑)

    months_ganji: list[tuple[int, str]] = [
        (1, f"{m1_stem['ko']}{m1_branch['ko']}({m1_stem['hanja']}{m1_branch['hanja']})")
    ]
    in_stem = ((stem_idx % 5) * 2 + 2) % 10
    for k in range(11):
        ms = STEMS[(in_stem + k) % 10]
        mb = BRANCHES[(2 + k) % 12]
        months_ganji.append((k + 2, f"{ms['ko']}{mb['ko']}({ms['hanja']}{mb['hanja']})"))

    ganji_ko = f"{stem['ko']}{branch['ko']}"
    ganji_hanja = f"{stem['hanja']}{branch['hanja']}"
    year_label = f"{ganji_ko}년({ganji_hanja}年)"
    elements_desc = (
        f"천간 {stem['ko']}{stem['element_ko']}({stem['hanja']}{stem['element_hanja']})와 "
        f"지지 {branch['ko']}{branch['element_ko']}({branch['hanja']}{branch['element_hanja']})"
    )

    return {
        "year": y,
        "ganji_ko": ganji_ko,
        "ganji_hanja": ganji_hanja,
        "year_label": year_label,
        "full_label": f"{y}년 {year_label}",
        "stem_element": stem["element"],
        "branch_element": branch["element"],
        "elements_desc": elements_desc,
        "months_ganji": months_ganji,
    }


TENGOD_GROUP_MAP = {
    "비견": "비겁", "겁재": "비겁",
    "식신": "식상", "상관": "식상",
    "편재": "재성", "정재": "재성",
    "편관": "관성", "정관": "관성",
    "편인": "인성", "정인": "인성",
}

YONGSIN_INDUSTRIES = {
    "wood": ("교육 · 콘텐츠 · 패션 · 건축 · 바이오", ["브랜드/콘텐츠 기획자", "교육·강사·컨설턴트", "UX/공간·패션 디자이너", "바이오·친환경 연구원", "출판·에디터·PM"]),
    "fire": ("AI/IT · 미디어 · 광고 · 뷰티 · 엔터", ["AI·IT 서비스 기획자", "디지털 마케터·광고기획", "방송·영상 크리에이터", "뷰티·라이프스타일 디렉터", "프레젠테이션·영업 리더"]),
    "earth": ("플랫폼 · 부동산 · 유통 · 컨설팅 · HR", ["비즈니스 전략 컨설턴트", "부동산·자산관리 전문가", "플랫폼·운영 총괄(PM)", "HR·조직문화·인사담당", "유통·F&B 브랜드 대표"]),
    "metal": ("금융 · 법률 · 반도체/기술 · 회계 · 의료", ["금융·투자·회계 전문가", "법률·노무·세무 전문직", "반도체·엔지니어링 전문가", "보안·데이터 분석가", "의료·정밀기술 전문가"]),
    "water": ("데이터/SW · 무역 · 물류 · 심리상담 · 여행", ["소프트웨어·데이터 개발자", "글로벌 무역·유통 기획", "심리상담·코칭 전문가", "여행·호스피탈리티 기획", "전략 리서처·애널리스트"]),
}


def calculate_career_aptitude(
    pillars: dict[str, Any],
    yongsin: dict[str, Any],
    shinsal: list[dict[str, str]],
) -> dict[str, Any]:
    """십성 분포·용신 오행·신살을 종합해 적합한 직업 유형과 조직/전문직/사업 적합도를 계산."""
    group_counts = {"비겁": 0, "식상": 0, "재성": 0, "관성": 0, "인성": 0}
    for key in ["year", "month", "day", "hour"]:
        p = pillars[key]
        if not p["known"]:
            continue
        for part in [p["stem"], p["branch"]]:
            tg = part["tengod"]
            grp = TENGOD_GROUP_MAP.get(tg)
            if grp:
                group_counts[grp] += 1

    dominant_group = max(group_counts, key=lambda g: group_counts[g])
    shinsal_names = {s["name"] for s in shinsal}

    # 3대 커리어 트랙 점수 산출 -> 합계 100% 정규화
    org_raw = 30 + group_counts["관성"] * 14 + group_counts["인성"] * 6 + group_counts["재성"] * 4
    pro_raw = 30 + group_counts["인성"] * 13 + group_counts["식상"] * 9 + (10 if "문창귀인" in shinsal_names or "화개살" in shinsal_names else 0)
    biz_raw = 25 + group_counts["재성"] * 12 + group_counts["비겁"] * 11 + group_counts["식상"] * 7 + (8 if "역마살" in shinsal_names or "도화살" in shinsal_names else 0)

    total_raw = org_raw + pro_raw + biz_raw
    org_pct = int(round(org_raw * 100.0 / total_raw))
    pro_pct = int(round(pro_raw * 100.0 / total_raw))
    biz_pct = max(0, 100 - org_pct - pro_pct)

    yong_key = yongsin["yongsin"]["key"]
    industries_str, default_jobs = YONGSIN_INDUSTRIES[yong_key]

    type_titles = {
        "비겁": "주도형 프로젝트 리더 · 독립 전문가",
        "식상": "창의적 기획 · 콘텐츠 크리에이터형",
        "재성": "실속 비즈니스 · 자산/영업 전략가형",
        "관성": "신뢰 중심 조직 리더 · 매니지먼트형",
        "인성": "깊이 있는 연구 · 전문 자격/지식형",
    }

    return {
        "dominant_group": dominant_group,
        "group_counts": group_counts,
        "type_title": type_titles[dominant_group],
        "suitable_industries": industries_str,
        "default_jobs": default_jobs,
        "track_ratios": {
            "organization": org_pct,
            "specialist": pro_pct,
            "business": biz_pct,
        },
    }


def calculate_saju(
    birth_date_str: str,
    calendar_type: str = "양력",
    birth_time: str = "사시",
    time_unknown: bool = False,
    gender: str = "여성",
    is_leap_month: bool = False,
    user_name: str = "",
    target_year: int = 2027,
) -> dict[str, Any]:
    """만세력 기반으로 사주팔자 8글자, 십성, 오행 비율을 정확히 계산."""
    solar_date, input_date_label = _convert_to_solar_date(birth_date_str, calendar_type, is_leap_month)

    if time_unknown or not birth_time or birth_time not in BIRTH_TIME_MAP:
        time_unknown = True
        hour_branch_idx = None
        kst_hour, kst_minute = 12, 0
        time_label = "시간 모름"
    else:
        hour_branch_idx, kst_hour, kst_minute = BIRTH_TIME_MAP[birth_time]
        time_label = birth_time

    # KST -> UTC 변환 후 율리우스 일 및 태양 황경 계산
    dt_kst = datetime(solar_date.year, solar_date.month, solar_date.day, kst_hour, kst_minute, 0)
    dt_utc = dt_kst - timedelta(hours=9)
    jd = _datetime_to_jd(dt_utc)
    sun_lon = _solar_longitude_deg(jd)

    # 1. 년주(年柱): 입춘(태양황경 315도) 기준 연도 전환
    ipchun_jd = _find_solar_term_jd(solar_date.year, 315.0, 2, 4)
    saju_year = solar_date.year - 1 if jd < ipchun_jd else solar_date.year
    year_stem_idx = (saju_year - 4) % 10
    year_branch_idx = (saju_year - 4) % 12

    # 2. 월주(月柱): 12절기(입춘 315도부터 30도 간격) + 오호둔법
    saju_month_index = int(((sun_lon - 315.0) % 360.0) // 30.0)
    month_branch_idx = (2 + saju_month_index) % 12
    in_month_stem = ((year_stem_idx % 5) * 2 + 2) % 10
    month_stem_idx = (in_month_stem + saju_month_index) % 10

    # 3. 일주(日柱): 1900-01-01 = 갑술(甲戌, 60갑자 인덱스 10) 기준 연속 60갑자
    ref_date = date(1900, 1, 1)
    days_diff = (solar_date - ref_date).days
    day_ganji_idx = (10 + days_diff) % 60
    day_stem_idx = day_ganji_idx % 10
    day_branch_idx = day_ganji_idx % 12

    # 4. 시주(時柱): 오서둔법
    if not time_unknown and hour_branch_idx is not None:
        ja_hour_stem = ((day_stem_idx % 5) * 2) % 10
        hour_stem_idx = (ja_hour_stem + hour_branch_idx) % 10
        hour_pillar = _format_pillar_cell(hour_stem_idx, hour_branch_idx, day_stem_idx)
    else:
        hour_stem_idx = None
        hour_pillar = {
            "known": False,
            "stem": {"ko": "-", "hanja": "-", "display": "미상", "element": "none", "element_ko": "-", "tengod": "-", "badge": "시간 모름"},
            "branch": {"ko": "-", "hanja": "-", "display": "미상", "element": "none", "element_ko": "-", "tengod": "-", "badge": "시간 모름"},
            "ganji_ko": "미상",
            "ganji_hanja": "未詳",
            "ganji_display": "시간 모름",
        }

    year_pillar = _format_pillar_cell(year_stem_idx, year_branch_idx, day_stem_idx)
    month_pillar = _format_pillar_cell(month_stem_idx, month_branch_idx, day_stem_idx)
    day_pillar = _format_pillar_cell(day_stem_idx, day_branch_idx, day_stem_idx, is_day_pillar=True)

    # 5. 오행(五行) 카운트 및 비율 계산
    counts = {e: 0 for e in ELEMENT_ORDER}
    active_pillars = [year_pillar, month_pillar, day_pillar]
    if hour_pillar["known"]:
        active_pillars.append(hour_pillar)

    for p in active_pillars:
        counts[p["stem"]["element"]] += 1
        counts[p["branch"]["element"]] += 1

    percentages = _compute_element_percentages(counts)
    balance_badge = _build_balance_badge(percentages)

    day_stem_ko = STEMS[day_stem_idx]["ko"]
    day_animal = BRANCHES[day_branch_idx]["animal"]
    default_epithet = f"{STEM_IMAGE_MAP[day_stem_ko]} · {day_animal}"

    # 6. 용신/희신/기신, 주요 신살, 10년 대운 계산
    yongsin = _calculate_yongsin(day_stem_idx, month_branch_idx, counts)
    all_branches = [year_branch_idx, month_branch_idx, day_branch_idx]
    if not time_unknown and hour_branch_idx is not None:
        all_branches.append(hour_branch_idx)
    shinsal = _calculate_shinsal(year_branch_idx, day_stem_idx, day_branch_idx, all_branches)
    year_meta = get_year_fortune_meta(target_year)
    daeun = _calculate_daeun(
        jd=jd,
        sun_lon=sun_lon,
        birth_year=solar_date.year,
        year_stem_idx=year_stem_idx,
        month_stem_idx=month_stem_idx,
        month_branch_idx=month_branch_idx,
        day_stem_idx=day_stem_idx,
        gender=gender,
        target_year=year_meta["year"],
    )

    name_saju = analyze_name_saju(user_name, yongsin)
    meta_prefix = f"{name_saju['name']}님 · " if name_saju else ""
    pillars_dict = {
        "hour": hour_pillar,
        "day": day_pillar,
        "month": month_pillar,
        "year": year_pillar,
    }
    career_aptitude = calculate_career_aptitude(pillars_dict, yongsin, shinsal)

    return {
        "input": {
            "user_name": name_saju["name"] if name_saju else "",
            "target_year": year_meta["year"],
            "birth_date": birth_date_str,
            "calendar_type": calendar_type,
            "is_leap_month": is_leap_month,
            "solar_date": solar_date.strftime("%Y-%m-%d"),
            "solar_date_dot": solar_date.strftime("%Y.%m.%d"),
            "display_date_dot": birth_date_str.replace("-", "."),
            "birth_time": time_label,
            "time_unknown": time_unknown,
            "gender": gender,
            "meta_summary": f"{meta_prefix}{input_date_label} · {time_label} · {gender}",
        },
        "target_year_meta": year_meta,
        "pillars": pillars_dict,
        "day_pillar_display": day_pillar["ganji_display"],
        "default_epithet": default_epithet,
        "elements": {
            "counts": counts,
            "percentages": percentages,
            "balance_badge": balance_badge,
            "total_chars": len(active_pillars) * 2,
        },
        "yongsin": yongsin,
        "shinsal": shinsal,
        "daeun": daeun,
        "name_saju": name_saju,
        "career_aptitude": career_aptitude,
    }


# 천간합 / 지지 육합 / 삼합 / 육충 테이블
STEM_HAP_PAIRS = {(0, 5), (5, 0), (1, 6), (6, 1), (2, 7), (7, 2), (3, 8), (8, 3), (4, 9), (9, 4)}
BRANCH_YUKHAP_PAIRS = {(0, 1), (1, 0), (2, 11), (11, 2), (3, 10), (10, 3), (4, 9), (9, 4), (5, 8), (8, 5), (6, 7), (7, 6)}
BRANCH_CHUNG_PAIRS = {(0, 6), (6, 0), (1, 7), (7, 1), (2, 8), (8, 2), (3, 9), (9, 3), (4, 10), (10, 4), (5, 11), (11, 5)}
BRANCH_SAMHAP_GROUPS = [{8, 0, 4}, {11, 3, 7}, {2, 6, 10}, {5, 9, 1}]

ELEMENT_LUCKY_TIME = {
    "wood": "오전 03:30 ~ 07:29 (인시 · 묘시)",
    "fire": "오전 09:30 ~ 오후 01:29 (사시 · 오시)",
    "earth": "오전 07:30 ~ 09:29 / 오후 01:30 ~ 03:29 (진시 · 미시)",
    "metal": "오후 03:30 ~ 07:29 (신시 · 유시)",
    "water": "오후 09:30 ~ 오전 01:29 (해시 · 자시)",
}


def calculate_daily_iljin(saju: dict[str, Any], target_date: date | None = None) -> dict[str, Any]:
    """오늘(KST)의 일진 60갑자와 내 사주 일간·일지·용신의 상호작용을 계산."""
    if target_date is None:
        now_kst = datetime.utcnow() + timedelta(hours=9)
        target_date = now_kst.date()

    days_diff = (target_date - date(1900, 1, 1)).days
    iljin_idx = (10 + days_diff) % 60
    t_stem_idx = iljin_idx % 10
    t_branch_idx = iljin_idx % 12
    t_stem = STEMS[t_stem_idx]
    t_branch = BRANCHES[t_branch_idx]

    # 내 일간·일지 인덱스 찾기
    my_stem_ko = saju["pillars"]["day"]["stem"]["ko"]
    my_branch_ko = saju["pillars"]["day"]["branch"]["ko"]
    my_stem_idx = next(i for i, s in enumerate(STEMS) if s["ko"] == my_stem_ko)
    my_branch_idx = next(i for i, b in enumerate(BRANCHES) if b["ko"] == my_branch_ko)

    stem_tengod = _calc_ten_god(my_stem_idx, t_stem_idx)
    branch_tengod = _calc_ten_god(my_stem_idx, t_branch["main_stem"])

    yong_key = saju["yongsin"]["yongsin"]["key"]
    hee_key = saju["yongsin"]["heesin"]["key"]
    gi_key = saju["yongsin"]["gisin"]["key"]

    score = 78
    relation_tags: list[str] = []
    if t_stem["element"] == yong_key or t_branch["element"] == yong_key:
        score += 11
        relation_tags.append(f"용신 {ELEMENT_META[yong_key]['label']} 유입")
    if t_stem["element"] == hee_key or t_branch["element"] == hee_key:
        score += 6
        relation_tags.append(f"희신 {ELEMENT_META[hee_key]['label']} 지원")
    if (my_stem_idx, t_stem_idx) in STEM_HAP_PAIRS:
        score += 7
        relation_tags.append("천간합(귀인·조화)")
    if (my_branch_idx, t_branch_idx) in BRANCH_YUKHAP_PAIRS:
        score += 7
        relation_tags.append("일지 육합(순조로움)")
    if (my_branch_idx, t_branch_idx) in BRANCH_CHUNG_PAIRS:
        score -= 7
        relation_tags.append("일지 충(변화·신중)")
    if t_stem["element"] == gi_key and t_branch["element"] == gi_key:
        score -= 6

    score = max(65, min(97, score))
    if not relation_tags:
        relation_tags.append(f"{stem_tengod} · {branch_tengod} 흐름")

    weekday_ko = ["월", "화", "수", "목", "금", "토", "일"][target_date.weekday()]
    return {
        "date_str": target_date.strftime("%Y.%m.%d"),
        "weekday": weekday_ko,
        "iljin_display": f"{t_stem['ko']}{t_branch['ko']}일({t_stem['hanja']}{t_branch['hanja']}日)",
        "stem_element": t_stem["element"],
        "branch_element": t_branch["element"],
        "stem_tengod": stem_tengod,
        "branch_tengod": branch_tengod,
        "score": score,
        "grade": "대길(大吉)" if score >= 90 else ("길(吉)" if score >= 82 else ("무난" if score >= 74 else "신중")),
        "tags": relation_tags,
        "lucky_time": ELEMENT_LUCKY_TIME[yong_key],
    }


def calculate_compatibility(
    saju_a: dict[str, Any],
    saju_b: dict[str, Any],
    relation_type: str = "연인 · 썸",
) -> dict[str, Any]:
    """두 사람의 만세력(일간합·일지합충·오행/용신 상호보완) 기반 궁합 지수 계산."""
    a_stem_idx = next(i for i, s in enumerate(STEMS) if s["ko"] == saju_a["pillars"]["day"]["stem"]["ko"])
    a_branch_idx = next(i for i, b in enumerate(BRANCHES) if b["ko"] == saju_a["pillars"]["day"]["branch"]["ko"])
    b_stem_idx = next(i for i, s in enumerate(STEMS) if s["ko"] == saju_b["pillars"]["day"]["stem"]["ko"])
    b_branch_idx = next(i for i, b in enumerate(BRANCHES) if b["ko"] == saju_b["pillars"]["day"]["branch"]["ko"])

    a_el_idx = ELEMENT_INDEX[STEMS[a_stem_idx]["element"]]
    b_el_idx = ELEMENT_INDEX[STEMS[b_stem_idx]["element"]]
    a_yong = saju_a["yongsin"]["yongsin"]["key"]
    b_yong = saju_b["yongsin"]["yongsin"]["key"]
    a_counts = saju_a["elements"]["counts"]
    b_counts = saju_b["elements"]["counts"]

    score = 72
    tags: list[str] = []

    # 1. 일간 관계
    if (a_stem_idx, b_stem_idx) in STEM_HAP_PAIRS:
        score += 13
        tags.append("일간 천간합(강한 끌림)")
    elif (a_el_idx + 1) % 5 == b_el_idx or (b_el_idx + 1) % 5 == a_el_idx:
        score += 9
        tags.append("일간 오행 상생(자연스러운 조화)")
    elif a_el_idx == b_el_idx:
        score += 6
        tags.append("일간 비화(편안한 동질감)")
    else:
        score += 2
        tags.append("일간 상극(서로 다른 매력)")

    # 2. 일지 관계
    if (a_branch_idx, b_branch_idx) in BRANCH_YUKHAP_PAIRS:
        score += 10
        tags.append("일지 육합(깊은 정서 유대)")
    elif any({a_branch_idx, b_branch_idx}.issubset(g) and a_branch_idx != b_branch_idx for g in BRANCH_SAMHAP_GROUPS):
        score += 7
        tags.append("일지 삼합(함께 성장하는 합)")
    elif (a_branch_idx, b_branch_idx) in BRANCH_CHUNG_PAIRS:
        score -= 5
        tags.append("일지 충(서로 다름을 존중 필요)")

    # 3. 용신 상호 보완 (가장 중요!)
    b_helps_a = b_counts.get(a_yong, 0) >= 2
    a_helps_b = a_counts.get(b_yong, 0) >= 2
    if b_helps_a and a_helps_b:
        score += 12
        tags.append("쌍방 용신 보완(귀인 궁합)")
    elif b_helps_a or a_helps_b:
        score += 7
        tags.append("오행 상호 보완")

    score = max(62, min(98, score))
    if score >= 90:
        grade = "천생연분 · 귀인 궁합"
    elif score >= 82:
        grade = "서로를 빛내는 최상 조화"
    elif score >= 74:
        grade = "함께 성장하는 안정 궁합"
    else:
        grade = "배려로 깊어지는 보완 궁합"

    return {
        "relation_type": relation_type,
        "score": score,
        "grade": grade,
        "tags": tags[:4],
        "a_helps_b": a_helps_b,
        "b_helps_a": b_helps_a,
    }

import math
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import streamlit as st

# 한국 표준시(KST, UTC+9)
KST = ZoneInfo("Asia/Seoul")

# 학습용 모델 가정
CAFFEINE_MW = 194.19  # g/mol
HALF_LIFE_HOURS = 5.0
SLEEP_THRESHOLD_UM = 7.3

# 대표적인 1회 제공량당 카페인 함량(mg). 실제 제품 표시가 있으면 직접 수정하세요.
DRINKS = {
    "아메리카노 (약 240 mL)": 150,
    "에스프레소 (1샷)": 63,
    "드립 커피 (약 240 mL)": 95,
    "인스턴트 커피 (1잔)": 60,
    "녹차 (약 240 mL)": 30,
    "홍차 (약 240 mL)": 47,
    "콜라 (약 355 mL)": 34,
    "에너지음료 (약 250 mL)": 80,
    "디카페인 커피 (약 240 mL)": 5,
}

st.set_page_config(
    page_title="청소년 카페인·수면 계산기",
    page_icon="☕",
    layout="centered",
)

st.title("☕ 청소년 카페인 & 수면 계산기")
st.write(
    "음료 종류와 섭취량, 체중, 취침 예정 시각을 입력하면 "
    "하루 카페인 참고량과 비교하고 취침 전 카페인 농도를 단순 추정합니다."
)

now_kst = datetime.now(KST)
st.caption(f"현재 한국 표준시(KST): {now_kst.strftime('%Y년 %m월 %d일 %H:%M:%S')}")

st.warning(
    "교육용 추정 도구입니다. 체중 1 kg당 2.5 mg, 반감기 5시간, "
    "수면 전 기준 7.3 μM는 계산을 위한 가정이며 모든 청소년에게 적용되는 "
    "의학적 안전 기준이 아닙니다."
)

# 네 가지 핵심 기능을 아이콘으로 한눈에 보기
overview_cols = st.columns(4)
overview_items = [
    ("☕", "음료 섭취량", "종류 · 잔/캔 수"),
    ("⏰", "취침 카운트다운", "한국시간 기준"),
    ("🧪", "취침 전 농도", "예상 혈중 농도"),
    ("🌙", "섭취 시각", "필요 경과 시간"),
]
for col, (icon, title, detail) in zip(overview_cols, overview_items):
    with col:
        with st.container(border=True):
            st.markdown(f"<div style='text-align:center;font-size:30px'>{icon}</div>", unsafe_allow_html=True)
            st.markdown(f"<div style='text-align:center;font-weight:700'>{title}</div>", unsafe_allow_html=True)
            st.caption(detail)

st.divider()

st.subheader("☕ 1. 오늘 마실 카페인 음료")
weight = st.number_input(
    "체중 (kg)", min_value=10.0, max_value=200.0, value=50.0, step=1.0
)
drink = st.selectbox("음료 종류", list(DRINKS.keys()))
servings = st.number_input(
    "마실 잔/캔 수", min_value=0.0, max_value=20.0, value=1.0, step=0.5
)
caffeine_per_serving = st.number_input(
    "1잔/1캔당 카페인 함량 (mg)",
    min_value=0.0,
    max_value=2000.0,
    value=float(DRINKS[drink]),
    step=1.0,
    help="제품 라벨에 표시된 함량을 알고 있다면 직접 수정하세요.",
)

total_caffeine = servings * caffeine_per_serving
daily_reference = weight * 2.5

a, b = st.columns(2)
a.metric("예상 카페인 섭취량", f"{total_caffeine:.1f} mg")
b.metric("2.5 mg/kg 계산 참고량", f"{daily_reference:.1f} mg")

if total_caffeine <= daily_reference:
    st.success(
        f"입력한 섭취량은 계산 참고량의 "
        f"{(total_caffeine / daily_reference * 100) if daily_reference else 0:.1f}%입니다."
    )
else:
    st.error(
        f"입력한 섭취량은 계산 참고량보다 "
        f"{total_caffeine - daily_reference:.1f} mg 많습니다."
    )

st.caption(
    "음료별 함량은 대표 예시값입니다. 브랜드·용량·제조 방식에 따라 달라지므로 "
    "실제 제품의 카페인 표시를 우선 확인하세요."
)

st.divider()
st.subheader("⏰ 2. 한국시간 기준 취침까지 남은 시간")

bedtime = st.time_input(
    "오늘 잠자리에 들 예정인 시각 (한국시간)",
    value=time(23, 0),
    step=timedelta(minutes=5),
)

# 오늘 날짜와 현재 시각을 모두 Asia/Seoul 기준으로 계산한다.
bedtime_kst = datetime.combine(now_kst.date(), bedtime, tzinfo=KST)

# 입력한 시각이 현재 KST보다 같거나 이전이면 다음 날 취침으로 처리한다.
if bedtime_kst <= now_kst:
    bedtime_kst += timedelta(days=1)

remaining = bedtime_kst - now_kst
hours_until_bed = remaining.total_seconds() / 3600

st.success(
    f"취침 예정 시각: **{bedtime_kst.strftime('%Y년 %m월 %d일 %H:%M')} (한국시간)**  \n"
    f"현재부터 취침까지 **약 {hours_until_bed:.2f}시간 "
    f"({int(remaining.total_seconds() // 3600)}시간 "
    f"{int((remaining.total_seconds() % 3600) // 60)}분)** 남았습니다."
)

st.caption(
    "예: 한국시간으로 현재가 21:30이고 취침 시각을 23:00으로 입력하면 "
    "1시간 30분으로 계산합니다. 자정이 지난 시각을 입력해도 다음 취침 시각으로 처리합니다."
)

st.divider()
st.subheader("🧪 3. 취침 전 예상 카페인 농도")

col1, col2 = st.columns(2)
with col1:
    vd_min = st.number_input(
        "분포용적 하한 (L/kg)", min_value=0.1, max_value=2.0, value=0.6, step=0.05
    )
with col2:
    vd_max = st.number_input(
        "분포용적 상한 (L/kg)", min_value=0.1, max_value=2.0, value=0.7, step=0.05
    )

if vd_min > vd_max:
    st.error("분포용적 하한은 상한보다 작거나 같아야 합니다.")
    st.stop()

def remaining_fraction(hours: float) -> float:
    """반감기 모델에서 경과 시간 후 남은 비율."""
    return 0.5 ** (max(0.0, hours) / HALF_LIFE_HOURS)

def mg_l_to_um(mg_l: float) -> float:
    return mg_l * 1000 / CAFFEINE_MW

# 총 섭취량이 현재 시점에 한 번에 섭취된다고 가정한 단순 추정
# 분포용적이 작을수록 추정 농도가 높다.
initial_mg_l_low = total_caffeine / (vd_max * weight) if total_caffeine else 0.0
initial_mg_l_high = total_caffeine / (vd_min * weight) if total_caffeine else 0.0

decay = remaining_fraction(hours_until_bed)
bed_um_low = mg_l_to_um(initial_mg_l_low * decay)
bed_um_high = mg_l_to_um(initial_mg_l_high * decay)
threshold_mg_l = SLEEP_THRESHOLD_UM * CAFFEINE_MW / 1000

r1, r2 = st.columns(2)
r1.metric("취침 전 예상 농도 범위", f"{bed_um_low:.2f}–{bed_um_high:.2f} μM")
r2.metric("비교용 참고 농도", f"{SLEEP_THRESHOLD_UM:.1f} μM")

if bed_um_high <= SLEEP_THRESHOLD_UM:
    st.info("이 단순 모델에서는 예상 농도 범위가 참고 농도 이하입니다.")
elif bed_um_low > SLEEP_THRESHOLD_UM:
    st.warning("이 단순 모델에서는 예상 농도 범위가 참고 농도를 초과합니다.")
else:
    st.info("분포용적 가정에 따라 예상 범위가 참고 농도의 양쪽에 걸쳐 있습니다.")

st.divider()
st.subheader("🌙 4. 참고 농도 이하가 되기 위한 섭취 시각")

st.write(
    "현재 입력한 카페인 양을 한 번에 섭취한다고 가정하고, "
    "취침 시점의 추정 농도가 7.3 μM 이하가 되려면 얼마나 시간이 필요한지 계산합니다."
)

if total_caffeine == 0:
    st.info("카페인 섭취량이 0 mg이므로 계산할 필요가 없습니다.")
else:
    # 더 높은 농도를 산출하는 분포용적 하한을 보수적 계산에 사용
    initial_high = total_caffeine / (vd_min * weight)
    if initial_high <= threshold_mg_l:
        st.info(
            "이 단순 모델에서는 섭취 직후 추정 농도도 참고 농도 이하입니다. "
            "다만 수면에 영향이 없음을 보장하지는 않습니다."
        )
    else:
        required_hours = HALF_LIFE_HOURS * math.log2(initial_high / threshold_mg_l)
        latest_intake_kst = bedtime_kst - timedelta(hours=required_hours)

        st.metric("참고 농도 이하까지 필요한 경과 시간", f"{required_hours:.2f}시간")
        st.metric(
            "계산상 가장 늦은 섭취 시각",
            latest_intake_kst.strftime("%Y년 %m월 %d일 %H:%M (한국시간)"),
        )

        if latest_intake_kst <= now_kst:
            st.warning(
                "계산된 섭취 시각이 이미 지났습니다. 이 단순 모델에서는 지금 섭취하면 "
                "취침 시점에 참고 농도를 초과할 수 있습니다."
            )
        else:
            st.info(
                "위 시각은 설정한 농도 기준을 이용한 수학적 추정치이지, "
                "그 시각까지 마셔도 수면에 문제가 없다는 보장은 아닙니다."
            )

with st.expander("계산 원리와 가정 확인"):
    st.markdown(
        f"""
        **① 하루 카페인 참고량**

        `체중 × 2.5 mg/kg = {weight:.1f} × 2.5 = {daily_reference:.1f} mg`

        **② 반감기 5시간 모델**

        `남은 비율 = (1/2)^(경과 시간 / 5)`

        **③ μM를 mg/L로 변환**

        `7.3 × 194.19 ÷ 1000 = {threshold_mg_l:.4f} mg/L`

        **④ 농도 추정**

        `초기 농도(mg/L) = 카페인 양(mg) ÷ (분포용적(L/kg) × 체중(kg))`

        이후 현재 시각부터 취침까지 남은 시간({hours_until_bed:.2f}시간)에 대해
        반감기 모델을 적용합니다.
        """
    )

st.caption(
    "중요한 한계: 이 계산은 선택한 음료를 현재 시점에 한 번에 마신다고 가정합니다. "
    "실제 카페인은 흡수 과정이 있고, 개인별 반감기와 분포용적은 다릅니다. "
    "계산 결과는 의료적 진단이나 청소년의 카페인 안전성 판정에 사용할 수 없습니다."
)

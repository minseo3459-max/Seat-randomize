import streamlit as st
import random
from PIL import Image, ImageDraw, ImageFont

# 페이지 기본 설정
st.set_page_config(page_title="학생 랜덤 자리 배치기", page_icon="🪑", layout="wide")

st.title("🎲 학생 랜덤 자리 배치 및 시각화 프로그램")
st.markdown("입력된 학생 명단을 바탕으로 3분단 구조의 자리를 무작위로 배정하고, 실제 교실 모습을 시각적으로 묘사한 그림을 생성합니다.")

# --- 1. 사이드바: 학생 명단 입력 ---
with st.sidebar:
    st.header("📝 학생 명단 입력")
    st.write("학생 이름을 엔터(줄바꿈)로 구분하여 입력해 주세요.")
    
    # 예시 명단
    example_names = "홍길동\n김철수\n이영희\n박지민\n정국\n뷔\n제이홉\n슈가\n진\nRM\n이순신\n세종\n유관순\n장영실\n김구\n안중근\n윤동주\n백범\n백남준\n이상"
    student_input = st.text_area("명단 입력칸", height=300, placeholder="홍길동\n김철수\n이영희", value=example_names)
    
    # 빈 줄 제거 및 리스트화
    students = [name.strip() for name in student_input.split('\n') if name.strip()]
    num_students = len(students)
    
    st.info(f"**현재 총 인원 수: {num_students}명**")

# --- 2. 메인 화면: 자리 배치(분단) 구성 ---
st.header("🪑 자리 배치 틀 구성")
st.markdown("각 분단의 줄 수와 칸 수를 조절하여 원하는 교실 형태를 만들어보세요.")

# 3분단 설정을 위한 컬럼 나누기
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("1분단")
    rows_1 = st.number_input("1분단 줄 수 (행)", min_value=1, max_value=10, value=4)
    cols_1 = st.number_input("1분단 칸 수 (열)", min_value=1, max_value=4, value=2)

with col2:
    st.subheader("2분단")
    rows_2 = st.number_input("2분단 줄 수 (행)", min_value=1, max_value=10, value=4)
    cols_2 = st.number_input("2분단 칸 수 (열)", min_value=1, max_value=4, value=2)

with col3:
    st.subheader("3분단")
    rows_3 = st.number_input("3분단 줄 수 (행)", min_value=1, max_value=10, value=4)
    cols_3 = st.number_input("3분단 칸 수 (열)", min_value=1, max_value=4, value=2)

# 총 좌석 수 계산
total_seats = (rows_1 * cols_1) + (rows_2 * cols_2) + (rows_3 * cols_3)
st.write(f"### 🧮 생성된 총 좌석 수: {total_seats}석")

if total_seats < num_students:
    st.error("⚠️ 학생 수보다 좌석 수가 부족합니다! 분단의 줄이나 칸을 늘려주세요.")

st.markdown("---")

# --- 3. 랜덤 배정 및 시각화 그림 생성 함수 ---
def generate_seating_chart(seat_list, rows_list, cols_list, file_path="seating_chart.png"):
    # 이미지 크기 및 설정
    width = 1200
    height = 1000
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    
    # 폰트 설정
    try:
        font_name = ImageFont.truetype("NanumGothic.ttf", 25)
        font_group = ImageFont.truetype("NanumGothic.ttf", 30)
        font_side = ImageFont.truetype("NanumGothic.ttf", 35)
    except IOError:
        # 한글 폰트가 없을 경우 기본 폰트 사용 (한글이 깨질 수 있음)
        font_name = ImageFont.load_default()
        font_group = ImageFont.load_default()
        font_side = ImageFont.load_default()
        st.warning("시스템에 'NanumGothic.ttf' 폰트가 없어 한글이 깨질 수 있습니다.")

    # 1. 환경 요소 그리기 (칠판, 창문, 복도)
    # 칠판
    draw.rectangle([(width // 2 - 200, 10), (width // 2 + 200, 100)], fill="gray", outline="black")
    
    # 최신 Pillow용 텍스트 중앙 정렬 계산 (칠판 텍스트)
    board_text = "칠판 (Blackboard)"
    bbox = draw.textbbox((0, 0), board_text, font=font_group)
    text_w = bbox[2] - bbox[0]
    draw.text((width // 2 - text_w // 2, 40), board_text, fill="white", font=font_group)
    
    # 창문 (왼쪽)
    draw.rectangle([(0, height // 2 - 200), (50, height // 2 + 200)], fill="lightblue", outline="black")
    draw.text((10, height // 2 - 100), "창\n문", fill="black", font=font_side)
    
    # 복도 (오른쪽)
    draw.rectangle([(width - 50, height // 2 - 200), (width, height // 2 + 200)], fill="lightgray", outline="black")
    draw.text((width - 40, height // 2 - 100), "복\n도", fill="black", font=font_side)

    # 2. 좌석 배치 그리기
    group_names = ["1분단 (Group 1)", "2분단 (Group 2)", "3분단 (Group 3)"]
    group_colors = ["blue", "orange", "green"]
    current_idx = 0
    start_y = 150
    seat_width = 110
    seat_height = 80
    pair_gap = 10   # 짝꿍 사이 간격
    group_gap = 80  # 분단 사이 간격
    row_gap = 20    # 행 사이 간격

    # 각 분단별 시작 x 좌표 계산
    group_widths = [(cols_list[i] * seat_width) + ((cols_list[i] - 1) * pair_gap) for i in range(3)]
    total_chart_width = sum(group_widths) + (2 * group_gap)
    start_x = (width - total_chart_width) // 2

    current_group_x = start_x
    
    for i in range(3):
        rows = rows_list[i]
        cols = cols_list[i]
        color = group_colors[i]
        
        # 분단 제목
        draw.text((current_group_x + 30, start_y), group_names[i], fill=color, font=font_group)
        
        group_start_y = start_y + 60
        
        for r in range(rows):
            for c in range(cols):
                seat_idx = current_idx + (r * cols) + c
                student_name = seat_list[seat_idx]
                
                # 좌석 위치 계산
                x1 = current_group_x + (c * (seat_width + pair_gap))
                y1 = group_start_y + (r * (seat_height + row_gap))
                x2 = x1 + seat_width
                y2 = y1 + seat_height
                
                # 네모칸 그리기
                if student_name == "(빈 자리)":
                    draw.rectangle([(x1, y1), (x2, y2)], fill="lightgray", outline="black")
                    name_color = "black"
                else:
                    draw.rectangle([(x1, y1), (x2, y2)], fill=color, outline="black")
                    name_color = "white"
                
                # ★ 변경된 부분: 이름 그리기 (최신 Pillow 버전용 텍스트 중앙 정렬) ★
                bbox = draw.textbbox((0, 0), student_name, font=font_name)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                text_x = x1 + (seat_width - text_width) // 2
                text_y = y1 + (seat_height - text_height) // 2 - 5 # 폰트 상하여백 보정
                
                draw.text((text_x, text_y), student_name, fill=name_color, font=font_name)
                
        current_idx += (rows * cols)
        # 다음 분단을 위해 x 좌표 업데이트
        current_group_x += group_widths[i] + group_gap

    # 이미지 저장 및 표시
    image.save(file_path)
    return file_path

# --- 4. 랜덤 배정 버튼 및 그림 표시 ---
if st.button("🚀 자리 랜덤 배정 및 그림 생성!", type="primary", use_container_width=True):
    if num_students == 0:
        st.warning("사이드바에 학생 명단을 먼저 입력해 주세요.")
    elif total_seats < num_students:
        st.error("좌석이 부족하여 배정할 수 없습니다.")
    else:
        # 학생 리스트에 남는 자리만큼 빈 좌석 추가
        seat_list = students.copy()
        seat_list.extend(["(빈 자리)"] * (total_seats - num_students))
        
        # 리스트 무작위로 섞기
        random.shuffle(seat_list)
        
        # 분단 크기 리스트
        rows_list = [rows_1, rows_2, rows_3]
        cols_list = [cols_1, cols_2, cols_3]
        
        st.header("🎉 자리 배치 결과 그림")
        
        # 자리 배치도 그림 생성
        with st.spinner("자리 배치도를 그리고 있습니다..."):
            image_path = generate_seating_chart(seat_list, rows_list, cols_list)
        
        # 생성된 그림 표시
        st.image(image_path, caption="생성된 교실 자리 배치도", use_container_width=True)
        
        # 다운로드 버튼 추가
        with open(image_path, "rb") as file:
            btn = st.download_button(
                label="🖼️ 자리 배치도 그림 다운로드",
                data=file,
                file_name="classroom_seating_chart.png",
                mime="image/png"
            )
        
        st.balloons()
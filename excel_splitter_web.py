import streamlit as st
import pandas as pd
import io # 파일을 처리하기 위한 라이브러리

# 웹 앱의 제목 설정 (Tkinter의 win.title() 역할)
st.title('📊 전략사업TF팀 엑셀 분석 도구')
st.markdown("---") # 수평선 추가

# 세션 상태 초기화 (데이터가 저장될 공간)
if 'tx' not in st.session_state:
    st.session_state.tx = pd.DataFrame()
if 'tx1' not in st.session_state:
    st.session_state.tx1 = pd.DataFrame()


# 파일 업로드 (Tkinter의 openmenu_click() 대체)
uploaded_file = st.file_uploader(
    "1. 분할할 엑셀 파일 (.xlsx)을 업로드하세요.",
    type=["xlsx"]
)

if uploaded_file is not None:
    # 파일을 DataFrame으로 읽고 세션 상태에 저장
    st.session_state.tx = pd.read_excel(uploaded_file)
    st.success("엑셀 로딩 완료! (데이터 확인 버튼 클릭)")

st.header("2. 분할 조건 입력")

# 구분자 입력 (ent1 대체)
sep = st.text_input(
    label='구분자 입력',
    value='|', # 기본값 설정
    help='셀 내부 데이터를 나누는 구분자(예: |, ; , 공백 등)를 입력하세요.'
)

# 분할 칼럼 입력 (ent2 대체)
sep_f = st.text_input(
    label='분할 대상 칼럼 이름 입력',
    help='구분자로 분리할 데이터가 들어있는 칼럼의 이름을 정확하게 입력하세요.'
)

def run_split_logic():
    """Tkinter의 exe_click() 함수 로직을 웹 환경에 맞게 재구성"""
    data_1 = st.session_state.tx
    
    if data_1.empty:
        st.error("먼저 엑셀 파일을 업로드하고 데이터를 로드하세요.")
        return

    if not sep_f or sep_f not in data_1.columns:
        st.error(f"'{sep_f}' 칼럼 이름을 정확히 입력하거나 파일에 해당 칼럼이 있는지 확인하세요.")
        return

    try:
        # --- 기존 Pandas 분할 로직 ---
        data_1_split = data_1[sep_f].astype(str).str.split(sep)
        data_1_split2 = data_1_split.apply(lambda x: pd.Series(x))
        new_col_name = sep_f + '_sep'
        data_1_split3 = data_1_split2.stack().reset_index(level=1, drop=True).to_frame(new_col_name)
        data_2 = data_1.merge(data_1_split3, left_index=True, right_index=True, how='left')
        data_2[new_col_name] = data_2[new_col_name].str.strip()
        # --- 로직 끝 ---
        
        st.session_state.tx1 = data_2
        st.success('✅ 데이터 분할 완료! "결과 확인 및 다운로드" 섹션을 확인하세요.')
        
    except Exception as e:
        st.error(f"분할 중 오류가 발생했습니다. 오류: {e}")

# 실행 버튼 (btn1 대체)
st.button("3. 구분자 분할 실행하기", on_click=run_split_logic)

st.header("4. 데이터 확인 및 다운로드")

# 엑셀 확인 버튼 (btn2 대체)
if st.button("업로드된 엑셀 데이터 확인 (분할 전)"):
    if not st.session_state.tx.empty:
        st.dataframe(st.session_state.tx)
    else:
        st.info("업로드된 데이터가 없습니다.")

st.markdown("---")

# 분할 결과 확인
st.subheader("분할 결과 (tx1)")
if not st.session_state.tx1.empty:
    st.dataframe(st.session_state.tx1)
    
    # 세이브 기능 (savemenu_click 대체)
    # 다운로드할 수 있는 파일을 메모리에서 생성
    excel_buffer = io.BytesIO()
    st.session_state.tx1.to_excel(excel_buffer, index=False, sheet_name='분할_데이터')
    excel_buffer.seek(0)
    
    # 다운로드 버튼 생성
    st.download_button(
        label="5. 분할된 데이터 엑셀 파일 다운로드",
        data=excel_buffer,
        file_name='분할_결과.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
else:
    st.info("실행 버튼을 눌러 분할을 완료해야 결과를 확인할 수 있습니다.")







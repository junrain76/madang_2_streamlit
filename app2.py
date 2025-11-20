import streamlit as st
import duckdb
import pandas as pd
import os # 파일 경로 확인을 위해 추가

# 1. 💾 DB 파일 경로 및 연결 설정
DB_FILE = 'madang.db'

@st.cache_resource # 캐시를 사용하여 DB 연결을 세션 전체에서 유지
def get_db_connection():
    """DuckDB 파일에 안전하게 연결합니다."""
    # Streamlit Cloud에 배포 시 DB 파일이 존재하는지 확인
    if not os.path.exists(DB_FILE):
        st.error(f"❌ 데이터베이스 파일을 찾을 수 없습니다. '{DB_FILE}' 파일이 GitHub에 업로드되었는지 확인하십시오.")
        st.stop() # 파일이 없으면 앱 실행 중지

    # 연결 시도
    try:
        conn = duckdb.connect(database=DB_FILE, read_only=False)
        return conn
    except Exception as e:
        st.error(f"❌ DuckDB 연결 오류: {e}")
        st.info("다른 프로그램이 'madang.db' 파일을 사용하고 있는지 확인하십시오.")
        st.stop()
        
conn = get_db_connection()

# 2. 📖 Streamlit 인터페이스
st.set_page_config(page_title="DuckDB 마당 매니저", layout="wide")
st.title("📚 DuckDB 마당 매니저 (배포용 최종본)")
st.caption("고객 정보 및 주문 내역 조회 앱")

# 3. 📝 이름 입력 기능
st.header("고객 정보 조회")
# setup_db.py에서 입력한 이름과 동일한 이름을 기본값으로 설정
input_name = st.text_input("조회할 고객 이름을 입력하세요:", value="정준우") 

if st.button("주문 내역 조회") or st.session_state.get('initial_run', True):
    st.session_state['initial_run'] = False
    
    if input_name:
        # SQL 쿼리: Customer, Orders, Book 테이블 조인
        query = f"""
        SELECT 
            T1.name AS 고객명, 
            T3.bookname AS 서적명, 
            T2.saleprice AS 판매가, 
            T2.orderdate AS 주문일
        FROM Customer AS T1 
        INNER JOIN Orders AS T2 ON T1.custid = T2.custid
        INNER JOIN Book AS T3 ON T2.bookid = T3.bookid
        WHERE T1.name = '{input_name}';
        """
        
        # 4. 쿼리 실행 및 결과 표시
        try:
            df = conn.execute(query).df()
            
            if df.empty:
                # 주문 내역이 없거나 이름이 없는지 확인
                check_customer = conn.execute(f"SELECT * FROM Customer WHERE name = '{input_name}'").df()
                if not check_customer.empty:
                    st.info(f"✅ 고객 '{input_name}'님은 등록되어 있으나, 주문 내역이 없습니다.")
                else:
                    st.warning(f"⚠️ 고객 '{input_name}'님은 데이터베이스에 등록되어 있지 않습니다.")
            else:
                st.subheader(f"'{input_name}'님의 주문 내역")
                st.dataframe(df)

        except Exception as e:
            st.error(f"❌ 쿼리 실행 중 오류가 발생했습니다: {e}")

# 참고: @st.cache_resource를 사용했으므로 conn.close()를 사용하지 않습니다.
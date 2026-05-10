import streamlit as st
import requests
import pandas as pd
from math import radians, cos, sin, asin, sqrt

# 1. 거리 계산 함수 (Haversine 공식)
def get_distance(lat1, lon1, lat2, lon2):
    R = 6371 # 지구 반지름 (km)
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

st.title("☀️ 내 주변 무더위 쉼터 찾기")

# API 설정
API_KEY = "a20b993d2ad259384378e5ac07872dfb84f4fbd5c826681a0942bf15faeb9f0d"
URL = "http://apis.data.go.kr/1741000/HeatWaveShelter2/getHeatWaveShelterList2"

# 2. 사용자 위치 정보 입력 (브라우저 보안상 수동 입력 또는 JS 라이브러리 활용 필요)
# 여기서는 간단한 테스트를 위해 위도/경도를 입력받는 방식으로 예시를 듭니다.
st.sidebar.header("내 위치 설정")
my_lat = st.sidebar.number_input("현재 위도(Lat)", value=37.5665) # 서울 시청 기준
my_lon = st.sidebar.number_input("현재 경도(Lon)", value=126.9780)

if st.button("가장 가까운 쉼터 찾기"):
    params = {
        'serviceKey': API_KEY,
        'type': 'json',
        'numOfRows': '100', # 한 번에 가져올 데이터 양
        'pageNo': '1'
    }

    response = requests.get(URL, params=params)
    
    if response.status_code == 200:
        data = response.json()
        shelters = data.get('HeatWaveShelter', [])[1].get('row', [])
        
        result_list = []
        for s in shelters:
            try:
                # API 응답 내 위도(la), 경도(lo) 확인
                s_lat = float(s['la'])
                s_lon = float(s['lo'])
                dist = get_distance(my_lat, my_lon, s_lat, s_lon)
                
                result_list.append({
                    '쉼터명': s['restname'],
                    '주소': s['restaddr'],
                    '거리(km)': round(dist, 2),
                    'lat': s_lat,
                    'lon': s_lon
                })
            except:
                continue
        
        # 거리순 정렬
        df = pd.DataFrame(result_list).sort_values(by='거리(km)')
        
        st.write(f"### 📍 현재 위치에서 가장 가까운 쉼터")
        st.dataframe(df.head(5))
        
        # 지도 표시
        st.map(df.head(5))
    else:
        st.error("API를 불러오는데 실패했습니다.")

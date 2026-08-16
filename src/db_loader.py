import pymysql
import pandas as pd
from sqlalchemy import create_engine

print("1. 3가지 원본 데이터 로드 시작...")

STORE_FILE = 'data/raw/상가정보.csv'  
POP_FILE = 'data/raw/연령별인구.csv'       
BIZ_FILE = 'data/raw/사업체현황.csv'                

df_store_raw = pd.read_csv(STORE_FILE, encoding='utf-8', encoding_errors='ignore')
df_pop_raw = pd.read_csv(POP_FILE, encoding='utf-8', encoding_errors='ignore')
df_biz_raw = pd.read_csv(BIZ_FILE, encoding='utf-8', encoding_errors='ignore')


print(f" - 상가 데이터 원본 행 수: {len(df_store_raw)}")
print(f" - 인구 데이터 원본 행 수: {len(df_pop_raw)}")
print(f" - 사업체 통계 원본 행 수: {len(df_biz_raw)}")



print("\n2. 데이터 전처리 및 컬럼 정규화 중...")

df_store = df_store_raw.copy()
df_store = df_store[['상가업소번호', '상호명', '지점명', '상권업종대분류명', '행정동코드', '경도', '위도']]
df_store.columns = ['store_id', 'store_name', 'branch_name', 'industry_middle_name', 'adstrd_code', 'longitude', 'latitude']
df_store = df_store.drop_duplicates(subset=['store_id'])
df_store = df_store.dropna(subset=['store_id', 'adstrd_code'])


df_pop = df_pop_raw.copy()
df_pop = df_pop.iloc[:, :5]
df_pop.columns = ['adstrd_code', 'adstrd_name', 'total_pop', 'pop_2030', 'pop_over60']

for col in ['total_pop', 'pop_2030', 'pop_over60']:
    if col in df_pop.columns:
        df_pop[col] = df_pop[col].astype(str).str.replace(',', '').str.strip()
        df_pop[col] = pd.to_numeric(df_pop[col], errors='coerce').fillna(0).astype(int)

df_pop = df_pop.drop_duplicates(subset=['adstrd_code'])
df_pop = df_pop.fillna(0)


df_biz = df_biz_raw.copy()

df_biz = df_biz.iloc[:, :7]
df_biz.columns = ['adstrd_code', 'adstrd_name', 'total_biz', 'corp_biz', 'private_biz', 'total_workers', 'extra']
df_biz = df_biz[['adstrd_code', 'adstrd_name', 'total_biz', 'corp_biz', 'private_biz', 'total_workers']]

for col in ['total_biz', 'corp_biz', 'private_biz', 'total_workers']:
    if col in df_biz.columns:
        df_biz[col] = df_biz[col].astype(str).str.replace(',', '').str.strip()
        df_biz[col] = pd.to_numeric(df_biz[col], errors='coerce').fillna(0).astype(int)

df_biz = df_biz.drop_duplicates(subset=['adstrd_code'])
df_biz = df_biz.fillna(0)


print("\n3. MariaDB 연결 및 스키마 기반 적재 중...")


DB_USER = 'root'
DB_PASSWORD = 'test1234'    
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'project_db'


engine_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(engine_url)

with open('db/schema.sql', 'r', encoding='utf-8') as f:
    schema_script = f.read()

conn_raw = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME, charset='utf8mb4', port=int(DB_PORT))
with conn_raw.cursor() as cursor:
    for statement in schema_script.split(';'):
        if statement.strip():
            cursor.execute(statement)
conn_raw.commit()
conn_raw.close()

df_store.to_sql('stores', engine, if_exists='append', index=False)
df_pop.to_sql('population', engine, if_exists='append', index=False)
df_biz.to_sql('business_stats', engine, if_exists='append', index=False)


print("\n4. MariaDB 적재 검증 (Verification)...")
with engine.connect() as conn:
    for tbl in ['stores', 'population', 'business_stats']:
        res = pd.read_sql(f"SELECT COUNT(*) AS cnt FROM {tbl};", conn)
        print(f" [검증] {tbl} 테이블 적재 행 수: {res['cnt'][0]}개")

print("\n모든 DB화 및 적재 검증 프로세스가 성공적으로 완료되었습니다!")
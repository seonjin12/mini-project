#가설1

SELECT * FROM population LIMIT 1\G
SELECT 시군구코드, 시군구명, 행정동코드, 행정동명 FROM stores LIMIT 1\G


SELECT 
    s.시군구명,
    COUNT(s.상가업소번호) AS 상가총개수,
    CAST(REPLACE(SUBSTRING_INDEX(p.행정구역, '(', -1), ')', '') AS UNSIGNED) AS 구코드,
    p.`2026년07월_계_총인구수` AS 총인구수,
    ROUND((COUNT(s.상가업소번호) / CAST(REPLACE(SUBSTRING_INDEX(p.행정구역, '(', -1), ')', '') AS UNSIGNED)) * 10000, 2) AS 인구_1만명당_사업체수
FROM stores s
JOIN population p ON s.시군구코드 = LEFT(REPLACE(SUBSTRING_INDEX(p.행정구역, '(', -1), ')', ''), 5)
GROUP BY s.시군구명, p.`2026년07월_계_총인구수`
ORDER BY 상가총개수 DESC;


#가설2

SELECT 
    TRIM(SUBSTRING_INDEX(REPLACE(행정구역, '서울특별시 ', ''), ' (', 1)) AS 시군구명,
    `2026년07월_계_총인구수` AS 총인구수,
    ROUND(((`2026년07월_계_20~29세` + `2026년07월_계_30~39세`) / `2026년07월_계_총인구수`) * 100, 1) AS 청년비율,
    ROUND(((`2026년07월_계_60~69세` + `2026년07월_계_70~79세` + `2026년07월_계_80~89세` + `2026년07월_계_90~99세` + `2026년07월_계_100세 이상`) / `2026년07월_계_총인구수`) * 100, 1) AS 고령비율
FROM population
WHERE 행정구역 LIKE '%구 (%'
ORDER BY 청년비율 DESC;

SELECT 
    s.시군구명,
    s.상권업종중분류명,
    COUNT(*) AS 업종별_상가수
FROM stores s
WHERE s.시군구명 IN ('관악구', '영등포구', '도봉구', '양천구')
GROUP BY s.시군구명, s.상권업종중분류명
ORDER BY s.시군구명, 업종별_상가수 DESC;

#가설3

SELECT 
    p.행정구역,
    CAST(REPLACE(p.`2026년07월_계_총인구수`, ',', '') AS UNSIGNED) AS 총인구수,
    COUNT(s.상가업소번호) AS 상가수,
    ROUND(COUNT(s.상가업소번호) / NULLIF(CAST(REPLACE(p.`2026년07월_계_총인구수`, ',', '') AS UNSIGNED), 0) * 1000, 2) AS 인구1천명당_상가수
FROM population p
LEFT JOIN stores s ON s.시군구명 != '' AND p.행정구역 LIKE CONCAT('%', s.시군구명, '%')
WHERE p.`2026년07월_계_총인구수` IS NOT NULL
GROUP BY p.행정구역, p.`2026년07월_계_총인구수`
HAVING 상가수 > 0
ORDER BY 인구1천명당_상가수 DESC
LIMIT 20;
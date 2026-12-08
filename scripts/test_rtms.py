"""국토교통부 아파트 매매 실거래가 API 연결 확인 스크립트.

환경변수 DATA_GO_KR_SERVICE_KEY (Decoding 키)를 사용한다.
환경변수가 없으면 저장소 루트의 .env 파일에서 읽는다.
사용법: python3 scripts/test_rtms.py [법정동코드5자리] [계약년월YYYYMM]
"""
import os
import sys
import xml.etree.ElementTree as ET

import requests

URL = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade"


def load_dotenv():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main():
    load_dotenv()
    key = os.environ.get("DATA_GO_KR_SERVICE_KEY")
    if not key:
        sys.exit("DATA_GO_KR_SERVICE_KEY 가 없습니다. .env.example 을 .env 로 복사해 키를 넣으세요.")

    lawd_cd = sys.argv[1] if len(sys.argv) > 1 else "11680"  # 서울 강남구
    deal_ymd = sys.argv[2] if len(sys.argv) > 2 else "202610"

    params = {"serviceKey": key, "LAWD_CD": lawd_cd, "DEAL_YMD": deal_ymd,
              "pageNo": 1, "numOfRows": 10}
    r = requests.get(URL, params=params, timeout=15)
    print("HTTP", r.status_code)
    try:
        root = ET.fromstring(r.content)
    except ET.ParseError:
        print(r.text[:500])
        sys.exit(1)

    code = root.findtext(".//resultCode") or root.findtext(".//returnReasonCode")
    msg = root.findtext(".//resultMsg") or root.findtext(".//returnAuthMsg")
    total = root.findtext(".//totalCount")
    print("resultCode:", code, "| resultMsg:", msg, "| totalCount:", total)

    for item in root.findall(".//item")[:10]:
        f = lambda t: (item.findtext(t) or "").strip()
        print(f"{f('dealYear')}-{f('dealMonth')}-{f('dealDay')} {f('umdNm')} "
              f"{f('aptNm')} {f('excluUseAr')}㎡ {f('floor')}층 {f('dealAmount')}만원")


if __name__ == "__main__":
    main()

from flask import Flask, request, jsonify, render_template_string
import re

app = Flask(__name__)

# 가상의 RFP 문서 분석 AI (규칙 기반 키워드 추출 시뮬레이션)
def analyze_rfp_text(text):
    text_lower = text.lower()
    
    # 카테고리별 주요 탐지 키워드
    tech_keywords = ['클라우드', '인공지능', 'ai', '빅데이터', '블록체인', '웹표준', 'api', '모바일']
    security_keywords = ['개인정보', '보안', '암호화', '전자서명', '접근통제', '인증', 'tsa']
    risk_keywords = ['지체상금', '하도급', '무상 유지보수', '상주', '패널티', '손해배상']
    
    # 본문에 포함된 키워드 추출
    found_tech = [word for word in tech_keywords if word in text_lower]
    found_security = [word for word in security_keywords if word in text_lower]
    found_risk = [word for word in risk_keywords if word in text_lower]
    
    # 예산(숫자+원/백만원)이나 기한 같은 패턴 추출 (단순 정규식 예시)
    budget_pattern = re.search(r'([0-9,]+(?:원|백만원|천만원|억원))', text)
    budget_info = budget_pattern.group(1) if budget_pattern else "미상 (직접 확인 필요)"
    
    return {
        "budget_info": budget_info,
        "tech_requirements": found_tech if found_tech else ["발견된 특이 기술 스택 없음"],
        "security_compliance": found_security if found_security else ["일반 보안 요건 적용"],
        "risk_factors": found_risk if found_risk else ["특이 리스크 키워드 없음"]
    }

# 메인 UI 페이지
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Public RFP Analyzer AI</title>
    <style>
        body { font-family: 'Malgun Gothic', sans-serif; margin: 40px; background-color: #f0f2f5; }
        .container { max-width: 700px; margin: auto; padding: 30px; background: white; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h2 { color: #2c3e50; }
        textarea { width: 100%; height: 150px; padding: 10px; margin-bottom: 15px; border: 1px solid #ccc; border-radius: 4px; resize: vertical; }
        button { background-color: #3498db; color: white; border: none; padding: 12px 20px; font-size: 16px; border-radius: 4px; cursor: pointer; }
        button:hover { background-color: #2980b9; }
        .result-box { margin-top: 25px; padding: 15px; background-color: #e8f4f8; border-left: 5px solid #3498db; border-radius: 4px; display: none; }
        .badge { display: inline-block; padding: 4px 8px; margin: 2px; border-radius: 12px; font-size: 13px; color: white; }
        .badge.tech { background-color: #2ecc71; }
        .badge.sec { background-color: #e74c3c; }
        .badge.risk { background-color: #f39c12; }
    </style>
</head>
<body>
    <div class="container">
        <h2>📄 공공 제안요청서(RFP) AI 분석기</h2>
        <p>RFP 본문 내용의 일부를 아래에 붙여넣으세요. AI가 핵심 요건과 리스크를 분석합니다.</p>
        <textarea id="rfpInput" placeholder="예: 본 사업의 예산은 500,000,000원이며, 개인정보 보호법을 준수하여 전자서명 및 접근통제 솔루션을 도입해야 한다..."></textarea>
        <button onclick="analyzeRFP()">문서 분석 실행</button>
        
        <div id="resultBox" class="result-box">
            <h4>📊 분석 결과 요약</h4>
            <p><strong>💰 추정 예산/규모:</strong> <span id="budgetRes"></span></p>
            <p><strong>💻 기술 요구사항:</strong> <span id="techRes"></span></p>
            <p><strong>🔒 보안/컴플라이언스:</strong> <span id="secRes"></span></p>
            <p><strong>⚠️ 프로젝트 리스크/주의:</strong> <span id="riskRes"></span></p>
        </div>
    </div>

    <script>
        function createBadges(items, className) {
            return items.map(item => `<span class="badge ${className}">${item}</span>`).join(' ');
        }

        function analyzeRFP() {
            const text = document.getElementById('rfpInput').value;
            if(!text) return alert('RFP 내용을 입력해주세요!');
            
            fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text })
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('resultBox').style.display = 'block';
                document.getElementById('budgetRes').innerText = data.result.budget_info;
                document.getElementById('techRes').innerHTML = createBadges(data.result.tech_requirements, 'tech');
                document.getElementById('secRes').innerHTML = createBadges(data.result.security_compliance, 'sec');
                document.getElementById('riskRes').innerHTML = createBadges(data.result.risk_factors, 'risk');
            })
            .catch(err => console.error('Error:', err));
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

# RFP 분석 API 엔드포인트
@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400
    
    input_text = data['text']
    analysis_result = analyze_rfp_text(input_text)
    
    return jsonify({
        'status': 'success',
        'result': analysis_result
    })

if __name__ == '__main__':
    # 클라우드 배포를 위해 호스트를 0.0.0.0으로 설정
    app.run(host='0.0.0.0', port=5000, debug=True)
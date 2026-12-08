# Screenshot Redactor · 스크린샷 가리개

A small, offline-first tool for blacking out sensitive text in screenshots before sharing. For Windows users and anyone with a modern desktop browser. No accounts, tracking, cloud API or uploads to an external server.

## 바로 사용
1. 이 저장소를 ZIP으로 내려받아 압축을 풉니다.
2. `index.html`을 Chrome 또는 Edge에서 엽니다.
3. 이미지를 열고, 가릴 부분을 드래그한 다음 **PNG 저장**을 누릅니다.

다운로드는 검은 사각형을 이미지 픽셀에 직접 합칩니다. 원본 파일은 수정하지 않습니다. **공유할 때는 원본이 아니라 저장한 PNG를 선택하세요.** 자동 탐지는 일부만 찾을 수 있으므로 모든 내용을 직접 확인하세요. 주문번호·이름·주소는 직접 가려주세요.

## 선택 기능: 이메일과 한국 전화번호 찾기
Python 3.10 이상과 Tesseract OCR(영문 데이터 포함)을 준비하고 Tesseract 실행 파일을 PATH에 추가합니다. `tesseract --version`으로 확인하세요. 그런 다음 압축을 푼 폴더에서 PowerShell을 열어 실행합니다.

```powershell
py -3 local_ocr.py
```

브라우저에서 http://127.0.0.1:8765 를 열고 이미지 → **이메일·전화번호 찾기**를 누릅니다. 이 옵션은 같은 PC에서만 실행되는 OCR 프로그램에 이미지를 전달하고 사각형 좌표만 돌려줍니다. 파일을 서버에 저장하지 않습니다. Ctrl+C로 종료합니다. 흐린 글자나 특이한 표기는 놓칠 수 있습니다.

## Status
First prototype. Try the built-in fictional receipt with **가짜 예시 열기**. No user numbers, release history or adoption claims yet.

## License
MIT.

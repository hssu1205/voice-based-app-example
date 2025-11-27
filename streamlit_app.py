import streamlit as st
import speech_recognition as sr
from audio_recorder_streamlit import audio_recorder
from gtts import gTTS
import tempfile
import os
from io import BytesIO
from pydub import AudioSegment

st.set_page_config(
    page_title="한국어 음성 분석 & 발음",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 한국어 음성 분석 & 정확한 발음 재생")
st.write("음성을 입력하면 분석 결과를 보여주고, 정확한 한국어 발음으로 읽어드립니다.")

# 세션 상태 초기화
if 'recognized_text' not in st.session_state:
    st.session_state.recognized_text = None
if 'audio_generated' not in st.session_state:
    st.session_state.audio_generated = False

# 음성 인식 함수
def transcribe_audio(audio_file_path):
    """음성 파일을 텍스트로 변환"""
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(audio_file_path) as source:
            # 배경 소음 조정
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)
            # 한국어로 음성 인식
            text = recognizer.recognize_google(audio, language='ko-KR')
            return text, True, None
    except sr.UnknownValueError:
        return None, False, "음성을 인식할 수 없습니다. 더 명확하게 말씀해주세요."
    except sr.RequestError as e:
        return None, False, f"Google Speech Recognition 서비스 오류: {e}"
    except Exception as e:
        return None, False, f"오류 발생: {e}"

# 텍스트를 음성으로 변환
def text_to_speech(text, speed='normal'):
    """텍스트를 한국어 음성으로 변환"""
    try:
        slow = (speed == 'slow')
        tts = gTTS(text=text, lang='ko', slow=slow)
        
        # BytesIO를 사용하여 메모리에 저장
        audio_bytes = BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        
        return audio_bytes, True, None
    except Exception as e:
        return None, False, f"음성 생성 중 오류 발생: {e}"

# 메인 컨텐츠를 두 컬럼으로 나누기
col1, col2 = st.columns([1, 1])

with col1:
    st.header("🎙️ 음성 입력")
    
    # 탭으로 마이크와 파일 업로드 구분
    tab1, tab2 = st.tabs(["마이크 녹음", "파일 업로드"])
    
    with tab1:
        st.write("### 마이크로 음성 녹음")
        st.info("🎤 1️⃣ 먼저 아래 버튼을 클릭하여 녹음하세요. 2️⃣ 녹음 완료 후 '분석 시작하기' 버튼을 누르세요.")
        
        # 오디오 녹음기
        audio_bytes = audio_recorder(
            text="🔴 녹음 시작/중지",
            recording_color="#e74c3c",
            neutral_color="#3498db",
            icon_name="microphone",
            icon_size="2x",
        )
        
        if audio_bytes:
            st.success("✅ 녹음이 완료되었습니다!")
            st.write("#### 📻 녹음된 음성:")
            st.audio(audio_bytes, format="audio/wav")
            
            st.divider()
            st.write("#### 🔍 다음 단계")
            st.warning("⬇️ 아래 '분석 시작하기' 버튼을 클릭하여 음성을 분석하세요.")
            
            if st.button("🚀 분석 시작하기", key="analyze_mic", type="primary", use_container_width=True):
                with st.spinner("🔄 음성을 분석 중입니다... 잠시만 기다려주세요."):
                    # 임시 파일로 저장
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                        tmp_file.write(audio_bytes)
                        tmp_file_path = tmp_file.name
                    
                    try:
                        # 음성 인식
                        text, success, error = transcribe_audio(tmp_file_path)
                        
                        if success:
                            st.session_state.recognized_text = text
                            st.session_state.audio_generated = False
                            st.success("✅ 음성 분석이 완료되었습니다!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(f"❌ {error}")
                            st.session_state.recognized_text = None
                    finally:
                        # 임시 파일 삭제
                        if os.path.exists(tmp_file_path):
                            os.unlink(tmp_file_path)
        else:
            st.info("📌 위의 '🔴 녹음 시작/중지' 버튼을 눌러 음성을 녹음해주세요.")
    
    with tab2:
        st.write("### 음성 파일 업로드")
        st.info("📁 WAV, MP3, OGG, M4A 형식의 파일을 업로드하세요.")
        
        uploaded_file = st.file_uploader(
            "음성 파일 선택",
            type=['wav', 'mp3', 'ogg', 'm4a'],
            help="WAV, MP3, OGG, M4A 형식의 음성 파일을 업로드하세요.",
            key="file_uploader"
        )
        
        if uploaded_file is not None:
            st.success("✅ 파일이 업로드되었습니다!")
            st.write("#### 📻 업로드된 음성:")
            st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")
            
            st.divider()
            st.write("#### 🔍 다음 단계")
            st.warning("⬇️ 아래 '분석 시작하기' 버튼을 클릭하여 음성을 분석하세요.")
            
            if st.button("🚀 분석 시작하기", key="analyze_file", type="primary", use_container_width=True):
                with st.spinner("🔄 음성을 분석 중입니다... 잠시만 기다려주세요."):
                    # 임시 파일로 저장
                    file_extension = uploaded_file.name.split('.')[-1]
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as tmp_file:
                        tmp_file.write(uploaded_file.read())
                        tmp_file_path = tmp_file.name
                    
                    try:
                        # MP3/M4A/OGG 파일인 경우 WAV로 변환
                        if file_extension.lower() in ['mp3', 'm4a', 'ogg']:
                            audio = AudioSegment.from_file(tmp_file_path, format=file_extension.lower())
                            wav_path = tmp_file_path.replace(f'.{file_extension}', '.wav')
                            audio.export(wav_path, format='wav')
                            os.unlink(tmp_file_path)
                            tmp_file_path = wav_path
                        
                        # 음성 인식
                        text, success, error = transcribe_audio(tmp_file_path)
                        
                        if success:
                            st.session_state.recognized_text = text
                            st.session_state.audio_generated = False
                            st.success("✅ 음성 분석이 완료되었습니다!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(f"❌ {error}")
                            st.session_state.recognized_text = None
                    finally:
                        # 임시 파일 삭제
                        if os.path.exists(tmp_file_path):
                            os.unlink(tmp_file_path)
        else:
            st.info("📌 위에서 음성 파일을 선택해주세요.")

with col2:
    st.header("📝 분석 결과 & 정확한 발음")
    
    if st.session_state.recognized_text:
        # 분석된 텍스트 표시
        st.success("✅ 인식된 텍스트:")
        st.markdown(f"### {st.session_state.recognized_text}")
        
        # 텍스트 정보
        text_length = len(st.session_state.recognized_text)
        word_count = len(st.session_state.recognized_text.split())
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("총 글자 수", f"{text_length}자")
        with col_b:
            st.metric("단어 수", f"{word_count}개")
        
        st.divider()
        
        # 음성 속도 선택
        st.write("### 🔊 정확한 발음으로 듣기")
        speed_option = st.radio(
            "음성 속도 선택:",
            options=['normal', 'slow'],
            format_func=lambda x: '보통 속도' if x == 'normal' else '느린 속도 (학습용)',
            horizontal=True
        )
        
        # 음성 생성 버튼
        if st.button("🔊 정확한 발음으로 읽어주기", type="primary", use_container_width=True):
            with st.spinner("🎵 음성을 생성 중입니다..."):
                audio_data, success, error = text_to_speech(
                    st.session_state.recognized_text, 
                    speed=speed_option
                )
                
                if success:
                    st.session_state.audio_data = audio_data
                    st.session_state.audio_generated = True
                    st.rerun()
                else:
                    st.error(f"❌ {error}")
        
        # 생성된 음성 재생 및 다운로드
        if st.session_state.audio_generated and 'audio_data' in st.session_state:
            st.success("✅ 음성 생성 완료!")
            
            # 오디오 재생
            st.audio(st.session_state.audio_data, format='audio/mp3')
            
            # 다운로드 버튼
            st.download_button(
                label="💾 음성 파일 다운로드 (MP3)",
                data=st.session_state.audio_data,
                file_name=f"korean_pronunciation_{st.session_state.recognized_text[:10]}.mp3",
                mime="audio/mp3",
                use_container_width=True
            )
            
            # 재설정 버튼
            if st.button("🔄 새로운 음성 입력하기", use_container_width=True):
                st.session_state.recognized_text = None
                st.session_state.audio_generated = False
                if 'audio_data' in st.session_state:
                    del st.session_state.audio_data
                st.rerun()
    else:
        st.info("👈 왼쪽에서 음성을 입력하고 '음성 분석하기' 버튼을 눌러주세요.")
        
        # 사용 방법 안내
        with st.expander("💡 사용 방법", expanded=True):
            st.markdown("""
            ### 📖 앱 사용 가이드
            
            #### 1️⃣ 음성 입력
            - **마이크 녹음**: 
              - 🔴 '녹음 시작/중지' 버튼을 클릭하여 녹음
              - 명확하게 한국어로 말하세요
              - 녹음을 완료하면 다시 버튼을 눌러 중지
              - 조용한 환경에서 녹음하면 더 정확합니다
            
            - **파일 업로드**: 
              - WAV, MP3, OGG, M4A 파일 지원
              - 음질이 좋을수록 인식률이 높아집니다
            
            #### 2️⃣ 음성 분석
            - 녹음 완료 또는 파일 업로드 후
            - **🚀 '분석 시작하기' 버튼을 클릭**
            - Google Speech Recognition으로 텍스트 변환
            - 분석된 텍스트가 오른쪽에 표시됩니다
            
            #### 3️⃣ 정확한 발음 듣기
            - 음성 속도를 선택 (보통/느림)
            - '🔊 정확한 발음으로 읽어주기' 버튼 클릭
            - Google TTS로 정확한 한국어 발음 생성
            - 바로 재생하거나 MP3 파일로 다운로드
            
            #### 💡 팁
            - **학습용**: 느린 속도로 들으며 발음 연습
            - **확인용**: 보통 속도로 자연스러운 발음 확인
            - **비교**: 본인 음성과 생성된 음성을 비교하며 발음 교정
            """)

# 하단 정보
st.divider()
st.caption("ℹ️ 이 앱은 Google Speech Recognition과 Google Text-to-Speech(gTTS)를 사용합니다. 인터넷 연결이 필요합니다.")

# 사이드바에 통계 및 정보
with st.sidebar:
    st.header("📊 앱 정보")
    st.markdown("""
    ### 🎯 주요 기능
    - 🎤 음성 인식 (한국어)
    - 📝 텍스트 분석
    - 🔊 정확한 발음 재생
    - 💾 음성 파일 다운로드
    
    ### 🛠️ 기술 스택
    - **음성 인식**: Google Speech Recognition
    - **음성 합성**: Google TTS (gTTS)
    - **오디오 처리**: PyDub, SoundFile
    - **녹음**: audio-recorder-streamlit
    
    ### 📌 지원 형식
    - **입력**: WAV, MP3, OGG, M4A
    - **출력**: MP3
    """)
    
    if st.session_state.recognized_text:
        st.success("✅ 분석 완료")
        if st.session_state.audio_generated:
            st.success("✅ 음성 생성 완료")
    else:
        st.info("대기 중...")

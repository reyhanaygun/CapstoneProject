import os
import json
import re
from datetime import datetime, timezone
from typing import List, Dict, Any

import streamlit as st
import pandas as pd
import httpx
import plotly.express as px
import plotly.graph_objects as go
import random # Added for random.choice

# Streamlit config MUST be the first Streamlit command
st.set_page_config(
    page_title="Duygu Günlüğüm", 
    page_icon="📝", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
:root {
    --primary-text-color: #2c3e50; /* Darker text for titles */
    --secondary-text-color: #34495e; /* Slightly lighter text for body */
    --background-color-light: #f8f9fa; /* Light background */
    --background-color-dark: #ecf0f1; /* Slightly darker for sidebar/containers */
    --accent-color: #3498db; /* Blue accent */
    --success-color: #2ecc71; /* Green for success */
    --button-hover-color: #27ae60; /* Darker green on hover */
    --border-color: #e0e0e0; /* Light grey border */
    --shadow-color: rgba(0, 0, 0, 0.08); /* Soft shadow */
    --font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
}

body {
    color: var(--secondary-text-color);
    font-family: var(--font-family);
    line-height: 1.6;
}

.stApp {
    background-color: var(--background-color-light);
    padding: 0; /* remove extra padding to allow full-width containers */
}

/* Make main container full-width */
.block-container {
    max-width: 100% !important;
    padding-left: 24px;
    padding-right: 24px;
}

.stTextArea > label {
    color: var(--primary-text-color);
    font-weight: 600;
    font-size: 1.1em;
    margin-bottom: 5px;
}

.stTextArea > div > div > textarea {
    background-color: white;
    border: 1px solid var(--border-color);
    border-radius: 12px;
    color: var(--secondary-text-color);
    font-size: 16px;
    padding: 15px;
    line-height: 1.5;
    box-shadow: 0 2px 5px var(--shadow-color);
    transition: all 0.3s ease;
}

.stTextArea > div > div > textarea:focus {
    border-color: var(--accent-color);
    outline: none;
    box-shadow: 0 4px 8px var(--shadow-color);
}

.stButton > button {
    background-color: var(--success-color);
    color: white;
    border-radius: 10px;
    border: none;
    padding: 12px 24px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 6px var(--shadow-color);
}

.stButton > button:hover {
    background-color: var(--button-hover-color);
    transform: translateY(-2px);
    box-shadow: 0 6px 8px var(--shadow-color);
}

.stButton > button:disabled {
    background-color: #bdc3c7;
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
}

h1, h2, h3, h4, h5, h6 {
    color: var(--primary-text-color);
    font-weight: 700;
    margin-bottom: 0.8em;
    padding-top: 0.5em; /* Add some padding above titles */
}

.stMarkdown {
    color: var(--secondary-text-color);
    line-height: 1.7;
}

/* Custom alert styles */
.custom-success {
    background-color: #e8f8f0;
    border: 1px solid #1e8e5a;
    color: #1e6f4a;
    padding: 14px 16px;
    border-radius: 10px;
    box-shadow: 0 2px 5px var(--shadow-color);
}
.custom-info {
    background-color: #eaf4fe;
    border: 1px solid #1f6fb2;
    color: #154c79;
    padding: 14px 16px;
    border-radius: 10px;
    box-shadow: 0 2px 5px var(--shadow-color);
}
/* High-contrast note */
.custom-note {
    background-color: #fff7e6;
    border: 1px solid #faad14;
    color: #8c6d1f;
    padding: 14px 16px;
    border-radius: 10px;
    box-shadow: 0 2px 5px var(--shadow-color);
}

/* Sidebar styling */
.stSidebar > div:first-child {
    background-color: var(--background-color-dark);
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 8px var(--shadow-color);
}

/* Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px; /* Space between tabs */
}

.stTabs [data-baseweb="tab"] {
    background-color: white;
    border-radius: 10px;
    padding: 10px 20px;
    transition: all 0.2s ease;
    box-shadow: 0 2px 4px var(--shadow-color);
    color: var(--primary-text-color);
    font-weight: 500;
}

.stTabs [data-baseweb="tab"]:hover {
    background-color: rgba(52, 152, 219, 0.1);
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: var(--accent-color);
    color: white;
    font-weight: 600;
    box-shadow: 0 4px 8px rgba(52, 152, 219, 0.3);
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Config & Credentials
# -----------------------------

def _has_local_secrets_file() -> bool:
    home_path = os.path.join(os.path.expanduser("~"), ".streamlit", "secrets.toml")
    proj_path = os.path.join(os.getcwd(), ".streamlit", "secrets.toml")
    return os.path.exists(home_path) or os.path.exists(proj_path)


def get_secret(key: str, default: str = "") -> str:
    env_value = os.getenv(key)
    if env_value not in (None, ""):
        return env_value
    # Only try st.secrets if a secrets.toml exists to avoid noisy warnings
    if _has_local_secrets_file():
        try:
            return st.secrets.get(key, default)  # type: ignore[attr-defined]
        except Exception:
            return default
    return default


GOOGLE_API_KEY: str = get_secret("GOOGLE_API_KEY", "")
FIREBASE_SERVICE_ACCOUNT_JSON: str = get_secret("FIREBASE_SERVICE_ACCOUNT_JSON", "")
FIREBASE_PROJECT_ID: str = get_secret("FIREBASE_PROJECT_ID", "")
FIREBASE_CLIENT_EMAIL: str = get_secret("FIREBASE_CLIENT_EMAIL", "")
FIREBASE_PRIVATE_KEY: str = get_secret("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n") if get_secret("FIREBASE_PRIVATE_KEY") else ""


# -----------------------------
# Firestore init
# -----------------------------

def init_firestore_client():
    import firebase_admin
    from firebase_admin import credentials, firestore

    if firebase_admin._apps:  # already initialized
        return firestore.client()

    cred = None
    if FIREBASE_SERVICE_ACCOUNT_JSON:
        try:
            data = json.loads(FIREBASE_SERVICE_ACCOUNT_JSON)
            cred = credentials.Certificate(data)
        except Exception:
            # If provided as file path (local dev convenience)
            if os.path.exists(FIREBASE_SERVICE_ACCOUNT_JSON):
                cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT_JSON)
            else:
                raise
    elif FIREBASE_PROJECT_ID and FIREBASE_CLIENT_EMAIL and FIREBASE_PRIVATE_KEY:
        service_account_info = {
            "type": "service_account",
            "project_id": FIREBASE_PROJECT_ID,
            "private_key_id": "dummy",
            "private_key": FIREBASE_PRIVATE_KEY,
            "client_email": FIREBASE_CLIENT_EMAIL,
            "client_id": "dummy",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": f"https://www.googleapis.com/robot/v1/metadata/x509/{FIREBASE_CLIENT_EMAIL}",
        }
        cred = credentials.Certificate(service_account_info)
    else:
        # last resort: local file at backend/service-account.json (dev only)
        candidate = os.path.join("backend", "service-account.json")
        if os.path.exists(candidate):
            cred = credentials.Certificate(candidate)
        else:
            raise RuntimeError("Firebase service account credentials are not configured for Streamlit app")

    firebase_admin.initialize_app(cred)
    return firestore.client()


# -----------------------------
# Sentiment Analysis
# -----------------------------

API_URL = "https://language.googleapis.com/v1/documents:analyzeSentiment"


def _analyze_sentiment(text: str) -> Dict[str, Any]:
    if not text.strip():
        return {"documentSentiment": {"score": 0.0, "magnitude": 0.0}}

    # Genişletilmiş ve detaylı duygu sözlüğü
    sentiment_lexicon = {
        "positive": {
            "joy": ["mutlu", "keyifli", "heyecanlı", "güzel", "harika", "memnun", "övünç", "başarılı"],
            "hope": ["umutlu", "olumlu", "iyimser", "desteklenmiş", "güvenli"],
            "calm": ["sakin", "rahat", "huzurlu", "dengeli", "tatmin"],
            "interest": ["ilginç", "merak", "dikkat", "keşfetmek"]
        },
        "negative": {
            "sad": ["üzgün", "mutsuz", "kötü", "hayal kırıklığı", "endişeli"],
            "anger": ["sinirli", "öfkeli", "rahatsız", "gergin", "kızgın"],
            "fear": ["korku", "tedirgin", "kaygılı", "stresli", "panik"],
            "boredom": ["sıkıcı", "monoton", "yorucu", "can sıkıcı"]
        }
    }

    # Gelişmiş tokenizer: Türkçe karakterleri ve duygu ifadelerini destekle
    def tokenize(text):
        # Noktalama işaretlerini ve özel karakterleri kaldır
        text = re.sub(r'[^\w\sğüşöçıĞÜŞÖÇİ]', '', text.lower())
        return text.split()

    tokens = tokenize(text)
    
    # Duygu puanlaması
    sentiment_hits = {
        "positive": {
            "total": 0,
            "categories": {cat: 0 for cat in sentiment_lexicon["positive"]}
        },
        "negative": {
            "total": 0,
            "categories": {cat: 0 for cat in sentiment_lexicon["negative"]}
        }
    }

    # Detaylı kelime taraması
    for token in tokens:
        for category, words in sentiment_lexicon["positive"].items():
            if token in words:
                sentiment_hits["positive"]["total"] += 1
                sentiment_hits["positive"]["categories"][category] += 1
        
        for category, words in sentiment_lexicon["negative"].items():
            if token in words:
                sentiment_hits["negative"]["total"] += 1
                sentiment_hits["negative"]["categories"][category] += 1

    # Bağlamsal analiz için ek kontroller
    context_modifiers = {
        "positive": ["çok", "fazla", "gerçekten", "kesinlikle"],
        "negative": ["hiç", "değil", "kötü", "zor"]
    }

    # Bağlam modifikatörleri için kontrol
    for i, token in enumerate(tokens):
        if token in context_modifiers["positive"]:
            if i+1 < len(tokens):
                sentiment_hits["positive"]["total"] += 1
        elif token in context_modifiers["negative"]:
            if i+1 < len(tokens):
                sentiment_hits["negative"]["total"] += 1

    # Gelişmiş puanlama
    total_hits = sentiment_hits["positive"]["total"] + sentiment_hits["negative"]["total"]
    
    if total_hits == 0:
        # Genel metin analizi
        if any(word in text.lower() for word in ["kitap", "kahve", "yağmur"]):
            # Nötr ama olumlu çağrışımlı kelimeler
            return {"documentSentiment": {"score": 0.2, "magnitude": 0.3}}
        return {"documentSentiment": {"score": 0.0, "magnitude": 0.0}}

    # Daha hassas puanlama
    score = (sentiment_hits["positive"]["total"] - sentiment_hits["negative"]["total"]) / total_hits
    magnitude = min(1.0, total_hits / len(tokens))

    return {
        "documentSentiment": {
            "score": score,
            "magnitude": magnitude,
            "positive_hits": sentiment_hits["positive"]["total"],
            "negative_hits": sentiment_hits["negative"]["total"],
            "positive_categories": sentiment_hits["positive"]["categories"],
            "negative_categories": sentiment_hits["negative"]["categories"]
        }
    }

def analyze_sentiment(text: str) -> Dict[str, Any]:
    return _analyze_sentiment(text)


# Günlük yorumu ve tavsiye fonksiyonu
def generate_journal_advice(text: str, sentiment_score: float) -> str:
    """
    Generates personalized journal advice based on text content and sentiment.
    
    Args:
        text (str): User's journal entry text
        sentiment_score (float): Sentiment score of the entry
    
    Returns:
        str: Personalized advice
    """
    # Normalize text and convert to lowercase
    text_lower = str(text).lower()
    
    # Emotion and context keywords
    emotion_keywords = {
        "stress": ["stres", "gergin", "endişe", "kaygı", "baskı", "yorgun", "zor"],
        "work": ["iş", "çalışma", "proje", "toplantı", "iş yükü", "performans"],
        "relationship": ["ilişki", "aşk", "arkadaş", "aile", "çatışma", "iletişim"],
        "health": ["sağlık", "hasta", "ağrı", "yorgunluk", "beslenme", "spor"],
        "personal_growth": ["hedef", "gelişim", "öğrenme", "beceri", "eğitim"],
        "happiness": ["mutlu", "keyif", "heyecan", "başarı", "övünç"],
        "sadness": ["üzgün", "mutsuz", "hayal kırıklığı", "keder", "yalnız"],
        "anger": ["sinir", "öfke", "kızgın", "rahatsız", "gergin"]
    }
    
    # Advice collections
    advice_collections = {
        "stress": [
            "Stresle başa çıkmak için günde 10 dakika nefes egzersizi yapabilirsin.",
            "Kendinize küçük molalar vermek stresi azaltmada çok etkili olabilir.",
            "Düzenli uyku ve dengeli beslenme stres yönetiminde kritik öneme sahip.",
            "Meditasyon veya yoga gibi rahatlama teknikleri denenebilir.",
            "Günlük aktivitelerinizi önceliklendirin ve gereksiz yükleri atın."
        ],
        "work": [
            "İş hedeflerinizi küçük, yönetilebilir parçalara ayırmayı deneyin.",
            "Zaman yönetimi ve planlama becerilerinizi geliştirmek için araçlar kullanabilirsiniz.",
            "Düzenli aralar vermek ve mola almak iş verimliliğini artırır.",
            "İş-yaşam dengesine özen gösterin ve kendinize zaman ayırın.",
            "Profesyonel gelişim için sürekli öğrenmeye açık olun."
        ],
        "relationship": [
            "İletişimde açık ve dürüst olmak ilişkilerin temelini oluşturur.",
            "Empati kurmak ve karşı tarafı anlamaya çalışmak çok önemli.",
            "Çatışmaları yapıcı bir şekilde çözmek için dinleme becerilerinizi geliştirin.",
            "İlişkilerinize zaman ve emek ayırın, karşılıklı saygı ve anlayış önemli.",
            "Duygularınızı ifade etmekten çekinmeyin."
        ],
        "health": [
            "Düzenli fiziksel aktivite hem fiziksel hem de zihinsel sağlığı destekler.",
            "Sağlıklı ve dengeli beslenmeye özen gösterin.",
            "Yeterli ve kaliteli uyku sağlığınız için çok önemli.",
            "Düzenli sağlık kontrolleri ihmal edilmemeli.",
            "Stresi azaltmak için düzenli egzersiz ve spor yapın."
        ],
        "personal_growth": [
            "Sürekli öğrenme ve gelişime açık olun.",
            "Kendinize küçük, ulaşılabilir hedefler koyun.",
            "Yeni beceriler edinmek için fırsatları değerlendirin.",
            "Kişisel gelişim kitapları ve podcastleri dinleyebilirsiniz.",
            "Hatalardan ders almak ve olumlu yaklaşmak önemli."
        ],
        "happiness": [
            "Küçük mutlulukların farkına varın ve onları kutlayın.",
            "Minnettarlık günlüğü tutarak olumlu düşünmeyi pekiştirebilirsiniz.",
            "Kendinize nazik davranın ve başarılarınızın tadını çıkarın.",
            "Sevdiğiniz aktivitelere zaman ayırın.",
            "Pozitif insanlarla vakit geçirin."
        ],
        "sadness": [
            "Duygularınızı kabul edin ve yargılamayın.",
            "Güvendiğiniz biriyle konuşmak rahatlatıcı olabilir.",
            "Kendine şefkat göster ve iyileşme sürecine izin ver.",
            "Profesyonel destek almaktan çekinmeyin.",
            "Günlük tutmaya devam edin, duygusal farkındalığınızı artırın."
        ],
        "anger": [
            "Öfkenizi sağlıklı bir şekilde ifade etmenin yollarını bulun.",
            "Derin nefes teknikleri ve meditasyon öfkeyi yönetmede yardımcı olabilir.",
            "Öfke tetikleyicilerinizi tanıyın ve onlarla başa çıkma stratejileri geliştirin.",
            "Fiziksel aktivite ve spor öfkeyi boşaltmada etkili olabilir.",
            "Gerekirse profesyonel destek almayı düşünün."
        ]
    }
    
    # Detect context and emotion
    detected_contexts = []
    for context, keywords in emotion_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            detected_contexts.append(context)
    
    # Fallback advice if no specific context detected
    fallback_advice = [
        "Her gün küçük adımlarla ilerlemek, büyük değişimlerin anahtarıdır.",
        "Kendinize nazik davranın. Duygularınız geçicidir, potansiyeliniz kalıcı.",
        "Günlük tutmaya devam edin, bu size iyi geliyor.",
        "Kendinizi anlamak, kendini geliştirmenin ilk adımıdır.",
        "Her deneyim bir öğrenme fırsatıdır."
    ]
    
    # Sentiment-based advice selection
    if sentiment_score > 0.5:
        # Very positive sentiment
        advice_pool = [
            advice for context in detected_contexts 
            for advice in advice_collections.get(context, []) + fallback_advice
        ] or fallback_advice
    elif sentiment_score > 0:
        # Slightly positive sentiment
        advice_pool = [
            advice for context in detected_contexts 
            for advice in advice_collections.get(context, []) + fallback_advice
        ] or fallback_advice
    elif sentiment_score == 0:
        # Neutral sentiment
        advice_pool = [
            advice for context in detected_contexts 
            for advice in advice_collections.get(context, []) + fallback_advice
        ] or fallback_advice
    elif sentiment_score > -0.5:
        # Slightly negative sentiment
        advice_pool = [
            advice for context in detected_contexts 
            for advice in advice_collections.get("sadness", []) + 
                         advice_collections.get("stress", []) + 
                         fallback_advice
        ]
    else:
        # Very negative sentiment
        advice_pool = [
            advice for context in detected_contexts 
            for advice in advice_collections.get("sadness", []) + 
                         advice_collections.get("stress", []) + 
                         advice_collections.get("anger", []) + 
                         fallback_advice
        ]
    
    # Ensure unique advice
    unique_advice = list(dict.fromkeys(advice_pool))
    
    # Select a random advice, prioritizing context-specific ones
    return random.choice(unique_advice[:5] or unique_advice)


# -----------------------------
# UI
# -----------------------------

st.title("🌈 Duygu Günlüğüm")
st.markdown("Duygularını takip et, analiz et ve kendini daha iyi anla.")

with st.sidebar:
    st.markdown("## 🔐 Kullanıcı Ayarları")
    user_id = st.text_input("Kullanıcı Kimliği", value="", help="Ruh halinizi takip etmek için benzersiz bir kimlik")
    st.markdown("---")
    st.markdown("### 💡 Ruh Halini Takip Etme İpuçları")
    st.markdown("""
    - Her gün kısa da olsa yaz; alışkanlık oluştur.
    - Duygularını ve yoğunluğunu (0–10) not et.
    - Olay–Duygu–Düşünce bağlantısını yaz.
    - Uyku, beslenme ve hareketini kısaca not al; tetikleyicileri fark et.
    - Günün olumlu 1 küçük anını yaz (minnettarlık).
    - Haftalık geri bakış yap; kalıpları ve küçük bir hedefi belirle.
    """)

db = None
try:
    db = init_firestore_client()
except Exception as exc:
    st.error(f"Firestore initialization failed: {exc}")
    st.error(f"Firebase config details:\n"
             f"Project ID: {FIREBASE_PROJECT_ID}\n"
             f"Client Email: {FIREBASE_CLIENT_EMAIL}\n"
             f"Service Account JSON: {'Present' if FIREBASE_SERVICE_ACCOUNT_JSON else 'Missing'}")

# Yeni fonksiyon: İyi Olma Hali Önerileri
def get_wellness_tips() -> Dict[str, List[str]]:
    return {
        "Kaliteli Uyku İçin Öneriler": [
            "Her gün aynı saatte yatıp kalk",
            "Uyumadan 1 saat önce elektronik cihazlardan uzak dur",
            "Yatak odanı serin ve karanlık tut",
            "Uyku öncesi rahatlatıcı müzik dinle",
            "Gün içinde düzenli egzersiz yap",
            "Akşam kafein ve alkol tüketimini sınırla"
        ],
        "Günlük Meditasyon Pratikleri": [
            "Her gün 10-15 dakika sessiz bir yerde nefes egzersizi yap",
            "Sabah uyanınca 5 dakika mindfulness meditasyonu",
            "Günün stresli anlarında kısa nefes egzersizleri",
            "Meditasyon uygulamaları kullan (Headspace, Calm)",
            "Doğada veya sessiz bir ortamda meditasyon yap"
        ],
        "Günlük Tutmanın Faydaları": [
            "Duygularını ve düşüncelerini düzenli olarak kaydet",
            "İç görü ve öz farkındalık kazanmaya yardımcı olur",
            "Stresi azaltır ve duygusal boşalım sağlar",
            "Kişisel gelişimi ve hedef belirlemeyi kolaylaştırır",
            "Psikolojik sağlığı destekler",
            "Geçmiş deneyimlerden ders çıkarmaya yardımcı olur"
        ],
        "Duygusal Sağlık İçin Günlük Rutinler": [
            "Her gün en az 30 dakika fiziksel aktivite",
            "Sosyal ilişkilerini güçlendir ve destekleyici insanlarla vakit geçir",
            "Düzenli olarak profesyonel destek al",
            "Kendine merhamet göster ve olumlu iç konuşmalar yap",
            "Hobilerini ve keyif aldığın aktiviteleri sürdür"
        ]
    }

# Revert to previous tab configuration
tab1, tab2, tab3 = st.tabs(["📝 Günlük", "📊 Analiz", "💡 İyi Olma Rehberi"])

with tab1:
    st.subheader("📝 Günlük Girişi")
    text = st.text_area(
        "Bugün nasıl hissediyorsun?", 
        height=200, 
        placeholder="Duygularını ve düşüncelerini yaz...",
        help="Detaylı ve samimi bir şekilde yaz"
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        submit = st.button("Analiz Et & Kaydet", type="primary", use_container_width=True, disabled=not (db and user_id and text.strip()))
    with col2:
        st.write("")

    if submit and db and user_id and text.strip():
        try:
            analysis = analyze_sentiment(text)
            score = float(analysis.get("documentSentiment", {}).get("score", 0.0))
            magnitude = float(analysis.get("documentSentiment", {}).get("magnitude", 0.0))

            # Günlük yorumu ve tavsiyesi
            journal_advice = generate_journal_advice(text, score)

            entry = {
                "userId": user_id,
                "text": text,
                "sentimentScore": score,
                "sentimentMagnitude": magnitude,
                "createdAt": datetime.now(timezone.utc),
                "advice": journal_advice  # Yeni eklenen alan
            }
            
            try:
                doc_ref = db.collection("entries").document()
                doc_ref.set(entry)
                st.markdown("<div class='custom-success'>Günlüğünüz kaydedildi. ✅</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='custom-info'><strong>🌈 Kısa yorum ve öneri:</strong><br/>{journal_advice}</div>", unsafe_allow_html=True)
            except Exception:
                st.markdown("<div class='custom-error'>Kayıt sırasında bir hata oluştu. Lütfen daha sonra tekrar deneyin.</div>", unsafe_allow_html=True)
        except Exception as analysis_exc:
            st.error(f"Sentiment analysis failed: {analysis_exc}")


with tab2:
    st.subheader("📊 Zaman İçinde Ruh Hali")
    entries: List[Dict[str, Any]] = []
    if db and user_id:
        try:
            q = db.collection("entries").where("userId", "==", user_id)
            docs = q.stream()
            for doc in docs:
                data = doc.to_dict() or {}
                created_at = data.get("createdAt")
                iso_created = created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at)
                entries.append(
                    {
                        "id": doc.id,
                        "createdAt": iso_created,
                        "sentimentScore": float(data.get("sentimentScore", 0.0)),
                        "sentimentMagnitude": float(data.get("sentimentMagnitude", 0.0)),
                        "text": data.get("text", ""),
                    }
                )
            entries.sort(key=lambda e: e["createdAt"])  # client-side sort
        except Exception as exc:
            st.error(f"Kayıtlar okunamadı: {exc}")

    if entries:
        df = pd.DataFrame(entries)
        df["createdAt"] = pd.to_datetime(df["createdAt"], errors="coerce")
        # Enforce numeric types for reliable sorting and comparisons
        df["sentimentScore"] = pd.to_numeric(df.get("sentimentScore"), errors="coerce")
        df["sentimentMagnitude"] = pd.to_numeric(df.get("sentimentMagnitude"), errors="coerce")
        df = df.dropna(subset=["createdAt", "sentimentScore"]).sort_values("createdAt")

        # Filtreler: tarih aralığı, anahtar kelime, sadece pozitif
        min_d = df["createdAt"].min().date()
        max_d = df["createdAt"].max().date()
        fcol1, fcol2, fcol3 = st.columns([2, 2, 2])
        with fcol1:
            date_range = st.date_input("Tarih aralığı", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        with fcol2:
            keyword = st.text_input("Anahtar kelime (metin içinde)", value="")
        with fcol3:
            only_pos = st.checkbox("Sadece pozitif", value=False)

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = date_range
            df = df[(df["createdAt"].dt.date >= start) & (df["createdAt"].dt.date <= end)]
        if keyword.strip():
            df = df[df["text"].astype(str).str.contains(keyword.strip(), case=False, na=False)]
        if only_pos:
            df = df[df["sentimentScore"] > 0]

        if df.empty:
            st.info("Filtrelerle eşleşen kayıt bulunamadı.")
            st.stop()

        # Sentiment Scatter Plot with Density
        scatter_density = go.Figure()
        
        # Scatter plot with color intensity based on density
        scatter_density.add_trace(go.Scatter(
            x=df['createdAt'], 
            y=df['sentimentScore'], 
            mode='markers',
            marker=dict(
                color=df['sentimentScore'],  # Color based on sentiment score
                colorscale='RdYlGn',  # Red-Yellow-Green color scale
                showscale=True,
                size=10,
                opacity=0.7,
                colorbar=dict(title='Duygu Puanı')
            ),
            text=[f"Tarih: {date.strftime('%d.%m.%Y')}<br>Puan: {score:.2f}<br>Büyüklük: {mag:.2f}" for date, score, mag in zip(df['createdAt'], df['sentimentScore'], df['sentimentMagnitude'])],
            hoverinfo='text',
            name='Duygu Puanları'
        ))
        
        scatter_density.update_layout(
            title='Duygu Puanları Zaman Çizelgesi',
            xaxis_title='Tarih',
            yaxis_title='Duygu Puanı',
            height=450,
            plot_bgcolor='white',
            xaxis=dict(showgrid=True, gridcolor='#ecf0f1'),
            yaxis=dict(showgrid=True, gridcolor='#ecf0f1', range=[-1, 1]),
        )
        
        # Add zero line
        scatter_density.add_hline(y=0, line_dash="dash", line_color="#7f8c8d")
        
        st.plotly_chart(scatter_density, use_container_width=True)

        with st.expander("Kayıtları Göster"):
            full_df = df[["createdAt", "sentimentScore", "sentimentMagnitude", "text"]].copy()
            full_df["Tarih"] = full_df["createdAt"].dt.strftime("%d.%m.%Y %H:%M")
            full_df["Duygu Puanı"] = full_df["sentimentScore"].round(2)
            full_df["Büyüklük"] = full_df["sentimentMagnitude"].round(2)
            full_df["Metin"] = full_df["text"].astype(str).apply(lambda s: (s[:200] + "...") if len(s) > 200 else s)
            
            st.dataframe(
                full_df[["Tarih", "Duygu Puanı", "Büyüklük", "Metin"]],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Kayıt yok. Kullanıcı kimliği girip bir metin kaydetmeyi deneyebilirsin.")


with tab3:
    st.subheader("💡 İyi Olma Hali Rehberi")

    # Scoped CSS for tip cards
    st.markdown(
        """
        <style>
        .tip-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }
        .tip-card { background: #ffffff; border: 1px solid #e6e8eb; border-radius: 12px; padding: 14px 16px; box-shadow: 0 2px 5px rgba(0,0,0,0.06); }
        .tip-title { font-weight: 700; color: #2c3e50; margin-bottom: 6px; }
        .tip-badge { display: inline-block; background: #eaf4fe; color: #1f6fb2; border: 1px solid #1f6fb2; border-radius: 999px; padding: 2px 10px; font-size: 12px; margin-bottom: 8px; }
        .tip-list { margin: 0; padding-left: 18px; color: #34495e; }
        .tip-list li { margin: 4px 0; }
        .section-title { margin-top: 12px; margin-bottom: 8px; color: #2c3e50; font-weight: 700; }
        .template { background: #fcfcfd; border: 1px dashed #d5d8dc; padding: 10px 12px; border-radius: 10px; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Cards grid
    st.markdown("<div class='tip-grid'>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Uyku Hijyeni</div>
          <div class='tip-title'>Daha dinlendirici bir uyku</div>
          <ul class='tip-list'>
            <li>Her gün aynı saatte yat ve kalk.</li>
            <li>Yatmadan 60 dk önce ekranları bırak.</li>
            <li>Odayı serin, karanlık ve sessiz tut.</li>
            <li>Akşam kafein ve ağır yemeklerden kaçın.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Nefes & Meditasyon</div>
          <div class='tip-title'>4–7–8 nefes tekniği (2–4 tur)</div>
          <ul class='tip-list'>
            <li>4 saniye boyunca burundan nefes al.</li>
            <li>7 saniye nefesi tut.</li>
            <li>8 saniyede yavaşça ver.</li>
            <li>Günde 2 kez; stres ve uyku için idealdir.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Günlük Tutma</div>
          <div class='tip-title'>ODD yöntemi: Olay–Duygu–Düşünce</div>
          <ul class='tip-list'>
            <li>Bugün ne oldu? (kısa ve somut)</li>
            <li>Nasıl hissettim? (duygu + yoğunluk 0–10)</li>
            <li>Ne düşündüm / ne öğrendim?</li>
            <li>Yarın için 1 küçük adım.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Hareket & Beslenme</div>
          <div class='tip-title'>Ruh halini dengeleyen rutinler</div>
          <ul class='tip-list'>
            <li>Günde 20–30 dk hafif yürüyüş.</li>
            <li>Her öğünde sebze ve protein ekle.</li>
            <li>Su takibi: 6–8 bardak hedefi.</li>
            <li>Öğleden sonra kısa esneme molaları.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Dijital Detoks</div>
          <div class='tip-title'>Zihni toparlayan mikro molalar</div>
          <ul class='tip-list'>
            <li>Bildirimleri sessize al; odak blokları (25 dk).</li>
            <li>Yemek ve yatak odasında ekran yok.</li>
            <li>Günde 2 kez sosyal medya sınırı (10–15 dk).</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='tip-card'>
          <div class='tip-badge'>Mini Rutin</div>
          <div class='tip-title'>Sabah ve akşam akışı (5–10 dk)</div>
          <ul class='tip-list'>
            <li>Sabah: su iç, 1 dk nefes, günün niyeti.</li>
            <li>Akşam: minnettarlık, 1 dk nefes, telefon yok.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🧭 Günlük Şablonu")
    st.markdown(
        """
        <div class='template'>
        • Bugün olanlar (kısaca): …<br/>
        • Duygular (0–10): …<br/>
        • Düşünceler / çıkarımlar: …<br/>
        • Yarın için küçük hedef: …
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("<div class='custom-note'>💖 Kendinize nazik davranın. Her gün küçük adımlarla ilerlemek yeterlidir.</div>", unsafe_allow_html=True)


st.caption("Ayarlar: Streamlit Cloud'da Settings → Secrets → Add a new secret ile GOOGLE_API_KEY ve Firebase servis hesabını ekleyin.")



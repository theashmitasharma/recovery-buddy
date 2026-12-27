#!/usr/bin/env python3
"""
My Recovery Buddy - A supportive post-surgery recovery web app
Built with Streamlit - Luxury Wellness Aesthetic
"""

import streamlit as st
import json
import os
from datetime import datetime, timedelta
import random

# Page config must be first Streamlit command
st.set_page_config(page_title="My Recovery Buddy", page_icon="🌸", layout="wide")

# Hide Streamlit branding for professional appearance.
# NOTE: the bottom-right "Hosted with Streamlit" badge uses hashed class names
# that change between Streamlit versions, so we target it with WILDCARDS
# ([class*="viewerBadge"]) and by the streamlit.io link it wraps, rather than
# exact class names — those break on every Streamlit upgrade.
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none !important;}
    [data-testid="stToolbar"] {display: none !important;}
    [data-testid="stDecoration"] {display: none !important;}
    [data-testid="stStatusWidget"] {display: none !important;}
    [data-testid="stAppDeployButton"] {display: none !important;}
    [data-testid="stMainMenu"] {display: none !important;}
    #stStreamlitLogo {display: none !important;}
    /* Bottom-right "Hosted with Streamlit" viewer badge (version-proof) */
    [class*="viewerBadge"] {display: none !important;}
    [class*="viewerBadge_container"] {display: none !important;}
    [class*="viewerBadge_link"] {display: none !important;}
    a[href*="streamlit.io"] {display: none !important;}
    a[href*="share.streamlit.io"] {display: none !important;}
    /* Catch-all: any fixed element pinned to the very bottom-right corner */
    .stApp > a[href^="https://streamlit.io"] {display: none !important;}
    /* "Manage app" button — only the owner sees this, but hide it too */
    [data-testid="manage-app-button"] {display: none !important;}
    [data-testid="stAppToolbar"] {display: none !important;}
    .stAppToolbar {display: none !important;}
    [class*="manageAppButton"] {display: none !important;}
    [class*="_profileContainer"] {display: none !important;}
    [class*="_terminalButton"] {display: none !important;}
    /* Any leftover avatar/profile pill the badge may leave behind */
    [class*="profileContainer"], [class*="profilePreview"] {display: none !important;}
</style>
""", unsafe_allow_html=True)

# ---- Mobile-friendly layout + connected bottom tab bar ----
# layout="wide" looks great on a Mac but leaves phones cramped/edge-to-edge.
# We add breathing room on small screens, and build the bottom nav as ONE
# connected segmented bar. The nav is wrapped in st.container(key="bottomnav"),
# so we can target it reliably via the .st-key-bottomnav class (no fragile
# per-button selectors or :has()). We also FORCE it to stay horizontal, since
# Streamlit otherwise stacks columns vertically on narrow phone screens.
st.markdown("""
<style>
    /* ===== Phone layout (narrow screens) — just breathing room ===== */
    @media (max-width: 640px) {
        .block-container { padding: 1rem 1rem 6rem 1rem !important; }
        .stMarkdown p, .stMarkdown li, label { font-size: 1.02rem !important; line-height: 1.55 !important; }
        h1 { font-size: 1.7rem !important; }
        h2 { font-size: 1.4rem !important; }
        h3 { font-size: 1.2rem !important; }
    }

    /* ===== Bottom tab bar: one connected segmented row ===== */
    /* Force the nav's columns to stay in a single horizontal row even on
       phones (overrides Streamlit's default column stacking). */
    .st-key-bottomnav [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 0 !important;
        border: 1px solid #D8E3D8 !important;
        border-radius: 14px !important;
        overflow: hidden !important;
        box-shadow: 0 2px 8px rgba(90,122,90,0.12) !important;
        background: #FFFFFF !important;
    }
    .st-key-bottomnav [data-testid="stColumn"] {
        flex: 1 1 0 !important;
        min-width: 0 !important;     /* defeat Streamlit's mobile min-width:100% (which stacks them) */
        width: auto !important;
        padding: 0 !important;
    }
    /* No internal divider lines — one clean rectangle; the active green fill
       is the only separation. */
    .st-key-bottomnav button {
        width: 100% !important;
        border: none !important;
        border-radius: 0 !important;
        min-height: 50px !important;
        /* Fluid font that shrinks on narrow phones so "Progress"/"History"
           never clip to just the first letter. */
        font-size: clamp(0.6rem, 2.7vw, 0.85rem) !important;
        font-weight: 600 !important;
        white-space: nowrap !important;
        padding: 0.4rem 0.1rem !important;
    }
    /* Active tab: green background, WHITE text */
    .st-key-bottomnav button[kind="primary"],
    .st-key-bottomnav [data-testid="stBaseButton-primary"] {
        background: #5A7A5A !important;
        color: #FFFFFF !important;
    }
    /* Inactive tabs: white background, GREEN text (never invisible) */
    .st-key-bottomnav button[kind="secondary"],
    .st-key-bottomnav [data-testid="stBaseButton-secondary"] {
        background: #FFFFFF !important;
        color: #5A7A5A !important;
    }
    /* Ensure the inner label text inherits the button color (some themes
       force a child color, which caused the white-on-white blank tabs). */
    .st-key-bottomnav button p,
    .st-key-bottomnav button span,
    .st-key-bottomnav button div {
        color: inherit !important;
    }
</style>
""", unsafe_allow_html=True)

# App version
APP_VERSION = "2.0.0"
APP_CREATOR = "Ashmita Sharma"
LAST_MEDICAL_REVIEW = "January 2026"

# ============================================
# TRANSLATIONS / i18n
# ============================================
# Languages the app offers. (code, native label). English first = default.
LANGUAGES = [
    ("en", "English"),
    ("es", "Español"),
    ("zh", "中文"),
    ("fr", "Français"),
    ("ar", "العربية"),
    ("hi", "हिन्दी"),
]
LANG_LABELS = dict(LANGUAGES)
# Right-to-left languages need the whole layout mirrored.
RTL_LANGS = {"ar"}

# Translation table: key -> {lang_code: text}. Covers core UI chrome
# (navigation, disclaimer, settings, onboarding). Any key missing a
# language falls back to English, and any key missing entirely falls
# back to the key itself, so partial coverage never crashes the app.
TRANSLATIONS = {
    # --- Bottom navigation ---
    "nav_home": {"en": "Home", "es": "Inicio", "zh": "主页", "fr": "Accueil", "ar": "الرئيسية", "hi": "होम"},
    "nav_progress": {"en": "Progress", "es": "Progreso", "zh": "进度", "fr": "Progrès", "ar": "التقدم", "hi": "प्रगति"},
    "nav_history": {"en": "History", "es": "Historial", "zh": "历史", "fr": "Historique", "ar": "السجل", "hi": "इतिहास"},
    "nav_more": {"en": "More", "es": "Más", "zh": "更多", "fr": "Plus", "ar": "المزيد", "hi": "और"},
    "emergency": {"en": "📞 Emergency", "es": "📞 Emergencia", "zh": "📞 紧急", "fr": "📞 Urgence", "ar": "📞 طوارئ", "hi": "📞 आपातकाल"},

    # --- Medical disclaimer (first screen everyone sees) ---
    "disc_title": {
        "en": "⚠️ Important Medical Disclaimer", "es": "⚠️ Aviso médico importante",
        "zh": "⚠️ 重要医疗免责声明", "fr": "⚠️ Avertissement médical important",
        "ar": "⚠️ إخلاء مسؤولية طبية هام", "hi": "⚠️ महत्वपूर्ण चिकित्सा अस्वीकरण",
    },
    "disc_warning": {
        "en": "🏥 This app provides **general recovery information only** and is NOT medical advice.",
        "es": "🏥 Esta aplicación ofrece **solo información general de recuperación** y NO es asesoramiento médico.",
        "zh": "🏥 本应用仅提供**一般康复信息**，并非医疗建议。",
        "fr": "🏥 Cette application fournit **uniquement des informations générales de rétablissement** et ne constitue PAS un avis médical.",
        "ar": "🏥 يقدّم هذا التطبيق **معلومات عامة عن التعافي فقط** وليس نصيحة طبية.",
        "hi": "🏥 यह ऐप **केवल सामान्य रिकवरी जानकारी** प्रदान करता है और यह चिकित्सीय सलाह नहीं है।",
    },
    "disc_doesnot": {
        "en": "**My Recovery Buddy does NOT:**", "es": "**My Recovery Buddy NO:**",
        "zh": "**My Recovery Buddy 不会：**", "fr": "**My Recovery Buddy NE :**",
        "ar": "**لا يقوم My Recovery Buddy بما يلي:**", "hi": "**My Recovery Buddy निम्नलिखित नहीं करता:**",
    },
    "disc_b1": {
        "en": "• Provide medical diagnosis or treatment recommendations",
        "es": "• Proporcionar diagnóstico médico ni recomendaciones de tratamiento",
        "zh": "• 提供医疗诊断或治疗建议",
        "fr": "• Fournir un diagnostic médical ou des recommandations de traitement",
        "ar": "• تقديم تشخيص طبي أو توصيات علاجية",
        "hi": "• चिकित्सीय निदान या उपचार संबंधी सिफारिशें प्रदान करना",
    },
    "disc_b2": {
        "en": "• Replace professional medical advice from your surgeon",
        "es": "• Reemplazar el consejo médico profesional de su cirujano",
        "zh": "• 替代您外科医生的专业医疗建议",
        "fr": "• Remplacer les conseils médicaux professionnels de votre chirurgien",
        "ar": "• استبدال النصيحة الطبية المتخصصة من جرّاحك",
        "hi": "• आपके सर्जन की पेशेवर चिकित्सीय सलाह का स्थान लेना",
    },
    "disc_b3": {
        "en": "• Serve as an emergency medical resource",
        "es": "• Servir como recurso médico de emergencia",
        "zh": "• 作为紧急医疗资源",
        "fr": "• Servir de ressource médicale d'urgence",
        "ar": "• العمل كمورد طبي للطوارئ",
        "hi": "• आपातकालीन चिकित्सा संसाधन के रूप में काम करना",
    },
    "disc_consult": {
        "en": "**Always consult your surgeon or healthcare provider** for personalized medical guidance about your recovery.",
        "es": "**Consulte siempre a su cirujano o proveedor de atención médica** para obtener orientación médica personalizada sobre su recuperación.",
        "zh": "**请始终咨询您的外科医生或医疗服务提供者**，以获取有关您康复的个性化医疗指导。",
        "fr": "**Consultez toujours votre chirurgien ou votre professionnel de santé** pour des conseils médicaux personnalisés sur votre rétablissement.",
        "ar": "**استشر دائمًا جرّاحك أو مقدّم الرعاية الصحية** للحصول على إرشادات طبية مخصصة بشأن تعافيك.",
        "hi": "अपनी रिकवरी के बारे में व्यक्तिगत चिकित्सीय मार्गदर्शन के लिए **हमेशा अपने सर्जन या स्वास्थ्य सेवा प्रदाता से परामर्श करें।**",
    },
    "disc_emergency": {
        "en": "🚨 **MEDICAL EMERGENCY?** Call 911 or go to the nearest emergency room immediately.",
        "es": "🚨 **¿EMERGENCIA MÉDICA?** Llame al 911 o acuda de inmediato a la sala de emergencias más cercana.",
        "zh": "🚨 **医疗紧急情况？** 请立即拨打 911 或前往最近的急诊室。",
        "fr": "🚨 **URGENCE MÉDICALE ?** Appelez le 911 ou rendez-vous immédiatement aux urgences les plus proches.",
        "ar": "🚨 **حالة طبية طارئة؟** اتصل بالرقم 911 أو توجّه فورًا إلى أقرب غرفة طوارئ.",
        "hi": "🚨 **चिकित्सीय आपातकाल?** 911 पर कॉल करें या तुरंत निकटतम आपातकालीन कक्ष में जाएँ।",
    },
    "disc_sources": {
        "en": "*Information compiled from board-certified medical sources including the American Society of Plastic Surgeons, Mayo Clinic, Cleveland Clinic, WebMD, and RealSelf.*",
        "es": "*Información recopilada de fuentes médicas certificadas, incluidas la American Society of Plastic Surgeons, Mayo Clinic, Cleveland Clinic, WebMD y RealSelf.*",
        "zh": "*信息汇编自权威认证的医疗来源，包括美国整形外科医师协会、梅奥诊所、克利夫兰诊所、WebMD 和 RealSelf。*",
        "fr": "*Informations compilées à partir de sources médicales certifiées, notamment l'American Society of Plastic Surgeons, Mayo Clinic, Cleveland Clinic, WebMD et RealSelf.*",
        "ar": "*معلومات مجمّعة من مصادر طبية معتمدة تشمل American Society of Plastic Surgeons وMayo Clinic وCleveland Clinic وWebMD وRealSelf.*",
        "hi": "*जानकारी बोर्ड-प्रमाणित चिकित्सा स्रोतों से संकलित की गई है, जिनमें American Society of Plastic Surgeons, Mayo Clinic, Cleveland Clinic, WebMD और RealSelf शामिल हैं।*",
    },
    "disc_accept": {
        "en": "I Understand - Continue to App", "es": "Entiendo: continuar a la aplicación",
        "zh": "我已了解 — 进入应用", "fr": "J'ai compris — continuer vers l'application",
        "ar": "أوافق — المتابعة إلى التطبيق", "hi": "मैं समझता/समझती हूँ — ऐप पर जारी रखें",
    },

    # --- Settings / More ---
    "more_title": {"en": "More", "es": "Más", "zh": "更多", "fr": "Plus", "ar": "المزيد", "hi": "और"},
    "more_subtitle": {
        "en": "Your preferences, data, resources, and help — all in one place.",
        "es": "Tus preferencias, datos, recursos y ayuda, todo en un solo lugar.",
        "zh": "您的偏好设置、数据、资源和帮助，尽在一处。",
        "fr": "Vos préférences, données, ressources et aide, tout au même endroit.",
        "ar": "تفضيلاتك وبياناتك ومواردك والمساعدة، كلها في مكان واحد.",
        "hi": "आपकी प्राथमिकताएँ, डेटा, संसाधन और सहायता — सब एक ही जगह।",
    },
    "appearance": {"en": "Appearance", "es": "Apariencia", "zh": "外观", "fr": "Apparence", "ar": "المظهر", "hi": "रूप-रंग"},
    "language_label": {"en": "Language", "es": "Idioma", "zh": "语言", "fr": "Langue", "ar": "اللغة", "hi": "भाषा"},
    "larger_text": {"en": "Larger text", "es": "Texto más grande", "zh": "更大字体", "fr": "Texte plus grand", "ar": "نص أكبر", "hi": "बड़ा टेक्स्ट"},
    "celebration_style": {"en": "Celebration Style", "es": "Estilo de celebración", "zh": "庆祝样式", "fr": "Style de célébration", "ar": "نمط الاحتفال", "hi": "उत्सव शैली"},
    "reminders_h": {"en": "Reminders", "es": "Recordatorios", "zh": "提醒", "fr": "Rappels", "ar": "التذكيرات", "hi": "अनुस्मारक"},
    "resources_help": {"en": "Resources & Help", "es": "Recursos y ayuda", "zh": "资源与帮助", "fr": "Ressources et aide", "ar": "الموارد والمساعدة", "hi": "संसाधन और सहायता"},
    "symptom_checker_btn": {"en": "Symptom Checker", "es": "Verificador de síntomas", "zh": "症状自查", "fr": "Vérificateur de symptômes", "ar": "فاحص الأعراض", "hi": "लक्षण जांचकर्ता"},
    "surgery_resources_btn": {"en": "Surgery Resources", "es": "Recursos quirúrgicos", "zh": "手术资源", "fr": "Ressources chirurgicales", "ar": "موارد الجراحة", "hi": "सर्जरी संसाधन"},
    "faq_btn": {"en": "FAQ", "es": "Preguntas frecuentes", "zh": "常见问题", "fr": "FAQ", "ar": "الأسئلة الشائعة", "hi": "अक्सर पूछे जाने वाले प्रश्न"},
    "about_btn": {"en": "About My Recovery Buddy", "es": "Acerca de My Recovery Buddy", "zh": "关于 My Recovery Buddy", "fr": "À propos de My Recovery Buddy", "ar": "حول My Recovery Buddy", "hi": "My Recovery Buddy के बारे में"},
    "data_privacy": {"en": "Data & Privacy", "es": "Datos y privacidad", "zh": "数据与隐私", "fr": "Données et confidentialité", "ar": "البيانات والخصوصية", "hi": "डेटा और गोपनीयता"},

    # --- Onboarding / intake ---
    "ob_title_new": {"en": "Let's Get to Know You", "es": "Conozcámonos", "zh": "让我们了解您", "fr": "Faisons connaissance", "ar": "لنتعرّف عليك", "hi": "आइए आपको जानें"},
    "ob_title_edit": {"en": "Edit Your Details", "es": "Edita tus datos", "zh": "编辑您的信息", "fr": "Modifier vos informations", "ar": "عدّل بياناتك", "hi": "अपनी जानकारी संपादित करें"},
    "ob_sub_new": {
        "en": "A few details so I can personalize your recovery. I only ask once, and everything stays on your device.",
        "es": "Algunos datos para personalizar tu recuperación. Solo lo pregunto una vez y todo queda en tu dispositivo.",
        "zh": "填写一些信息，以便为您定制康复计划。我只会询问一次，所有信息都保存在您的设备上。",
        "fr": "Quelques détails pour personnaliser votre rétablissement. Je ne le demande qu'une fois, et tout reste sur votre appareil.",
        "ar": "بعض التفاصيل حتى أخصّص رحلة تعافيك. أسألك مرة واحدة فقط، وكل شيء يبقى على جهازك.",
        "hi": "आपकी रिकवरी को व्यक्तिगत बनाने के लिए कुछ जानकारी। मैं केवल एक बार पूछता हूँ, और सब कुछ आपके डिवाइस पर ही रहता है।",
    },
    "ob_sub_edit": {
        "en": "Update anything that has changed.", "es": "Actualiza lo que haya cambiado.",
        "zh": "更新任何有变化的信息。", "fr": "Mettez à jour tout ce qui a changé.",
        "ar": "حدّث أي شيء تغيّر.", "hi": "जो कुछ भी बदला है उसे अपडेट करें।",
    },
    "ob_name": {"en": "What's your first name?", "es": "¿Cuál es tu nombre?", "zh": "您的名字是？", "fr": "Quel est votre prénom ?", "ar": "ما اسمك الأول؟", "hi": "आपका पहला नाम क्या है?"},
    "ob_age": {"en": "Your age", "es": "Tu edad", "zh": "您的年龄", "fr": "Votre âge", "ar": "عمرك", "hi": "आपकी उम्र"},
    "ob_surgeon": {"en": "Your surgeon's name", "es": "Nombre de tu cirujano", "zh": "您外科医生的姓名", "fr": "Le nom de votre chirurgien", "ar": "اسم جرّاحك", "hi": "आपके सर्जन का नाम"},
    "ob_surgery_date": {"en": "Surgery date", "es": "Fecha de la cirugía", "zh": "手术日期", "fr": "Date de l'opération", "ar": "تاريخ الجراحة", "hi": "सर्जरी की तारीख"},
    "ob_procedure": {"en": "Which procedure did you have?", "es": "¿Qué procedimiento te realizaron?", "zh": "您做了哪种手术？", "fr": "Quelle intervention avez-vous eue ?", "ar": "ما الإجراء الذي خضعت له؟", "hi": "आपकी कौन-सी प्रक्रिया हुई थी?"},
    "ob_start": {"en": "Start My Recovery 🌸", "es": "Comenzar mi recuperación 🌸", "zh": "开始我的康复 🌸", "fr": "Commencer mon rétablissement 🌸", "ar": "ابدأ تعافيي 🌸", "hi": "मेरी रिकवरी शुरू करें 🌸"},
    "ob_save": {"en": "Save & Continue 🌸", "es": "Guardar y continuar 🌸", "zh": "保存并继续 🌸", "fr": "Enregistrer et continuer 🌸", "ar": "حفظ ومتابعة 🌸", "hi": "सहेजें और जारी रखें 🌸"},
    "ob_name_error": {
        "en": "Please enter your first name so I know what to call you.",
        "es": "Ingresa tu nombre para saber cómo llamarte.",
        "zh": "请输入您的名字，以便我知道如何称呼您。",
        "fr": "Veuillez saisir votre prénom pour que je sache comment vous appeler.",
        "ar": "من فضلك أدخل اسمك الأول حتى أعرف كيف أناديك.",
        "hi": "कृपया अपना पहला नाम दर्ज करें ताकि मुझे पता चले कि आपको क्या कहकर बुलाऊँ।",
    },

    # --- Time-based greeting ({name}) ---
    "greet_morning": {"en": "Good morning, {name}! How are you feeling today? ☀️", "es": "¡Buenos días, {name}! ¿Cómo te sientes hoy? ☀️", "zh": "早上好，{name}！今天感觉怎么样？☀️", "fr": "Bonjour, {name} ! Comment vous sentez-vous aujourd'hui ? ☀️", "ar": "صباح الخير يا {name}! كيف تشعر اليوم؟ ☀️", "hi": "सुप्रभात, {name}! आज आप कैसा महसूस कर रहे हैं? ☀️"},
    "greet_afternoon": {"en": "Good afternoon, {name}! Hope you're having a gentle day 🌸", "es": "¡Buenas tardes, {name}! Espero que tengas un día tranquilo 🌸", "zh": "下午好，{name}！希望你今天过得平静 🌸", "fr": "Bon après-midi, {name} ! J'espère que votre journée est douce 🌸", "ar": "مساء الخير يا {name}! أتمنى أن يكون يومك لطيفًا 🌸", "hi": "नमस्कार, {name}! आशा है आपका दिन सुकून भरा हो 🌸"},
    "greet_evening": {"en": "Good evening, {name}! Time to rest and heal 🌙", "es": "¡Buenas noches, {name}! Es hora de descansar y sanar 🌙", "zh": "晚上好，{name}！该休息和康复了 🌙", "fr": "Bonsoir, {name} ! Il est temps de vous reposer et de guérir 🌙", "ar": "مساء الخير يا {name}! حان وقت الراحة والتعافي 🌙", "hi": "शुभ संध्या, {name}! अब आराम करने और ठीक होने का समय है 🌙"},
    "greet_night": {"en": "Hey {name}, remember to get good sleep tonight 💤", "es": "Hola {name}, recuerda dormir bien esta noche 💤", "zh": "嗨 {name}，记得今晚好好睡觉 💤", "fr": "Bonsoir {name}, pensez à bien dormir cette nuit 💤", "ar": "مرحبًا {name}، تذكّر أن تنام جيدًا الليلة 💤", "hi": "अरे {name}, आज रात अच्छी नींद लेना न भूलें 💤"},

    # --- Mascot speech bubbles ---
    "mascot_d3": {"en": "Hang in there! The first few days are the hardest.", "es": "¡Aguanta! Los primeros días son los más difíciles.", "zh": "坚持住！最初几天是最艰难的。", "fr": "Tenez bon ! Les premiers jours sont les plus difficiles.", "ar": "اصمد! الأيام الأولى هي الأصعب.", "hi": "डटे रहें! शुरुआती कुछ दिन सबसे कठिन होते हैं।"},
    "mascot_d7": {"en": "You're doing great! Keep resting!", "es": "¡Lo estás haciendo muy bien! ¡Sigue descansando!", "zh": "你做得很好！继续休息！", "fr": "Vous vous en sortez très bien ! Continuez à vous reposer !", "ar": "أنت تبلي بلاءً حسنًا! واصل الراحة!", "hi": "आप बहुत अच्छा कर रहे हैं! आराम करते रहें!"},
    "mascot_d14": {"en": "Look at you go! Over a week of healing!", "es": "¡Mírate! ¡Más de una semana de recuperación!", "zh": "瞧瞧你！已经康复一周多了！", "fr": "Regardez-vous ! Plus d'une semaine de guérison !", "ar": "انظر إلى تقدمك! أكثر من أسبوع من التعافي!", "hi": "देखो तुम कितना आगे बढ़े! एक हफ्ते से ज़्यादा की रिकवरी!"},
    "mascot_d30": {"en": "Amazing progress! You're a healing superstar!", "es": "¡Un progreso increíble! ¡Eres una estrella de la recuperación!", "zh": "进步惊人！你是康复超级明星！", "fr": "Des progrès incroyables ! Vous êtes une star de la guérison !", "ar": "تقدّم مذهل! أنت نجم في التعافي!", "hi": "शानदार प्रगति! आप रिकवरी के सुपरस्टार हैं!"},
    "mascot_d31": {"en": "Look how far you've come! 🎉", "es": "¡Mira cuánto has avanzado! 🎉", "zh": "看看你走了多远！🎉", "fr": "Regardez le chemin parcouru ! 🎉", "ar": "انظر كم قطعت من طريق! 🎉", "hi": "देखिए आप कितना आगे आ गए हैं! 🎉"},
    "mascot_welcome_back": {"en": "Welcome back to your recovery journey!", "es": "¡Bienvenido de nuevo a tu viaje de recuperación!", "zh": "欢迎回到你的康复之旅！", "fr": "Bienvenue à nouveau dans votre parcours de rétablissement !", "ar": "مرحبًا بعودتك إلى رحلة تعافيك!", "hi": "आपकी रिकवरी यात्रा में फिर से स्वागत है!"},

    # --- Home screen ---
    "home_welcome_title": {"en": "🌸 Welcome to My Recovery Buddy", "es": "🌸 Bienvenido a My Recovery Buddy", "zh": "🌸 欢迎使用 My Recovery Buddy", "fr": "🌸 Bienvenue sur My Recovery Buddy", "ar": "🌸 مرحبًا بك في My Recovery Buddy", "hi": "🌸 My Recovery Buddy में आपका स्वागत है"},
    "home_welcome_sub": {"en": "I'm here to support you through your post-surgery healing journey.", "es": "Estoy aquí para apoyarte en tu recuperación después de la cirugía.", "zh": "我在这里陪伴你度过术后的康复旅程。", "fr": "Je suis là pour vous accompagner dans votre rétablissement après l'opération.", "ar": "أنا هنا لدعمك خلال رحلة تعافيك بعد الجراحة.", "hi": "मैं आपकी सर्जरी के बाद की रिकवरी यात्रा में आपका साथ देने के लिए यहाँ हूँ।"},
    "home_day_of_recovery": {"en": "Day {day} of Recovery", "es": "Día {day} de recuperación", "zh": "康复第 {day} 天", "fr": "Jour {day} du rétablissement", "ar": "اليوم {day} من التعافي", "hi": "रिकवरी का दिन {day}"},
    "metric_last_checkin": {"en": "Last Check-in", "es": "Último registro", "zh": "上次签到", "fr": "Dernier bilan", "ar": "آخر تسجيل", "hi": "पिछली जांच"},
    "metric_streak": {"en": "Streak", "es": "Racha", "zh": "连续天数", "fr": "Série", "ar": "التتابع", "hi": "निरंतरता"},
    "metric_days": {"en": "{n} days", "es": "{n} días", "zh": "{n} 天", "fr": "{n} jours", "ar": "{n} يوم", "hi": "{n} दिन"},
    "when_today": {"en": "today", "es": "hoy", "zh": "今天", "fr": "aujourd'hui", "ar": "اليوم", "hi": "आज"},
    "when_tomorrow": {"en": "tomorrow", "es": "mañana", "zh": "明天", "fr": "demain", "ar": "غدًا", "hi": "कल"},
    "when_in_days": {"en": "in {n} days", "es": "en {n} días", "zh": "{n} 天后", "fr": "dans {n} jours", "ar": "خلال {n} يوم", "hi": "{n} दिन में"},
    "appt_next_label": {"en": "📅 **Next appointment {when}** —", "es": "📅 **Próxima cita {when}** —", "zh": "📅 **下次预约 {when}** —", "fr": "📅 **Prochain rendez-vous {when}** —", "ar": "📅 **الموعد القادم {when}** —", "hi": "📅 **अगली अपॉइंटमेंट {when}** —"},
    "appt_at": {"en": " at {time}", "es": " a las {time}", "zh": " {time}", "fr": " à {time}", "ar": " الساعة {time}", "hi": " {time} बजे"},
    "appt_with": {"en": " with {doc}", "es": " con {doc}", "zh": " 与 {doc}", "fr": " avec {doc}", "ar": " مع {doc}", "hi": " {doc} के साथ"},
    "reminder_checkin": {"en": "📋 You haven't checked in today — tap **Begin Check-In** below to log how you're doing.", "es": "📋 Aún no has registrado hoy — toca **Comenzar registro** abajo para anotar cómo estás.", "zh": "📋 你今天还没有签到——点击下方的**开始签到**来记录你的状态。", "fr": "📋 Vous n'avez pas encore fait votre bilan aujourd'hui — appuyez sur **Commencer le bilan** ci-dessous pour noter comment vous allez.", "ar": "📋 لم تسجّل اليوم بعد — اضغط **ابدأ التسجيل** بالأسفل لتدوين حالتك.", "hi": "📋 आपने आज जांच नहीं की है — नीचे **जांच शुरू करें** दबाकर दर्ज करें कि आप कैसा महसूस कर रहे हैं।"},
    "reminder_meds": {"en": "💊 Still to take today: {names}", "es": "💊 Aún por tomar hoy: {names}", "zh": "💊 今天还需服用：{names}", "fr": "💊 Encore à prendre aujourd'hui : {names}", "ar": "💊 ما زال يجب تناوله اليوم: {names}", "hi": "💊 आज अभी भी लेना बाकी: {names}"},
    "care_tip_label": {"en": "🌿 **Care tip (Day {day}):** ", "es": "🌿 **Consejo de cuidado (Día {day}):** ", "zh": "🌿 **护理提示（第 {day} 天）：** ", "fr": "🌿 **Conseil de soin (Jour {day}) :** ", "ar": "🌿 **نصيحة العناية (اليوم {day}):** ", "hi": "🌿 **देखभाल सुझाव (दिन {day}):** "},
    "concern_contact_btn": {"en": "📞 Contact options", "es": "📞 Opciones de contacto", "zh": "📞 联系方式", "fr": "📞 Options de contact", "ar": "📞 خيارات التواصل", "hi": "📞 संपर्क विकल्प"},
    "home_affirmation_h": {"en": "Today's Affirmation", "es": "Afirmación de hoy", "zh": "今日肯定语", "fr": "Affirmation du jour", "ar": "تأكيد اليوم", "hi": "आज की प्रेरणा"},
    "home_wedo_h": {"en": "What We Do Together", "es": "Lo que hacemos juntos", "zh": "我们一起做的事", "fr": "Ce que nous faisons ensemble", "ar": "ما نقوم به معًا", "hi": "हम मिलकर क्या करते हैं"},
    "home_wedo_1": {"en": "• Check your physical symptoms", "es": "• Revisar tus síntomas físicos", "zh": "• 检查你的身体症状", "fr": "• Vérifier vos symptômes physiques", "ar": "• فحص أعراضك الجسدية", "hi": "• आपके शारीरिक लक्षणों की जांच"},
    "home_wedo_2": {"en": "• Support your emotional wellbeing", "es": "• Apoyar tu bienestar emocional", "zh": "• 支持你的情绪健康", "fr": "• Soutenir votre bien-être émotionnel", "ar": "• دعم صحتك العاطفية", "hi": "• आपकी भावनात्मक भलाई का समर्थन"},
    "home_wedo_3": {"en": "• Provide personalized daily tips", "es": "• Ofrecer consejos diarios personalizados", "zh": "• 提供个性化的每日建议", "fr": "• Fournir des conseils quotidiens personnalisés", "ar": "• تقديم نصائح يومية مخصصة", "hi": "• व्यक्तिगत दैनिक सुझाव देना"},
    "home_wedo_4": {"en": "• Track your healing progress", "es": "• Seguir tu progreso de recuperación", "zh": "• 跟踪你的康复进展", "fr": "• Suivre vos progrès de guérison", "ar": "• متابعة تقدّم تعافيك", "hi": "• आपकी रिकवरी प्रगति को ट्रैक करना"},
    "begin_checkin_btn": {"en": "Begin Check-In", "es": "Comenzar registro", "zh": "开始签到", "fr": "Commencer le bilan", "ar": "ابدأ التسجيل", "hi": "जांच शुरू करें"},
    "tip_of_day_h": {"en": "Tip of the Day", "es": "Consejo del día", "zh": "每日小贴士", "fr": "Astuce du jour", "ar": "نصيحة اليوم", "hi": "आज का सुझाव"},
    "quick_mood_h": {"en": "Quick Mood Check", "es": "Chequeo rápido de ánimo", "zh": "快速心情检查", "fr": "Vérification rapide de l'humeur", "ar": "فحص سريع للمزاج", "hi": "त्वरित मूड जांच"},
    "mood_q": {"en": "How are you feeling right now?", "es": "¿Cómo te sientes ahora mismo?", "zh": "你现在感觉如何？", "fr": "Comment vous sentez-vous en ce moment ?", "ar": "كيف تشعر الآن؟", "hi": "आप अभी कैसा महसूस कर रहे हैं?"},
    "mood_struggling": {"en": "😢 Struggling", "es": "😢 Con dificultad", "zh": "😢 很难受", "fr": "😢 En difficulté", "ar": "😢 أعاني", "hi": "😢 संघर्ष"},
    "mood_okay": {"en": "😐 Okay", "es": "😐 Regular", "zh": "😐 还行", "fr": "😐 Correct", "ar": "😐 لا بأس", "hi": "😐 ठीक-ठाक"},
    "mood_good": {"en": "🙂 Good", "es": "🙂 Bien", "zh": "🙂 不错", "fr": "🙂 Bien", "ar": "🙂 جيد", "hi": "🙂 अच्छा"},
    "mood_great": {"en": "😊 Great", "es": "😊 Genial", "zh": "😊 很好", "fr": "😊 Très bien", "ar": "😊 رائع", "hi": "😊 बहुत बढ़िया"},
    "log_mood_btn": {"en": "Log Mood", "es": "Registrar ánimo", "zh": "记录心情", "fr": "Enregistrer l'humeur", "ar": "سجّل المزاج", "hi": "मूड दर्ज करें"},
    "mood_logged": {"en": "✅ Mood logged: {mood}", "es": "✅ Ánimo registrado: {mood}", "zh": "✅ 心情已记录：{mood}", "fr": "✅ Humeur enregistrée : {mood}", "ar": "✅ تم تسجيل المزاج: {mood}", "hi": "✅ मूड दर्ज किया गया: {mood}"},
    "todays_basics_h": {"en": "Today's Basics", "es": "Lo básico de hoy", "zh": "今日基础事项", "fr": "L'essentiel du jour", "ar": "أساسيات اليوم", "hi": "आज की बुनियादी बातें"},
    "water_today": {"en": "💧 Water today: **{n}** glasses", "es": "💧 Agua hoy: **{n}** vasos", "zh": "💧 今日饮水：**{n}** 杯", "fr": "💧 Eau aujourd'hui : **{n}** verres", "ar": "💧 الماء اليوم: **{n}** أكواب", "hi": "💧 आज पानी: **{n}** गिलास"},
    "add_water_btn": {"en": "➕ Add a glass of water", "es": "➕ Agregar un vaso de agua", "zh": "➕ 添加一杯水", "fr": "➕ Ajouter un verre d'eau", "ar": "➕ أضف كوب ماء", "hi": "➕ एक गिलास पानी जोड़ें"},
    "rested_today": {"en": "😴 Rested well today", "es": "😴 Descansé bien hoy", "zh": "😴 今天休息得好", "fr": "😴 Bien reposé aujourd'hui", "ar": "😴 ارتحت جيدًا اليوم", "hi": "😴 आज अच्छा आराम किया"},
    "home_privacy": {"en": "🔒 **Your data stays on your device** — We don't collect or store your personal information on external servers.", "es": "🔒 **Tus datos permanecen en tu dispositivo** — No recopilamos ni almacenamos tu información personal en servidores externos.", "zh": "🔒 **你的数据只保存在你的设备上** — 我们不会在外部服务器收集或存储你的个人信息。", "fr": "🔒 **Vos données restent sur votre appareil** — Nous ne collectons ni ne stockons vos informations personnelles sur des serveurs externes.", "ar": "🔒 **بياناتك تبقى على جهازك** — نحن لا نجمع أو نخزّن معلوماتك الشخصية على خوادم خارجية.", "hi": "🔒 **आपका डेटा आपके डिवाइस पर ही रहता है** — हम आपकी व्यक्तिगत जानकारी बाहरी सर्वरों पर एकत्र या संग्रहीत नहीं करते।"},
    "home_review_caption": {"en": "📚 Medical information last reviewed: {date}", "es": "📚 Información médica revisada por última vez: {date}", "zh": "📚 医疗信息最后审核时间：{date}", "fr": "📚 Informations médicales revues pour la dernière fois : {date}", "ar": "📚 آخر مراجعة للمعلومات الطبية: {date}", "hi": "📚 चिकित्सा जानकारी की अंतिम समीक्षा: {date}"},
    "home_disclaimer_caption": {"en": "💚 Remember: I'm here to support you, not replace medical advice. Always follow your surgeon's instructions.", "es": "💚 Recuerda: estoy aquí para apoyarte, no para reemplazar el consejo médico. Sigue siempre las instrucciones de tu cirujano.", "zh": "💚 请记住：我在这里支持你，而不是替代医疗建议。请始终遵循外科医生的指示。", "fr": "💚 N'oubliez pas : je suis là pour vous soutenir, pas pour remplacer un avis médical. Suivez toujours les instructions de votre chirurgien.", "ar": "💚 تذكّر: أنا هنا لدعمك، لا لأحلّ محل النصيحة الطبية. اتبع دائمًا تعليمات جرّاحك.", "hi": "💚 याद रखें: मैं आपका साथ देने के लिए हूँ, चिकित्सीय सलाह की जगह लेने के लिए नहीं। हमेशा अपने सर्जन के निर्देशों का पालन करें।"},

    # --- Mood tracker ---
    "mt_title": {"en": "How Are You Feeling?", "es": "¿Cómo te sientes?", "zh": "你感觉如何？", "fr": "Comment vous sentez-vous ?", "ar": "كيف تشعر؟", "hi": "आप कैसा महसूस कर रहे हैं?"},
    "mt_subtitle": {"en": "Track your emotional wellbeing during recovery.", "es": "Haz seguimiento de tu bienestar emocional durante la recuperación.", "zh": "在康复期间记录你的情绪健康。", "fr": "Suivez votre bien-être émotionnel pendant la convalescence.", "ar": "تابع صحتك العاطفية أثناء التعافي.", "hi": "रिकवरी के दौरान अपनी भावनात्मक भलाई को ट्रैक करें।"},
    "mt_selfcare_btn": {"en": "Self-Care Ideas", "es": "Ideas de autocuidado", "zh": "自我关怀建议", "fr": "Idées de soins personnels", "ar": "أفكار للعناية بالذات", "hi": "आत्म-देखभाल के सुझाव"},
    "mt_select": {"en": "Select your mood today:", "es": "Selecciona tu estado de ánimo de hoy:", "zh": "选择你今天的心情：", "fr": "Sélectionnez votre humeur du jour :", "ar": "اختر مزاجك اليوم:", "hi": "आज का अपना मूड चुनें:"},
    "mt_recent": {"en": "Recent Mood History", "es": "Historial reciente de ánimo", "zh": "近期心情记录", "fr": "Historique récent de l'humeur", "ar": "سجل المزاج الأخير", "hi": "हाल का मूड इतिहास"},

    # --- Physical check-in ---
    "pc_title": {"en": "Physical Check-In", "es": "Revisión física", "zh": "身体检查", "fr": "Bilan physique", "ar": "الفحص الجسدي", "hi": "शारीरिक जांच"},
    "pc_subtitle": {"en": "Day {day} — Let's see how your body is healing, {name}.", "es": "Día {day} — Veamos cómo está sanando tu cuerpo, {name}.", "zh": "第 {day} 天——来看看你的身体恢复得怎么样，{name}。", "fr": "Jour {day} — Voyons comment votre corps guérit, {name}.", "ar": "اليوم {day} — لنرَ كيف يتعافى جسدك يا {name}.", "hi": "दिन {day} — देखते हैं आपका शरीर कैसे ठीक हो रहा है, {name}।"},
    "pc_not_diagnosis": {"en": "<strong>Not a Diagnosis Tool:</strong> This check-in helps you track symptoms for your records. It does not diagnose conditions. Always consult your surgeon about any concerns.", "es": "<strong>No es una herramienta de diagnóstico:</strong> Esta revisión te ayuda a registrar síntomas para tu historial. No diagnostica enfermedades. Consulta siempre a tu cirujano ante cualquier inquietud.", "zh": "<strong>这不是诊断工具：</strong>此检查帮助你记录症状以作参考。它不会诊断病情。如有任何疑虑，请务必咨询你的外科医生。", "fr": "<strong>Pas un outil de diagnostic :</strong> Ce bilan vous aide à suivre vos symptômes pour vos dossiers. Il ne diagnostique pas de pathologies. Consultez toujours votre chirurgien en cas de préoccupation.", "ar": "<strong>ليست أداة تشخيص:</strong> يساعدك هذا الفحص على تتبّع الأعراض لسجلّاتك. وهو لا يشخّص الحالات. استشر جرّاحك دائمًا بشأن أي مخاوف.", "hi": "<strong>यह निदान उपकरण नहीं है:</strong> यह जांच आपके रिकॉर्ड के लिए लक्षणों को ट्रैक करने में मदद करती है। यह स्थितियों का निदान नहीं करती। किसी भी चिंता के लिए हमेशा अपने सर्जन से परामर्श करें।"},
    "pc_pain_q": {"en": "How's your pain level?", "es": "¿Cuál es tu nivel de dolor?", "zh": "你的疼痛程度如何？", "fr": "Quel est votre niveau de douleur ?", "ar": "ما مستوى ألمك؟", "hi": "आपके दर्द का स्तर कैसा है?"},
    "pc_pain_label": {"en": "Pain level", "es": "Nivel de dolor", "zh": "疼痛程度", "fr": "Niveau de douleur", "ar": "مستوى الألم", "hi": "दर्द का स्तर"},
    "pc_pain_help": {"en": "1 = No pain, 10 = Worst imaginable", "es": "1 = Sin dolor, 10 = El peor imaginable", "zh": "1 = 无痛，10 = 难以想象的剧痛", "fr": "1 = Aucune douleur, 10 = La pire imaginable", "ar": "1 = لا ألم، 10 = أسوأ ألم يمكن تخيّله", "hi": "1 = कोई दर्द नहीं, 10 = सबसे भयानक"},
    "pc_pain_low": {"en": "Excellent! Keep it up! 💚", "es": "¡Excelente! ¡Sigue así! 💚", "zh": "很好！继续保持！💚", "fr": "Excellent ! Continuez comme ça ! 💚", "ar": "ممتاز! واصل هكذا! 💚", "hi": "बहुत बढ़िया! ऐसे ही बनाए रखें! 💚"},
    "pc_pain_mid": {"en": "Manageable - stay on top of meds 💛", "es": "Manejable: no olvides tus medicamentos 💛", "zh": "可以应对——按时服药 💛", "fr": "Gérable - ne négligez pas vos médicaments 💛", "ar": "يمكن التحكم به - التزم بأدويتك 💛", "hi": "संभाला जा सकता है — दवाएं समय पर लेते रहें 💛"},
    "pc_pain_high": {"en": "Consider calling your surgeon if this persists ❤️", "es": "Considera llamar a tu cirujano si esto continúa ❤️", "zh": "如果持续，请考虑联系你的外科医生 ❤️", "fr": "Envisagez d'appeler votre chirurgien si cela persiste ❤️", "ar": "فكّر في الاتصال بجرّاحك إذا استمر هذا ❤️", "hi": "यदि यह बना रहे तो अपने सर्जन को कॉल करने पर विचार करें ❤️"},
    "pd_1": {"en": "😊 No pain", "es": "😊 Sin dolor", "zh": "😊 无痛", "fr": "😊 Aucune douleur", "ar": "😊 لا ألم", "hi": "😊 कोई दर्द नहीं"},
    "pd_2": {"en": "😌 Minimal", "es": "😌 Mínimo", "zh": "😌 极轻微", "fr": "😌 Minimale", "ar": "😌 ضئيل", "hi": "😌 न्यूनतम"},
    "pd_3": {"en": "🙂 Mild", "es": "🙂 Leve", "zh": "🙂 轻微", "fr": "🙂 Légère", "ar": "🙂 خفيف", "hi": "🙂 हल्का"},
    "pd_4": {"en": "😐 Moderate-low", "es": "😐 Moderado-bajo", "zh": "😐 中低", "fr": "😐 Modérée-faible", "ar": "😐 متوسط-منخفض", "hi": "😐 मध्यम-कम"},
    "pd_5": {"en": "😕 Moderate", "es": "😕 Moderado", "zh": "😕 中度", "fr": "😕 Modérée", "ar": "😕 متوسط", "hi": "😕 मध्यम"},
    "pd_6": {"en": "😟 Moderate-high", "es": "😟 Moderado-alto", "zh": "😟 中高", "fr": "😟 Modérée-élevée", "ar": "😟 متوسط-مرتفع", "hi": "😟 मध्यम-अधिक"},
    "pd_7": {"en": "😣 Significant", "es": "😣 Considerable", "zh": "😣 明显", "fr": "😣 Importante", "ar": "😣 كبير", "hi": "😣 काफ़ी"},
    "pd_8": {"en": "😖 Severe", "es": "😖 Intenso", "zh": "😖 严重", "fr": "😖 Sévère", "ar": "😖 شديد", "hi": "😖 गंभीर"},
    "pd_9": {"en": "😫 Very severe", "es": "😫 Muy intenso", "zh": "😫 非常严重", "fr": "😫 Très sévère", "ar": "😫 شديد جدًا", "hi": "😫 बहुत गंभीर"},
    "pd_10": {"en": "😰 Worst possible", "es": "😰 El peor posible", "zh": "😰 最严重", "fr": "😰 La pire possible", "ar": "😰 الأسوأ على الإطلاق", "hi": "😰 सबसे भयानक"},
    "pc_symptoms_h": {"en": "Current Symptoms", "es": "Síntomas actuales", "zh": "当前症状", "fr": "Symptômes actuels", "ar": "الأعراض الحالية", "hi": "वर्तमान लक्षण"},
    "pc_swelling": {"en": "Swelling", "es": "Hinchazón", "zh": "肿胀", "fr": "Gonflement", "ar": "تورّم", "hi": "सूजन"},
    "pc_bleeding": {"en": "Bleeding", "es": "Sangrado", "zh": "出血", "fr": "Saignement", "ar": "نزيف", "hi": "रक्तस्राव"},
    "pc_bruising": {"en": "Bruising", "es": "Moretones", "zh": "淤青", "fr": "Ecchymoses", "ar": "كدمات", "hi": "नील"},
    "sev_none": {"en": "None", "es": "Ninguno", "zh": "无", "fr": "Aucun", "ar": "لا شيء", "hi": "कोई नहीं"},
    "sev_mild": {"en": "Mild", "es": "Leve", "zh": "轻微", "fr": "Léger", "ar": "خفيف", "hi": "हल्का"},
    "sev_moderate": {"en": "Moderate", "es": "Moderado", "zh": "中度", "fr": "Modéré", "ar": "متوسط", "hi": "मध्यम"},
    "sev_severe": {"en": "Severe", "es": "Intenso", "zh": "严重", "fr": "Sévère", "ar": "شديد", "hi": "गंभीर"},
    "bleed_none": {"en": "None", "es": "Ninguno", "zh": "无", "fr": "Aucun", "ar": "لا شيء", "hi": "कोई नहीं"},
    "bleed_spotting": {"en": "Spotting", "es": "Manchado", "zh": "点滴出血", "fr": "Gouttes", "ar": "تنقيط", "hi": "हल्की बूंदें"},
    "bleed_light": {"en": "Light", "es": "Leve", "zh": "少量", "fr": "Faible", "ar": "خفيف", "hi": "थोड़ा"},
    "bleed_heavy": {"en": "Heavy", "es": "Abundante", "zh": "大量", "fr": "Abondant", "ar": "غزير", "hi": "अधिक"},
    "pc_fever": {"en": "Fever or feeling feverish", "es": "Fiebre o sensación febril", "zh": "发烧或感觉发热", "fr": "Fièvre ou sensation fébrile", "ar": "حمّى أو شعور بالحمّى", "hi": "बुखार या बुखार जैसा महसूस होना"},
    "pc_numbness": {"en": "Numbness in surgical area", "es": "Entumecimiento en la zona quirúrgica", "zh": "手术部位麻木", "fr": "Engourdissement dans la zone opérée", "ar": "خدر في منطقة الجراحة", "hi": "सर्जरी वाले क्षेत्र में सुन्नता"},
    "pc_temp": {"en": "Temperature if known", "es": "Temperatura si la conoces", "zh": "体温（如已知）", "fr": "Température si connue", "ar": "درجة الحرارة إن عُرفت", "hi": "तापमान यदि ज्ञात हो"},
    "pc_other": {"en": "Anything else you want to share?", "es": "¿Algo más que quieras compartir?", "zh": "还有什么想分享的吗？", "fr": "Souhaitez-vous partager autre chose ?", "ar": "هل من شيء آخر تودّ مشاركته؟", "hi": "क्या कुछ और साझा करना चाहते हैं?"},
    "pc_other_ph": {"en": "Optional: describe any other symptoms or concerns...", "es": "Opcional: describe cualquier otro síntoma o inquietud...", "zh": "可选：描述任何其他症状或疑虑……", "fr": "Facultatif : décrivez tout autre symptôme ou préoccupation...", "ar": "اختياري: صف أي أعراض أو مخاوف أخرى...", "hi": "वैकल्पिक: किसी अन्य लक्षण या चिंता का वर्णन करें..."},
    "pc_see_assessment": {"en": "See My Assessment", "es": "Ver mi evaluación", "zh": "查看我的评估", "fr": "Voir mon évaluation", "ar": "عرض تقييمي", "hi": "मेरा आकलन देखें"},

    # --- Emotional check-in ---
    "em_title": {"en": "💭 Emotional Check-In", "es": "💭 Revisión emocional", "zh": "💭 情绪检查", "fr": "💭 Bilan émotionnel", "ar": "💭 الفحص العاطفي", "hi": "💭 भावनात्मक जांच"},
    "em_subtitle": {"en": "How are you feeling emotionally today, {name}?", "es": "¿Cómo te sientes emocionalmente hoy, {name}?", "zh": "{name}，你今天情绪上感觉如何？", "fr": "Comment vous sentez-vous émotionnellement aujourd'hui, {name} ?", "ar": "كيف تشعر عاطفيًا اليوم يا {name}؟", "hi": "आज आप भावनात्मक रूप से कैसा महसूस कर रहे हैं, {name}?"},
    "em_great": {"en": "Great", "es": "Genial", "zh": "很好", "fr": "Très bien", "ar": "رائع", "hi": "बहुत बढ़िया"},
    "em_good": {"en": "Good", "es": "Bien", "zh": "不错", "fr": "Bien", "ar": "جيد", "hi": "अच्छा"},
    "em_okay": {"en": "Okay", "es": "Regular", "zh": "还行", "fr": "Correct", "ar": "لا بأس", "hi": "ठीक-ठाक"},
    "em_down": {"en": "Down", "es": "Decaído", "zh": "低落", "fr": "Abattu", "ar": "محبَط", "hi": "उदास"},
    "em_struggling": {"en": "Struggling", "es": "Con dificultad", "zh": "很难受", "fr": "En difficulté", "ar": "أعاني", "hi": "संघर्ष"},
    "em_hear_you": {"en": "I hear you", "es": "Te escucho", "zh": "我懂你", "fr": "Je vous comprends", "ar": "أنا أسمعك", "hi": "मैं आपकी बात समझता हूँ"},
    "em_hear_you_body": {"en": "What you're feeling is completely normal and valid. Post-surgical blues are incredibly common.", "es": "Lo que sientes es completamente normal y válido. La tristeza posquirúrgica es muy común.", "zh": "你的感受完全正常且合理。术后情绪低落非常普遍。", "fr": "Ce que vous ressentez est tout à fait normal et légitime. Le blues post-opératoire est très courant.", "ar": "ما تشعر به طبيعي تمامًا ومبرَّر. الاكتئاب بعد الجراحة شائع جدًا.", "hi": "आप जो महसूस कर रहे हैं वह पूरी तरह सामान्य और वैध है। सर्जरी के बाद उदासी बेहद आम है।"},
    "em_why_h": {"en": "Here's why you might be feeling this way:", "es": "Esto es lo que podría explicar cómo te sientes:", "zh": "你可能这样感觉的原因：", "fr": "Voici pourquoi vous pourriez ressentir cela :", "ar": "إليك لماذا قد تشعر بهذا:", "hi": "आप ऐसा क्यों महसूस कर सकते हैं:"},
    "em_why_1": {"en": "🧠 Anesthesia affects your brain chemistry for days", "es": "🧠 La anestesia afecta la química de tu cerebro durante días", "zh": "🧠 麻醉会影响你的大脑化学数天", "fr": "🧠 L'anesthésie affecte la chimie de votre cerveau pendant des jours", "ar": "🧠 يؤثّر التخدير على كيمياء دماغك لأيام", "hi": "🧠 एनेस्थीसिया कई दिनों तक आपके मस्तिष्क की रसायन-क्रिया को प्रभावित करता है"},
    "em_why_2": {"en": "💊 Pain medications can cause mood changes", "es": "💊 Los analgésicos pueden causar cambios de humor", "zh": "💊 止痛药可能引起情绪变化", "fr": "💊 Les antidouleurs peuvent provoquer des changements d'humeur", "ar": "💊 قد تسبّب مسكّنات الألم تغيّرات في المزاج", "hi": "💊 दर्द की दवाएं मूड में बदलाव ला सकती हैं"},
    "em_why_3": {"en": "⚡ Your body is using all its energy to heal", "es": "⚡ Tu cuerpo está usando toda su energía para sanar", "zh": "⚡ 你的身体正把全部能量用于愈合", "fr": "⚡ Votre corps utilise toute son énergie pour guérir", "ar": "⚡ يستخدم جسدك كل طاقته للشفاء", "hi": "⚡ आपका शरीर ठीक होने के लिए अपनी सारी ऊर्जा लगा रहा है"},
    "em_why_4": {"en": "🏠 Limited mobility and isolation are hard", "es": "🏠 La movilidad limitada y el aislamiento son difíciles", "zh": "🏠 行动受限和与外界隔离很难熬", "fr": "🏠 La mobilité réduite et l'isolement sont difficiles", "ar": "🏠 محدودية الحركة والعزلة أمران صعبان", "hi": "🏠 सीमित गतिशीलता और अलगाव कठिन होते हैं"},
    "em_why_5": {"en": "🪞 Swelling can make you look/feel unlike yourself", "es": "🪞 La hinchazón puede hacer que no te veas/sientas como tú mismo", "zh": "🪞 肿胀会让你看起来/感觉不像自己", "fr": "🪞 Le gonflement peut vous donner une apparence/sensation qui ne vous ressemble pas", "ar": "🪞 قد يجعلك التورّم تبدو/تشعر وكأنك لست نفسك", "hi": "🪞 सूजन के कारण आप खुद जैसे नहीं लग/महसूस कर सकते हैं"},
    "em_remember_h": {"en": "Remember", "es": "Recuerda", "zh": "请记住", "fr": "Rappelez-vous", "ar": "تذكّر", "hi": "याद रखें"},
    "em_remember_body": {"en": "Final {name} results take {results}. What you see right now is NOT what you'll look like when you're healed. 🌸", "es": "Los resultados finales de {name} tardan {results}. Lo que ves ahora NO es como te verás cuando estés recuperado. 🌸", "zh": "{name} 的最终效果需要 {results}。你现在看到的并不是康复后的样子。🌸", "fr": "Les résultats définitifs de {name} prennent {results}. Ce que vous voyez maintenant n'est PAS à quoi vous ressemblerez une fois guéri. 🌸", "ar": "تستغرق النتائج النهائية لـ {name} مدة {results}. ما تراه الآن ليس شكلك بعد التعافي. 🌸", "hi": "{name} के अंतिम परिणाम में {results} लगते हैं। अभी जो आप देख रहे हैं वह ठीक होने के बाद आपका रूप नहीं है। 🌸"},
    "em_okay_h": {"en": "That's perfectly valid!", "es": "¡Eso es totalmente válido!", "zh": "这完全没问题！", "fr": "C'est tout à fait légitime !", "ar": "هذا أمر مبرَّر تمامًا!", "hi": "यह बिल्कुल उचित है!"},
    "em_okay_body": {"en": "Recovery is a marathon, not a sprint. \"Okay\" is absolutely acceptable when you're healing from surgery.", "es": "La recuperación es una maratón, no una carrera corta. Sentirse \"regular\" es totalmente aceptable mientras sanas de una cirugía.", "zh": "康复是一场马拉松，而非短跑。在术后恢复期间，感觉“还行”完全可以接受。", "fr": "Le rétablissement est un marathon, pas un sprint. Se sentir « correct » est tout à fait acceptable lorsqu'on guérit d'une opération.", "ar": "التعافي سباق ماراثون لا سباق سرعة. الشعور بأنك \"لا بأس\" مقبول تمامًا أثناء التعافي من الجراحة.", "hi": "रिकवरी एक मैराथन है, स्प्रिंट नहीं। सर्जरी से उबरते समय \"ठीक-ठाक\" महसूस करना पूरी तरह स्वीकार्य है।"},
    "em_firstweek": {"en": "🌱 The first week is the hardest emotionally for most people. You're almost through it!", "es": "🌱 La primera semana es la más difícil emocionalmente para la mayoría. ¡Ya casi la superas!", "zh": "🌱 对大多数人来说，第一周在情绪上最难熬。你快挺过去了！", "fr": "🌱 La première semaine est la plus difficile émotionnellement pour la plupart des gens. Vous y êtes presque !", "ar": "🌱 الأسبوع الأول هو الأصعب عاطفيًا لمعظم الناس. أوشكت على تجاوزه!", "hi": "🌱 ज़्यादातर लोगों के लिए पहला सप्ताह भावनात्मक रूप से सबसे कठिन होता है। आप लगभग इससे पार पा चुके हैं!"},
    "em_positive_h": {"en": "That's wonderful to hear!", "es": "¡Qué maravilla escuchar eso!", "zh": "听到这个真好！", "fr": "C'est merveilleux à entendre !", "ar": "يسعدني سماع ذلك!", "hi": "यह सुनकर बहुत अच्छा लगा!"},
    "em_positive_body": {"en": "A positive mindset can really help with healing. Just remember it's also okay to have down moments - recovery isn't linear.", "es": "Una actitud positiva puede ayudar mucho a sanar. Solo recuerda que también está bien tener momentos bajos: la recuperación no es lineal.", "zh": "积极的心态真的有助于愈合。只是别忘了，有低落的时刻也没关系——康复不是一条直线。", "fr": "Un état d'esprit positif peut vraiment aider à guérir. N'oubliez pas qu'il est aussi normal d'avoir des moments de découragement : le rétablissement n'est pas linéaire.", "ar": "العقلية الإيجابية تساعد حقًا في الشفاء. لكن تذكّر أنه لا بأس أيضًا أن تمر بلحظات صعبة - فالتعافي ليس خطًّا مستقيمًا.", "hi": "सकारात्मक सोच वास्तव में ठीक होने में मदद करती है। बस याद रखें कि उदास पल आना भी ठीक है — रिकवरी सीधी रेखा में नहीं होती।"},
    "em_gentle_h": {"en": "Gentle Reminders", "es": "Recordatorios amables", "zh": "温柔的提醒", "fr": "Doux rappels", "ar": "تذكيرات لطيفة", "hi": "कोमल अनुस्मारक"},
    "em_continue_tips": {"en": "Continue to Daily Tips", "es": "Continuar a los consejos diarios", "zh": "继续查看每日建议", "fr": "Continuer vers les astuces du jour", "ar": "المتابعة إلى النصائح اليومية", "hi": "दैनिक सुझावों पर जारी रखें"},

    # --- Self-care checklist ---
    "sc_title": {"en": "Daily Self-Care Checklist", "es": "Lista diaria de autocuidado", "zh": "每日自我关怀清单", "fr": "Liste de soins personnels du jour", "ar": "قائمة العناية الذاتية اليومية", "hi": "दैनिक आत्म-देखभाल सूची"},
    "sc_subtitle": {"en": "Take care of yourself today! Check off what you've done.", "es": "¡Cuídate hoy! Marca lo que ya hiciste.", "zh": "今天好好照顾自己！勾选你已完成的事项。", "fr": "Prenez soin de vous aujourd'hui ! Cochez ce que vous avez fait.", "ar": "اعتنِ بنفسك اليوم! حدّد ما أنجزته.", "hi": "आज अपना ख्याल रखें! जो किया है उसे चिह्नित करें।"},
    "sc_completed": {"en": "{done}/{total} completed today ({pct}%)", "es": "{done}/{total} completados hoy ({pct}%)", "zh": "今日已完成 {done}/{total}（{pct}%）", "fr": "{done}/{total} terminés aujourd'hui ({pct} %)", "ar": "{done}/{total} أُنجزت اليوم ({pct}%)", "hi": "आज {done}/{total} पूरा ({pct}%)"},
    "sc_all_done": {"en": "🎉 Amazing! You completed all your self-care tasks! 🎉", "es": "🎉 ¡Increíble! ¡Completaste todas tus tareas de autocuidado! 🎉", "zh": "🎉 太棒了！你完成了所有自我关怀任务！🎉", "fr": "🎉 Incroyable ! Vous avez accompli toutes vos tâches de soins personnels ! 🎉", "ar": "🎉 رائع! لقد أكملت جميع مهام العناية بنفسك! 🎉", "hi": "🎉 शानदार! आपने अपनी सभी आत्म-देखभाल गतिविधियां पूरी कीं! 🎉"},

    # --- History ---
    "hist_title": {"en": "Your History", "es": "Tu historial", "zh": "你的历史", "fr": "Votre historique", "ar": "سجلّك", "hi": "आपका इतिहास"},
    "hist_subtitle": {"en": "Look back on your check-ins and moods over time.", "es": "Revisa tus registros y estados de ánimo a lo largo del tiempo.", "zh": "回顾你一段时间以来的签到和心情。", "fr": "Revenez sur vos bilans et vos humeurs au fil du temps.", "ar": "استعرض تسجيلاتك وحالاتك المزاجية عبر الوقت.", "hi": "समय के साथ अपनी जांच और मूड पर नज़र डालें।"},
    "hist_log_mood": {"en": "😊 Log Today's Mood", "es": "😊 Registrar el ánimo de hoy", "zh": "😊 记录今天的心情", "fr": "😊 Enregistrer l'humeur du jour", "ar": "😊 سجّل مزاج اليوم", "hi": "😊 आज का मूड दर्ज करें"},
    "hist_checkins_h": {"en": "Check-in History", "es": "Historial de registros", "zh": "签到记录", "fr": "Historique des bilans", "ar": "سجل التسجيلات", "hi": "जांच इतिहास"},
    "hist_day": {"en": "Day {day}", "es": "Día {day}", "zh": "第 {day} 天", "fr": "Jour {day}", "ar": "اليوم {day}", "hi": "दिन {day}"},
    "hist_pain": {"en": "Pain {pain}/10", "es": "Dolor {pain}/10", "zh": "疼痛 {pain}/10", "fr": "Douleur {pain}/10", "ar": "الألم {pain}/10", "hi": "दर्द {pain}/10"},
    "hist_no_checkins": {"en": "No check-ins yet. Tap **Begin Check-In** on the Home screen to start tracking.", "es": "Aún no hay registros. Toca **Comenzar registro** en la pantalla de inicio para empezar.", "zh": "还没有签到。点击主页上的**开始签到**开始记录。", "fr": "Aucun bilan pour l'instant. Appuyez sur **Commencer le bilan** sur l'accueil pour commencer.", "ar": "لا توجد تسجيلات بعد. اضغط **ابدأ التسجيل** في الشاشة الرئيسية للبدء.", "hi": "अभी तक कोई जांच नहीं। ट्रैक करना शुरू करने के लिए होम स्क्रीन पर **जांच शुरू करें** दबाएं।"},
    "hist_moods_h": {"en": "Mood History", "es": "Historial de ánimo", "zh": "心情记录", "fr": "Historique de l'humeur", "ar": "سجل المزاج", "hi": "मूड इतिहास"},
    "hist_no_moods": {"en": "No moods logged yet. Use **Log Today's Mood** above.", "es": "Aún no hay ánimos registrados. Usa **Registrar el ánimo de hoy** arriba.", "zh": "还没有记录心情。使用上面的**记录今天的心情**。", "fr": "Aucune humeur enregistrée. Utilisez **Enregistrer l'humeur du jour** ci-dessus.", "ar": "لا توجد حالات مزاجية مسجّلة بعد. استخدم **سجّل مزاج اليوم** بالأعلى.", "hi": "अभी तक कोई मूड दर्ज नहीं। ऊपर **आज का मूड दर्ज करें** का उपयोग करें।"},

    # --- Dashboard / My Data ---
    "db_title": {"en": "My Data", "es": "Mis datos", "zh": "我的数据", "fr": "Mes données", "ar": "بياناتي", "hi": "मेरा डेटा"},
    "db_subtitle": {"en": "View and manage all your recovery information in one place.", "es": "Consulta y gestiona toda tu información de recuperación en un solo lugar.", "zh": "在一处查看和管理你的所有康复信息。", "fr": "Consultez et gérez toutes vos informations de rétablissement au même endroit.", "ar": "اعرض وأدر جميع معلومات تعافيك في مكان واحد.", "hi": "अपनी सारी रिकवरी जानकारी एक ही जगह देखें और प्रबंधित करें।"},
    "db_privacy": {"en": "🔒 All data is stored locally on your device only - never sent to any server", "es": "🔒 Todos los datos se guardan solo en tu dispositivo, nunca se envían a ningún servidor", "zh": "🔒 所有数据仅保存在你的设备上——绝不发送到任何服务器", "fr": "🔒 Toutes les données sont stockées uniquement sur votre appareil, jamais envoyées à un serveur", "ar": "🔒 تُخزَّن جميع البيانات على جهازك فقط - ولا تُرسل إلى أي خادم", "hi": "🔒 सारा डेटा केवल आपके डिवाइस पर संग्रहीत होता है — किसी सर्वर पर नहीं भेजा जाता"},
    "db_quick_stats": {"en": "Quick Stats", "es": "Estadísticas rápidas", "zh": "快速统计", "fr": "Statistiques rapides", "ar": "إحصاءات سريعة", "hi": "त्वरित आँकड़े"},
    "db_stat_day": {"en": "Recovery Day", "es": "Día de recuperación", "zh": "康复天数", "fr": "Jour de rétablissement", "ar": "يوم التعافي", "hi": "रिकवरी दिन"},
    "db_stat_streak": {"en": "Day Streak", "es": "Racha de días", "zh": "连续天数", "fr": "Série de jours", "ar": "سلسلة الأيام", "hi": "दिनों की श्रृंखला"},
    "db_stat_checkins": {"en": "Check-ins", "es": "Registros", "zh": "签到", "fr": "Bilans", "ar": "التسجيلات", "hi": "जांच"},
    "db_stat_journals": {"en": "Journal Entries", "es": "Entradas del diario", "zh": "日记条目", "fr": "Entrées de journal", "ar": "مدخلات اليوميات", "hi": "जर्नल प्रविष्टियां"},
    "db_my_info": {"en": "My Information", "es": "Mi información", "zh": "我的信息", "fr": "Mes informations", "ar": "معلوماتي", "hi": "मेरी जानकारी"},
    "db_name": {"en": "Name", "es": "Nombre", "zh": "姓名", "fr": "Nom", "ar": "الاسم", "hi": "नाम"},
    "db_age": {"en": "Age", "es": "Edad", "zh": "年龄", "fr": "Âge", "ar": "العمر", "hi": "उम्र"},
    "db_surgeon": {"en": "Surgeon", "es": "Cirujano", "zh": "外科医生", "fr": "Chirurgien", "ar": "الجرّاح", "hi": "सर्जन"},
    "db_procedure": {"en": "Procedure", "es": "Procedimiento", "zh": "手术", "fr": "Intervention", "ar": "الإجراء", "hi": "प्रक्रिया"},
    "db_surgery_date": {"en": "Surgery Date", "es": "Fecha de la cirugía", "zh": "手术日期", "fr": "Date de l'opération", "ar": "تاريخ الجراحة", "hi": "सर्जरी की तारीख"},
    "db_recovery_day": {"en": "Recovery Day", "es": "Día de recuperación", "zh": "康复天数", "fr": "Jour de rétablissement", "ar": "يوم التعافي", "hi": "रिकवरी दिन"},
    "db_progress_h": {"en": "Recovery Progress", "es": "Progreso de recuperación", "zh": "康复进展", "fr": "Progrès du rétablissement", "ar": "تقدّم التعافي", "hi": "रिकवरी प्रगति"},
    "db_progress_checkins": {"en": "Check-ins completed: {n}", "es": "Registros completados: {n}", "zh": "已完成签到：{n}", "fr": "Bilans effectués : {n}", "ar": "التسجيلات المكتملة: {n}", "hi": "पूरी की गई जांच: {n}"},
    "db_progress_journals": {"en": "Journal entries written: {n}", "es": "Entradas del diario escritas: {n}", "zh": "已写日记：{n}", "fr": "Entrées de journal écrites : {n}", "ar": "مدخلات اليوميات المكتوبة: {n}", "hi": "लिखी गई जर्नल प्रविष्टियां: {n}"},
    "db_progress_streak": {"en": "Current streak: {n} days", "es": "Racha actual: {n} días", "zh": "当前连续：{n} 天", "fr": "Série actuelle : {n} jours", "ar": "التتابع الحالي: {n} يوم", "hi": "वर्तमान श्रृंखला: {n} दिन"},
    "db_pain_trend": {"en": "Pain Trend", "es": "Tendencia del dolor", "zh": "疼痛趋势", "fr": "Tendance de la douleur", "ar": "اتجاه الألم", "hi": "दर्द की प्रवृत्ति"},
    "db_avg_pain": {"en": "**Average pain level:** {avg}/10", "es": "**Nivel de dolor promedio:** {avg}/10", "zh": "**平均疼痛程度：** {avg}/10", "fr": "**Niveau de douleur moyen :** {avg}/10", "ar": "**متوسط مستوى الألم:** {avg}/10", "hi": "**औसत दर्द स्तर:** {avg}/10"},
    "db_no_pain": {"en": "📊 No pain data recorded yet. Complete a daily check-in to start tracking your pain levels.", "es": "📊 Aún no hay datos de dolor. Completa un registro diario para empezar a seguir tu nivel de dolor.", "zh": "📊 还没有疼痛数据。完成每日签到以开始记录你的疼痛程度。", "fr": "📊 Aucune donnée de douleur pour l'instant. Effectuez un bilan quotidien pour suivre vos niveaux de douleur.", "ar": "📊 لا توجد بيانات ألم بعد. أكمل تسجيلاً يوميًا لبدء تتبّع مستويات ألمك.", "hi": "📊 अभी तक कोई दर्द डेटा नहीं। अपने दर्द स्तर को ट्रैक करना शुरू करने के लिए दैनिक जांच पूरी करें।"},
    "db_checkin_history": {"en": "Check-in History", "es": "Historial de registros", "zh": "签到记录", "fr": "Historique des bilans", "ar": "سجل التسجيلات", "hi": "जांच इतिहास"},

    # --- Daily wisdom / daily tip ---
    "dw_generic_tip": {"en": "Keep up with your recovery routine! Consistency is key at this stage.", "es": "¡Mantén tu rutina de recuperación! La constancia es clave en esta etapa.", "zh": "坚持你的康复日常！在这个阶段，持之以恒是关键。", "fr": "Poursuivez votre routine de rétablissement ! La régularité est essentielle à ce stade.", "ar": "واظب على روتين تعافيك! الانتظام هو المفتاح في هذه المرحلة.", "hi": "अपनी रिकवरी दिनचर्या बनाए रखें! इस चरण में निरंतरता ही कुंजी है।"},
    "dw_title": {"en": "Your Daily Wisdom", "es": "Tu sabiduría diaria", "zh": "你的每日智慧", "fr": "Votre sagesse du jour", "ar": "حكمتك اليومية", "hi": "आपकी दैनिक सीख"},
    "dw_subtitle": {"en": "Personalized guidance for Day {day}", "es": "Orientación personalizada para el día {day}", "zh": "第 {day} 天的个性化指导", "fr": "Conseils personnalisés pour le jour {day}", "ar": "إرشادات مخصصة لليوم {day}", "hi": "दिन {day} के लिए व्यक्तिगत मार्गदर्शन"},
    "dw_todays_tip": {"en": "Today's Tip", "es": "Consejo de hoy", "zh": "今日提示", "fr": "Astuce du jour", "ar": "نصيحة اليوم", "hi": "आज का सुझाव"},
    "dw_essentials": {"en": "Recovery Essentials", "es": "Esenciales de recuperación", "zh": "康复要点", "fr": "L'essentiel du rétablissement", "ar": "أساسيات التعافي", "hi": "रिकवरी की ज़रूरी बातें"},

    # --- Completion screen ---
    "cp_title": {"en": "You're All Set, {name}!", "es": "¡Todo listo, {name}!", "zh": "一切就绪，{name}！", "fr": "Tout est prêt, {name} !", "ar": "كل شيء جاهز يا {name}!", "hi": "सब तैयार है, {name}!"},
    "cp_subtitle": {"en": "Day {day} check-in complete", "es": "Registro del día {day} completado", "zh": "第 {day} 天签到完成", "fr": "Bilan du jour {day} terminé", "ar": "اكتمل تسجيل اليوم {day}", "hi": "दिन {day} की जांच पूरी"},
    "cp_remember_h": {"en": "Remember", "es": "Recuerda", "zh": "请记住", "fr": "Rappelez-vous", "ar": "تذكّر", "hi": "याद रखें"},
    "cp_remember_1": {"en": "🌿 Rest is productive", "es": "🌿 Descansar es productivo", "zh": "🌿 休息是有意义的", "fr": "🌿 Le repos est productif", "ar": "🌿 الراحة مثمرة", "hi": "🌿 आराम करना उपयोगी है"},
    "cp_remember_2": {"en": "🕐 Healing takes time", "es": "🕐 Sanar lleva tiempo", "zh": "🕐 愈合需要时间", "fr": "🕐 La guérison prend du temps", "ar": "🕐 التعافي يستغرق وقتًا", "hi": "🕐 ठीक होने में समय लगता है"},
    "cp_remember_3": {"en": "🌊 Trust the process", "es": "🌊 Confía en el proceso", "zh": "🌊 相信过程", "fr": "🌊 Faites confiance au processus", "ar": "🌊 ثق بالعملية", "hi": "🌊 प्रक्रिया पर भरोसा रखें"},
    "cp_remember_4": {"en": "📞 Call your surgeon with concerns", "es": "📞 Llama a tu cirujano si tienes dudas", "zh": "📞 有疑虑请联系外科医生", "fr": "📞 Appelez votre chirurgien en cas de doute", "ar": "📞 اتصل بجرّاحك عند وجود مخاوف", "hi": "📞 चिंता होने पर अपने सर्जन को कॉल करें"},
    "cp_next_h": {"en": "What's Next", "es": "Qué sigue", "zh": "接下来", "fr": "Et ensuite", "ar": "ما التالي", "hi": "आगे क्या"},
    "cp_next_body": {"en": "Come back tomorrow<br>for your next check-in!<br><br>💚 Wishing you a<br>smooth recovery", "es": "¡Vuelve mañana<br>para tu próximo registro!<br><br>💚 Te deseamos una<br>recuperación tranquila", "zh": "明天再回来<br>进行下一次签到！<br><br>💚 祝你<br>顺利康复", "fr": "Revenez demain<br>pour votre prochain bilan !<br><br>💚 Nous vous souhaitons<br>un bon rétablissement", "ar": "عُد غدًا<br>لتسجيلك التالي!<br><br>💚 نتمنى لك<br>تعافيًا سلسًا", "hi": "कल फिर आएं<br>अपनी अगली जांच के लिए!<br><br>💚 आपकी सहज<br>रिकवरी की कामना"},
    "cp_journal_h": {"en": "Reflection Journal", "es": "Diario de reflexión", "zh": "反思日记", "fr": "Journal de réflexion", "ar": "يوميات التأمل", "hi": "चिंतन जर्नल"},
    "cp_journal_toggle": {"en": "📓 Click to write in your recovery journal", "es": "📓 Haz clic para escribir en tu diario de recuperación", "zh": "📓 点击以在你的康复日记中写下", "fr": "📓 Cliquez pour écrire dans votre journal de rétablissement", "ar": "📓 انقر للكتابة في يوميات تعافيك", "hi": "📓 अपनी रिकवरी जर्नल में लिखने के लिए क्लिक करें"},
    "cp_photos_h": {"en": "Photo Progress Tracker", "es": "Seguimiento visual del progreso", "zh": "照片进展记录", "fr": "Suivi photo des progrès", "ar": "متتبّع التقدّم بالصور", "hi": "फ़ोटो प्रगति ट्रैकर"},
    "cp_photos_toggle": {"en": "📸 Click to track your visual progress", "es": "📸 Haz clic para seguir tu progreso visual", "zh": "📸 点击以记录你的视觉进展", "fr": "📸 Cliquez pour suivre vos progrès en images", "ar": "📸 انقر لتتبّع تقدّمك بالصور", "hi": "📸 अपनी दृश्य प्रगति ट्रैक करने के लिए क्लिक करें"},

    # --- Surgeon's own instructions (credibility feature) ---
    "ob_instructions": {"en": "Your surgeon's instructions (optional)", "es": "Instrucciones de tu cirujano (opcional)", "zh": "您外科医生的指示（可选）", "fr": "Les instructions de votre chirurgien (facultatif)", "ar": "تعليمات جرّاحك (اختياري)", "hi": "आपके सर्जन के निर्देश (वैकल्पिक)"},
    "ob_instructions_ph": {"en": "e.g. No lifting over 10 lbs for 6 weeks; wear compression garment 23 hrs/day; sleep elevated...", "es": "p. ej. No levantar más de 5 kg durante 6 semanas; usar prenda de compresión 23 h/día; dormir elevado...", "zh": "例如：6 周内不要提起超过 10 磅的重物；每天穿戴加压衣物 23 小时；垫高睡觉……", "fr": "p. ex. Ne rien soulever de plus de 5 kg pendant 6 semaines ; porter le vêtement de compression 23 h/j ; dormir surélevé...", "ar": "مثال: لا ترفع أكثر من 5 كغ لمدة 6 أسابيع؛ ارتدِ ملابس الضغط 23 ساعة يوميًا؛ نم مع رفع الرأس...", "hi": "उदा. 6 हफ्ते तक 5 किलो से ज़्यादा न उठाएं; रोज़ 23 घंटे कम्प्रेशन गारमेंट पहनें; सिर ऊँचा करके सोएं..."},
    "home_surgeon_instructions_h": {"en": "Your Surgeon's Instructions", "es": "Instrucciones de tu cirujano", "zh": "您外科医生的指示", "fr": "Instructions de votre chirurgien", "ar": "تعليمات جرّاحك", "hi": "आपके सर्जन के निर्देश"},
    "home_warning_signs_btn": {"en": "⚠️ Warning signs — when to get help", "es": "⚠️ Señales de alarma: cuándo buscar ayuda", "zh": "⚠️ 警示信号——何时就医", "fr": "⚠️ Signes d'alerte — quand consulter", "ar": "⚠️ علامات تحذيرية — متى تطلب المساعدة", "hi": "⚠️ चेतावनी संकेत — मदद कब लें"},
    "general_guidance_note": {"en": "These are general tips for your procedure — your surgeon's specific instructions always come first.", "es": "Estos son consejos generales para tu procedimiento; las instrucciones específicas de tu cirujano siempre tienen prioridad.", "zh": "这些是针对你手术的一般性建议——你外科医生的具体指示始终优先。", "fr": "Ce sont des conseils généraux pour votre intervention — les instructions spécifiques de votre chirurgien priment toujours.", "ar": "هذه نصائح عامة لإجرائك — تعليمات جرّاحك المحددة لها الأولوية دائمًا.", "hi": "ये आपकी प्रक्रिया के लिए सामान्य सुझाव हैं — आपके सर्जन के विशिष्ट निर्देश हमेशा प्राथमिकता रखते हैं।"},
}


def get_lang():
    """Current UI language code; defaults to English."""
    try:
        return st.session_state.get("lang", "en")
    except Exception:
        return "en"


def t(key, **kwargs):
    """Translate a UI key into the active language.

    Falls back to English, then to the raw key, so missing translations
    degrade gracefully instead of crashing. Optional kwargs are applied
    with str.format() for interpolated strings.
    """
    entry = TRANSLATIONS.get(key, {})
    text = entry.get(get_lang()) or entry.get("en") or key
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return text


def loc(val):
    """Resolve a {lang: str} dict to the active language (fallback English).
    Passes non-dict values through unchanged, so it's safe on plain strings."""
    if isinstance(val, dict):
        return val.get(get_lang()) or val.get("en") or ""
    return val


def loc_list(val):
    """Resolve a {lang: [...]} dict to the active language's list (fallback English).
    Passes a plain list through unchanged."""
    if isinstance(val, dict):
        return val.get(get_lang()) or val.get("en") or []
    return val


def render_language_picker(key, label_visibility="visible"):
    """Language dropdown that persists the choice and reruns on change.
    Shared by the disclaimer gate (so non-English users can switch before
    reading anything) and the Settings page."""
    lang_codes = [code for code, _ in LANGUAGES]
    idx = lang_codes.index(get_lang()) if get_lang() in lang_codes else 0
    chosen = st.selectbox(
        t("language_label"), lang_codes, index=idx,
        format_func=lambda code: LANG_LABELS.get(code, code),
        key=key, label_visibility=label_visibility,
    )
    if chosen != get_lang():
        st.session_state.lang = chosen
        st.session_state.progress_data['lang'] = chosen
        save_progress(st.session_state.progress_data)
        st.rerun()

# ============================================
# COZY MESSAGES AND AFFIRMATIONS
# ============================================

def get_time_greeting(name):
    """Get time-based greeting"""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return t("greet_morning", name=name)
    elif 12 <= hour < 17:
        return t("greet_afternoon", name=name)
    elif 17 <= hour < 21:
        return t("greet_evening", name=name)
    else:
        return t("greet_night", name=name)

AFFIRMATIONS = [
    "You're doing amazing 💚",
    "Healing takes time, and that's okay",
    "Be patient with yourself today",
    "Your body is working hard to heal",
    "One day at a time 🌱",
    "You've got this!",
    "Rest is productive",
    "It's okay to take it slow",
    "Small progress is still progress",
    "Your only job right now is to heal",
    "Be gentle with yourself",
    "Healing is not linear",
    "You deserve kindness today 💚",
    "Every day is a step forward",
    "Trust the process"
]

COMFORT_REMINDERS = [
    "Have you had water today? 💧",
    "Remember to take a deep breath 🌬️",
    "It's okay to rest 🛋️",
    "You deserve kindness today 💚",
    "Take a moment to stretch gently",
    "How about some calming music? 🎵",
    "Remember: healing takes time"
]

HEALING_QUOTES = [
    "\"Healing is not linear\" 🌱",
    "\"Be gentle with yourself\"",
    "\"Small progress is still progress\"",
    "\"Your only job right now is to heal\"",
    "\"Rest is not laziness, it's recovery\"",
    "\"Every day you're getting stronger\"",
    "\"Patience is part of healing\""
]

DAILY_TIPS = [
    {"tip": "Stay hydrated! Aim for 8 glasses of water today 💧", "icon": "💧"},
    {"tip": "Sleep elevated to reduce swelling 🛏️", "icon": "🛏️"},
    {"tip": "Avoid salty foods - they increase swelling 🧂", "icon": "🧂"},
    {"tip": "Take short walks if approved by your surgeon 🚶", "icon": "🚶"},
    {"tip": "Ice the area as directed (20 min on, 20 min off) 🧊", "icon": "🧊"},
    {"tip": "Wear your compression garments as instructed 👕", "icon": "👕"},
    {"tip": "Avoid looking down at your phone too much 📱", "icon": "📱"},
    {"tip": "Keep your follow-up appointments! 📅", "icon": "📅"},
    {"tip": "Don't skip meals - your body needs fuel to heal 🍎", "icon": "🍎"},
    {"tip": "Avoid alcohol - it can increase swelling and bruising 🍷", "icon": "🍷"},
    {"tip": "No smoking! It significantly delays healing 🚭", "icon": "🚭"},
    {"tip": "Take your medications on schedule ⏰", "icon": "⏰"},
    {"tip": "Get plenty of protein for tissue repair 🥚", "icon": "🥚"},
    {"tip": "Avoid strenuous activities until cleared 🏃", "icon": "🏃"},
    {"tip": "Be patient with bruising - it can take weeks to fade 💜", "icon": "💜"}
]

# Localized tip text, aligned 1:1 (by index) with DAILY_TIPS above.
# Rendered with loc_list(DAILY_TIPS_L)[index]; icons come from DAILY_TIPS.
DAILY_TIPS_L = {
    "en": [tip["tip"] for tip in DAILY_TIPS],
    "es": [
        "¡Mantente hidratado! Intenta tomar 8 vasos de agua hoy 💧",
        "Duerme con la cabeza elevada para reducir la hinchazón 🛏️",
        "Evita las comidas saladas: aumentan la hinchazón 🧂",
        "Da paseos cortos si tu cirujano lo aprueba 🚶",
        "Aplica hielo según las indicaciones (20 min sí, 20 min no) 🧊",
        "Usa tus prendas de compresión según las instrucciones 👕",
        "Evita mirar demasiado hacia abajo al teléfono 📱",
        "¡No faltes a tus citas de seguimiento! 📅",
        "No te saltes comidas: tu cuerpo necesita energía para sanar 🍎",
        "Evita el alcohol: puede aumentar la hinchazón y los moretones 🍷",
        "¡No fumes! Retrasa mucho la recuperación 🚭",
        "Toma tus medicamentos a tiempo ⏰",
        "Consume suficiente proteína para reparar los tejidos 🥚",
        "Evita las actividades intensas hasta que te lo autoricen 🏃",
        "Ten paciencia con los moretones: pueden tardar semanas en desaparecer 💜",
    ],
    "zh": [
        "保持水分！今天争取喝 8 杯水 💧",
        "垫高头部睡觉以减轻肿胀 🛏️",
        "避免咸食——会加重肿胀 🧂",
        "如果外科医生允许，可以短距离散步 🚶",
        "按指示冰敷（敷 20 分钟，停 20 分钟）🧊",
        "按指示穿戴你的加压衣物 👕",
        "避免过度低头看手机 📱",
        "按时参加复诊！📅",
        "不要不吃饭——身体需要能量来愈合 🍎",
        "避免饮酒——它会加重肿胀和淤青 🍷",
        "不要吸烟！它会显著延缓愈合 🚭",
        "按时服药 ⏰",
        "摄入充足蛋白质以修复组织 🥚",
        "在获得许可前避免剧烈活动 🏃",
        "对淤青要有耐心——可能需要数周才能消退 💜",
    ],
    "fr": [
        "Restez hydraté ! Visez 8 verres d'eau aujourd'hui 💧",
        "Dormez surélevé pour réduire le gonflement 🛏️",
        "Évitez les aliments salés : ils augmentent le gonflement 🧂",
        "Faites de courtes marches si votre chirurgien l'autorise 🚶",
        "Appliquez de la glace selon les indications (20 min oui, 20 min non) 🧊",
        "Portez vos vêtements de compression comme indiqué 👕",
        "Évitez de trop baisser la tête vers votre téléphone 📱",
        "Ne manquez pas vos rendez-vous de suivi ! 📅",
        "Ne sautez pas de repas : votre corps a besoin d'énergie pour guérir 🍎",
        "Évitez l'alcool : il peut augmenter le gonflement et les ecchymoses 🍷",
        "Ne fumez pas ! Cela retarde considérablement la guérison 🚭",
        "Prenez vos médicaments à l'heure ⏰",
        "Consommez suffisamment de protéines pour réparer les tissus 🥚",
        "Évitez les activités intenses jusqu'à autorisation 🏃",
        "Soyez patient avec les ecchymoses : elles peuvent mettre des semaines à disparaître 💜",
    ],
    "ar": [
        "حافظ على ترطيب جسمك! استهدف 8 أكواب ماء اليوم 💧",
        "نم مع رفع رأسك لتقليل التورّم 🛏️",
        "تجنّب الأطعمة المالحة؛ فهي تزيد التورّم 🧂",
        "قم بنزهات قصيرة إذا سمح جرّاحك 🚶",
        "ضع الثلج حسب التعليمات (20 دقيقة وضعًا، 20 دقيقة راحة) 🧊",
        "ارتدِ ملابس الضغط حسب التعليمات 👕",
        "تجنّب النظر إلى هاتفك للأسفل كثيرًا 📱",
        "لا تفوّت مواعيد المتابعة! 📅",
        "لا تتخطَّ الوجبات؛ جسدك يحتاج الطاقة للشفاء 🍎",
        "تجنّب الكحول؛ فقد يزيد التورّم والكدمات 🍷",
        "ممنوع التدخين! فهو يؤخّر الشفاء كثيرًا 🚭",
        "تناول أدويتك في مواعيدها ⏰",
        "احصل على كمية كافية من البروتين لإصلاح الأنسجة 🥚",
        "تجنّب الأنشطة الشاقة حتى يُسمح لك 🏃",
        "كن صبورًا مع الكدمات؛ فقد تستغرق أسابيع لتختفي 💜",
    ],
    "hi": [
        "हाइड्रेटेड रहें! आज 8 गिलास पानी पीने का लक्ष्य रखें 💧",
        "सूजन कम करने के लिए सिर ऊँचा करके सोएं 🛏️",
        "नमकीन भोजन से बचें — ये सूजन बढ़ाते हैं 🧂",
        "यदि आपके सर्जन अनुमति दें तो छोटी सैर करें 🚶",
        "निर्देशानुसार बर्फ लगाएं (20 मिनट लगाएं, 20 मिनट हटाएं) 🧊",
        "निर्देशानुसार अपने कम्प्रेशन गारमेंट पहनें 👕",
        "फ़ोन की ओर बहुत देर तक नीचे देखने से बचें 📱",
        "अपनी फ़ॉलो-अप अपॉइंटमेंट न चूकें! 📅",
        "भोजन न छोड़ें — ठीक होने के लिए आपके शरीर को ऊर्जा चाहिए 🍎",
        "शराब से बचें — इससे सूजन और नील बढ़ सकते हैं 🍷",
        "धूम्रपान न करें! यह उपचार को काफी धीमा कर देता है 🚭",
        "अपनी दवाएं समय पर लें ⏰",
        "ऊतकों की मरम्मत के लिए पर्याप्त प्रोटीन लें 🥚",
        "अनुमति मिलने तक कठिन गतिविधियों से बचें 🏃",
        "नील के प्रति धैर्य रखें — इन्हें फीका होने में हफ्ते लग सकते हैं 💜",
    ],
}

# Recovery milestones by day. title/message are {lang: str} — resolve with loc().
RECOVERY_MILESTONES = {
    1: {"title": {"en": "Day 1 - Rest Day", "es": "Día 1 - Día de descanso", "zh": "第 1 天 - 休息日", "fr": "Jour 1 - Journée de repos", "ar": "اليوم 1 - يوم راحة", "hi": "दिन 1 - आराम का दिन"}, "message": {"en": "Focus on rest. Swelling is normal.", "es": "Concéntrate en descansar. La hinchazón es normal.", "zh": "专注休息。肿胀是正常的。", "fr": "Concentrez-vous sur le repos. Le gonflement est normal.", "ar": "ركّز على الراحة. التورّم أمر طبيعي.", "hi": "आराम पर ध्यान दें। सूजन सामान्य है।"}, "icon": "🛏️"},
    3: {"title": {"en": "Day 3 - Peak Swelling", "es": "Día 3 - Máxima hinchazón", "zh": "第 3 天 - 肿胀高峰", "fr": "Jour 3 - Pic de gonflement", "ar": "اليوم 3 - ذروة التورّم", "hi": "दिन 3 - सबसे अधिक सूजन"}, "message": {"en": "Swelling peaks around day 2-3. This is normal!", "es": "La hinchazón alcanza su punto máximo alrededor del día 2-3. ¡Es normal!", "zh": "肿胀通常在第 2-3 天达到高峰。这是正常的！", "fr": "Le gonflement culmine vers le 2e-3e jour. C'est normal !", "ar": "يبلغ التورّم ذروته حوالي اليوم 2-3. هذا طبيعي!", "hi": "सूजन दूसरे-तीसरे दिन के आसपास चरम पर होती है। यह सामान्य है!"}, "icon": "📈"},
    7: {"title": {"en": "Week 1 Complete!", "es": "¡Primera semana completa!", "zh": "第一周完成！", "fr": "Première semaine terminée !", "ar": "اكتمل الأسبوع الأول!", "hi": "पहला सप्ताह पूरा!"}, "message": {"en": "Major milestone! Stitches may be removed soon.", "es": "¡Un gran logro! Pronto podrían retirarte los puntos.", "zh": "重要里程碑！缝线可能很快就会拆除。", "fr": "Étape importante ! Les points de suture pourraient bientôt être retirés.", "ar": "إنجاز كبير! قد تُزال الغرز قريبًا.", "hi": "बड़ी उपलब्धि! टांके जल्द ही हट सकते हैं।"}, "icon": "🎉"},
    14: {"title": {"en": "Two Weeks!", "es": "¡Dos semanas!", "zh": "两周了！", "fr": "Deux semaines !", "ar": "أسبوعان!", "hi": "दो सप्ताह!"}, "message": {"en": "Swelling starts decreasing. Bruising fading.", "es": "La hinchazón comienza a disminuir. Los moretones se desvanecen.", "zh": "肿胀开始消退，淤青逐渐消失。", "fr": "Le gonflement commence à diminuer. Les ecchymoses s'estompent.", "ar": "يبدأ التورّم بالانحسار. والكدمات تتلاشى.", "hi": "सूजन कम होने लगती है। नील फीके पड़ने लगते हैं।"}, "icon": "🌟"},
    21: {"title": {"en": "Three Weeks!", "es": "¡Tres semanas!", "zh": "三周了！", "fr": "Trois semaines !", "ar": "ثلاثة أسابيع!", "hi": "तीन सप्ताह!"}, "message": {"en": "Most bruising should be gone. Feeling more normal!", "es": "La mayoría de los moretones deberían haber desaparecido. ¡Te sientes más normal!", "zh": "大部分淤青应该已经消退。感觉更正常了！", "fr": "La plupart des ecchymoses devraient avoir disparu. Vous vous sentez plus normal !", "ar": "من المفترض أن تكون معظم الكدمات قد زالت. تشعر بحال أفضل!", "hi": "अधिकांश नील चले जाने चाहिए। अब अधिक सामान्य महसूस हो रहा है!"}, "icon": "✨"},
    30: {"title": {"en": "One Month!", "es": "¡Un mes!", "zh": "一个月了！", "fr": "Un mois !", "ar": "شهر واحد!", "hi": "एक महीना!"}, "message": {"en": "Major healing accomplished. Results emerging!", "es": "Gran parte de la recuperación lograda. ¡Los resultados empiezan a verse!", "zh": "主要的愈合已完成。效果开始显现！", "fr": "La majeure partie de la guérison est accomplie. Les résultats apparaissent !", "ar": "تحقّق جزء كبير من الشفاء. وبدأت النتائج بالظهور!", "hi": "अधिकांश उपचार पूरा हुआ। परिणाम दिखने लगे हैं!"}, "icon": "🏆"},
    60: {"title": {"en": "Two Months!", "es": "¡Dos meses!", "zh": "两个月了！", "fr": "Deux mois !", "ar": "شهران!", "hi": "दो महीने!"}, "message": {"en": "Swelling continues to improve. Almost there!", "es": "La hinchazón sigue mejorando. ¡Ya casi llegas!", "zh": "肿胀持续改善。就快好了！", "fr": "Le gonflement continue de s'améliorer. Vous y êtes presque !", "ar": "يستمر التورّم في التحسّن. أوشكت على الوصول!", "hi": "सूजन में सुधार जारी है। बस पहुँचने ही वाले हैं!"}, "icon": "🌸"},
    90: {"title": {"en": "Three Months!", "es": "¡Tres meses!", "zh": "三个月了！", "fr": "Trois mois !", "ar": "ثلاثة أشهر!", "hi": "तीन महीने!"}, "message": {"en": "Final results starting to show!", "es": "¡Los resultados finales empiezan a notarse!", "zh": "最终效果开始显现！", "fr": "Les résultats définitifs commencent à apparaître !", "ar": "بدأت النتائج النهائية بالظهور!", "hi": "अंतिम परिणाम दिखने लगे हैं!"}, "icon": "💫"}
}

# Mascot expressions based on recovery day
def get_mascot_message(day):
    """Get mascot message based on recovery day"""
    if day <= 3:
        return {"emoji": "🌸", "expression": "determined", "message": t("mascot_d3")}
    elif day <= 7:
        return {"emoji": "🌸", "expression": "encouraging", "message": t("mascot_d7")}
    elif day <= 14:
        return {"emoji": "🌸", "expression": "happy", "message": t("mascot_d14")}
    elif day <= 30:
        return {"emoji": "🌸", "expression": "proud", "message": t("mascot_d30")}
    else:
        return {"emoji": "🌸", "expression": "celebrating", "message": t("mascot_d31")}

# Self-care checklist items
SELF_CARE_CHECKLIST = [
    {"id": "meds", "icon": "💊", "label": {"en": "Took medications", "es": "Tomé los medicamentos", "zh": "已服药", "fr": "Pris mes médicaments", "ar": "تناولت الأدوية", "hi": "दवाएं लीं"}},
    {"id": "water", "icon": "💧", "label": {"en": "Drank 8 glasses of water", "es": "Bebí 8 vasos de agua", "zh": "喝了 8 杯水", "fr": "Bu 8 verres d'eau", "ar": "شربت 8 أكواب ماء", "hi": "8 गिलास पानी पिया"}},
    {"id": "food", "icon": "🥗", "label": {"en": "Ate nutritious food", "es": "Comí alimentos nutritivos", "zh": "吃了有营养的食物", "fr": "Mangé des aliments nutritifs", "ar": "تناولت طعامًا مغذّيًا", "hi": "पौष्टिक भोजन किया"}},
    {"id": "rest", "icon": "😴", "label": {"en": "Rested enough", "es": "Descansé lo suficiente", "zh": "休息充足", "fr": "Me suis suffisamment reposé", "ar": "ارتحت بما يكفي", "hi": "पर्याप्त आराम किया"}},
    {"id": "movement", "icon": "🚶", "label": {"en": "Did gentle movement (if approved)", "es": "Hice movimiento suave (si está aprobado)", "zh": "进行了温和的活动（如获准）", "fr": "Fait des mouvements doux (si autorisé)", "ar": "قمت بحركة خفيفة (إن سُمح)", "hi": "हल्की गतिविधि की (यदि अनुमति हो)"}},
    {"id": "breathing", "icon": "🌬️", "label": {"en": "Practiced deep breathing", "es": "Practiqué respiración profunda", "zh": "练习了深呼吸", "fr": "Pratiqué la respiration profonde", "ar": "تدرّبت على التنفّس العميق", "hi": "गहरी सांस लेने का अभ्यास किया"}},
    {"id": "support", "icon": "💚", "label": {"en": "Reached out to someone supportive", "es": "Contacté a alguien que me apoya", "zh": "联系了支持我的人", "fr": "Contacté une personne de soutien", "ar": "تواصلت مع شخص داعم", "hi": "किसी सहयोगी व्यक्ति से संपर्क किया"}}
]

# Mood options with emojis
# label/response are {lang: str} — resolve with loc(). 'id' is a stable key
# used for button keys and stored history (language-independent).
MOOD_OPTIONS = [
    {"emoji": "😢", "id": "struggling", "color": "#FFB4B4",
     "label": {"en": "Struggling", "es": "Con dificultad", "zh": "很难受", "fr": "En difficulté", "ar": "أعاني", "hi": "संघर्ष"},
     "response": {"en": "I'm sorry you're having a hard time. Remember, it's okay to not be okay. Healing is tough. 💚", "es": "Lamento que estés pasando un momento difícil. Recuerda que está bien no estar bien. Sanar es duro. 💚", "zh": "很抱歉你正在经历艰难的时刻。记住，感觉不好也没关系。康复很不容易。💚", "fr": "Je suis désolé que vous traversiez un moment difficile. Rappelez-vous qu'il est normal de ne pas aller bien. Guérir est difficile. 💚", "ar": "يؤسفني أنك تمر بوقت عصيب. تذكّر أنه لا بأس ألّا تكون بخير. التعافي صعب. 💚", "hi": "मुझे दुख है कि आप कठिन समय से गुजर रहे हैं। याद रखें, ठीक महसूस न करना भी ठीक है। ठीक होना कठिन है। 💚"}},
    {"emoji": "😐", "id": "okay", "color": "#FFE4B4",
     "label": {"en": "Okay", "es": "Regular", "zh": "还行", "fr": "Correct", "ar": "لا بأس", "hi": "ठीक-ठाक"},
     "response": {"en": "Okay days are perfectly normal during recovery. You're doing great just by getting through it!", "es": "Los días regulares son totalmente normales durante la recuperación. ¡Lo haces genial solo con seguir adelante!", "zh": "康复期间感觉一般的日子完全正常。能坚持下来你就已经很棒了！", "fr": "Les journées « correctes » sont tout à fait normales pendant la convalescence. Rien que de tenir bon, vous faites du très bon travail !", "ar": "الأيام العادية طبيعية تمامًا أثناء التعافي. مجرد تجاوزك لها يعني أنك تبلي بلاءً حسنًا!", "hi": "रिकवरी के दौरान ठीक-ठाक दिन बिल्कुल सामान्य हैं। बस इससे गुजरना ही आपकी बड़ी बात है!"}},
    {"emoji": "🙂", "id": "good", "color": "#C4E8C4",
     "label": {"en": "Good", "es": "Bien", "zh": "不错", "fr": "Bien", "ar": "جيد", "hi": "अच्छा"},
     "response": {"en": "That's wonderful to hear! Keep up the positive energy! 🌸", "es": "¡Qué bueno saberlo! ¡Sigue con esa energía positiva! 🌸", "zh": "听到这个真好！继续保持积极的能量！🌸", "fr": "C'est merveilleux à entendre ! Gardez cette énergie positive ! 🌸", "ar": "يسعدني سماع ذلك! حافظ على طاقتك الإيجابية! 🌸", "hi": "यह सुनकर बहुत अच्छा लगा! इसी सकारात्मक ऊर्जा को बनाए रखें! 🌸"}},
    {"emoji": "😊", "id": "great", "color": "#A8D8A8",
     "label": {"en": "Great", "es": "Genial", "zh": "很好", "fr": "Très bien", "ar": "رائع", "hi": "बहुत बढ़िया"},
     "response": {"en": "So happy for you! What a great recovery day! 🎉", "es": "¡Qué alegría por ti! ¡Qué gran día de recuperación! 🎉", "zh": "真为你高兴！多么棒的康复日！🎉", "fr": "Je suis si heureux pour vous ! Quelle belle journée de rétablissement ! 🎉", "ar": "أنا سعيد جدًا من أجلك! يا له من يوم تعافٍ رائع! 🎉", "hi": "आपके लिए बहुत खुशी है! कितना शानदार रिकवरी दिन! 🎉"}}
]

# Gentle emotional reminders on the emotional check-in — {lang: [...]} (loc_list).
EM_REMINDERS = {
    "en": [
        "🌸 Swelling distorts your results - don't judge what you see right now",
        "🦋 Comparison is the thief of joy - everyone heals differently",
        "📱 It's okay to limit social media and 'transformation' photos",
        "💕 Reach out to friends, family, or your surgeon if you're struggling",
        "🌱 Healing takes time - be patient with yourself",
        "💚 Your body is working hard to heal",
        "🌙 Rest is productive - don't feel guilty",
        "☀️ Small progress is still progress",
        "🌷 Trust the process - your body knows how to heal",
        "💜 It's okay to have emotional ups and downs during recovery",
    ],
    "es": [
        "🌸 La hinchazón distorsiona tus resultados: no juzgues lo que ves ahora mismo",
        "🦋 La comparación roba la alegría: cada persona sana de manera diferente",
        "📱 Está bien limitar las redes sociales y las fotos de 'transformación'",
        "💕 Busca apoyo en amigos, familia o tu cirujano si lo estás pasando mal",
        "🌱 Sanar lleva tiempo: ten paciencia contigo mismo",
        "💚 Tu cuerpo está trabajando duro para sanar",
        "🌙 Descansar es productivo: no te sientas culpable",
        "☀️ Un pequeño progreso sigue siendo progreso",
        "🌷 Confía en el proceso: tu cuerpo sabe cómo sanar",
        "💜 Está bien tener altibajos emocionales durante la recuperación",
    ],
    "zh": [
        "🌸 肿胀会扭曲你的效果——不要用现在看到的样子来评判",
        "🦋 比较会偷走快乐——每个人的康复都不一样",
        "📱 适当减少社交媒体和‘蜕变’照片是可以的",
        "💕 如果你感到难受，向朋友、家人或外科医生求助",
        "🌱 康复需要时间——对自己耐心一点",
        "💚 你的身体正在努力愈合",
        "🌙 休息是有意义的——不要有负罪感",
        "☀️ 再小的进步也是进步",
        "🌷 相信过程——你的身体知道如何愈合",
        "💜 康复期间有情绪起伏是正常的",
    ],
    "fr": [
        "🌸 Le gonflement fausse vos résultats : ne jugez pas ce que vous voyez en ce moment",
        "🦋 La comparaison vole la joie : chacun guérit différemment",
        "📱 Il est normal de limiter les réseaux sociaux et les photos de « transformation »",
        "💕 Tournez-vous vers vos amis, votre famille ou votre chirurgien si vous avez du mal",
        "🌱 La guérison prend du temps : soyez patient avec vous-même",
        "💚 Votre corps travaille dur pour guérir",
        "🌙 Le repos est productif : ne culpabilisez pas",
        "☀️ Un petit progrès reste un progrès",
        "🌷 Faites confiance au processus : votre corps sait comment guérir",
        "💜 Il est normal d'avoir des hauts et des bas émotionnels pendant la convalescence",
    ],
    "ar": [
        "🌸 التورّم يشوّه نتائجك - لا تحكم على ما تراه الآن",
        "🦋 المقارنة تسرق الفرح - كل شخص يتعافى بطريقة مختلفة",
        "📱 لا بأس أن تقلّل من وسائل التواصل وصور ‘التحوّل’",
        "💕 تواصل مع الأصدقاء أو العائلة أو جرّاحك إذا كنت تعاني",
        "🌱 التعافي يستغرق وقتًا - كن صبورًا مع نفسك",
        "💚 جسدك يعمل بجد على الشفاء",
        "🌙 الراحة مثمرة - لا تشعر بالذنب",
        "☀️ التقدّم البسيط يبقى تقدّمًا",
        "🌷 ثق بالعملية - جسدك يعرف كيف يشفى",
        "💜 لا بأس أن تمر بتقلّبات عاطفية أثناء التعافي",
    ],
    "hi": [
        "🌸 सूजन आपके परिणामों को विकृत करती है — अभी जो दिख रहा है उससे आकलन न करें",
        "🦋 तुलना खुशी छीन लेती है — हर कोई अलग तरह से ठीक होता है",
        "📱 सोशल मीडिया और ‘ट्रांसफ़ॉर्मेशन’ फ़ोटो सीमित करना ठीक है",
        "💕 यदि आप संघर्ष कर रहे हैं तो दोस्तों, परिवार या अपने सर्जन से संपर्क करें",
        "🌱 ठीक होने में समय लगता है — खुद के साथ धैर्य रखें",
        "💚 आपका शरीर ठीक होने के लिए कड़ी मेहनत कर रहा है",
        "🌙 आराम करना उपयोगी है — अपराधबोध महसूस न करें",
        "☀️ छोटी प्रगति भी प्रगति है",
        "🌷 प्रक्रिया पर भरोसा रखें — आपका शरीर जानता है कि कैसे ठीक होना है",
        "💜 रिकवरी के दौरान भावनात्मक उतार-चढ़ाव होना ठीक है",
    ],
}

# Symptom checker data
SYMPTOM_CHECKER = {
    "normal": {
        "symptoms": [
            "Mild to moderate swelling",
            "Bruising (yellow, purple, green)",
            "Mild discomfort or tightness",
            "Numbness or tingling",
            "Itching around incisions",
            "Fatigue or tiredness",
            "Mild headache",
            "Constipation (from pain meds)",
            "Dry skin around incision"
        ],
        "message": "These symptoms are typically normal during recovery. Continue following your surgeon's instructions.",
        "action": "Monitor and continue care",
        "color": "#E8F5E8"
    },
    "call_soon": {
        "symptoms": [
            "Increasing pain not relieved by medication",
            "Swelling that seems to be getting worse after day 3",
            "Persistent nausea or vomiting",
            "Drainage that changes color or smells bad",
            "Redness spreading from incision",
            "Low-grade fever (99-100.4°F)"
        ],
        "message": "These symptoms may need attention. Call your surgeon's office during business hours.",
        "action": "Call surgeon within 24 hours",
        "color": "#FFF8E7"
    },
    "urgent": {
        "symptoms": [
            "High fever (over 101°F)",
            "Sudden severe pain",
            "Heavy bleeding that won't stop",
            "Signs of infection (hot, red, swollen)",
            "Difficulty breathing",
            "Chest pain",
            "Severe dizziness or fainting",
            "Calf pain or swelling (possible blood clot)"
        ],
        "message": "These symptoms require immediate attention!",
        "action": "Call surgeon immediately or go to ER",
        "color": "#FFE5E5"
    }
}

# Medical Sources for Citations
MEDICAL_SOURCES = {
    "asps": {
        "name": "American Society of Plastic Surgeons",
        "url": "https://www.plasticsurgery.org",
        "abbrev": "ASPS"
    },
    "mayo": {
        "name": "Mayo Clinic",
        "url": "https://www.mayoclinic.org",
        "abbrev": "Mayo Clinic"
    },
    "cleveland": {
        "name": "Cleveland Clinic",
        "url": "https://my.clevelandclinic.org",
        "abbrev": "Cleveland Clinic"
    },
    "webmd": {
        "name": "WebMD",
        "url": "https://www.webmd.com",
        "abbrev": "WebMD"
    },
    "realself": {
        "name": "RealSelf",
        "url": "https://www.realself.com",
        "abbrev": "RealSelf"
    }
}

# Surgery Resources by procedure
SURGERY_RESOURCES = {
    "rhinoplasty": {
        "name": "Rhinoplasty (Nose Surgery)",
        "links": [
            {"source": "Mayo Clinic", "url": "https://www.mayoclinic.org/tests-procedures/rhinoplasty/about/pac-20384532"},
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/rhinoplasty"},
            {"source": "Cleveland Clinic", "url": "https://my.clevelandclinic.org/health/treatments/11023-rhinoplasty-nose-surgery"}
        ],
        "recovery_time": "1-2 weeks for initial recovery, 6-12 months for final results",
        "common_symptoms": "Swelling, bruising around eyes, nasal congestion, mild discomfort"
    },
    "facelift": {
        "name": "Facelift",
        "links": [
            {"source": "Mayo Clinic", "url": "https://www.mayoclinic.org/tests-procedures/face-lift/about/pac-20394059"},
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/facelift"}
        ],
        "recovery_time": "2-4 weeks, with final results at 2-3 months",
        "common_symptoms": "Swelling, bruising, tightness, numbness"
    },
    "breast_augmentation": {
        "name": "Breast Augmentation",
        "links": [
            {"source": "Mayo Clinic", "url": "https://www.mayoclinic.org/tests-procedures/breast-augmentation/about/pac-20393178"},
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-augmentation"}
        ],
        "recovery_time": "1-2 weeks, avoid strenuous activity for 4-6 weeks",
        "common_symptoms": "Swelling, soreness, tightness, sensitivity changes"
    },
    "buttock_enhancement": {
        "name": "Buttock Enhancement (Gluteal Augmentation/BBL)",
        "links": [
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/buttock-enhancement"}
        ],
        "recovery_time": "2-3 weeks, avoid sitting directly for 2-6 weeks",
        "common_symptoms": "Swelling, bruising, discomfort when sitting"
    },
    "tummy_tuck": {
        "name": "Tummy Tuck (Abdominoplasty)",
        "links": [
            {"source": "Mayo Clinic", "url": "https://www.mayoclinic.org/tests-procedures/tummy-tuck/about/pac-20384892"},
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/tummy-tuck"}
        ],
        "recovery_time": "2-4 weeks, full recovery 3-6 months",
        "common_symptoms": "Swelling, bruising, tightness, drain tubes initially"
    },
    "liposuction": {
        "name": "Liposuction",
        "links": [
            {"source": "Mayo Clinic", "url": "https://www.mayoclinic.org/tests-procedures/liposuction/about/pac-20384586"},
            {"source": "ASPS", "url": "https://www.plasticsurgery.org/cosmetic-procedures/liposuction"}
        ],
        "recovery_time": "1-2 weeks, compression garments for several weeks",
        "common_symptoms": "Swelling, bruising, fluid drainage, numbness"
    }
}

# FAQ data
FAQ_DATA = [
    {
        "question": "When can I shower after surgery?",
        "answer": "This varies by procedure. Most surgeons allow showering 24-48 hours after surgery, but you may need to keep incisions dry or covered. Always follow your surgeon's specific instructions.",
        "source": "ASPS"
    },
    {
        "question": "When can I exercise after surgery?",
        "answer": "Light walking is usually encouraged within days of surgery. Most surgeons recommend waiting 4-6 weeks before any strenuous exercise. Always get clearance from your surgeon first.",
        "source": "Mayo Clinic"
    },
    {
        "question": "Is bruising normal?",
        "answer": "Yes! Bruising is very common and typically peaks around day 2-3 and then gradually fades over 1-3 weeks. Colors may change from purple to green to yellow as it heals.",
        "source": "Cleveland Clinic"
    },
    {
        "question": "When will swelling go down?",
        "answer": "Swelling peaks around day 2-3, then gradually decreases. Most swelling resolves within 2-4 weeks, but subtle swelling can persist for months. Final results may take 6-12 months.",
        "source": "ASPS"
    },
    {
        "question": "When can I wear makeup?",
        "answer": "For facial procedures, most surgeons recommend waiting until incisions are fully healed (usually 10-14 days) before applying makeup near surgical areas.",
        "source": "RealSelf"
    },
    {
        "question": "Is it normal to feel emotional after surgery?",
        "answer": "Absolutely! Post-surgical blues are very common due to anesthesia, pain medications, limited mobility, and the body's healing response. These feelings usually improve within 1-2 weeks.",
        "source": "Cleveland Clinic"
    },
    {
        "question": "When should I call my surgeon?",
        "answer": "Call if you have: fever over 101°F, sudden increase in pain, heavy bleeding, signs of infection (redness, warmth, discharge), difficulty breathing, or anything that concerns you.",
        "source": "Mayo Clinic"
    },
    {
        "question": "Can I sleep on my side?",
        "answer": "This depends on your procedure. For facial surgery, sleep elevated on your back. For breast surgery, sleep on your back. For body procedures, follow your surgeon's guidance. Most restrictions last 2-4 weeks.",
        "source": "ASPS"
    }
]

def get_citation_html(source_keys, inline=True):
    """Generate citation HTML for given source keys"""
    if isinstance(source_keys, str):
        source_keys = [source_keys]

    citations = []
    for key in source_keys:
        if key in MEDICAL_SOURCES:
            src = MEDICAL_SOURCES[key]
            citations.append(f'<a href="{src["url"]}" target="_blank" style="color: #5A7A5A; text-decoration: none;">{src["abbrev"]}</a>')

    if inline:
        return f'<span class="citation-inline">Sources: {", ".join(citations)}</span>'
    return citations

# ============================================
# GOOGLE ANALYTICS
# ============================================
import streamlit.components.v1 as components

# Inject GA into parent frame for reliable tracking
components.html("""
<script async src="https://www.googletagmanager.com/gtag/js?id=G-63W4QGD1SJ"></script>
<script>
  // Initialize in current frame
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-63W4QGD1SJ');

  // Also inject into parent frame (Streamlit's main window)
  try {
    if (window.parent && window.parent !== window) {
      var parentWindow = window.parent;
      if (!parentWindow.gtag) {
        parentWindow.dataLayer = parentWindow.dataLayer || [];
        parentWindow.gtag = function(){parentWindow.dataLayer.push(arguments);};
        parentWindow.gtag('js', new Date());
        parentWindow.gtag('config', 'G-63W4QGD1SJ');

        // Load gtag.js in parent
        var script = parentWindow.document.createElement('script');
        script.async = true;
        script.src = 'https://www.googletagmanager.com/gtag/js?id=G-63W4QGD1SJ';
        parentWindow.document.head.appendChild(script);
      }
    }
  } catch(e) { console.log('GA parent injection skipped'); }
</script>
""", height=0)

# ============================================
# PWA (Progressive Web App) Setup
# ============================================
components.html("""
<script>
  // Inject PWA elements into parent frame
  try {
    if (window.parent && window.parent.document) {
      var parentDoc = window.parent.document;
      var parentHead = parentDoc.head;

      // Add manifest link if not already present
      if (!parentDoc.querySelector('link[rel="manifest"]')) {
        var manifest = parentDoc.createElement('link');
        manifest.rel = 'manifest';
        manifest.href = '/app/static/manifest.json';
        parentHead.appendChild(manifest);
      }

      // Add theme color meta tag
      if (!parentDoc.querySelector('meta[name="theme-color"]')) {
        var themeColor = parentDoc.createElement('meta');
        themeColor.name = 'theme-color';
        themeColor.content = '#A8C5A8';
        parentHead.appendChild(themeColor);
      }

      // Add Apple touch icon
      if (!parentDoc.querySelector('link[rel="apple-touch-icon"]')) {
        var appleIcon = parentDoc.createElement('link');
        appleIcon.rel = 'apple-touch-icon';
        appleIcon.href = '/app/static/icon-192.png';
        parentHead.appendChild(appleIcon);
      }

      // Add mobile web app capable meta tags
      if (!parentDoc.querySelector('meta[name="mobile-web-app-capable"]')) {
        var mobileCapable = parentDoc.createElement('meta');
        mobileCapable.name = 'mobile-web-app-capable';
        mobileCapable.content = 'yes';
        parentHead.appendChild(mobileCapable);
      }

      if (!parentDoc.querySelector('meta[name="apple-mobile-web-app-capable"]')) {
        var appleCapable = parentDoc.createElement('meta');
        appleCapable.name = 'apple-mobile-web-app-capable';
        appleCapable.content = 'yes';
        parentHead.appendChild(appleCapable);
      }

      if (!parentDoc.querySelector('meta[name="apple-mobile-web-app-status-bar-style"]')) {
        var statusBar = parentDoc.createElement('meta');
        statusBar.name = 'apple-mobile-web-app-status-bar-style';
        statusBar.content = 'default';
        parentHead.appendChild(statusBar);
      }

      // Register service worker
      if ('serviceWorker' in window.parent.navigator) {
        window.parent.navigator.serviceWorker.register('/app/static/sw.js', {scope: '/'})
          .then(function(registration) {
            console.log('My Recovery Buddy: Service Worker registered with scope:', registration.scope);
          })
          .catch(function(error) {
            console.log('My Recovery Buddy: Service Worker registration failed:', error);
          });
      }
    }
  } catch(e) {
    console.log('PWA setup skipped:', e);
  }
</script>
""", height=0)

# ============================================
# CUSTOM CSS - Luxury Wellness Spa Aesthetic
# ============================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap');

    /* Color Palette - Improved contrast for readability */
    :root {
        --sage-light: #E8F0E8;
        --sage: #A8C5A8;
        --sage-dark: #5A7A5A;
        --pink-light: #FDF2F4;
        --pink: #F5D5DC;
        --pink-accent: #E8B4BC;
        --cream: #FDFBF7;
        --cream-dark: #F5F0E8;
        --text-dark: #2D3A2D;
        --text-medium: #3D4D3D;
        --text-light: #3A4A3A;
        --white: #FFFFFF;
        --shadow: rgba(61, 74, 61, 0.08);
        --shadow-hover: rgba(61, 74, 61, 0.12);
    }

    /* ===== CRITICAL: ENSURE ALL TEXT IS DARK AND READABLE ===== */

    /* Global dark text for content elements */
    .main p, .main span, .main li, .main td, .main th, .main label {
        color: #333333 !important;
    }

    /* Headers always dark green */
    .main h1, .main h2, .main h3, .main h4, .main h5, .main h6 {
        color: #2C5530 !important;
    }

    /* Subtext and captions - MUST BE DARK */
    .stat-label, small, .caption, .subtext {
        color: #555555 !important;
    }

    /* Streamlit caption elements - MUST BE DARK */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] span,
    .stCaption,
    [class*="caption"] {
        color: #555555 !important;
    }

    /* Links should be blue and clickable */
    a:not(button):not(.stButton a) {
        color: #0066CC !important;
        text-decoration: underline !important;
    }

    a:not(button):not(.stButton a):hover {
        color: #004499 !important;
    }

    /* Ensure markdown text is dark */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] span:not(.st-emotion-cache-10trblm),
    [data-testid="stMarkdownContainer"] li {
        color: #333333 !important;
    }

    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {
        color: #2C5530 !important;
    }

    /* EXCEPTIONS: White text on dark backgrounds */
    .stButton > button,
    .stButton > button span,
    .stButton > button p {
        color: white !important;
    }

    /* Step circles with white text */
    .step-circle.completed {
        color: white !important;
    }

    /* Emergency banner red text */
    .emergency-banner p {
        color: #C0392B !important;
    }

    /* ===== WIDE LAYOUT & RESPONSIVE DESIGN ===== */

    /* Max width container for readability */
    .main .block-container {
        max-width: 1200px;
        padding: 2rem 2rem;
    }

    /* Responsive columns */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem 1rem;
        }

        [data-testid="column"] {
            width: 100% !important;
            flex: 100% !important;
        }
    }

    /* Privacy badge styles */
    .privacy-badge {
        background: linear-gradient(135deg, #E8F5E8 0%, #F0FFF0 100%);
        border: 1px solid #A8C5A8;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        font-size: 0.8rem;
        color: #3D6B3D;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Welcome back card */
    .welcome-back-card {
        background: linear-gradient(135deg, #FDF2F4 0%, #FFEEF2 100%);
        border: 1px solid #E8B4BC;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }

    /* Dashboard stat card */
    .stat-card {
        background: #FFFFFF;
        border: 1px solid #E8F0E8;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    .stat-card .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #2C5530 !important;
    }

    .stat-card .stat-label {
        font-size: 0.85rem;
        color: #555555 !important;
        margin-top: 0.25rem;
    }

    /* Section divider */
    .section-divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #E8F0E8, transparent);
        margin: 1.5rem 0;
    }

    /* Home button */
    .home-button {
        position: fixed;
        bottom: 20px;
        right: 20px;
        z-index: 999;
    }

    /* ===== HIDE ALL STREAMLIT INTERNAL DEBUG/KEY ELEMENTS ===== */

    /* Hide any element showing internal keys - comprehensive targeting */
    [data-testid="stWidgetLabel"] span[style*="visibility: hidden"],
    .st-emotion-cache-ue6h4q,
    div[data-testid="stMarkdownContainer"] > div:empty,
    [class*="eyeqlp"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* Hide auto-generated key displays in Streamlit 1.50+ */
    [data-testid="stExpander"] summary > span:first-child:not(:last-child),
    [data-testid="stExpander"] summary div[data-testid="stMarkdownContainer"]:has(p:empty),
    details summary > div:first-child:empty {
        display: none !important;
    }

    /* Force expander summary to show only the label text */
    [data-testid="stExpander"] summary {
        display: flex !important;
        align-items: center !important;
    }

    [data-testid="stExpander"] summary > div {
        flex-grow: 1 !important;
    }

    /* Ensure expander text is visible and correct */
    [data-testid="stExpander"] summary p {
        color: #2D3A2D !important;
        margin: 0 !important;
        font-size: 1rem !important;
    }

    /* Hide any raw text fallback for icons (like _arrow_right_) */
    [data-testid="stExpander"] summary span[data-testid] {
        font-size: 0 !important;
    }

    [data-testid="stExpander"] summary span[data-testid]::before {
        content: "▶" !important;
        font-size: 0.8rem !important;
    }

    [data-testid="stExpander"][open] summary span[data-testid]::before {
        content: "▼" !important;
    }

    /* Hide Streamlit internal icon text like :material/arrow: */
    [data-testid="stExpanderToggleIcon"] {
        font-size: 0 !important;
        width: 1rem !important;
        height: 1rem !important;
    }

    [data-testid="stExpanderToggleIcon"]::before {
        content: "▶" !important;
        font-size: 0.8rem !important;
        display: block !important;
    }

    details[open] [data-testid="stExpanderToggleIcon"]::before {
        content: "▼" !important;
    }

    /* Input elements - white background, dark text */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #2D3A2D !important;
        border: 2px solid #D0D8D0 !important;
    }

    /* Multiselect chips - sage green instead of red */
    .stMultiSelect [data-baseweb="tag"] {
        background-color: #A8C5A8 !important;
        border-color: #5A7A5A !important;
    }

    .stMultiSelect [data-baseweb="tag"] span {
        color: #2D3A2D !important;
    }

    /* Slider number - remove ALL colored backgrounds */
    .stSlider [data-baseweb="slider"] [data-testid="stThumbValue"],
    .stSlider div[data-testid="stTickBarMax"],
    .stSlider div[data-testid="stTickBarMin"],
    .stSlider [data-testid="stThumbValue"],
    .stSlider span[data-testid="stThumbValue"] {
        background: transparent !important;
        background-color: transparent !important;
        color: #2D3A2D !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Slider thumb value - the number display above the slider */
    [data-testid="stThumbValue"] {
        background: transparent !important;
        background-color: transparent !important;
        color: #2D3A2D !important;
        font-weight: 600 !important;
    }

    /* Slider - clean styling without borders */
    .stSlider > div > div {
        background: transparent !important;
    }

    /* ===== EXPANDER STYLING - WHITE/LIGHT HEADERS ===== */

    /* Expander header - white background */
    [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid #E0E8E0 !important;
        border-radius: 12px !important;
        margin-bottom: 1rem !important;
    }

    [data-testid="stExpander"] > details {
        background: #FFFFFF !important;
        border: none !important;
    }

    [data-testid="stExpander"] > details > summary {
        background: #FFFFFF !important;
        color: #2D3A2D !important;
        padding: 1rem !important;
        border-radius: 12px !important;
    }

    /* Expander header text */
    [data-testid="stExpander"] summary span {
        color: #2D3A2D !important;
        font-weight: 500 !important;
    }

    /* Expander content area */
    [data-testid="stExpander"] > details > div {
        background: #FAFAFA !important;
        padding: 1rem !important;
        border-top: 1px solid #E0E8E0 !important;
    }

    /* ===== SECTION SPACING ===== */

    /* Add breathing room between major sections */
    .stMarkdown h4 {
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }

    /* Space after cards */
    .wellness-card {
        margin-bottom: 1.5rem !important;
    }

    /* Space between form elements */
    .stSelectbox, .stTextInput, .stNumberInput, .stSlider {
        margin-bottom: 1rem !important;
    }

    /* Add padding to checkbox groups */
    .stCheckbox {
        margin-bottom: 0.5rem !important;
    }

    /* Global Styles */
    .stApp {
        background: linear-gradient(180deg, var(--cream) 0%, var(--sage-light) 100%);
        min-height: 100vh;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Main container */
    .main .block-container {
        padding: 2rem 1rem 4rem 1rem;
        max-width: 720px;
    }

    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Playfair Display', serif !important;
        color: var(--text-dark) !important;
    }

    p, li, span, div, label {
        font-family: 'Inter', sans-serif !important;
    }

    /* Ensure all form labels are dark and readable */
    label, .stTextInput label, .stSelectbox label, .stNumberInput label,
    .stSlider label, .stCheckbox label, .stRadio label {
        color: #2D3A2D !important;
    }

    /* Make slider value text dark */
    .stSlider [data-testid="stTickBarMin"],
    .stSlider [data-testid="stTickBarMax"],
    .stSlider [data-baseweb="slider"] > div > div > div {
        color: #2D3A2D !important;
    }

    /* ===== GLOBAL INPUT FIXES - WHITE BG, DARK TEXT ===== */

    /* All text inputs - white background, dark text */
    input, textarea {
        background-color: #FFFFFF !important;
        color: #2D3A2D !important;
    }

    /* Number input specifically */
    .stNumberInput input {
        background-color: #FFFFFF !important;
        color: #2D3A2D !important;
        border: 2px solid #D0D8D0 !important;
    }

    .stNumberInput > div > div > input {
        background: #FFFFFF !important;
        color: #2D3A2D !important;
    }

    /* Number input buttons */
    .stNumberInput button {
        background: #F5F5F5 !important;
        color: #2D3A2D !important;
    }

    /* All checkboxes - dark readable text */
    .stCheckbox label span,
    .stCheckbox > label > div > p,
    .stCheckbox label p {
        color: #2D3A2D !important;
    }

    /* Checkbox container styling */
    .stCheckbox > label {
        color: #2D3A2D !important;
        background: transparent !important;
    }

    /* Checkbox text specifically */
    [data-testid="stCheckbox"] label,
    [data-testid="stCheckbox"] span {
        color: #2D3A2D !important;
    }

    /* Expander styling - be specific, don't style all divs */
    .streamlit-expanderContent {
        background: #FFFFFF !important;
    }

    .streamlit-expanderContent p,
    .streamlit-expanderContent > p {
        color: #2D3A2D !important;
    }

    /* Expander header text only */
    [data-testid="stExpander"] summary span {
        color: #2D3A2D !important;
    }

    /* Sidebar styling - specific elements only */
    section[data-testid="stSidebar"] {
        background: #FDFBF7 !important;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p {
        color: #2D3A2D !important;
    }

    /* Sidebar expander */
    section[data-testid="stSidebar"] .streamlit-expanderContent {
        background: #F5F0E8 !important;
    }

    /* Text area styling */
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #2D3A2D !important;
        border: 2px solid #D0D8D0 !important;
    }

    /* Select box text */
    .stSelectbox div[data-baseweb="select"] {
        background: #FFFFFF !important;
    }

    .stSelectbox div[data-baseweb="select"] > div {
        color: #2D3A2D !important;
        background: #FFFFFF !important;
    }

    /* Multiselect */
    .stMultiSelect div[data-baseweb="select"] {
        background: #FFFFFF !important;
    }

    .stMultiSelect span {
        color: #2D3A2D !important;
    }

    /* Open dropdown menu (popover is rendered OUTSIDE .stSelectbox, so target globally) */
    div[data-baseweb="popover"],
    ul[data-baseweb="menu"],
    div[data-baseweb="popover"] ul {
        background: #FFFFFF !important;
    }

    ul[data-baseweb="menu"] li,
    li[role="option"] {
        background: #FFFFFF !important;
        color: #2D3A2D !important;
    }

    ul[data-baseweb="menu"] li:hover,
    li[role="option"]:hover,
    li[role="option"][aria-selected="true"] {
        background: #E8F0E8 !important;
        color: #2D3A2D !important;
    }

    /* Date picker calendar popover */
    div[data-baseweb="calendar"],
    div[data-baseweb="calendar"] div {
        background: #FFFFFF !important;
        color: #2D3A2D !important;
    }

    div[data-baseweb="calendar"] button {
        color: #2D3A2D !important;
    }

    /* Slider - remove any red border/outline */
    .stSlider > div {
        border: none !important;
        outline: none !important;
    }

    .stSlider [data-baseweb="slider"] {
        border: none !important;
        outline: none !important;
    }

    /* File uploader */
    .stFileUploader {
        background: #FFFFFF !important;
    }

    .stFileUploader label {
        color: #2D3A2D !important;
    }

    /* Download button */
    .stDownloadButton button {
        background: #FFFFFF !important;
        color: #2D3A2D !important;
        border: 2px solid #A8C5A8 !important;
    }

    /* Logo Header - Fixed cutoff issues */
    .logo-header {
        text-align: center;
        padding: 2rem 1rem 2rem 1rem;
        margin-bottom: 1.5rem;
        overflow: visible;
    }

    .logo-header svg {
        max-width: 100%;
        height: auto;
        overflow: visible;
    }

    /* Mobile responsive logo */
    @media (max-width: 600px) {
        .logo-header {
            padding: 1.5rem 0.5rem 1.5rem 0.5rem;
        }
        .logo-header svg {
            width: 100%;
            max-width: 360px;
        }
    }

    .logo-icon {
        font-size: 3.5rem;
        margin-bottom: 0.5rem;
        display: block;
    }

    .logo-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.2rem;
        font-weight: 600;
        color: var(--text-dark);
        margin: 0;
        letter-spacing: -0.5px;
        padding-bottom: 0.25rem;
    }

    .logo-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        color: var(--text-light);
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
        font-weight: 400;
    }

    /* ===== FIX TEXT CUTOFF GLOBALLY ===== */
    /* Add padding-bottom to all containers */
    .wellness-card, .tip-card, .info-box, .success-box, .warning-box,
    .danger-box, .stat-card, .source-card, .legal-page, .disclaimer-modal {
        padding-bottom: 1.5rem !important;
        overflow: visible !important;
    }

    /* Ensure all text has bottom margin */
    p, h1, h2, h3, h4, h5, h6, li {
        margin-bottom: 0.5rem;
    }

    /* SVG text should not be clipped */
    svg text {
        overflow: visible;
    }

    /* Progress Steps */
    .progress-container {
        background: var(--white);
        border-radius: 20px;
        padding: 1.25rem 1.5rem;
        margin: 1.5rem 0 2rem 0;
        box-shadow: 0 2px 12px var(--shadow);
    }

    .progress-steps {
        display: flex;
        justify-content: space-between;
        align-items: center;
        position: relative;
    }

    .progress-step {
        display: flex;
        flex-direction: column;
        align-items: center;
        z-index: 2;
        flex: 1;
    }

    .step-circle {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }

    .step-circle.completed {
        background: linear-gradient(135deg, var(--sage) 0%, var(--sage-dark) 100%);
        color: white;
    }

    .step-circle.active {
        background: linear-gradient(135deg, var(--pink) 0%, var(--pink-accent) 100%);
        color: var(--text-dark);
        box-shadow: 0 4px 15px rgba(232, 180, 188, 0.4);
        transform: scale(1.1);
    }

    .step-circle.pending {
        background: var(--cream-dark);
        color: var(--text-light);
    }

    .step-label {
        font-size: 0.7rem;
        color: var(--text-light);
        margin-top: 0.5rem;
        text-align: center;
        font-weight: 500;
    }

    .step-label.active {
        color: var(--text-dark);
    }

    /* Progress bar line */
    .progress-line {
        position: absolute;
        top: 18px;
        left: 10%;
        right: 10%;
        height: 3px;
        background: var(--cream-dark);
        border-radius: 2px;
        z-index: 1;
    }

    .progress-line-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--sage) 0%, var(--sage-dark) 100%);
        border-radius: 2px;
        transition: width 0.5s ease;
    }

    /* Cards */
    .wellness-card {
        background: var(--white);
        border-radius: 24px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 20px var(--shadow);
        transition: all 0.3s ease;
    }

    .wellness-card:hover {
        box-shadow: 0 6px 25px var(--shadow-hover);
    }

    .wellness-card h3 {
        font-size: 1.4rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        color: #2C5530 !important;
    }

    .wellness-card p {
        color: #333333 !important;
    }

    /* Info boxes with gradients */
    .info-box {
        background: linear-gradient(135deg, var(--sage-light) 0%, rgba(168, 197, 168, 0.3) 100%);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--sage);
    }

    .info-box p {
        margin: 0;
        color: var(--text-dark);
        line-height: 1.6;
    }

    .warning-box {
        background: linear-gradient(135deg, #FFF8E7 0%, #FFF3D6 100%);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid #F5C842;
    }

    .warning-box p, .warning-box li, .warning-box strong, .warning-box span {
        color: #5C4813 !important;
    }

    .warning-box h3, .warning-box h4 {
        color: #4A3A0F !important;
    }

    .danger-box {
        background: linear-gradient(135deg, var(--pink-light) 0%, rgba(245, 213, 220, 0.5) 100%);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--pink-accent);
    }

    .danger-box p, .danger-box li, .danger-box strong, .danger-box span {
        color: #6B2D3A !important;
    }

    .danger-box h3, .danger-box h4 {
        color: #5A1F2B !important;
    }

    .success-box {
        background: linear-gradient(135deg, var(--sage-light) 0%, rgba(168, 197, 168, 0.4) 100%);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--sage-dark);
    }

    .success-box p {
        color: #2D4A2D !important;
        font-weight: 500;
    }

    /* Tip Card */
    .tip-card {
        background: linear-gradient(135deg, var(--white) 0%, var(--cream) 100%);
        border-radius: 20px;
        padding: 1.75rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 15px var(--shadow);
        border: 1px solid rgba(168, 197, 168, 0.2);
    }

    .tip-card h4 {
        color: #2D4A2D;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.75rem;
    }

    .tip-card p {
        font-size: 1.1rem;
        line-height: 1.7;
        color: var(--text-dark);
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--sage) 0%, var(--sage-dark) 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 50px !important;
        padding: 0.75rem 2rem !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        font-size: 1rem !important;
        letter-spacing: 0.3px !important;
        box-shadow: 0 4px 15px rgba(123, 163, 123, 0.3) !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(123, 163, 123, 0.4) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* Secondary buttons */
    .secondary-btn > button {
        background: var(--white) !important;
        color: var(--sage-dark) !important;
        border: 2px solid var(--sage) !important;
    }

    .secondary-btn > button:hover {
        background: var(--sage-light) !important;
    }

    /* Danger buttons - destructive actions */
    .danger-btn button,
    .danger-btn .stButton > button {
        background: linear-gradient(135deg, #E53935 0%, #C62828 100%) !important;
        color: white !important;
        border: none !important;
    }

    .danger-btn button:hover,
    .danger-btn .stButton > button:hover {
        background: linear-gradient(135deg, #D32F2F 0%, #B71C1C 100%) !important;
        box-shadow: 0 4px 15px rgba(211, 47, 47, 0.4) !important;
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background: var(--white) !important;
        border: 2px solid var(--cream-dark) !important;
        border-radius: 12px !important;
        padding: 0.75rem 1rem !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        color: #2D3A2D !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: #6B7B6B !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--sage) !important;
        box-shadow: 0 0 0 3px rgba(168, 197, 168, 0.2) !important;
    }

    /* Select boxes */
    .stSelectbox > div > div {
        background: var(--white) !important;
        border: 2px solid var(--cream-dark) !important;
        border-radius: 12px !important;
    }

    .stSelectbox > div > div > div {
        color: #2D3A2D !important;
    }

    .stSelectbox [data-baseweb="select"] span {
        color: #2D3A2D !important;
    }

    /* Sliders */
    .stSlider > div > div > div > div {
        background: linear-gradient(90deg, var(--sage-light) 0%, var(--sage) 100%) !important;
    }

    .stSlider > div > div > div > div > div {
        background: var(--sage-dark) !important;
        box-shadow: 0 2px 8px rgba(123, 163, 123, 0.4) !important;
    }

    /* Checkboxes */
    .stCheckbox > label > div[data-testid="stCheckbox"] > div {
        border-color: var(--sage) !important;
    }

    .stCheckbox > label {
        color: #2D3A2D !important;
    }

    .stCheckbox > label > span {
        color: #2D3A2D !important;
    }

    /* Radio buttons */
    .stRadio > div {
        gap: 0.75rem !important;
    }

    .stRadio > div > label {
        background: var(--white) !important;
        border: 2px solid var(--cream-dark) !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.25rem !important;
        transition: all 0.3s ease !important;
        color: #2D3A2D !important;
    }

    .stRadio > div > label:hover {
        border-color: var(--sage) !important;
        background: var(--sage-light) !important;
    }

    .stRadio > div > label > div > p {
        color: #2D3A2D !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: var(--cream-dark);
        border-radius: 16px;
        padding: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 12px !important;
        padding: 0.5rem 1rem !important;
        font-family: 'Inter', sans-serif !important;
        color: var(--text-medium) !important;
    }

    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: var(--white) !important;
        color: var(--text-dark) !important;
        box-shadow: 0 2px 8px var(--shadow) !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: var(--white) !important;
        border-radius: 12px !important;
        border: 1px solid var(--cream-dark) !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Metrics */
    .stMetric {
        background: var(--white);
        border-radius: 16px;
        padding: 1rem;
        box-shadow: 0 2px 10px var(--shadow);
    }

    .stMetric label {
        color: var(--text-light) !important;
    }

    .stMetric [data-testid="stMetricValue"] {
        color: var(--text-dark) !important;
        font-family: 'Playfair Display', serif !important;
    }

    /* Procedure buttons */
    .procedure-btn {
        background: var(--white) !important;
        border: 2px solid var(--cream-dark) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        margin: 0.4rem 0 !important;
        transition: all 0.3s ease !important;
        text-align: left !important;
    }

    .procedure-btn:hover {
        border-color: var(--sage) !important;
        background: var(--sage-light) !important;
        transform: translateX(5px) !important;
    }

    /* Number input */
    .stNumberInput > div > div > input {
        background: var(--white) !important;
        border: 2px solid var(--cream-dark) !important;
        border-radius: 12px !important;
        color: #2D3A2D !important;
    }

    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--sage-light), transparent);
        margin: 2rem 0;
    }

    /* Mobile Responsive */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem 0.75rem 3rem 0.75rem;
        }

        .logo-title {
            font-size: 1.8rem;
        }

        .wellness-card {
            padding: 1.5rem;
            border-radius: 20px;
        }

        .progress-container {
            padding: 1rem;
        }

        .step-label {
            font-size: 0.6rem;
        }

        .step-circle {
            width: 30px;
            height: 30px;
            font-size: 0.75rem;
        }
    }

    /* Smooth transitions */
    * {
        transition: background-color 0.2s ease, border-color 0.2s ease;
    }

    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: var(--cream);
    }

    ::-webkit-scrollbar-thumb {
        background: var(--sage);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: var(--sage-dark);
    }

    /* Animation for cards */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .wellness-card, .tip-card, .info-box {
        animation: fadeIn 0.4s ease-out;
    }

    /* Emoji styling */
    .emoji-large {
        font-size: 2.5rem;
        display: block;
        text-align: center;
        margin-bottom: 1rem;
    }

    /* Quote styling */
    .affirmation {
        text-align: center;
        font-style: italic;
        color: var(--text-medium);
        font-size: 1.1rem;
        padding: 1rem 2rem;
        position: relative;
    }

    .affirmation::before {
        content: '"';
        font-family: 'Playfair Display', serif;
        font-size: 3rem;
        color: var(--sage-light);
        position: absolute;
        left: 0;
        top: -10px;
    }

    /* ===== LOADING SCREEN ===== */
    .loading-screen {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(180deg, #FDFBF7 0%, #E8F0E8 100%);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 9999;
        animation: fadeOut 0.5s ease-out 2s forwards;
    }

    @keyframes fadeOut {
        to { opacity: 0; visibility: hidden; }
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }

    @keyframes dots {
        0%, 20% { content: '.'; }
        40% { content: '..'; }
        60%, 100% { content: '...'; }
    }

    /* ===== SOFT ANIMATIONS FOR COZY FEEL ===== */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes gentlePulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }

    @keyframes softGlow {
        0%, 100% { box-shadow: 0 2px 15px rgba(168, 197, 168, 0.2); }
        50% { box-shadow: 0 2px 25px rgba(168, 197, 168, 0.4); }
    }

    @keyframes floatEmoji {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-5px); }
    }

    /* Apply animations to elements */
    .wellness-card, .tip-card, .info-box {
        animation: fadeInUp 0.5s ease-out;
    }

    .welcome-back-card {
        animation: fadeInUp 0.6s ease-out, softGlow 3s ease-in-out infinite;
    }

    .emoji-large {
        animation: floatEmoji 3s ease-in-out infinite;
    }

    .affirmation {
        animation: fadeInUp 0.7s ease-out;
    }

    /* Hover effects for interactive elements */
    .wellness-card:hover, .tip-card:hover {
        transform: translateY(-2px);
        transition: transform 0.3s ease;
    }

    .stButton > button {
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }

    .loading-icon {
        font-size: 4rem;
        animation: pulse 1.5s ease-in-out infinite;
        margin-bottom: 1rem;
    }

    .loading-text {
        font-family: 'Playfair Display', serif;
        font-size: 1.5rem;
        color: #2D3A2D;
    }

    .loading-text::after {
        content: '...';
        animation: dots 1.5s steps(3, end) infinite;
    }

    /* ===== FOOTER STYLES ===== */
    .app-footer {
        margin-top: 3rem;
        padding: 2rem 1rem;
        border-top: 1px solid #E0E8E0;
        text-align: center;
    }

    .disclaimer-text {
        font-size: 0.75rem;
        color: #6B7B6B;
        line-height: 1.5;
        max-width: 600px;
        margin: 0 auto 1rem auto;
    }

    .footer-links {
        font-size: 0.8rem;
        color: #5A7A5A;
        margin-bottom: 0.5rem;
    }

    .footer-links a {
        color: #5A7A5A;
        text-decoration: none;
    }

    .footer-links a:hover {
        text-decoration: underline;
    }

    .version-text {
        font-size: 0.7rem;
        color: #555555;
    }

    .copyright-text {
        font-size: 0.75rem;
        color: #555555;
        margin-top: 1.5rem;
        line-height: 1.6;
    }

    .copyright-text a {
        color: #3D6B3D;
        text-decoration: underline;
    }

    .copyright-text a:hover {
        color: #2C5530;
    }

    /* ===== DISCLAIMER MODAL STYLES ===== */
    .disclaimer-modal {
        background: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 12px;
        padding: 2rem;
        margin: 1rem auto;
        max-width: 600px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }

    .disclaimer-modal h2 {
        color: #1A1A1A;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.5rem;
        margin-bottom: 1rem;
        text-align: center;
    }

    .disclaimer-modal p {
        color: #333333;
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 0.75rem;
    }

    .disclaimer-modal ul {
        color: #333333;
        margin-left: 1.5rem;
    }

    .disclaimer-modal li {
        color: #333333;
        margin-bottom: 0.25rem;
    }

    .disclaimer-highlight {
        background: #FFF9E6;
        border-left: 4px solid #F5A623;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }

    .disclaimer-highlight p {
        color: #1A1A1A;
        font-weight: 500;
        margin: 0;
    }

    /* ===== EMERGENCY WARNING STYLES ===== */
    .emergency-banner {
        background: linear-gradient(135deg, #FFE5E5 0%, #FFF0F0 100%);
        border: 2px solid #E74C3C;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin: 1rem 0;
        text-align: center;
    }

    .emergency-banner p {
        color: #C0392B;
        font-weight: 600;
        margin: 0;
        font-size: 0.9rem;
    }

    .emergency-banner a {
        color: #E74C3C;
        text-decoration: underline;
    }

    .consult-doctor-reminder {
        background: #F0F8F0;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        margin-top: 0.75rem;
        font-size: 0.8rem;
        color: #5A7A5A;
        text-align: center;
    }

    .consult-doctor-reminder a {
        color: #3D6B3D;
        text-decoration: underline;
    }

    /* ===== CITATION STYLES ===== */
    .citation-inline {
        font-size: 0.75rem;
        color: #6B8B6B;
        font-style: italic;
        display: block;
        margin-top: 0.5rem;
    }

    .citation-inline a {
        color: #5A7A5A;
        text-decoration: underline;
    }

    .citation-inline a:hover {
        color: #3D6B3D;
    }

    .citation-box {
        background: linear-gradient(135deg, #F5F8F5 0%, #FDFBF7 100%);
        border-left: 3px solid #A8C5A8;
        padding: 0.75rem 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
        font-size: 0.8rem;
        color: #333333 !important;
    }

    .citation-box a {
        color: #0066CC !important;
        text-decoration: underline;
    }

    .citation-box a:hover {
        text-decoration: underline;
    }

    .source-card {
        background: #FFFFFF;
        border: 1px solid #E8F0E8;
        border-radius: 12px;
        padding: 1.25rem;
        margin: 0.75rem 0;
        transition: box-shadow 0.2s ease;
    }

    .source-card:hover {
        box-shadow: 0 4px 12px rgba(90, 122, 90, 0.1);
    }

    .source-card h3 {
        color: #2C5530 !important;
        font-size: 1.1rem;
        margin: 0 0 0.5rem 0;
    }

    .source-card p {
        color: #333333 !important;
        font-size: 0.9rem;
        margin: 0;
    }

    .source-card a {
        color: #0066CC !important;
        font-size: 0.9rem;
        text-decoration: underline !important;
        word-break: break-all;
    }

    /* ===== LEGAL PAGE STYLES ===== */
    .legal-page {
        background: linear-gradient(135deg, #FDFBF7 0%, #F8F5F0 100%);
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid #E8E0D8;
    }

    .legal-page h1 {
        color: #2C5530 !important;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.8rem;
        margin-bottom: 1.5rem;
        text-align: center;
    }

    .legal-page h2 {
        color: #2C5530 !important;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.2rem;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }

    .legal-page p, .legal-page li {
        color: #333333 !important;
        font-size: 0.9rem;
        line-height: 1.7;
    }

    .legal-page a {
        color: #0066CC !important;
        text-decoration: underline !important;
    }

    .legal-page ul {
        margin-left: 1.5rem;
    }

    .legal-page .last-updated {
        font-size: 0.8rem;
        color: #555555;
        text-align: center;
        margin-top: 2rem;
    }

    .footer-legal-links {
        margin-top: 0.5rem;
    }

    .footer-legal-links a {
        color: #555555;
        text-decoration: none;
        font-size: 0.75rem;
        margin: 0 0.5rem;
    }

    .footer-legal-links a:hover {
        color: #2C5530;
        text-decoration: underline;
    }

    /* Footer button styling - make them look like subtle links */
    .app-footer + div button,
    div[data-testid="stHorizontalBlock"]:has(button[key*="footer"]) button {
        background: transparent !important;
        border: none !important;
        color: #555555 !important;
        font-size: 0.75rem !important;
        padding: 0.25rem 0.5rem !important;
        text-decoration: underline !important;
        box-shadow: none !important;
    }

    div[data-testid="stHorizontalBlock"]:has(button[key*="footer"]) button:hover {
        color: #2C5530 !important;
        background: transparent !important;
    }

    /* ===== ERROR MESSAGE STYLES ===== */
    .friendly-error {
        background: linear-gradient(135deg, #FFF8E7 0%, #FFF3D6 100%);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        margin: 2rem auto;
        max-width: 500px;
        border-left: 4px solid #F5C842;
    }

    .friendly-error p {
        color: #5C4813;
        margin: 0.5rem 0;
    }

    /* ===== BOTTOM NAVIGATION BAR (MOBILE-STYLE) ===== */
    .bottom-nav {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        width: 100%;
        background: linear-gradient(180deg, #FFFFFF 0%, #FDFBF7 100%);
        box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.08);
        padding: 8px 0 12px 0;
        z-index: 9999;
        display: flex;
        justify-content: space-around;
        align-items: center;
        border-top: 1px solid #E8F0E8;
    }

    .bottom-nav-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-decoration: none;
        padding: 6px 12px;
        border-radius: 12px;
        transition: all 0.2s ease;
        cursor: pointer;
        min-width: 60px;
    }

    .bottom-nav-item:hover {
        background: rgba(168, 197, 168, 0.15);
    }

    .bottom-nav-item.active {
        background: rgba(168, 197, 168, 0.2);
    }

    .bottom-nav-icon {
        font-size: 1.5rem;
        margin-bottom: 2px;
        transition: transform 0.2s ease;
    }

    .bottom-nav-item:hover .bottom-nav-icon {
        transform: scale(1.1);
    }

    .bottom-nav-item.active .bottom-nav-icon {
        transform: scale(1.15);
    }

    .bottom-nav-label {
        font-size: 0.65rem;
        font-weight: 500;
        color: #555555;
        text-align: center;
        transition: color 0.2s ease;
    }

    .bottom-nav-item.active .bottom-nav-label {
        color: #2C5530;
        font-weight: 600;
    }

    .bottom-nav-item:hover .bottom-nav-label {
        color: #2C5530;
    }

    /* Active indicator dot */
    .bottom-nav-item.active::after {
        content: '';
        position: absolute;
        bottom: 2px;
        width: 4px;
        height: 4px;
        background: #A8C5A8;
        border-radius: 50%;
    }

    /* Add padding to main content so it's not hidden behind nav */
    .main .block-container {
        padding-bottom: 100px !important;
    }

    /* Hide default Streamlit bottom padding */
    .stApp > header + div {
        padding-bottom: 80px;
    }

    /* Mobile responsive adjustments */
    @media (max-width: 768px) {
        .bottom-nav {
            padding: 6px 0 10px 0;
        }
        .bottom-nav-icon {
            font-size: 1.3rem;
        }
        .bottom-nav-label {
            font-size: 0.6rem;
        }
        .bottom-nav-item {
            min-width: 50px;
            padding: 4px 8px;
        }
    }
</style>
""", unsafe_allow_html=True)

# Recovery data is stored on the user's own device (browser localStorage),
# never on a server. This key names the entry in the browser's localStorage.
PROGRESS_KEY = "recovery_progress"

# Steps configuration

# Procedure categories for organized display
PROCEDURE_CATEGORIES = {
    "breast": {
        "name": "Breast Procedures",
        "procedures": ["breast_augmentation", "breast_implant_removal", "breast_implant_revision", "breast_lift", "breast_reduction", "fat_transfer_breast"]
    },
    "fat_reduction": {
        "name": "Fat Reduction",
        "procedures": ["liposuction", "laser_lipo", "nonsurgical_fat_reduction"]
    },
    "body_lifts": {
        "name": "Body Lifts",
        "procedures": ["arm_lift", "body_contouring", "body_lift", "buttock_enhancement", "mommy_makeover", "thigh_lift", "tummy_tuck"]
    },
    "face_neck": {
        "name": "Face & Neck",
        "procedures": ["brow_lift", "buccal_fat_removal", "cheek_augmentation", "chin_surgery", "ear_surgery", "eyelid_surgery", "facelift", "facial_implants", "neck_lift", "rhinoplasty", "thread_lift"]
    },
    "minimally_invasive": {
        "name": "Minimally Invasive",
        "procedures": ["botox", "chemical_peel", "dermabrasion", "dermal_fillers", "laser_hair_removal", "laser_resurfacing", "microdermabrasion", "skin_rejuvenation", "spider_vein_treatment", "tattoo_removal"]
    },
    "male_specific": {
        "name": "Male-Specific",
        "procedures": ["gynecomastia", "hair_transplant"]
    },
    "aesthetic_genital": {
        "name": "Aesthetic Genital",
        "procedures": ["aesthetic_genital_surgery", "nonsurgical_genital"]
    }
}

# Procedure-specific recovery information
PROCEDURES = {
    # ===== BREAST PROCEDURES =====
    "breast_augmentation": {
        "name": "Breast Augmentation",
        "medical_term": "Augmentation Mammaplasty",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-augmentation",
        "recovery_timeline": "3-6 months for implants to settle",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "3-6 months for implants to settle",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "minimal to moderate", "pain": "moderate to severe (5-8)", "tightness": "very common"},
            2: {"swelling": "increasing", "bruising": "may increase", "pain": "moderate (5-7)", "tightness": "expected"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "tightness": "very tight feeling normal"},
            7: {"swelling": "noticeably less", "bruising": "mostly gone", "pain": "mild (2-4)", "tightness": "improving"},
            14: {"swelling": "much improved", "bruising": "gone", "pain": "minimal (1-3)", "tightness": "still settling"},
        },
        "tips": {
            1: "Wear your surgical bra 24/7 as instructed. Sleep on your back propped up.",
            3: "Your breasts will look very high and tight - this is the 'drop and fluff' phase beginning!",
            7: "You may be feeling better but avoid lifting anything over 5 pounds still.",
            14: "Implants are still high and firm. They'll continue to settle over the next few months.",
        },
        "warning_signs": ["one breast significantly larger than other suddenly", "fever over 101°F", "severe redness or warmth", "foul-smelling discharge", "severe pain not controlled by meds"],
    },
    "breast_implant_removal": {
        "name": "Breast Implant Removal",
        "medical_term": "Explant Surgery",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-implant-removal",
        "recovery_timeline": "2-4 weeks for initial recovery",
        "common_symptoms": ["swelling", "bruising", "discomfort", "shape changes"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "3-6 months for tissue to settle",
        "normal_symptoms": {
            1: {"swelling": "moderate", "bruising": "developing", "pain": "moderate (4-6)", "shape": "deflated appearance normal"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "shape": "still adjusting"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "shape": "beginning to settle"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "shape": "continuing to improve"},
        },
        "tips": {
            1: "Wear your surgical bra as instructed. Your breasts may look deflated - this improves over time.",
            7: "Breast tissue will continue to change shape over the coming months. Be patient with the process.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "signs of infection", "unusual discharge"],
    },
    "breast_implant_revision": {
        "name": "Breast Implant Revision",
        "medical_term": "Implant Replacement",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-implant-revision",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-5 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate to severe (5-7)", "tightness": "expected"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "tightness": "very tight"},
            7: {"swelling": "improving", "bruising": "fading", "pain": "mild (2-4)", "tightness": "improving"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "tightness": "settling"},
        },
        "tips": {
            1: "Recovery may be slightly longer than your original augmentation due to scar tissue.",
            7: "Follow your surgeon's specific instructions for compression and activity restrictions.",
        },
        "warning_signs": ["fever over 101°F", "severe asymmetry", "signs of infection", "implant displacement"],
    },
    "breast_lift": {
        "name": "Breast Lift",
        "medical_term": "Mastopexy",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-lift",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-5 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "common around nipples"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-4)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually improving"},
        },
        "tips": {
            1: "Wear your surgical bra 24/7. Sleep on your back elevated.",
            7: "Your breasts may sit very high initially. They will settle over the coming weeks.",
        },
        "warning_signs": ["fever over 101°F", "nipple color changes", "opening of incisions", "severe asymmetry"],
    },
    "breast_reduction": {
        "name": "Breast Reduction",
        "medical_term": "Reduction Mammaplasty",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/breast-reduction",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "4-6 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate to severe (5-7)", "numbness": "nipple numbness common"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "numbness": "normal"},
            7: {"swelling": "noticeably better", "bruising": "yellowing", "pain": "mild (2-4)", "numbness": "may persist for months"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "may persist"},
        },
        "tips": {
            1: "Wear your surgical bra 24/7. Sleep on your back, slightly elevated.",
            3: "Peak swelling - breasts may look larger than expected. Size reduction comes after swelling subsides.",
            7: "You may notice immediate relief from back/shoulder pain already!",
        },
        "warning_signs": ["fever over 101°F", "one breast significantly more swollen/red", "foul smell from incisions", "nipple turning dark", "opening of incisions"],
    },
    "fat_transfer_breast": {
        "name": "Fat Transfer Breast Augmentation",
        "medical_term": "Breast Augmentation with Fat Grafting",
        "category": "breast",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/fat-transfer-breast-augmentation",
        "recovery_timeline": "2-4 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "soreness", "firmness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-4 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months (30-50% fat retention typical)",
        "normal_symptoms": {
            1: {"swelling": "moderate in breasts and donor sites", "bruising": "developing", "pain": "moderate (4-6)", "firmness": "expected"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "firmness": "normal"},
            7: {"swelling": "improving", "bruising": "fading", "pain": "mild (2-3)", "firmness": "softening"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "firmness": "continuing to soften"},
        },
        "tips": {
            1: "Expect swelling at both breast and liposuction donor sites. Wear compression garment on donor areas.",
            7: "Some fat will be naturally reabsorbed. Final volume is typically 50-70% of initial transfer.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "hard lumps that worsen", "signs of infection"],
    },

    # ===== FAT REDUCTION =====
    "liposuction": {
        "name": "Liposuction",
        "medical_term": "Lipoplasty",
        "category": "fat_reduction",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/liposuction",
        "recovery_timeline": "4-6 weeks for major swelling to resolve",
        "common_symptoms": ["swelling", "bruising", "pain", "numbness", "fluid drainage"],
        "peak_swelling_day": 4,
        "swelling_duration": "4-6 weeks",
        "bruising_duration": "2-4 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate to severe (5-7)", "numbness": "treated areas numb"},
            3: {"swelling": "continuing to increase", "bruising": "darkening", "pain": "moderate (4-6)", "numbness": "normal"},
            4: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "numbness": "normal"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-4)", "numbness": "may persist for weeks"},
            14: {"swelling": "much improved but area still larger", "bruising": "mostly gone", "pain": "minimal", "numbness": "improving"},
        },
        "tips": {
            1: "Compression garment 24/7 is CRUCIAL. Put pads in garment to absorb drainage.",
            3: "You may look bigger than before surgery due to swelling. This is normal and temporary!",
            7: "Lumpiness and firmness are normal at this stage. Tissue will smooth out over time.",
            14: "Results are starting to show but you're only 25% of the way to final results. Patience!",
        },
        "warning_signs": ["fever over 101°F", "severe pain not controlled by meds", "skin turning dark or cold", "foul-smelling drainage", "dizziness or fainting"],
    },
    "laser_lipo": {
        "name": "Laser/Ultrasound Assisted Liposuction",
        "medical_term": "Laser-Assisted Lipoplasty",
        "category": "fat_reduction",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/laser-assisted-liposuction",
        "recovery_timeline": "3-5 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "warmth", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-5 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to significant", "bruising": "developing", "pain": "moderate (4-6)", "warmth": "treated area may feel warm"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "warmth": "decreasing"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "warmth": "normal"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "warmth": "resolved"},
        },
        "tips": {
            1: "Wear compression garment as instructed. Some warmth at treatment site is normal from the laser/ultrasound.",
            7: "Skin tightening benefits may continue to improve for several months.",
        },
        "warning_signs": ["fever over 101°F", "burns or blistering", "severe pain", "signs of infection"],
    },
    "nonsurgical_fat_reduction": {
        "name": "Nonsurgical Fat Reduction",
        "medical_term": "Minimally Invasive Body Contouring",
        "category": "fat_reduction",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/nonsurgical-fat-reduction",
        "recovery_timeline": "Minimal downtime, results over 2-4 months",
        "common_symptoms": ["redness", "swelling", "numbness", "tingling"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-2 weeks",
        "bruising_duration": "rare",
        "final_results": "2-4 months",
        "normal_symptoms": {
            1: {"swelling": "mild to moderate", "redness": "at treatment site", "numbness": "temporary", "tingling": "common"},
            3: {"swelling": "decreasing", "redness": "improving", "numbness": "resolving", "tingling": "decreasing"},
            7: {"swelling": "minimal", "redness": "mostly resolved", "numbness": "rare", "tingling": "resolved"},
            14: {"swelling": "resolved", "redness": "gone", "numbness": "resolved", "tingling": "none"},
        },
        "tips": {
            1: "You can typically return to normal activities immediately. Massage treated area as instructed.",
            14: "Results are gradual - fat cells are eliminated over weeks to months. Be patient!",
        },
        "warning_signs": ["severe pain", "skin discoloration lasting more than 2 weeks", "paradoxical fat growth"],
    },

    # ===== BODY LIFTS =====
    "arm_lift": {
        "name": "Arm Lift",
        "medical_term": "Brachioplasty",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/arm-lift",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "tightness", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-5 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "along incisions"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually improving"},
        },
        "tips": {
            1: "Keep arms elevated when possible. Avoid lifting anything over 5 pounds.",
            7: "Scars will be visible but will fade significantly over 12-18 months.",
        },
        "warning_signs": ["fever over 101°F", "opening of incisions", "severe swelling in hands", "signs of infection"],
    },
    "body_contouring": {
        "name": "Body Contouring",
        "medical_term": "Post-Weight Loss Skin Removal",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/body-contouring",
        "recovery_timeline": "6-8 weeks, varies by extent",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness", "drain output"],
        "peak_swelling_day": 4,
        "swelling_duration": "6-8 weeks",
        "bruising_duration": "3-4 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate to severe (5-8)", "drains": "output normal"},
            4: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "drains": "decreasing output"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "moderate (3-5)", "drains": "may be removed"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "mild (2-4)", "drains": "removed"},
        },
        "tips": {
            1: "This is major surgery. Accept all help offered and prioritize rest.",
            7: "Compression garments are essential for proper healing and contouring.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "opening of incisions", "signs of blood clots"],
    },
    "body_lift": {
        "name": "Body Lift",
        "medical_term": "Belt Lipectomy",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/body-lift",
        "recovery_timeline": "6-8 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness", "numbness"],
        "peak_swelling_day": 5,
        "swelling_duration": "6-10 weeks",
        "bruising_duration": "3-4 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "severe (6-8)", "mobility": "very limited"},
            5: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate to severe (5-7)", "mobility": "improving slowly"},
            7: {"swelling": "beginning to improve", "bruising": "starting to fade", "pain": "moderate (4-6)", "mobility": "slowly improving"},
            14: {"swelling": "improved", "bruising": "yellowing", "pain": "mild to moderate (3-5)", "mobility": "much better"},
        },
        "tips": {
            1: "This is one of the most extensive procedures. Walking hunched is expected initially.",
            14: "Progress may feel slow but you're healing from major surgery. Be patient with yourself.",
        },
        "warning_signs": ["fever over 101°F", "severe pain not controlled by meds", "signs of blood clots", "wound separation"],
    },
    "buttock_enhancement": {
        "name": "Buttock Enhancement",
        "medical_term": "Gluteal Augmentation/BBL",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/buttock-enhancement",
        "recovery_timeline": "4-6 weeks, no sitting for 2-3 weeks",
        "common_symptoms": ["swelling", "bruising", "pain", "numbness"],
        "peak_swelling_day": 4,
        "swelling_duration": "6-8 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant in buttocks and lipo areas", "bruising": "developing", "pain": "moderate to severe (5-8)", "numbness": "common in lipo areas"},
            4: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "numbness": "normal"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "moderate (3-5)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "mild (2-4)", "numbness": "improving"},
        },
        "tips": {
            1: "NO SITTING ON YOUR BUTT! Use your BBL pillow or lie on your stomach/side only.",
            3: "Your butt looks huge right now - some of this is swelling. Expect 20-40% of transferred fat to be naturally reabsorbed.",
            7: "Still no direct sitting! You can use your BBL pillow for short periods if absolutely necessary.",
        },
        "warning_signs": ["severe shortness of breath", "chest pain", "severe pain in legs", "fever over 101°F", "asymmetric severe swelling"],
    },
    "mommy_makeover": {
        "name": "Mommy Makeover",
        "medical_term": "Combined Body Contouring",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/mommy-makeover",
        "recovery_timeline": "6-8 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness", "numbness"],
        "peak_swelling_day": 4,
        "swelling_duration": "6-8 weeks",
        "bruising_duration": "3-4 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant in all treated areas", "bruising": "developing", "pain": "severe (6-8)", "numbness": "multiple areas numb"},
            4: {"swelling": "peak in all areas", "bruising": "darkest", "pain": "moderate (5-7)", "numbness": "normal"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "moderate (4-6)", "numbness": "expected"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "mild to moderate (3-5)", "numbness": "may persist for months"},
        },
        "tips": {
            1: "You had multiple procedures - recovery is INTENSE. Accept all help offered.",
            3: "Emotional lows are very common after major surgery. This is temporary and will improve.",
            7: "You may have drains removed this week. This is a turning point in feeling more human!",
        },
        "warning_signs": ["fever over 101°F", "severe pain not controlled by meds", "shortness of breath or chest pain", "foul smell from any incision", "calf pain or swelling"],
    },
    "thigh_lift": {
        "name": "Thigh Lift",
        "medical_term": "Thighplasty",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/thigh-lift",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness"],
        "peak_swelling_day": 4,
        "swelling_duration": "4-6 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate to severe (5-7)", "tightness": "expected"},
            4: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (4-6)", "tightness": "very tight"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild to moderate (3-5)", "tightness": "improving"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "mild (2-3)", "tightness": "settling"},
        },
        "tips": {
            1: "Keep legs elevated. Walking is important for blood clot prevention.",
            7: "Compression garments are essential. Scars in the groin area may take time to mature.",
        },
        "warning_signs": ["fever over 101°F", "leg swelling significantly worse on one side", "wound separation", "signs of infection"],
    },
    "tummy_tuck": {
        "name": "Tummy Tuck",
        "medical_term": "Abdominoplasty",
        "category": "body_lifts",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/tummy-tuck",
        "recovery_timeline": "6-8 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "pain", "tightness"],
        "peak_swelling_day": 4,
        "swelling_duration": "6-8 weeks for major swelling",
        "bruising_duration": "2-3 weeks",
        "final_results": "6-12 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "severe (6-8)", "tightness": "very tight, hunched posture normal"},
            4: {"swelling": "peak", "bruising": "darkest", "pain": "moderate (4-7)", "tightness": "may start standing straighter"},
            7: {"swelling": "improving but still significant", "bruising": "yellowing", "pain": "moderate (3-5)", "tightness": "improving"},
            14: {"swelling": "much improved but still present", "bruising": "mostly gone", "pain": "mild (2-4)", "tightness": "much better"},
        },
        "tips": {
            1: "Stay hunched - trying to stand straight too soon can stress your incisions. Walk like a question mark!",
            4: "You may be able to stand slightly straighter. Let your body guide you - don't force it.",
            7: "Many people can stand noticeably straighter around now. Gentle walks can help — if your surgeon agrees.",
            14: "Swelling can fluctuate for weeks. Your surgeon may have you keep wearing a compression garment right now.",
        },
        "warning_signs": ["fever over 101°F", "severe pain not controlled by meds", "opening of incision", "foul smell from incision", "excessive drain output suddenly"],
    },

    # ===== FACE & NECK =====
    "brow_lift": {
        "name": "Brow Lift",
        "medical_term": "Forehead Lift",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/brow-lift",
        "recovery_timeline": "2-3 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "numbness", "itching"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-3 weeks",
        "bruising_duration": "10-14 days",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "forehead numbness common"},
            3: {"swelling": "peak - eyes may swell shut", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "normal"},
            7: {"swelling": "noticeably better", "bruising": "yellowing", "pain": "mild (1-3)", "numbness": "may persist for weeks"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "may persist for months"},
        },
        "tips": {
            1: "Keep your head elevated at 45 degrees at all times. Ice packs on forehead (not incisions).",
            3: "Peak swelling day. If your eyes are swollen shut, use cool compresses. This WILL improve!",
            7: "Sutures or staples may be removed soon. The tight feeling will gradually relax over weeks.",
        },
        "warning_signs": ["severe headache not relieved by meds", "fever over 101°F", "vision changes", "increasing redness at incisions", "clear fluid leaking"],
    },
    "buccal_fat_removal": {
        "name": "Buccal Fat Removal",
        "medical_term": "Cheek Reduction",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/cheek-reduction",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "stiffness", "difficulty chewing"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant in cheeks", "bruising": "minimal", "pain": "mild to moderate (3-5)", "chewing": "soft diet recommended"},
            3: {"swelling": "peak - face may look fuller", "bruising": "if present, at worst", "pain": "mild (2-4)", "chewing": "still soft diet"},
            7: {"swelling": "improving", "bruising": "fading", "pain": "minimal (1-2)", "chewing": "gradually returning to normal"},
            14: {"swelling": "much improved", "bruising": "gone", "pain": "minimal", "chewing": "normal"},
        },
        "tips": {
            1: "Stick to soft foods and avoid chewing on the incision sites inside your mouth.",
            7: "Results are hard to see due to swelling. True results visible at 2-3 months.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "signs of infection inside mouth", "excessive swelling that worsens"],
    },
    "cheek_augmentation": {
        "name": "Cheek Augmentation",
        "medical_term": "Cheek Enhancement",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/cheek-augmentation",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "tightness", "numbness"],
        "peak_swelling_day": 2,
        "swelling_duration": "2-3 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "2-3 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to significant", "bruising": "developing", "pain": "mild to moderate (3-5)", "numbness": "common"},
            2: {"swelling": "peak", "bruising": "darkening", "pain": "mild (2-4)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "minimal", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually resolving"},
        },
        "tips": {
            1: "Sleep with head elevated. Avoid pressure on cheeks.",
            7: "Final results take time as swelling continues to resolve over several weeks.",
        },
        "warning_signs": ["fever over 101°F", "implant shifting", "severe asymmetry", "signs of infection"],
    },
    "chin_surgery": {
        "name": "Chin Surgery",
        "medical_term": "Genioplasty/Mentoplasty",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/chin-surgery",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "numbness", "tightness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "lower lip/chin numbness common"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "numbness": "may persist for months"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually improving"},
        },
        "tips": {
            1: "Soft diet for the first week. Avoid putting pressure on chin.",
            7: "Numbness in lower lip is common and usually resolves over weeks to months.",
        },
        "warning_signs": ["fever over 101°F", "implant shifting", "severe pain", "signs of infection"],
    },
    "ear_surgery": {
        "name": "Ear Surgery",
        "medical_term": "Otoplasty",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/ear-surgery",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "discomfort", "numbness"],
        "peak_swelling_day": 2,
        "swelling_duration": "2-3 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "2-3 months",
        "normal_symptoms": {
            1: {"swelling": "moderate", "bruising": "developing", "pain": "mild to moderate (3-5)", "numbness": "around ears"},
            2: {"swelling": "peak", "bruising": "at its worst", "pain": "mild (2-4)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "fading", "pain": "minimal", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "improving"},
        },
        "tips": {
            1: "Wear your headband as instructed - it protects your ears during healing.",
            7: "Avoid sleeping on your side. Keep ears protected from pressure and trauma.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "blood collecting under skin", "signs of infection"],
    },
    "eyelid_surgery": {
        "name": "Eyelid Surgery",
        "medical_term": "Blepharoplasty",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/eyelid-surgery",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "dryness", "sensitivity"],
        "peak_swelling_day": 2,
        "swelling_duration": "1-2 weeks",
        "bruising_duration": "7-14 days",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to significant", "bruising": "developing", "pain": "mild to moderate (2-5)", "dryness": "eyes may feel dry"},
            2: {"swelling": "peak - eyes may swell shut", "bruising": "darkening", "pain": "mild to moderate (2-5)", "dryness": "use drops"},
            7: {"swelling": "much improved", "bruising": "yellowing", "pain": "minimal", "dryness": "may persist"},
            14: {"swelling": "mostly resolved", "bruising": "mostly gone", "pain": "none to minimal", "dryness": "improving"},
        },
        "tips": {
            1: "Apply cold compresses gently to closed eyes. Use prescribed eye drops.",
            2: "Eyes may swell shut - this is temporary! Keep using cold compresses.",
            7: "Bruising is shifting colors - yellow/green means healing! Light sunglasses help outside.",
        },
        "warning_signs": ["severe eye pain", "vision changes or loss", "bleeding from incisions", "fever over 101°F", "inability to close eyes"],
    },
    "facelift": {
        "name": "Facelift",
        "medical_term": "Rhytidectomy",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/facelift",
        "recovery_timeline": "2-4 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "numbness", "tightness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks for major swelling",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "very common"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "normal"},
            7: {"swelling": "noticeably better", "bruising": "yellowing", "pain": "mild (1-3)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "may persist for weeks"},
        },
        "tips": {
            1: "Sleep with your head elevated at 30-45 degrees. A recliner works great!",
            3: "Peak swelling day - your face may look very tight and 'overdone'. This will settle!",
            7: "You might be getting stir-crazy. Light activity is okay but avoid bending over.",
            14: "Most sutures are out by now. Be extra gentle with skincare around incision areas.",
        },
        "warning_signs": ["severe pain on one side", "expanding firmness under skin", "fever over 101°F", "sudden increase in swelling", "discharge from incisions"],
    },
    "facial_implants": {
        "name": "Facial Implants",
        "medical_term": "Facial Augmentation",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/facial-implants",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "numbness", "tightness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "1-2 weeks",
        "final_results": "2-3 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "around implant area"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually improving"},
        },
        "tips": {
            1: "Soft diet recommended. Avoid pressure on implanted areas.",
            7: "Implants will feel firm initially and soften over time as tissue settles.",
        },
        "warning_signs": ["fever over 101°F", "implant shifting", "asymmetry worsening", "signs of infection"],
    },
    "neck_lift": {
        "name": "Neck Lift",
        "medical_term": "Lower Rhytidectomy",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/neck-lift",
        "recovery_timeline": "2-3 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "tightness", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "tightness": "neck feels very tight"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "tightness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-3)", "tightness": "improving"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "tightness": "settling"},
        },
        "tips": {
            1: "Keep head elevated. Avoid turning head sharply or looking down.",
            7: "The tight feeling is normal and will gradually improve over weeks.",
        },
        "warning_signs": ["fever over 101°F", "severe swelling on one side", "difficulty breathing or swallowing", "signs of infection"],
    },
    "rhinoplasty": {
        "name": "Rhinoplasty",
        "medical_term": "Nose Surgery",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/rhinoplasty",
        "recovery_timeline": "1-2 weeks for visible recovery, 12-18 months for final results",
        "common_symptoms": ["swelling", "bruising", "congestion", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-3 weeks for major swelling, up to a year for subtle swelling",
        "bruising_duration": "7-14 days",
        "final_results": "12-18 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to severe", "bruising": "developing", "pain": "moderate (4-7)", "bleeding": "light oozing normal"},
            3: {"swelling": "peak swelling day", "bruising": "at its worst", "pain": "moderate (4-6)", "bleeding": "should be minimal"},
            7: {"swelling": "noticeably less", "bruising": "mostly faded", "pain": "minimal (1-3)", "bleeding": "none"},
            14: {"swelling": "much improved but still present", "bruising": "gone", "pain": "minimal to none", "bleeding": "none"},
        },
        "tips": {
            1: "Keep your head elevated at all times, even when sleeping. Use 2-3 pillows.",
            3: "Today is typically peak swelling - this is NORMAL! Your nose will look very different from the final result.",
            7: "If your splint comes off today, don't panic at what you see! There's still lots of swelling underneath.",
            14: "You're doing amazing! Most people feel comfortable going out in public around now.",
        },
        "warning_signs": ["heavy bleeding", "fever over 101°F", "severe pain not controlled by meds", "vision changes", "increasing redness/warmth"],
    },
    "thread_lift": {
        "name": "Thread Lift",
        "medical_term": "Minimally Invasive Facelift",
        "category": "face_neck",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/thread-lift",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "tightness", "tenderness"],
        "peak_swelling_day": 2,
        "swelling_duration": "1-2 weeks",
        "bruising_duration": "1 week",
        "final_results": "1-3 months",
        "normal_symptoms": {
            1: {"swelling": "mild to moderate", "bruising": "minimal", "pain": "mild (2-4)", "puckering": "some dimpling normal initially"},
            2: {"swelling": "peak", "bruising": "if present, at worst", "pain": "mild (2-3)", "puckering": "expected"},
            7: {"swelling": "much improved", "bruising": "fading", "pain": "minimal", "puckering": "smoothing out"},
            14: {"swelling": "resolved", "bruising": "gone", "pain": "none", "puckering": "resolved"},
        },
        "tips": {
            1: "Avoid excessive facial movements. Sleep on your back with head elevated.",
            7: "Don't massage or manipulate the treated area. Let threads settle naturally.",
        },
        "warning_signs": ["thread visibility through skin", "severe pain", "infection signs", "asymmetry worsening"],
    },

    # ===== MINIMALLY INVASIVE =====
    "botox": {
        "name": "Botox/Dysport/Xeomin",
        "medical_term": "Botulinum Toxin",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/botulinum-toxin",
        "recovery_timeline": "No downtime, results in 7-14 days",
        "common_symptoms": ["mild swelling", "redness", "bruising possible"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-2 days",
        "bruising_duration": "3-7 days if present",
        "final_results": "7-14 days",
        "normal_symptoms": {
            1: {"swelling": "mild", "bruising": "possible at injection sites", "pain": "minimal", "results": "not visible yet"},
            3: {"swelling": "resolved", "bruising": "if present, fading", "pain": "none", "results": "beginning to show"},
            7: {"swelling": "none", "bruising": "mostly gone", "pain": "none", "results": "visible"},
            14: {"swelling": "none", "bruising": "gone", "pain": "none", "results": "full effect"},
        },
        "tips": {
            1: "Avoid rubbing treated areas for 24 hours. No exercise, alcohol, or lying flat for 4 hours.",
            7: "Botox should be starting to work. Give it the full 2 weeks for complete results.",
        },
        "warning_signs": ["severe headache", "vision changes (EMERGENCY)", "difficulty swallowing or breathing", "drooping eyelid"],
    },
    "chemical_peel": {
        "name": "Chemical Peel",
        "medical_term": "Chemexfoliation",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/chemical-peel",
        "recovery_timeline": "3-14 days depending on depth",
        "common_symptoms": ["redness", "peeling", "tightness", "sensitivity"],
        "peak_swelling_day": 2,
        "swelling_duration": "3-7 days",
        "bruising_duration": "rare",
        "final_results": "2-4 weeks for superficial, 2-3 months for deep",
        "normal_symptoms": {
            1: {"swelling": "mild to moderate", "redness": "significant", "pain": "mild stinging (2-4)", "peeling": "not yet"},
            3: {"swelling": "decreasing", "redness": "still significant", "pain": "minimal", "peeling": "beginning"},
            7: {"swelling": "none", "redness": "mild pink", "pain": "none", "peeling": "finishing"},
            14: {"swelling": "none", "redness": "may still be pink", "pain": "none", "peeling": "complete"},
        },
        "tips": {
            1: "Keep treated skin moisturized. Avoid touching your face. No makeup!",
            3: "Skin may start peeling. DO NOT pick or pull! Let it shed naturally.",
            14: "New skin is very sensitive. SPF 30+ daily is non-negotiable!",
        },
        "warning_signs": ["signs of infection", "fever", "severe pain", "blistering that worsens", "skin darkening in patches"],
    },
    "dermabrasion": {
        "name": "Dermabrasion",
        "medical_term": "Surgical Skin Planing",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/dermabrasion",
        "recovery_timeline": "1-2 weeks initial recovery",
        "common_symptoms": ["redness", "swelling", "oozing", "crusting"],
        "peak_swelling_day": 2,
        "swelling_duration": "1-2 weeks",
        "bruising_duration": "rare",
        "final_results": "2-3 months",
        "normal_symptoms": {
            1: {"swelling": "moderate", "redness": "significant", "oozing": "normal", "crusting": "beginning"},
            3: {"swelling": "peak", "redness": "intense", "oozing": "decreasing", "crusting": "forming"},
            7: {"swelling": "improving", "redness": "still present", "oozing": "minimal", "crusting": "shedding"},
            14: {"swelling": "resolved", "redness": "pink", "oozing": "none", "crusting": "resolved"},
        },
        "tips": {
            1: "Keep treated skin moist with prescribed ointments. Do not let it dry out.",
            7: "New pink skin is extremely sensitive. Protect from sun exposure.",
        },
        "warning_signs": ["signs of infection", "fever", "severe pain", "excessive oozing"],
    },
    "dermal_fillers": {
        "name": "Dermal Fillers",
        "medical_term": "Injectable Soft Tissue Fillers",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/dermal-fillers",
        "recovery_timeline": "1-3 days, results immediate to 2 weeks",
        "common_symptoms": ["swelling", "bruising", "tenderness", "lumps"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-3 days for most",
        "bruising_duration": "3-10 days if present",
        "final_results": "2-4 weeks",
        "normal_symptoms": {
            1: {"swelling": "mild to moderate", "bruising": "may develop", "pain": "mild (1-3)", "lumps": "may feel lumpy - normal"},
            3: {"swelling": "decreasing", "bruising": "if present, at worst", "pain": "minimal", "lumps": "settling"},
            7: {"swelling": "resolved", "bruising": "yellowing if present", "pain": "none", "lumps": "should be smooth"},
            14: {"swelling": "none", "bruising": "gone", "pain": "none", "lumps": "gone"},
        },
        "tips": {
            1: "Avoid rubbing treated areas. Ice gently if swollen. Arnica helps bruising.",
            7: "Fillers should be settled. Assess results now - touch-ups can be done if needed.",
        },
        "warning_signs": ["severe pain", "vision changes (EMERGENCY)", "skin turning white or blue", "increasing firmness"],
    },
    "laser_hair_removal": {
        "name": "Laser Hair Removal",
        "medical_term": "Laser Epilation",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/laser-hair-removal",
        "recovery_timeline": "No downtime, minor redness 1-3 days",
        "common_symptoms": ["redness", "mild swelling", "sensitivity"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-2 days",
        "bruising_duration": "rare",
        "final_results": "Multiple sessions needed over months",
        "normal_symptoms": {
            1: {"redness": "mild to moderate", "swelling": "minimal around follicles", "sensitivity": "sunburn-like", "hair": "may fall out over days"},
            3: {"redness": "mostly resolved", "swelling": "none", "sensitivity": "minimal", "hair": "shedding"},
            7: {"redness": "none", "swelling": "none", "sensitivity": "none", "hair": "continuing to shed"},
        },
        "tips": {
            1: "Apply aloe or cool compress if needed. Avoid sun exposure on treated area.",
            7: "Hair will shed over 1-3 weeks. Don't wax or pluck - only shave between sessions.",
        },
        "warning_signs": ["blistering", "severe burns", "prolonged redness", "skin color changes"],
    },
    "laser_resurfacing": {
        "name": "Laser Skin Resurfacing",
        "medical_term": "Laser Ablation",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/laser-skin-resurfacing",
        "recovery_timeline": "5-14 days depending on treatment depth",
        "common_symptoms": ["redness", "swelling", "oozing", "peeling"],
        "peak_swelling_day": 2,
        "swelling_duration": "3-7 days",
        "bruising_duration": "rare",
        "final_results": "1-3 months",
        "normal_symptoms": {
            1: {"swelling": "moderate to significant", "redness": "significant", "oozing": "normal", "pain": "mild to moderate"},
            3: {"swelling": "peak", "redness": "intense", "oozing": "decreasing", "pain": "mild"},
            7: {"swelling": "improving", "redness": "still present", "oozing": "minimal", "pain": "minimal"},
            14: {"swelling": "resolved", "redness": "pink (may last weeks)", "oozing": "none", "pain": "none"},
        },
        "tips": {
            1: "Keep skin moist with prescribed products. Do not let treated skin dry out or form scabs.",
            7: "Pink skin will persist for weeks. Makeup can be used once skin heals over.",
            14: "Strict sun protection is essential. Use SPF 30+ daily for several months.",
        },
        "warning_signs": ["signs of infection", "fever", "severe pain", "prolonged oozing", "skin darkening"],
    },
    "microdermabrasion": {
        "name": "Microdermabrasion",
        "medical_term": "Microresurfacing",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/microdermabrasion",
        "recovery_timeline": "No downtime",
        "common_symptoms": ["mild redness", "slight sensitivity"],
        "peak_swelling_day": 0,
        "swelling_duration": "None to minimal",
        "bruising_duration": "None",
        "final_results": "Immediate glow, cumulative with series",
        "normal_symptoms": {
            1: {"redness": "mild", "sensitivity": "slight", "dryness": "possible"},
            3: {"redness": "resolved", "sensitivity": "none", "dryness": "resolving"},
        },
        "tips": {
            1: "Moisturize well. Avoid harsh products for 24-48 hours.",
            3: "Skin will feel smoother. Multiple treatments provide best results.",
        },
        "warning_signs": ["severe redness lasting more than 24 hours", "infection signs"],
    },
    "skin_rejuvenation": {
        "name": "Skin Rejuvenation",
        "medical_term": "Photofacial/IPL",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/skin-rejuvenation-and-resurfacing",
        "recovery_timeline": "Minimal downtime, 1-7 days for full healing",
        "common_symptoms": ["redness", "warmth", "darkening of spots"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-3 days",
        "bruising_duration": "rare",
        "final_results": "2-4 weeks, multiple sessions recommended",
        "normal_symptoms": {
            1: {"redness": "mild to moderate", "warmth": "sunburn-like", "spots": "may darken temporarily"},
            3: {"redness": "mostly resolved", "warmth": "none", "spots": "still darker"},
            7: {"redness": "none", "warmth": "none", "spots": "beginning to fade/flake off"},
            14: {"redness": "none", "warmth": "none", "spots": "significantly improved"},
        },
        "tips": {
            1: "Cool compresses can help. Avoid sun exposure.",
            7: "Dark spots will crust and flake off naturally. Do not pick!",
        },
        "warning_signs": ["blistering", "burns", "prolonged swelling", "signs of infection"],
    },
    "spider_vein_treatment": {
        "name": "Spider Vein Treatment",
        "medical_term": "Sclerotherapy",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/spider-vein-treatment-sclerotherapy",
        "recovery_timeline": "No downtime, full results 3-6 weeks",
        "common_symptoms": ["bruising", "cramping", "redness", "darkening of veins"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-2 days",
        "bruising_duration": "1-2 weeks",
        "final_results": "3-6 weeks per session",
        "normal_symptoms": {
            1: {"bruising": "at injection sites", "cramping": "mild", "redness": "around treated veins", "veins": "may look darker initially"},
            7: {"bruising": "fading", "cramping": "none", "redness": "improving", "veins": "beginning to fade"},
            14: {"bruising": "mostly gone", "cramping": "none", "redness": "resolved", "veins": "continuing to fade"},
        },
        "tips": {
            1: "Wear compression stockings as directed. Walk regularly.",
            14: "Treated veins may take 3-6 weeks to fully fade. Multiple sessions may be needed.",
        },
        "warning_signs": ["severe pain", "swelling of entire leg", "signs of blood clot", "skin ulceration"],
    },
    "tattoo_removal": {
        "name": "Tattoo Removal",
        "medical_term": "Laser Tattoo Removal",
        "category": "minimally_invasive",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/tattoo-removal",
        "recovery_timeline": "1-2 weeks per session",
        "common_symptoms": ["blistering", "swelling", "redness", "scabbing"],
        "peak_swelling_day": 1,
        "swelling_duration": "3-7 days",
        "bruising_duration": "1-2 weeks",
        "final_results": "Multiple sessions over months to years",
        "normal_symptoms": {
            1: {"swelling": "moderate", "redness": "significant", "blistering": "common", "pain": "mild to moderate"},
            3: {"swelling": "decreasing", "redness": "still present", "blistering": "may rupture (normal)", "pain": "mild"},
            7: {"swelling": "resolved", "redness": "improving", "scabbing": "forming", "pain": "minimal"},
            14: {"swelling": "none", "redness": "fading", "scabbing": "healing", "pain": "none"},
        },
        "tips": {
            1: "Keep area clean and apply prescribed ointment. Blisters are normal - don't pop them.",
            7: "Let scabs fall off naturally. Keep area protected from sun.",
        },
        "warning_signs": ["signs of infection", "severe scarring", "prolonged blistering", "extreme pain"],
    },

    # ===== MALE-SPECIFIC =====
    "gynecomastia": {
        "name": "Gynecomastia Surgery",
        "medical_term": "Male Breast Reduction",
        "category": "male_specific",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/gynecomastia-surgery",
        "recovery_timeline": "2-4 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "soreness", "numbness"],
        "peak_swelling_day": 3,
        "swelling_duration": "3-6 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "numbness": "around chest"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "numbness": "expected"},
            7: {"swelling": "improving", "bruising": "yellowing", "pain": "mild (2-4)", "numbness": "may persist"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "numbness": "gradually improving"},
        },
        "tips": {
            1: "Wear your compression garment 24/7. Avoid upper body exercises.",
            7: "Chest may still appear swollen. True results visible at 2-3 months.",
        },
        "warning_signs": ["fever over 101°F", "severe asymmetry", "signs of infection", "fluid accumulation"],
    },
    "hair_transplant": {
        "name": "Hair Transplant",
        "medical_term": "Surgical Hair Restoration",
        "category": "male_specific",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/hair-transplant",
        "recovery_timeline": "2 weeks initial recovery, 12-18 months for full growth",
        "common_symptoms": ["swelling", "redness", "scabbing", "shedding"],
        "peak_swelling_day": 3,
        "swelling_duration": "1-2 weeks",
        "bruising_duration": "rare",
        "final_results": "12-18 months",
        "normal_symptoms": {
            1: {"swelling": "moderate, especially forehead", "redness": "at recipient site", "pain": "mild (2-4)", "scabbing": "forming"},
            3: {"swelling": "peak - may move to eyes", "redness": "normal", "pain": "mild", "scabbing": "present"},
            7: {"swelling": "resolving", "redness": "improving", "pain": "minimal", "scabbing": "falling off"},
            14: {"swelling": "resolved", "redness": "minimal", "pain": "none", "scabbing": "healed"},
        },
        "tips": {
            1: "Sleep with head elevated. Don't touch or scratch the grafts.",
            7: "Scabs will fall off naturally. Transplanted hair will shed at 2-4 weeks - this is NORMAL!",
            14: "The 'ugly duckling' phase begins. Hair sheds before regrowing at 3-4 months.",
        },
        "warning_signs": ["signs of infection", "excessive bleeding", "grafts falling out in clumps", "fever"],
    },

    # ===== AESTHETIC GENITAL =====
    "aesthetic_genital_surgery": {
        "name": "Aesthetic Genital Surgery",
        "medical_term": "Genital Cosmetic Surgery",
        "category": "aesthetic_genital",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/vaginal-rejuvenation",
        "recovery_timeline": "4-6 weeks initial recovery",
        "common_symptoms": ["swelling", "bruising", "discomfort", "sensitivity"],
        "peak_swelling_day": 3,
        "swelling_duration": "2-4 weeks",
        "bruising_duration": "2-3 weeks",
        "final_results": "3-6 months",
        "normal_symptoms": {
            1: {"swelling": "significant", "bruising": "developing", "pain": "moderate (4-6)", "sensitivity": "heightened"},
            3: {"swelling": "peak", "bruising": "at its worst", "pain": "moderate (3-5)", "sensitivity": "expected"},
            7: {"swelling": "improving", "bruising": "fading", "pain": "mild (2-4)", "sensitivity": "normalizing"},
            14: {"swelling": "much improved", "bruising": "mostly gone", "pain": "minimal", "sensitivity": "improving"},
        },
        "tips": {
            1: "Wear loose, comfortable clothing. Ice packs wrapped in cloth can help with swelling.",
            7: "Avoid strenuous activity and intimacy for 4-6 weeks as advised by your surgeon.",
        },
        "warning_signs": ["fever over 101°F", "severe pain", "signs of infection", "excessive bleeding", "wound opening"],
    },
    "nonsurgical_genital": {
        "name": "Nonsurgical Genital Procedures",
        "medical_term": "Nonsurgical Genital Rejuvenation",
        "category": "aesthetic_genital",
        "asps_url": "https://www.plasticsurgery.org/cosmetic-procedures/nonsurgical-vaginal-rejuvenation",
        "recovery_timeline": "Minimal downtime",
        "common_symptoms": ["mild swelling", "sensitivity", "warmth"],
        "peak_swelling_day": 1,
        "swelling_duration": "1-3 days",
        "bruising_duration": "rare",
        "final_results": "Results develop over weeks, multiple sessions may be needed",
        "normal_symptoms": {
            1: {"swelling": "mild", "sensitivity": "increased", "discomfort": "mild"},
            3: {"swelling": "resolved", "sensitivity": "normalizing", "discomfort": "none"},
            7: {"swelling": "none", "sensitivity": "normal", "discomfort": "none"},
        },
        "tips": {
            1: "Avoid intimacy for 24-48 hours. Follow your provider's specific instructions.",
            7: "Results are gradual. Multiple sessions may be recommended.",
        },
        "warning_signs": ["severe pain", "signs of infection", "prolonged swelling"],
    },
}

# Default tips
DEFAULT_TIPS = {
    1: "Day 1 is all about rest. Your only job is to heal. Stay hydrated and take your meds on schedule.",
    2: "Day 2 can feel worse than Day 1 as anesthesia wears off. This is normal - you're not going backward!",
    3: "Day 3 is often emotionally and physically challenging. Be extra gentle with yourself today.",
    4: "You're almost through the hardest part! Small improvements start to show around now.",
    5: "Day 5 - you might feel good enough to overdo it. Resist the urge! Rest is still crucial.",
    7: "One week down! You've made it through the toughest part of recovery.",
    14: "Two weeks in - you're a recovery champion! Results are still evolving but you're on the right track.",
}

# Affirmations
# Localized {lang: [...]} — resolve with loc_list(AFFIRMATIONS). Lists stay the
# same length across languages so index-based access works in every language.
AFFIRMATIONS = {
    "en": [
        "Healing is not linear, and that's perfectly okay.",
        "Your body is doing incredible work right now.",
        "Rest is not lazy - it's essential for recovery.",
        "Be patient with yourself. You're doing better than you think.",
        "Every day brings you closer to your final results.",
        "It's okay to have hard days. They don't last forever.",
        "You are brave for taking this step for yourself.",
        "Trust the process. Trust your body. Trust yourself.",
    ],
    "es": [
        "La recuperación no es lineal, y eso está perfectamente bien.",
        "Tu cuerpo está haciendo un trabajo increíble en este momento.",
        "Descansar no es pereza: es esencial para la recuperación.",
        "Ten paciencia contigo mismo. Lo estás haciendo mejor de lo que crees.",
        "Cada día te acerca más a tus resultados finales.",
        "Está bien tener días difíciles. No duran para siempre.",
        "Eres valiente por dar este paso por ti mismo.",
        "Confía en el proceso. Confía en tu cuerpo. Confía en ti.",
    ],
    "zh": [
        "康复不是一条直线，这完全没关系。",
        "你的身体此刻正在做着了不起的工作。",
        "休息不是懒惰——它对康复至关重要。",
        "对自己耐心一点。你做得比你想象的更好。",
        "每一天都让你更接近最终的效果。",
        "有艰难的日子也没关系，它们不会永远持续。",
        "为自己迈出这一步，你很勇敢。",
        "相信过程，相信你的身体，相信你自己。",
    ],
    "fr": [
        "La guérison n'est pas linéaire, et c'est tout à fait normal.",
        "Votre corps accomplit un travail incroyable en ce moment.",
        "Se reposer n'est pas de la paresse : c'est essentiel pour la guérison.",
        "Soyez patient avec vous-même. Vous vous en sortez mieux que vous ne le pensez.",
        "Chaque jour vous rapproche de vos résultats définitifs.",
        "Il est normal d'avoir des jours difficiles. Ils ne durent pas éternellement.",
        "Vous êtes courageux d'avoir franchi ce pas pour vous-même.",
        "Faites confiance au processus. Faites confiance à votre corps. Faites-vous confiance.",
    ],
    "ar": [
        "التعافي ليس خطًّا مستقيمًا، وهذا أمر طبيعي تمامًا.",
        "جسدك يقوم بعمل رائع الآن.",
        "الراحة ليست كسلًا، بل ضرورية للتعافي.",
        "كن صبورًا مع نفسك. أنت تبلي أفضل مما تظن.",
        "كل يوم يقرّبك من نتائجك النهائية.",
        "لا بأس أن تمر بأيام صعبة. فهي لا تدوم إلى الأبد.",
        "أنت شجاع لأنك اتخذت هذه الخطوة من أجل نفسك.",
        "ثق بالعملية. ثق بجسدك. ثق بنفسك.",
    ],
    "hi": [
        "रिकवरी सीधी रेखा में नहीं होती, और यह बिल्कुल ठीक है।",
        "आपका शरीर इस समय अद्भुत काम कर रहा है।",
        "आराम करना आलस्य नहीं है — यह रिकवरी के लिए ज़रूरी है।",
        "खुद के साथ धैर्य रखें। आप जितना सोचते हैं उससे बेहतर कर रहे हैं।",
        "हर दिन आपको आपके अंतिम परिणामों के करीब लाता है।",
        "कठिन दिन आना सामान्य है। वे हमेशा नहीं रहते।",
        "अपने लिए यह कदम उठाने के लिए आप बहादुर हैं।",
        "प्रक्रिया पर भरोसा रखें। अपने शरीर पर भरोसा रखें। खुद पर भरोसा रखें।",
    ],
}

# Community recovery quotes
COMMUNITY_QUOTES = [
    {"quote": "Day 7 was my turning point - suddenly I felt human again!", "day": 7, "procedure": "rhinoplasty"},
    {"quote": "The swelling at week 2 had me worried, but by week 4 I was so happy with my results.", "day": 14, "procedure": "facelift"},
    {"quote": "I cried on day 3 thinking I made a mistake. Now at 6 months, it's the best decision I ever made.", "day": 3, "procedure": "any"},
    {"quote": "Ice packs became my best friend. Stock up!", "day": 1, "procedure": "any"},
    {"quote": "The 'ugly duckling' phase is REAL but it ends! Trust the process.", "day": 5, "procedure": "rhinoplasty"},
    {"quote": "Walking helped so much more than I expected. Even just around the house.", "day": 2, "procedure": "tummy_tuck"},
    {"quote": "Week 3 I finally felt like myself. Hang in there!", "day": 21, "procedure": "blepharoplasty"},
    {"quote": "Pineapple juice before surgery - I had almost no bruising!", "day": 1, "procedure": "any"},
    {"quote": "The compression garment is annoying but SO worth it for the results.", "day": 7, "procedure": "liposuction"},
    {"quote": "Don't compare your day 5 to someone's day 30. Everyone heals differently.", "day": 5, "procedure": "any"},
    {"quote": "I'm 3 months post-op and keep forgetting I ever had surgery - that's when you know it's healed!", "day": 90, "procedure": "breast_augmentation"},
    {"quote": "Sleep elevated! I ignored this advice and regretted it. Listen to your surgeon.", "day": 1, "procedure": "any"},
]

# Countdown milestones per procedure (days until milestone)
PROCEDURE_MILESTONES = {
    "rhinoplasty": [
        {"milestone": "Cast removal", "days": 7, "icon": "🎉"},
        {"milestone": "Return to work (desk job)", "days": 10, "icon": "💼"},
        {"milestone": "Light exercise", "days": 21, "icon": "🚶"},
        {"milestone": "Full exercise", "days": 42, "icon": "🏃"},
        {"milestone": "Final results", "days": 365, "icon": "✨"},
    ],
    "facelift": [
        {"milestone": "Suture removal", "days": 7, "icon": "🎉"},
        {"milestone": "Return to work", "days": 14, "icon": "💼"},
        {"milestone": "Social activities", "days": 21, "icon": "🎭"},
        {"milestone": "Full exercise", "days": 42, "icon": "🏃"},
        {"milestone": "Final results", "days": 180, "icon": "✨"},
    ],
    "breast_augmentation": [
        {"milestone": "Shower normally", "days": 3, "icon": "🚿"},
        {"milestone": "Return to work (desk)", "days": 7, "icon": "💼"},
        {"milestone": "Light exercise", "days": 21, "icon": "🚶"},
        {"milestone": "Full exercise", "days": 42, "icon": "🏃"},
        {"milestone": "Final results", "days": 90, "icon": "✨"},
    ],
    "tummy_tuck": [
        {"milestone": "Drains removed", "days": 7, "icon": "🎉"},
        {"milestone": "Stand straight", "days": 14, "icon": "🧍"},
        {"milestone": "Return to work", "days": 21, "icon": "💼"},
        {"milestone": "Light exercise", "days": 42, "icon": "🚶"},
        {"milestone": "Full exercise", "days": 84, "icon": "🏃"},
    ],
    "liposuction": [
        {"milestone": "Return to work", "days": 5, "icon": "💼"},
        {"milestone": "Light exercise", "days": 14, "icon": "🚶"},
        {"milestone": "Full exercise", "days": 28, "icon": "🏃"},
        {"milestone": "Final results", "days": 90, "icon": "✨"},
    ],
    "eyelid_surgery": [
        {"milestone": "Sutures removed", "days": 5, "icon": "🎉"},
        {"milestone": "Return to work", "days": 10, "icon": "💼"},
        {"milestone": "Wear contacts", "days": 14, "icon": "👁️"},
        {"milestone": "Full exercise", "days": 21, "icon": "🏃"},
        {"milestone": "Final results", "days": 90, "icon": "✨"},
    ],
    "default": [
        {"milestone": "Initial healing", "days": 7, "icon": "🎉"},
        {"milestone": "Return to light activities", "days": 14, "icon": "🚶"},
        {"milestone": "Return to work", "days": 21, "icon": "💼"},
        {"milestone": "Full activities", "days": 42, "icon": "🏃"},
        {"milestone": "Final results", "days": 180, "icon": "✨"},
    ],
}

# Surgeon message templates
SURGEON_TEMPLATES = {
    "general_update": {
        "title": "General Post-Op Update",
        "template": """Hi [Surgeon's Office],

This is [NAME] checking in on Day [DAY] after my [PROCEDURE].

Current status:
- Pain level: [PAIN]/10
- Swelling: [SWELLING]
- Bruising: [BRUISING]

Overall I'm feeling [good/okay/concerned]. Just wanted to provide an update.

Thank you,
[NAME]"""
    },
    "concerning_symptoms": {
        "title": "Concerning Symptoms",
        "template": """Hi [Surgeon's Office],

This is [NAME], Day [DAY] post-op from my [PROCEDURE]. I'm experiencing some symptoms I wanted to report:

- [Describe symptom 1]
- [Describe symptom 2]

Should I come in for a check, or is this normal at this stage?

Please advise when you can.

Thank you,
[NAME]"""
    },
    "medication_question": {
        "title": "Medication Question",
        "template": """Hi [Surgeon's Office],

This is [NAME], Day [DAY] after my [PROCEDURE]. I have a question about my medications:

[Your question here]

Current medications I'm taking:
- [Medication 1]
- [Medication 2]

Please let me know what you recommend.

Thank you,
[NAME]"""
    },
    "schedule_followup": {
        "title": "Schedule Follow-up",
        "template": """Hi [Surgeon's Office],

This is [NAME]. I had my [PROCEDURE] and am currently on Day [DAY]. I would like to schedule my follow-up appointment.

My availability:
- [Days/times that work for you]

Please let me know what works.

Thank you,
[NAME]"""
    },
}

# Journaling prompts - 25+ rotating prompts
JOURNALING_PROMPTS = [
    {"prompt": "What are you grateful for today?", "category": "gratitude"},
    {"prompt": "How has your energy level been?", "category": "wellness"},
    {"prompt": "What's one thing that made you smile today?", "category": "positivity"},
    {"prompt": "Describe how your body feels right now.", "category": "awareness"},
    {"prompt": "What are you looking forward to?", "category": "hope"},
    {"prompt": "How did you sleep last night?", "category": "wellness"},
    {"prompt": "What self-care did you do today?", "category": "self-care"},
    {"prompt": "Write about your healing progress.", "category": "reflection"},
    {"prompt": "What emotions came up today?", "category": "emotional"},
    {"prompt": "What would you tell someone else going through this?", "category": "wisdom"},
    {"prompt": "Why did you decide to have this procedure? What made now the right time?", "category": "reflection"},
    {"prompt": "Write a letter to your future healed self. What do you hope to feel?", "category": "hope"},
    {"prompt": "What are you most looking forward to when you're fully healed?", "category": "goals"},
    {"prompt": "How has your support system shown up for you during recovery?", "category": "gratitude"},
    {"prompt": "What's one kind thing you can do for yourself today?", "category": "self-care"},
    {"prompt": "Describe a moment today when you felt strong or brave.", "category": "strength"},
    {"prompt": "List three things your body has done for you today.", "category": "gratitude"},
    {"prompt": "What fear about recovery has turned out to be unfounded?", "category": "reflection"},
    {"prompt": "How do you want to feel in one month? In three months?", "category": "goals"},
    {"prompt": "What small victory can you celebrate today?", "category": "positivity"},
    {"prompt": "How are you being patient with yourself during recovery?", "category": "self-care"},
    {"prompt": "What has surprised you most about your recovery?", "category": "reflection"},
    {"prompt": "Describe your perfect day once you're fully healed.", "category": "hope"},
    {"prompt": "What have you learned about yourself through this experience?", "category": "wisdom"},
    {"prompt": "How has your perspective on your body changed?", "category": "awareness"},
    {"prompt": "What comfort items have helped you most during recovery?", "category": "self-care"},
    {"prompt": "Write about a kind gesture someone did for you recently.", "category": "gratitude"},
    {"prompt": "What does healing mean to you beyond the physical?", "category": "emotional"},
    {"prompt": "How are you staying positive during challenging moments?", "category": "strength"},
    {"prompt": "What advice would you give yourself from day one of recovery?", "category": "wisdom"},
    {"prompt": "What does your body need from you right now?", "category": "awareness"},
    {"prompt": "Who in your life are you most thankful for during this time?", "category": "gratitude"},
    {"prompt": "What's one worry you can gently let go of today?", "category": "self-care"},
    {"prompt": "How have you grown more patient since your surgery?", "category": "strength"},
    {"prompt": "What song, show, or book has comforted you lately?", "category": "positivity"},
    {"prompt": "Describe a small win from today, no matter how tiny.", "category": "positivity"},
    {"prompt": "What does 'rest' look like for you right now?", "category": "self-care"},
    {"prompt": "What are you proud of about how you're handling recovery?", "category": "strength"},
    {"prompt": "How do you want to celebrate when you're fully healed?", "category": "hope"},
    {"prompt": "What boundary helped (or would help) protect your healing?", "category": "self-care"},
    {"prompt": "Write three words that describe today.", "category": "reflection"},
    {"prompt": "What part of your routine helps you feel like yourself?", "category": "wellness"},
    {"prompt": "What would you say to comfort a friend recovering like you?", "category": "wisdom"},
    {"prompt": "How has asking for help felt during this season?", "category": "emotional"},
    {"prompt": "What are you hopeful about for the week ahead?", "category": "hope"},
]

# Daily recovery checklist
DAILY_CHECKLIST = [
    {"task": "Take morning medications", "icon": "💊", "time": "morning"},
    {"task": "Drink 8oz water", "icon": "💧", "time": "morning"},
    {"task": "Gentle walk (5-10 mins)", "icon": "🚶", "time": "morning"},
    {"task": "Take midday medications", "icon": "💊", "time": "afternoon"},
    {"task": "Eat protein-rich meal", "icon": "🥩", "time": "afternoon"},
    {"task": "Drink 8oz water", "icon": "💧", "time": "afternoon"},
    {"task": "Gentle walk (5-10 mins)", "icon": "🚶", "time": "afternoon"},
    {"task": "Take evening medications", "icon": "💊", "time": "evening"},
    {"task": "Drink 8oz water", "icon": "💧", "time": "evening"},
    {"task": "Apply ice/compression as directed", "icon": "🧊", "time": "evening"},
    {"task": "Sleep elevated", "icon": "😴", "time": "evening"},
]

# Emergency info
EMERGENCY_INFO = {
    "call_911": [
        "Difficulty breathing or shortness of breath",
        "Chest pain",
        "Severe bleeding that won't stop",
        "Signs of stroke (face drooping, arm weakness, speech difficulty)",
        "Loss of consciousness",
        "Allergic reaction (severe swelling, hives, difficulty breathing)",
    ],
    "call_surgeon_urgent": [
        "Fever over 101°F (38.3°C)",
        "Sudden increase in pain not relieved by medication",
        "Wound opening or separation",
        "Signs of infection (increasing redness, warmth, pus)",
        "Unusual swelling that's getting worse",
        "Numbness or tingling that's spreading",
    ],
    "call_surgeon_soon": [
        "Mild fever (99-101°F)",
        "Nausea from medications",
        "Constipation lasting more than 3 days",
        "Questions about activity restrictions",
        "Running low on prescription medications",
    ],
}


def _get_local_storage():
    """Return a per-session browser localStorage handle.

    Created once per user session and reused so we don't render multiple
    storage components per script run.
    """
    if "_local_storage" not in st.session_state:
        from streamlit_local_storage import LocalStorage
        st.session_state["_local_storage"] = LocalStorage()
    return st.session_state["_local_storage"]


def load_progress():
    """Load this patient's recovery data from their own device.

    Data is stored in the browser's localStorage and never leaves the
    user's device — there is no server copy and no shared file.
    """
    try:
        raw = _get_local_storage().getItem(PROGRESS_KEY)
        if raw:
            return json.loads(raw)
    except Exception:
        pass
    return {}


def save_progress(data):
    """Persist this patient's recovery data to their own device only."""
    try:
        # Unique component key per write so repeated saves in one run don't collide.
        n = st.session_state.get("_ls_save_n", 0) + 1
        st.session_state["_ls_save_n"] = n
        _get_local_storage().setItem(PROGRESS_KEY, json.dumps(data), key=f"ls_set_{n}")
    except Exception:
        pass


# Progress photos are stored under their own device-local key (separate from the
# main data blob) so routine saves stay small. Each photo is compressed to a
# small thumbnail to respect the browser's localStorage budget.
PHOTOS_KEY = "recovery_photos"
MAX_PHOTOS = 30


def load_photos():
    """Load saved progress photos (dict keyed by recovery day) from this device."""
    try:
        raw = _get_local_storage().getItem(PHOTOS_KEY)
        if raw:
            return json.loads(raw)
    except Exception:
        pass
    return {}


def save_photos(photos):
    """Persist progress photos to this device only (separate from main data)."""
    try:
        n = st.session_state.get("_ls_save_n", 0) + 1
        st.session_state["_ls_save_n"] = n
        _get_local_storage().setItem(PHOTOS_KEY, json.dumps(photos), key=f"ls_photos_{n}")
    except Exception:
        pass


def compress_photo(uploaded_file, max_dim=500, quality=65):
    """Shrink an uploaded image to a small JPEG thumbnail, returned as base64.

    Keeps each stored photo to roughly tens of KB so many fit in localStorage.
    """
    try:
        from PIL import Image
        import io
        import base64
        img = Image.open(uploaded_file).convert("RGB")
        img.thumbnail((max_dim, max_dim))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        return base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return None






def render_bottom_nav():
    """Render bottom navigation bar using native Streamlit components"""
    current_step = st.session_state.get('step', 'welcome')

    # Map current step to nav item for highlighting
    step_to_nav = {
        "welcome": "welcome",
        "dashboard": "dashboard",
        "history": "history",
        "mood_tracker": "history",
        "self_care": "history",
        "settings": "settings",
        "about": "settings",
        "surgery_resources": "settings",
        "faq": "settings",
        "symptom_checker": "settings",
        "emergency_contacts": "settings",
    }

    active_nav = step_to_nav.get(current_step, "welcome")

    # Add divider before navigation
    st.divider()

    # Bottom navigation as ONE connected segmented bar. Wrapped in a named
    # container so the CSS (.st-key-bottomnav) can target it reliably and keep
    # the four tabs horizontal even on phones.
    with st.container(key="bottomnav"):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            btn_type = "primary" if active_nav == "welcome" else "secondary"
            if st.button(t('nav_home'), key="nav_home", use_container_width=True, type=btn_type):
                st.session_state.step = "welcome"
                st.rerun()

        with col2:
            btn_type = "primary" if active_nav == "dashboard" else "secondary"
            if st.button(t('nav_progress'), key="nav_progress", use_container_width=True, type=btn_type):
                st.session_state.step = "dashboard"
                st.rerun()

        with col3:
            btn_type = "primary" if active_nav == "history" else "secondary"
            if st.button(t('nav_history'), key="nav_history", use_container_width=True, type=btn_type):
                st.session_state.step = "history"
                st.rerun()

        with col4:
            btn_type = "primary" if active_nav == "settings" else "secondary"
            if st.button(t('nav_more'), key="nav_settings", use_container_width=True, type=btn_type):
                st.session_state.step = "settings"
                st.rerun()


def render_header():
    st.markdown("""
    <div class="logo-header">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 140" width="480" height="130" style="max-width: 100%;">
          <defs>
            <linearGradient id="hPetalG" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" style="stop-color:#A8C5A8;stop-opacity:1" />
              <stop offset="100%" style="stop-color:#C8D8C8;stop-opacity:1" />
            </linearGradient>
            <linearGradient id="hPetalP" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" style="stop-color:#F5D5DC;stop-opacity:1" />
              <stop offset="100%" style="stop-color:#FFEEF2;stop-opacity:1" />
            </linearGradient>
          </defs>
          <!-- Outer petals (sage green) - enlarged -->
          <ellipse cx="65" cy="45" rx="16" ry="38" fill="url(#hPetalG)" transform="rotate(-30 65 65)" opacity="0.8"/>
          <ellipse cx="65" cy="45" rx="16" ry="38" fill="url(#hPetalG)" transform="rotate(30 65 65)" opacity="0.8"/>
          <ellipse cx="65" cy="45" rx="16" ry="38" fill="url(#hPetalG)" transform="rotate(-60 65 65)" opacity="0.7"/>
          <ellipse cx="65" cy="45" rx="16" ry="38" fill="url(#hPetalG)" transform="rotate(60 65 65)" opacity="0.7"/>
          <!-- Middle petals (soft pink) - enlarged -->
          <ellipse cx="65" cy="50" rx="13" ry="32" fill="url(#hPetalP)" transform="rotate(-20 65 65)" opacity="0.9"/>
          <ellipse cx="65" cy="50" rx="13" ry="32" fill="url(#hPetalP)" transform="rotate(20 65 65)" opacity="0.9"/>
          <ellipse cx="65" cy="50" rx="13" ry="32" fill="url(#hPetalP)" transform="rotate(-45 65 65)" opacity="0.85"/>
          <ellipse cx="65" cy="50" rx="13" ry="32" fill="url(#hPetalP)" transform="rotate(45 65 65)" opacity="0.85"/>
          <!-- Inner petals - enlarged -->
          <ellipse cx="65" cy="55" rx="10" ry="24" fill="#FFEEF2" transform="rotate(-10 65 65)" opacity="0.95"/>
          <ellipse cx="65" cy="55" rx="10" ry="24" fill="#FFEEF2" transform="rotate(10 65 65)" opacity="0.95"/>
          <ellipse cx="65" cy="58" rx="8" ry="20" fill="#FDFBF7" opacity="0.9"/>
          <!-- Center - enlarged -->
          <circle cx="65" cy="65" r="13" fill="#FDFBF7" stroke="#E8B4BC" stroke-width="1.5"/>
          <circle cx="65" cy="65" r="8" fill="#A8C5A8" opacity="0.6"/>
          <circle cx="65" cy="65" r="4" fill="#5A7A5A" opacity="0.4"/>
          <!-- Text: My Recovery Buddy -->
          <text x="135" y="60" font-family="Georgia, serif" font-size="34" font-weight="600">
            <tspan fill="#C99DA6">My </tspan><tspan fill="#5A7A5A">Recovery</tspan><tspan fill="#8FB58F"> Buddy</tspan>
          </text>
          <!-- Tagline -->
          <text x="137" y="92" font-family="Arial, sans-serif" font-size="15" fill="#8B9B8B">Bloom through your recovery journey</text>
        </svg>
    </div>
    """, unsafe_allow_html=True)


def show_terms_of_service():
    """Display Terms of Service page"""

    st.markdown("""
    <div class="legal-page">
        <h1>Terms of Service</h1>

        <p>Welcome to My Recovery Buddy. By using this application, you agree to the following terms and conditions.</p>

        <h2>1. Informational Purpose Only</h2>
        <p>My Recovery Buddy is designed for informational and educational purposes only. The content provided in this app is intended to support your post-surgery recovery journey by offering general guidance, tracking tools, and emotional support resources.</p>

        <h2>2. Not Medical Advice</h2>
        <p>This app does not provide medical advice, diagnosis, or treatment. The information presented should never replace professional medical guidance. Always consult your surgeon, physician, or qualified healthcare provider with any questions about your medical condition, recovery progress, or treatment plan.</p>

        <h2>3. Age Requirement</h2>
        <p>Users must be 18 years of age or older to use this app. Users under 18 may use this app only with parental or guardian consent and supervision.</p>

        <h2>4. Limitation of Liability</h2>
        <p>My Recovery Buddy, its creators, and affiliates are not liable for any decisions, actions, or outcomes based on information provided within this app. You assume full responsibility for how you use the information and tools provided.</p>

        <h2>5. No Warranties</h2>
        <p>We make no warranties or guarantees about recovery outcomes, timelines, or results. Every individual's recovery is unique and depends on many factors beyond the scope of this app.</p>

        <h2>6. Updates and Modifications</h2>
        <p>We reserve the right to update, modify, or discontinue any features of this app at any time. These Terms of Service may also be updated periodically. Continued use of the app constitutes acceptance of any changes.</p>

        <h2>7. Intellectual Property</h2>
        <p>All content, design, features, and functionality of My Recovery Buddy are the intellectual property of My Recovery Buddy and its creators. Users agree not to copy, reproduce, distribute, or create derivative works based on this app without express written permission.</p>

        <h2>8. User Conduct</h2>
        <p>Users agree to use this app responsibly and not attempt to reverse engineer, hack, or misuse any part of the application.</p>

        <h2>9. Contact</h2>
        <p>If you have questions about these Terms of Service, please contact us at <a href="mailto:legal@recoverybuddy.app">legal@recoverybuddy.app</a>.</p>

        <p class="last-updated">Last updated: January 2026</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("← Back to App", key="btn_back_from_terms", type="primary", use_container_width=True):
            st.session_state.step = 'welcome'
            st.rerun()


def show_privacy_policy():
    """Display Privacy Policy page"""

    st.markdown("""
    <div class="legal-page">
        <h1>Privacy Policy</h1>

        <p>Your privacy is important to us. This Privacy Policy explains how My Recovery Buddy handles your information.</p>

        <h2>1. Information We Collect</h2>
        <p>My Recovery Buddy may collect the following types of information that you voluntarily provide:</p>
        <ul>
            <li>Your name (for personalized messages)</li>
            <li>Procedure type and surgery date</li>
            <li>Daily symptom check-ins (pain levels, swelling, bruising, etc.)</li>
            <li>Mood and emotional well-being entries</li>
            <li>Journal entries and notes</li>
            <li>Photos you choose to upload for progress tracking</li>
        </ul>

        <h2>2. Local Storage Only</h2>
        <p><strong>Your data stays on your device.</strong> All information you enter into My Recovery Buddy is stored locally in your browser's storage. We do not transmit, upload, or store your personal data on external servers.</p>

        <h2>3. No Data Selling or Sharing</h2>
        <p>We do not sell, trade, rent, or share your personal information with third parties. Your recovery journey is private and stays that way.</p>

        <h2>4. No Cross-Site Tracking</h2>
        <p>We do not use tracking cookies, pixels, or any technology to track your activity across other websites. We do not build advertising profiles or share data with advertisers.</p>

        <h2>5. Analytics</h2>
        <p>We may collect anonymous, aggregated usage statistics (such as page views) to improve the app experience. This data cannot be used to identify individual users.</p>

        <h2>6. Deleting Your Data</h2>
        <p>You have full control over your data. To delete all your My Recovery Buddy data:</p>
        <ul>
            <li>Use the "Delete my data" option inside the app, or</li>
            <li>Clear your browser's local storage / site data for this app</li>
        </ul>
        <p>Because your data lives only on this device, deleting it here removes it completely — there is no other copy.</p>

        <h2>7. Data Security</h2>
        <p>Your recovery data is stored only on your own device (in your browser's local storage). It never leaves your device, is never sent to a server, and we have no account system and no way to access it. Its security therefore depends on your device's security — we recommend using a secure, password-protected device.</p>

        <h2>8. Children's Privacy</h2>
        <p>My Recovery Buddy is not intended for use by children under 13. We do not knowingly collect information from children under 13 years of age.</p>

        <h2>9. Changes to This Policy</h2>
        <p>We may update this Privacy Policy from time to time. Any changes will be reflected on this page with an updated revision date.</p>

        <h2>10. Contact Us</h2>
        <p>If you have questions about this Privacy Policy or your data, please contact us at <a href="mailto:privacy@recoverybuddy.app">privacy@recoverybuddy.app</a>.</p>

        <p class="last-updated">Last updated: January 2026</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("← Back to App", key="btn_back_from_privacy", type="primary", use_container_width=True):
            st.session_state.step = 'welcome'
            st.rerun()


def show_references():
    """Display Medical References page"""

    st.header("Medical Sources & References")

    st.success("✅ Information compiled from board-certified medical sources")

    st.write("The medical information in My Recovery Buddy is compiled from the following credible healthcare sources. Always consult with your healthcare provider for personalized medical advice.")

    st.warning("⚠️ **Medical Disclaimer:** My Recovery Buddy provides general information for educational purposes only. This app is not a substitute for professional medical advice, diagnosis, or treatment.")

    st.subheader("Our Sources")

    # Source information
    st.write("**🏥 American Society of Plastic Surgeons (ASPS)**")
    st.write("The largest plastic surgery specialty organization, providing patient safety information and procedural guidelines.")
    st.write("Topics: Procedure information, recovery timelines, safety guidelines")
    st.write("[Visit Website](https://www.plasticsurgery.org)")

    st.divider()

    st.write("**🏛️ Mayo Clinic**")
    st.write("World-renowned nonprofit medical center providing expert health information reviewed by medical professionals.")
    st.write("Topics: Symptoms, warning signs, general recovery guidance")
    st.write("[Visit Website](https://www.mayoclinic.org)")

    st.divider()

    st.write("**💚 Cleveland Clinic**")
    st.write("Top-ranked hospital providing trusted health information backed by their medical experts.")
    st.write("Topics: Post-surgical care, pain management, healing timelines")
    st.write("[Visit Website](https://my.clevelandclinic.org)")

    st.divider()

    st.write("**🌐 WebMD**")
    st.write("Leading health information services platform with physician-reviewed content.")
    st.write("Topics: General recovery tips, symptom tracking, wellness guidance")
    st.write("[Visit Website](https://www.webmd.com)")

    st.divider()

    st.write("**✨ RealSelf**")
    st.write("Trusted community platform with doctor-verified information about cosmetic procedures.")
    st.write("Topics: Patient experiences, procedure-specific recovery, realistic expectations")
    st.write("[Visit Website](https://www.realself.com)")

    st.divider()

    st.subheader("How We Use These Sources")
    st.write("• **Recovery Timelines:** Based on clinical guidelines from ASPS and Cleveland Clinic")
    st.write("• **Normal Symptoms:** Compiled from Mayo Clinic and WebMD patient education materials")
    st.write("• **Warning Signs:** Sourced from ASPS safety guidelines and Cleveland Clinic emergency criteria")
    st.write("• **Daily Tips:** Adapted from post-operative care instructions across all sources")
    st.write("• **Emotional Support:** Informed by Mayo Clinic mental health resources")

    st.subheader("Content Review")
    st.write("Our recovery information is regularly reviewed and updated to ensure accuracy. Last content review: January 2026.")

    st.subheader("Report an Issue")
    st.write("If you notice any medical information that appears inaccurate or outdated, please contact us at medical@recoverybuddy.app")

    st.caption("Last updated: January 2026")

    st.divider()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("← Back to App", key="btn_back_from_references", type="primary", use_container_width=True):
            st.session_state.step = 'welcome'
            st.rerun()


def recovery_concern_message():
    """Return a gentle 'contact your surgeon' nudge if recent data warrants it, else None.

    Intentionally conservative and non-diagnostic — it only suggests contacting the
    provider, never interprets or advises medically.
    """
    pd = st.session_state.progress_data
    name = pd.get('name', '')
    entries = pd.get(name, {}).get('entries', []) if name else []
    if not entries:
        return None
    recent = entries[-3:]

    def _pain(e):
        p = e.get('pain_level', 0)
        return p if isinstance(p, (int, float)) else 0

    last = entries[-1]
    if _pain(last) >= 8:
        return "Your most recent pain level is high. If it isn't improving, please contact your surgeon's office."
    if sum(1 for e in recent if _pain(e) >= 7) >= 2:
        return "Your pain has stayed high over your last few check-ins. Consider checking in with your surgeon."
    if str(last.get('swelling', '')).lower() == 'severe':
        return "You reported severe swelling recently. If it's worsening, contact your surgeon's office."
    return None


def build_backup():
    """Serialize ALL on-device data (profile + photos) to a restorable JSON string."""
    return json.dumps({
        "app": "my-recovery-buddy",
        "version": APP_VERSION,
        "exported_at": datetime.now().strftime('%Y-%m-%d %H:%M'),
        "progress_data": st.session_state.progress_data,
        "photos": load_photos(),
    }, indent=2)


def build_meds_ics(medications):
    """Build an .ics with a daily recurring reminder for each medication that has a time.

    Returns (ics_text, count_of_timed_meds).
    """
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//My Recovery Buddy//EN"]
    base = datetime.now().strftime("%Y%m%d")
    count = 0
    for idx, m in enumerate(medications):
        if not isinstance(m, dict):
            continue
        t = (m.get('time') or '').strip()
        if not t:
            continue
        hhmm = None
        for fmt in ("%I:%M %p", "%I %p", "%H:%M", "%I:%M%p"):
            try:
                hhmm = datetime.strptime(t.upper().replace('.', ''), fmt).strftime("%H%M%S")
                break
            except ValueError:
                continue
        if not hhmm:
            continue
        name = m.get('name', 'Medication')
        dose = m.get('dose', '')
        summary = f"Take {name}" + (f" ({dose})" if dose else "")
        lines += [
            "BEGIN:VEVENT",
            f"UID:recoverybuddy-med-{idx}@local",
            f"DTSTART:{base}T{hhmm}",
            "RRULE:FREQ=DAILY",
            f"SUMMARY:{summary}",
            "DESCRIPTION:Medication reminder from My Recovery Buddy",
            "END:VEVENT",
        ]
        count += 1
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines), count


def build_appointments_ics(appointments):
    """Build an .ics calendar file (all-day events) for follow-up appointments."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//My Recovery Buddy//EN"]
    for idx, a in enumerate(appointments):
        d = a.get('date', '')
        if not d:
            continue
        dt = d.replace('-', '')  # YYYYMMDD
        summary = "Follow-up: " + (a.get('doctor') or 'Appointment')
        desc = a.get('notes', '') or ''
        if a.get('time'):
            desc = (f"Time: {a['time']}. " + desc).strip()
        lines += [
            "BEGIN:VEVENT",
            f"UID:recoverybuddy-appt-{idx}-{dt}@local",
            f"DTSTART;VALUE=DATE:{dt}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)


def build_recovery_report():
    """Build a self-contained HTML recovery summary to print or share with a surgeon/caregiver."""
    pd = st.session_state.progress_data
    name = pd.get('name', 'Patient')
    age = pd.get('age', '—')
    proc_key = pd.get('procedure', '')
    procedure = PROCEDURES.get(proc_key, {}).get('name', proc_key) or '—'
    surgery_date = pd.get('surgery_date', '—')
    surgeon = pd.get('surgeon_name') or '—'
    instructions = pd.get('surgeon_instructions', '').strip()
    day = st.session_state.user_data.get('day', pd.get('day', 0))
    entries = pd.get(name, {}).get('entries', [])
    meds = pd.get('medications', [])
    appts = sorted(pd.get('appointments', []), key=lambda a: a.get('date', ''))
    questions = pd.get('questions', [])
    generated = datetime.now().strftime('%B %d, %Y')

    def esc(s):
        return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    rows_checkins = ''.join(
        f"<tr><td>Day {esc(e.get('day', '?'))}</td><td>{esc(e.get('date', ''))}</td>"
        f"<td>{esc(e.get('pain_level', '—'))}/10</td><td>{esc(e.get('emotional_state', '—'))}</td></tr>"
        for e in entries
    ) or '<tr><td colspan="4">No check-ins recorded.</td></tr>'

    meds_rows = ''.join(
        f"<li>{esc(m.get('name', ''))}"
        + (f" — {esc(m.get('dose', ''))}" if m.get('dose') else '')
        + (f" at {esc(m.get('time', ''))}" if m.get('time') else '')
        + f" <em>({len(m.get('taken_dates', []))} doses logged)</em></li>"
        for m in meds if isinstance(m, dict)
    ) or '<li>None</li>'

    appt_rows = ''.join(
        f"<li>{esc(a.get('date', ''))}"
        + (f" {esc(a.get('time', ''))}" if a.get('time') else '')
        + (f" — {esc(a.get('doctor', ''))}" if a.get('doctor') else '')
        + (f" ({esc(a.get('notes', ''))})" if a.get('notes') else '')
        + "</li>"
        for a in appts
    ) or '<li>None scheduled</li>'

    q_rows = ''.join(
        f"<li>{'✓ ' if q.get('answered') else ''}{esc(q.get('text', ''))}</li>"
        for q in questions
    ) or '<li>None</li>'

    instr_html = ''
    if instructions:
        instr_html = "<h2>Surgeon's Instructions</h2><p>" + esc(instructions).replace(chr(10), '<br>') + "</p>"

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>My Recovery Buddy - Report for {esc(name)}</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;color:#2D3A2D;max-width:760px;margin:24px auto;padding:0 16px;}}
h1{{color:#5A7A5A;}} h2{{color:#5A7A5A;border-bottom:2px solid #E8F0E8;padding-bottom:4px;margin-top:28px;}}
table{{width:100%;border-collapse:collapse;}} td,th{{border:1px solid #E8F0E8;padding:6px 8px;text-align:left;}}
th{{background:#F5F0E8;}} .muted{{color:#6B7B6B;font-size:0.9em;}}
</style></head><body>
<h1>🌸 My Recovery Buddy — Recovery Report</h1>
<p class="muted">Generated {generated}</p>
<h2>Patient</h2>
<p><strong>Name:</strong> {esc(name)} &nbsp; <strong>Age:</strong> {esc(age)}<br>
<strong>Procedure:</strong> {esc(procedure)}<br>
<strong>Surgery date:</strong> {esc(surgery_date)} &nbsp; <strong>Recovery day:</strong> Day {esc(day)}<br>
<strong>Surgeon:</strong> {esc(surgeon)}</p>
{instr_html}
<h2>Check-in History</h2>
<table><tr><th>Day</th><th>Date</th><th>Pain</th><th>Mood</th></tr>{rows_checkins}</table>
<h2>Medications</h2><ul>{meds_rows}</ul>
<h2>Follow-up Appointments</h2><ul>{appt_rows}</ul>
<h2>Questions for Surgeon</h2><ul>{q_rows}</ul>
<p class="muted">This report was generated by My Recovery Buddy for informational purposes only and is not a substitute for professional medical advice.</p>
</body></html>"""


def show_dashboard():
    """My Data - Comprehensive view of all saved recovery data"""

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("db_title")}</h3>
        <p style="color: #3D4D3D;">{t("db_subtitle")}</p>
    </div>
    """, unsafe_allow_html=True)

    # Privacy notice
    st.markdown(f"""
    <div class="privacy-badge">
        {t("db_privacy")}
    </div>
    """, unsafe_allow_html=True)

    # Get all user data
    name = st.session_state.progress_data.get('name', 'Not set')
    procedure_key = st.session_state.progress_data.get('procedure', '')
    procedure_name = PROCEDURES.get(procedure_key, {}).get('name', procedure_key) if procedure_key else 'Not set'
    surgery_date = st.session_state.progress_data.get('surgery_date', 'Not set')
    age = st.session_state.progress_data.get('age', 'Not set')
    surgeon_name = st.session_state.progress_data.get('surgeon_name') or 'Not set'
    day = st.session_state.user_data.get('day', st.session_state.progress_data.get('day', 0))
    streak = st.session_state.streak
    # Real check-in records are saved under progress_data[name]['entries'].
    checkin_entries = st.session_state.progress_data.get(name, {}).get('entries', []) if name and name != 'Not set' else []
    total_checkins = len(checkin_entries)
    total_journals = len([e for e in st.session_state.journal_entries.values() if e and e.strip()])
    medications = st.session_state.progress_data.get('medications', [])

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== STATS ROW =====
    st.markdown(f"### {t('db_quick_stats')}")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">📅 {day}</div>
            <div class="stat-label">{t("db_stat_day")}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">🔥 {streak}</div>
            <div class="stat-label">{t("db_stat_streak")}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">📋 {total_checkins}</div>
            <div class="stat-label">{t("db_stat_checkins")}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">📝 {total_journals}</div>
            <div class="stat-label">{t("db_stat_journals")}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== MY INFORMATION =====
    st.markdown(f"### {t('db_my_info')}")
    info_col1, info_col2 = st.columns(2)

    with info_col1:
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid #E8F0E8; border-radius: 12px; padding: 1.25rem;">
            <p style="margin: 0.5rem 0;"><strong>{t("db_name")}:</strong> {name}</p>
            <p style="margin: 0.5rem 0;"><strong>{t("db_age")}:</strong> {age}</p>
            <p style="margin: 0.5rem 0;"><strong>{t("db_surgeon")}:</strong> {surgeon_name}</p>
            <p style="margin: 0.5rem 0;"><strong>{t("db_procedure")}:</strong> {procedure_name}</p>
            <p style="margin: 0.5rem 0;"><strong>{t("db_surgery_date")}:</strong> {surgery_date}</p>
            <p style="margin: 0.5rem 0;"><strong>{t("db_recovery_day")}:</strong> {t("home_day_of_recovery", day=day)}</p>
        </div>
        """, unsafe_allow_html=True)

    with info_col2:
        st.markdown(f"""
        <div style="background: #F5F0E8; border: 1px solid #E8D5C4; border-radius: 12px; padding: 1.25rem;">
            <p style="margin: 0; font-weight: 600; color: #5A7A5A;">{t("db_progress_h")}</p>
            <p style="margin: 0.5rem 0; color: #3D4D3D;">{t("db_progress_checkins", n=total_checkins)}</p>
            <p style="margin: 0.5rem 0; color: #3D4D3D;">{t("db_progress_journals", n=total_journals)}</p>
            <p style="margin: 0.5rem 0; color: #3D4D3D;">{t("db_progress_streak", n=streak)}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== PAIN TREND CHART =====
    st.markdown(f"### {t('db_pain_trend')}")
    if checkin_entries:
        import pandas as pd
        import altair as alt

        # Build a soft, on-brand area chart from real check-in records
        pain_data = [{
            'Day': e.get('day', 0),
            'Pain': e.get('pain_level', 0),
            'Date': e.get('date', '')
        } for e in checkin_entries]
        df = pd.DataFrame(pain_data)

        base = alt.Chart(df).encode(
            x=alt.X('Day:Q', title='Recovery Day',
                    axis=alt.Axis(labelColor='#5A7A5A', titleColor='#5A7A5A', grid=False, tickMinStep=1)),
            y=alt.Y('Pain:Q', title='Pain (0–10)', scale=alt.Scale(domain=[0, 10]),
                    axis=alt.Axis(labelColor='#5A7A5A', titleColor='#5A7A5A', grid=True, gridColor='#EEF3EE')),
        )
        area = base.mark_area(
            interpolate='monotone',
            line={'color': '#2E6B2E', 'strokeWidth': 3},
            color=alt.Gradient(
                gradient='linear',
                stops=[alt.GradientStop(color='#FFFFFF', offset=0),
                       alt.GradientStop(color='#A8C5A8', offset=1)],
                x1=1, x2=1, y1=1, y2=0,
            ),
        )
        points = base.mark_point(filled=True, size=70, color='#2E6B2E', opacity=1).encode(
            tooltip=[alt.Tooltip('Day:Q'), alt.Tooltip('Pain:Q'), alt.Tooltip('Date:N')]
        )
        chart = (area + points).properties(height=240).configure_view(strokeWidth=0)
        st.altair_chart(chart, use_container_width=True)

        # Show average
        avg_pain = sum(e.get('pain_level', 0) for e in checkin_entries) / len(checkin_entries)
        st.markdown(t("db_avg_pain", avg=f"{avg_pain:.1f}"))
    else:
        st.markdown(f"""
        <div style="background: #F5F5F5; padding: 1.5rem; border-radius: 12px; text-align: center;">
            <p style="color: #666; margin: 0;">{t("db_no_pain")}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== CHECK-IN HISTORY =====
    st.markdown(f"### {t('db_checkin_history')}")
    if checkin_entries:
        # Show all check-ins in an expandable section
        with st.expander(f"View all {len(checkin_entries)} check-ins", expanded=False):
            for checkin in reversed(checkin_entries):
                checkin_day = checkin.get('day', '?')
                checkin_date = checkin.get('date', 'Unknown date')
                pain_level = checkin.get('pain_level', 'N/A')
                mood = checkin.get('emotional_state', 'N/A')

                st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E8F0E8; border-radius: 8px; padding: 1rem; margin: 0.5rem 0;">
                    <p style="font-weight: 600; color: #5A7A5A; margin: 0;">Day {checkin_day} - {checkin_date}</p>
                    <p style="margin: 0.25rem 0; color: #3D4D3D;">Pain: {pain_level}/10 • Mood: {mood}</p>
                </div>
                """, unsafe_allow_html=True)

        # Show recent check-ins summary
        st.markdown("**Recent check-ins:**")
        for entry in checkin_entries[-5:]:
            checkin_date = entry.get('date', 'Unknown')
            pain = entry.get('pain_level', 'N/A')
            st.markdown(f"• Day {entry.get('day', '?')} ({checkin_date}): Pain {pain}/10")
    else:
        st.markdown("""
        <div style="background: #F5F5F5; padding: 1.5rem; border-radius: 12px; text-align: center;">
            <p style="color: #666; margin: 0;">📋 No check-ins recorded yet. Start your first daily check-in!</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== JOURNAL ENTRIES =====
    st.markdown("### Journal Entries")
    journal_entries = [(k, v) for k, v in st.session_state.journal_entries.items() if v and v.strip()]

    if journal_entries:
        with st.expander(f"View all {len(journal_entries)} journal entries", expanded=False):
            for key, entry in reversed(journal_entries):
                st.markdown(f"""
                <div style="background: #FFF9F0; border-left: 4px solid #E8B4BC; border-radius: 0 8px 8px 0; padding: 1rem; margin: 0.5rem 0;">
                    <p style="font-size: 0.8rem; color: #555555; margin: 0 0 0.5rem 0;">Entry: {key}</p>
                    <p style="color: #2D3A2D; margin: 0; white-space: pre-wrap;">{entry}</p>
                </div>
                """, unsafe_allow_html=True)

        # Show recent entries
        st.markdown("**Recent entries:**")
        for key, entry in journal_entries[-3:]:
            preview = entry[:100] + '...' if len(entry) > 100 else entry
            st.markdown(f"• *\"{preview}\"*")
    else:
        st.markdown("""
        <div style="background: #F5F5F5; padding: 1.5rem; border-radius: 12px; text-align: center;">
            <p style="color: #666; margin: 0;">📝 No journal entries yet. Express your thoughts in the Emotional Check-in section!</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== MEDICATIONS =====
    st.markdown("### Medications")
    today_str = datetime.now().strftime('%Y-%m-%d')
    meds_list = st.session_state.progress_data.get('medications', [])
    # Migrate any legacy plain-string medications to structured entries.
    _migrated = False
    for i, m in enumerate(meds_list):
        if isinstance(m, str):
            meds_list[i] = {"name": m, "dose": "", "time": "", "taken_dates": []}
            _migrated = True
    if _migrated:
        st.session_state.progress_data['medications'] = meds_list
        save_progress(st.session_state.progress_data)

    if meds_list:
        for i, med in enumerate(meds_list):
            taken_dates = med.get('taken_dates', [])
            label = med.get('name', '')
            if med.get('dose'):
                label += f" · {med['dose']}"
            if med.get('time'):
                label += f" · {med['time']}"
            med_col, del_col = st.columns([6, 1])
            with med_col:
                checked = st.checkbox(f"💊 {label}", value=(today_str in taken_dates), key=f"med_taken_{i}")
                if checked and today_str not in taken_dates:
                    med['taken_dates'] = taken_dates + [today_str]
                    save_progress(st.session_state.progress_data)
                elif not checked and today_str in taken_dates:
                    med['taken_dates'] = [d for d in taken_dates if d != today_str]
                    save_progress(st.session_state.progress_data)
            with del_col:
                if st.button("🗑️", key=f"del_med_{i}", help="Remove this medication"):
                    st.session_state.progress_data['medications'] = [mm for j, mm in enumerate(meds_list) if j != i]
                    save_progress(st.session_state.progress_data)
                    st.rerun()
        taken_today = sum(1 for m in meds_list if today_str in m.get('taken_dates', []))
        st.caption(f"✅ {taken_today} of {len(meds_list)} taken today")
    else:
        st.markdown("""
        <div style="background: #F5F5F5; padding: 1rem; border-radius: 12px;">
            <p style="color: #666; margin: 0;">No medications recorded. Add them below to track your doses.</p>
        </div>
        """, unsafe_allow_html=True)

    _meds_ics, _meds_ct = build_meds_ics(meds_list)
    if _meds_ct:
        st.download_button(
            "🔔 Add medication reminders to my calendar",
            data=_meds_ics,
            file_name="my_medication_reminders.ics",
            mime="text/calendar",
            use_container_width=True,
        )

    # Add medication input
    with st.expander("➕ Add a medication"):
        new_med = st.text_input("Medication name", key="new_medication_input", placeholder="e.g., Ibuprofen")
        new_med_dose = st.text_input("Dose (optional)", key="new_med_dose", placeholder="e.g., 400mg")
        new_med_time = st.text_input("Time (optional)", key="new_med_time", placeholder="e.g., 8:00 AM")
        if st.button("Add Medication", key="btn_add_med"):
            if new_med.strip():
                st.session_state.progress_data.setdefault('medications', [])
                st.session_state.progress_data['medications'].append({
                    "name": new_med.strip(),
                    "dose": new_med_dose.strip(),
                    "time": new_med_time.strip(),
                    "taken_dates": [],
                })
                save_progress(st.session_state.progress_data)
                st.success(f"Added: {new_med}")
                st.rerun()

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== FOLLOW-UP APPOINTMENTS =====
    st.markdown("### Follow-up Appointments")
    appointments = sorted(st.session_state.progress_data.get('appointments', []), key=lambda a: a.get('date', ''))
    if appointments:
        for idx, appt in enumerate(appointments):
            adate = appt.get('date', '')
            atime = appt.get('time', '')
            doctor = appt.get('doctor', '')
            notes = appt.get('notes', '')
            countdown = ''
            try:
                days_until = (datetime.strptime(adate, '%Y-%m-%d').date() - datetime.now().date()).days
                countdown = (f"in {days_until} days" if days_until > 1 else "tomorrow" if days_until == 1
                             else "today" if days_until == 0 else f"{abs(days_until)} days ago")
            except (TypeError, ValueError):
                pass
            appt_col, del_col = st.columns([6, 1])
            with appt_col:
                st.markdown(f"""
                <div style="background:#FFFFFF;border:1px solid #E8F0E8;border-radius:12px;padding:0.9rem;margin-bottom:0.4rem;">
                    <strong>📅 {adate}{(' · ' + atime) if atime else ''}</strong>
                    <span style="color:#5A7A5A;">{(' · ' + countdown) if countdown else ''}</span><br>
                    <span style="color:#3D4D3D;">{doctor}{(' — ' + notes) if notes else ''}</span>
                </div>
                """, unsafe_allow_html=True)
            with del_col:
                if st.button("🗑️", key=f"del_appt_{idx}", help="Remove this appointment"):
                    st.session_state.progress_data['appointments'] = [
                        a for j, a in enumerate(appointments) if j != idx
                    ]
                    save_progress(st.session_state.progress_data)
                    st.rerun()
    else:
        st.markdown("""
        <div style="background:#F5F5F5;padding:1rem;border-radius:12px;">
            <p style="color:#666;margin:0;">No appointments yet. Add your next follow-up below so you don't forget.</p>
        </div>
        """, unsafe_allow_html=True)

    if appointments:
        st.download_button(
            "📅 Add appointments to my calendar",
            data=build_appointments_ics(appointments),
            file_name="my_recovery_appointments.ics",
            mime="text/calendar",
            use_container_width=True,
        )

    with st.expander("➕ Add an appointment"):
        new_appt_date = st.date_input("Appointment date", key="new_appt_date")
        new_appt_time = st.text_input("Time (optional)", key="new_appt_time", placeholder="e.g., 2:30 PM")
        new_appt_doctor = st.text_input("Doctor / clinic", key="new_appt_doctor",
                                        value=st.session_state.progress_data.get('surgeon_name', ''),
                                        placeholder="e.g., Dr. Patel")
        new_appt_notes = st.text_input("Notes (optional)", key="new_appt_notes", placeholder="e.g., suture removal")
        if st.button("Add Appointment", key="btn_add_appt"):
            st.session_state.progress_data.setdefault('appointments', [])
            st.session_state.progress_data['appointments'].append({
                'date': new_appt_date.strftime('%Y-%m-%d'),
                'time': new_appt_time.strip(),
                'doctor': new_appt_doctor.strip(),
                'notes': new_appt_notes.strip(),
            })
            save_progress(st.session_state.progress_data)
            st.success("Appointment added!")
            st.rerun()

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== QUESTIONS FOR MY SURGEON =====
    st.markdown("### Questions for My Surgeon")
    st.caption("Jot down questions as you think of them, then bring this list to your appointment.")
    questions = st.session_state.progress_data.get('questions', [])
    if questions:
        for i, q in enumerate(questions):
            q_col, done_col, qdel_col = st.columns([6, 1, 1])
            with q_col:
                style = "text-decoration:line-through;color:#9AAE9A;" if q.get('answered') else "color:#3D4D3D;"
                st.markdown(f"<p style='{style} margin:0.4rem 0;'>• {q.get('text', '')}</p>", unsafe_allow_html=True)
            with done_col:
                if st.button("✓", key=f"q_done_{i}", help="Mark answered"):
                    q['answered'] = not q.get('answered', False)
                    save_progress(st.session_state.progress_data)
                    st.rerun()
            with qdel_col:
                if st.button("🗑️", key=f"q_del_{i}", help="Remove this question"):
                    st.session_state.progress_data['questions'] = [qq for j, qq in enumerate(questions) if j != i]
                    save_progress(st.session_state.progress_data)
                    st.rerun()
    else:
        st.markdown("""
        <div style="background:#F5F5F5;padding:1rem;border-radius:12px;">
            <p style="color:#666;margin:0;">No questions yet. Add anything you want to ask at your next visit.</p>
        </div>
        """, unsafe_allow_html=True)
    with st.expander("➕ Add a question"):
        new_q = st.text_input("Your question", key="new_question_input", placeholder="e.g., When can I start exercising?")
        if st.button("Add Question", key="btn_add_question"):
            if new_q.strip():
                st.session_state.progress_data.setdefault('questions', [])
                st.session_state.progress_data['questions'].append({"text": new_q.strip(), "answered": False})
                save_progress(st.session_state.progress_data)
                st.rerun()

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== RECOVERY REPORT (print / share with surgeon or caregiver) =====
    st.markdown("### Recovery Report")
    st.caption("A clean summary you can print or share with your surgeon or a caregiver.")
    st.download_button(
        "📄 Download Recovery Report",
        data=build_recovery_report(),
        file_name="my_recovery_report.html",
        mime="text/html",
        use_container_width=True,
    )

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== ACTION BUTTONS =====
    st.markdown("### Actions")
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("✏️ Edit My Info", key="dash_edit", type="primary", use_container_width=True):
            st.session_state.step = 'onboarding'
            st.rerun()

    with col2:
        # Export data button
        if st.button("📤 Export My Data", key="dash_export", use_container_width=True):
            st.session_state.show_export = True

    with col3:
        st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
        if st.button("🗑️ Clear All Data", key="dash_clear", use_container_width=True):
            st.session_state.show_clear_confirm = True
        st.markdown('</div>', unsafe_allow_html=True)

    # Export data section
    if st.session_state.get('show_export', False):
        st.markdown("---")
        st.markdown("#### Export Your Data")

        # Create export data
        import json
        from datetime import datetime as dt_export

        export_data = {
            "exported_at": dt_export.now().isoformat(),
            "app_version": APP_VERSION,
            "user_info": {
                "name": name,
                "procedure": procedure_name,
                "surgery_date": surgery_date,
                "recovery_day": day
            },
            "stats": {
                "streak": streak,
                "total_checkins": total_checkins,
                "total_journal_entries": total_journals
            },
            "check_in_history": checkin_entries,
            "journal_entries": dict(st.session_state.journal_entries),
            "medications": medications,
            "appointments": st.session_state.progress_data.get('appointments', [])
        }

        export_json = json.dumps(export_data, indent=2)

        st.download_button(
            label="⬇️ Download JSON",
            data=export_json,
            file_name=f"recovery_buddy_export_{dt_export.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            key="download_json"
        )

        # Also show as text for copy/paste
        with st.expander("View export data"):
            st.code(export_json, language="json")

        if st.button("Close Export", key="close_export"):
            st.session_state.show_export = False
            st.rerun()

    # Clear data confirmation
    if st.session_state.get('show_clear_confirm', False):
        st.markdown("---")
        st.markdown("""
        <div style="background: #FFF0F0; border: 2px solid #E74C3C; border-radius: 12px; padding: 1.5rem; margin: 1rem 0;">
            <h4 style="color: #C0392B; margin: 0 0 0.5rem 0;">⚠️ Are you sure?</h4>
            <p style="color: #333; margin: 0;">This will permanently delete all your recovery data including check-ins, journal entries, and progress history. This action cannot be undone.</p>
        </div>
        """, unsafe_allow_html=True)

        confirm_col1, confirm_col2 = st.columns(2)
        with confirm_col1:
            if st.button("❌ Cancel", key="cancel_clear", use_container_width=True):
                st.session_state.show_clear_confirm = False
                st.rerun()
        with confirm_col2:
            st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
            if st.button("🗑️ Yes, Delete Everything", key="confirm_clear", use_container_width=True):
                # Clear all data
                st.session_state.progress_data = {}
                st.session_state.user_data = {}
                st.session_state.pain_history = []
                st.session_state.check_in_history = []
                st.session_state.journal_entries = {}
                st.session_state.streak = 0
                st.session_state.is_returning_user = False

                # Erase the copy on this device (browser localStorage).
                try:
                    n = st.session_state.get("_ls_save_n", 0) + 1
                    st.session_state["_ls_save_n"] = n
                    _get_local_storage().deleteItem(PROGRESS_KEY, key=f"ls_del_{n}")
                except Exception:
                    pass

                st.session_state.show_clear_confirm = False
                st.success("All data has been cleared.")
                st.session_state.step = 'welcome'
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)


def show_about():
    """About page with app info and credits"""

    st.header("About My Recovery Buddy")

    # Two column layout
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("App Information")
        st.write(f"**Version:** {APP_VERSION}")
        st.write(f"**Created by:** {APP_CREATOR}")
        st.write(f"**Medical Review Date:** {LAST_MEDICAL_REVIEW}")

        st.subheader("Our Mission")
        st.write("My Recovery Buddy was created to provide compassionate support during your post-surgery recovery journey. We believe everyone deserves access to helpful recovery information and emotional support.")

        st.subheader("Contact & Support")
        st.write("📧 **Email:** support@recoverybuddy.app")
        st.write("💬 **Feedback:** feedback@recoverybuddy.app")

    with col_right:
        st.subheader("Content & Medical Sources")
        st.write("Recovery guidance is compiled from board-certified medical sources:")
        st.write("• American Society of Plastic Surgeons (ASPS)")
        st.write("• Mayo Clinic")
        st.write("• Cleveland Clinic")
        st.write("• WebMD · RealSelf")

        st.subheader("Privacy & Data")
        st.success("🔒 **Nothing leaves your device.** Your name, check-ins, photos, and notes live only in your browser on your own phone — never uploaded to or stored on any server. We don't collect, store, or share your personal information.")
        st.caption("Because no personal health information is sent to a server, the app is designed to avoid creating data-custody risk for you or your care team.")

        st.subheader("For Your Care Team")
        st.info("Patients can record their surgeon's own post-op instructions, track pain and symptoms, and generate a recovery summary to bring to follow-up visits — helping conversations with their surgeon, not replacing them.")

        st.subheader("Disclaimer")
        st.warning("This app provides general recovery information and support only and is NOT medical advice, diagnosis, or treatment. Always follow your surgeon's instructions and contact your surgeon or healthcare provider with any concerns.")

    st.divider()

    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🏠 Home", key="about_home", use_container_width=True):
            st.session_state.step = 'welcome'
            st.rerun()
    with col2:
        if st.button("📜 Terms of Service", key="about_terms", use_container_width=True):
            st.session_state.step = 'terms'
            st.rerun()
    with col3:
        if st.button("🔒 Privacy Policy", key="about_privacy", use_container_width=True):
            st.session_state.step = 'privacy'
            st.rerun()
    with col4:
        if st.button("📚 Medical References", key="about_refs", use_container_width=True):
            st.session_state.step = 'references'
            st.rerun()

    # Share and feedback section
    st.divider()
    st.subheader("Share & Support")

    share_col1, share_col2 = st.columns(2)
    with share_col1:
        st.success("💌 **Know someone recovering from surgery?** Share My Recovery Buddy with them!")
    with share_col2:
        st.info("📝 **Have feedback?** We'd love to hear from you!")


def show_settings():
    """Settings page with data management"""

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("more_title")}</h3>
        <p style="color: #3D4D3D;">{t("more_subtitle")}</p>
    </div>
    """, unsafe_allow_html=True)

    # Two column layout
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown(f"#### {t('appearance')}")

        # Language picker — changes the whole app's UI language on the fly.
        render_language_picker("settings_language")

        # Larger text for easier reading (older or post-anesthesia patients)
        large_text = st.toggle(t("larger_text"), value=st.session_state.progress_data.get('large_text', False), key="settings_large_text")
        if large_text != st.session_state.progress_data.get('large_text', False):
            st.session_state.progress_data['large_text'] = large_text
            save_progress(st.session_state.progress_data)
            st.rerun()

        # Celebration style
        celebration_options = [
            "🎈 Balloons", "❄️ Snow", "🫧 Bubbles", "❤️ Hearts",
            "🎊 Confetti", "✨ Sparkles", "🦋 Butterflies"
        ]
        current_index = celebration_options.index(st.session_state.celebration_style) if st.session_state.celebration_style in celebration_options else 0
        celebration = st.selectbox(t("celebration_style"), celebration_options, index=current_index, key="settings_celebration")
        if celebration != st.session_state.celebration_style:
            st.session_state.celebration_style = celebration

        st.markdown(f"#### {t('reminders_h')}")
        st.markdown("Add your medication and appointment reminders to your phone's calendar from the **Progress** page. (In-app push reminders arrive with the App Store version.)")

        st.markdown(f"#### {t('resources_help')}")
        if st.button(t("symptom_checker_btn"), key="more_symptoms", use_container_width=True):
            st.session_state.step = 'symptom_checker'
            st.rerun()
        if st.button(t("surgery_resources_btn"), key="more_resources", use_container_width=True):
            st.session_state.step = 'surgery_resources'
            st.rerun()
        if st.button(t("faq_btn"), key="more_faq", use_container_width=True):
            st.session_state.step = 'faq'
            st.rerun()
        if st.button(t("about_btn"), key="more_about", use_container_width=True):
            st.session_state.step = 'about'
            st.rerun()

    with col_right:
        st.markdown(f"#### {t('data_privacy')}")

        st.markdown("""
        <div class="privacy-badge" style="margin-bottom: 1rem;">
            🔒 All your data is stored locally on this device only
        </div>
        """, unsafe_allow_html=True)

        _settings_name = st.session_state.progress_data.get('name', '')
        _settings_checkins = len(st.session_state.progress_data.get(_settings_name, {}).get('entries', [])) if _settings_name else 0
        st.markdown("##### Your Saved Data:")
        st.markdown(f"""
        - **Name:** {st.session_state.progress_data.get('name', 'Not set')}
        - **Procedure:** {st.session_state.progress_data.get('procedure', 'Not set')}
        - **Journal entries:** {len(st.session_state.journal_entries)}
        - **Check-ins:** {_settings_checkins}
        - **Appointments:** {len(st.session_state.progress_data.get('appointments', []))}
        """)

        st.markdown("##### Data Management:")

        st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
        if st.button("🗑️ Clear All My Data", key="clear_data", use_container_width=True):
            st.session_state.show_clear_confirm = True
        st.markdown('</div>', unsafe_allow_html=True)

        if st.session_state.get('show_clear_confirm', False):
            st.warning("⚠️ This will permanently delete all your saved data. This cannot be undone.")
            confirm_col1, confirm_col2 = st.columns(2)
            with confirm_col1:
                st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
                if st.button("Yes, Delete Everything", key="confirm_delete"):
                    # Clear all data
                    st.session_state.progress_data = {}
                    st.session_state.user_data = {}
                    st.session_state.journal_entries = {}
                    st.session_state.checklist = {}
                    st.session_state.pain_history = []
                    st.session_state.check_in_history = []
                    st.session_state.streak = 0
                    st.session_state.is_returning_user = False
                    st.session_state.show_clear_confirm = False
                    # Erase the copy on this device (browser localStorage).
                    try:
                        n = st.session_state.get("_ls_save_n", 0) + 1
                        st.session_state["_ls_save_n"] = n
                        _get_local_storage().deleteItem(PROGRESS_KEY, key=f"ls_del_{n}")
                    except Exception:
                        pass
                    st.success("✅ All data cleared!")
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with confirm_col2:
                if st.button("Cancel", key="cancel_delete"):
                    st.session_state.show_clear_confirm = False
                    st.rerun()

        st.markdown("##### Backup & Restore:")
        st.caption("Your data lives only on this device. Back it up so you don't lose it if you clear your browser or switch phones.")
        st.download_button(
            "💾 Download full backup",
            data=build_backup(),
            file_name="my_recovery_buddy_backup.json",
            mime="application/json",
            use_container_width=True,
        )
        restore_file = st.file_uploader("Restore from a backup file", type=['json'], key="restore_uploader")
        if restore_file is not None:
            try:
                restore_file.seek(0)
                bundle = json.load(restore_file)
            except Exception:
                bundle = None
                st.error("Couldn't read that file. Make sure it's a backup downloaded from this app.")
            if isinstance(bundle, dict) and 'progress_data' in bundle:
                if st.button("⚠️ Restore (replaces current data)", key="confirm_restore"):
                    st.session_state.progress_data = bundle.get('progress_data') or {}
                    save_progress(st.session_state.progress_data)
                    _restored_photos = bundle.get('photos') or {}
                    if _restored_photos:
                        save_photos(_restored_photos)
                    # Drop cached session copies so restored data reloads fresh.
                    for _k in ['user_data', 'journal_entries', 'mood_history', 'medications',
                               'emergency_contacts', 'streak', 'is_returning_user', 'last_check_in']:
                        st.session_state.pop(_k, None)
                    st.session_state.step = 'welcome'
                    st.success("✅ Backup restored!")
                    st.rerun()
            elif bundle is not None:
                st.error("That doesn't look like a My Recovery Buddy backup file.")



def show_surgery_resources():
    """Surgery Resources page with links to official sources"""

    st.markdown("""
    <div class="wellness-card">
        <h3>📚 Surgery Resources</h3>
        <p style="color: #333;">Find official information about your procedure from trusted medical sources.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
        <p>📋 These links go to official medical websites with detailed information about each procedure,
        recovery timelines, and what to expect. Always consult your surgeon for personalized advice.</p>
    </div>
    """, unsafe_allow_html=True)

    for proc_key, proc_info in SURGERY_RESOURCES.items():
        with st.expander(f"📖 {proc_info['name']}", expanded=False):
            st.markdown(f"**Recovery Time:** {proc_info['recovery_time']}")
            st.markdown(f"**Common Symptoms:** {proc_info['common_symptoms']}")
            st.markdown("**Official Resources:**")
            for link in proc_info['links']:
                st.markdown(f"- [{link['source']}]({link['url']})")



def show_faq():
    """FAQ page with common questions"""

    st.markdown("""
    <div class="wellness-card">
        <h3>❓ Frequently Asked Questions</h3>
        <p style="color: #333;">Common questions about post-surgery recovery.</p>
    </div>
    """, unsafe_allow_html=True)

    # Search box
    search_query = st.text_input("🔍 Search questions", placeholder="Type to search...", key="faq_search")

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    for faq in FAQ_DATA:
        # Filter by search
        if search_query and search_query.lower() not in faq['question'].lower() and search_query.lower() not in faq['answer'].lower():
            continue

        with st.expander(f"❓ {faq['question']}", expanded=False):
            st.markdown(faq['answer'])
            st.markdown(f"*Source: {faq['source']}*")



def show_symptom_checker_page():
    """Symptom checker - Is this normal?"""

    st.markdown("""
    <div class="wellness-card">
        <h3>🩺 Symptom Checker</h3>
        <p style="color: #333;">Not sure if what you're experiencing is normal? Check here.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="warning-box">
        <p>⚠️ <strong>Disclaimer:</strong> This is for informational purposes only and is NOT medical advice.
        When in doubt, always call your surgeon's office.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Select any symptoms you're experiencing:")

    # Create columns for symptom checkboxes
    selected_symptoms = []

    st.markdown("#### 🟢 Typically Normal Symptoms")
    for symptom in SYMPTOM_CHECKER['normal']['symptoms']:
        if st.checkbox(symptom, key=f"sym_normal_{symptom}"):
            selected_symptoms.append(('normal', symptom))

    st.markdown("#### 🟡 May Need Attention")
    for symptom in SYMPTOM_CHECKER['call_soon']['symptoms']:
        if st.checkbox(symptom, key=f"sym_soon_{symptom}"):
            selected_symptoms.append(('call_soon', symptom))

    st.markdown("#### 🔴 Urgent - Seek Immediate Care")
    for symptom in SYMPTOM_CHECKER['urgent']['symptoms']:
        if st.checkbox(symptom, key=f"sym_urgent_{symptom}"):
            selected_symptoms.append(('urgent', symptom))

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    if selected_symptoms:
        # Determine highest severity
        severities = [s[0] for s in selected_symptoms]
        if 'urgent' in severities:
            level = 'urgent'
            st.markdown(f"""
            <div style="background: {SYMPTOM_CHECKER['urgent']['color']}; padding: 1.5rem; border-radius: 12px; border-left: 4px solid #E74C3C;">
                <h4 style="color: #C0392B; margin: 0 0 0.5rem 0;">🚨 {SYMPTOM_CHECKER['urgent']['action']}</h4>
                <p style="color: #333; margin: 0;">{SYMPTOM_CHECKER['urgent']['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        elif 'call_soon' in severities:
            level = 'call_soon'
            st.markdown(f"""
            <div style="background: {SYMPTOM_CHECKER['call_soon']['color']}; padding: 1.5rem; border-radius: 12px; border-left: 4px solid #F5C842;">
                <h4 style="color: #856404; margin: 0 0 0.5rem 0;">📞 {SYMPTOM_CHECKER['call_soon']['action']}</h4>
                <p style="color: #333; margin: 0;">{SYMPTOM_CHECKER['call_soon']['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            level = 'normal'
            st.markdown(f"""
            <div style="background: {SYMPTOM_CHECKER['normal']['color']}; padding: 1.5rem; border-radius: 12px; border-left: 4px solid #28A745;">
                <h4 style="color: #155724; margin: 0 0 0.5rem 0;">✅ {SYMPTOM_CHECKER['normal']['action']}</h4>
                <p style="color: #333; margin: 0;">{SYMPTOM_CHECKER['normal']['message']}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <p style="font-size: 0.85rem; color: #666; margin-top: 1rem; text-align: center;">
            <em>Source: American Society of Plastic Surgeons (ASPS), Mayo Clinic, Cleveland Clinic</em>
        </p>
        """, unsafe_allow_html=True)

    st.divider()

    if st.button("📞 Emergency Contacts", key="symptom_emergency", use_container_width=True):
        st.session_state.step = 'emergency_contacts'
        st.rerun()


def show_emergency_contacts():
    """Emergency contacts page"""

    st.markdown("""
    <div class="wellness-card">
        <h3>📞 Emergency Contacts</h3>
        <p style="color: #333;">Keep your important contacts handy.</p>
    </div>
    """, unsafe_allow_html=True)

    # Emergency banner
    st.markdown("""
    <div style="background: #FFE5E5; border: 2px solid #E74C3C; border-radius: 12px; padding: 1rem; margin-bottom: 1.5rem; text-align: center;">
        <p style="color: #C0392B; font-weight: 700; font-size: 1.2rem; margin: 0;">
            🚨 Medical Emergency? Call 911
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Warning signs — kept collapsed so the page stays calm, open when needed.
    with st.expander("🔴 Call 911 immediately if:"):
        for item in EMERGENCY_INFO["call_911"]:
            st.markdown(f"<p style='color: #C0392B; margin: 0.25rem 0 0.25rem 0.5rem;'>🔴 {item}</p>", unsafe_allow_html=True)
    with st.expander("🟠 Call your surgeon urgently if:"):
        for item in EMERGENCY_INFO["call_surgeon_urgent"]:
            st.markdown(f"<p style='color: #E67E22; margin: 0.25rem 0 0.25rem 0.5rem;'>🟠 {item}</p>", unsafe_allow_html=True)
    with st.expander("🟡 Call your surgeon soon if:"):
        for item in EMERGENCY_INFO["call_surgeon_soon"]:
            st.markdown(f"<p style='color: #B7950B; margin: 0.25rem 0 0.25rem 0.5rem;'>🟡 {item}</p>", unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # Surgeon info
    st.markdown("### Your Surgeon")
    surgeon_name = st.text_input("Surgeon's Name", value=st.session_state.emergency_contacts.get('surgeon_name', ''), key="surgeon_name_input")
    surgeon_phone = st.text_input("Surgeon's Phone", value=st.session_state.emergency_contacts.get('surgeon_phone', ''), key="surgeon_phone_input")

    st.markdown("### Emergency Contact")
    emergency_name = st.text_input("Contact Name", value=st.session_state.emergency_contacts.get('emergency_name', ''), key="emergency_name_input")
    emergency_phone = st.text_input("Contact Phone", value=st.session_state.emergency_contacts.get('emergency_phone', ''), key="emergency_phone_input")

    if st.button("💾 Save Contacts", key="save_contacts", type="primary"):
        st.session_state.emergency_contacts = {
            'surgeon_name': surgeon_name,
            'surgeon_phone': surgeon_phone,
            'emergency_name': emergency_name,
            'emergency_phone': emergency_phone
        }
        st.session_state.progress_data['emergency_contacts'] = st.session_state.emergency_contacts
        save_progress(st.session_state.progress_data)
        st.success("✅ Contacts saved!")

    # Quick dial buttons if contacts exist
    if surgeon_phone:
        st.markdown("### Quick Dial")
        st.markdown(f"""
        <a href="tel:{surgeon_phone}" style="display: inline-block; background: #A8C5A8; color: white;
           padding: 0.75rem 1.5rem; border-radius: 25px; text-decoration: none; margin-right: 1rem;">
            📞 Call Surgeon
        </a>
        """, unsafe_allow_html=True)



def show_self_care():
    """Daily self-care checklist"""

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("sc_title")}</h3>
        <p style="color: #333;">{t("sc_subtitle")}</p>
    </div>
    """, unsafe_allow_html=True)

    # Get today's date
    today = datetime.now().strftime('%Y-%m-%d')

    # Show affirmation
    _affs = loc_list(AFFIRMATIONS)
    affirmation = _affs[st.session_state.affirmation_index % len(_affs)]
    st.markdown(f"""
    <div class="info-box" style="text-align: center;">
        <p style="font-size: 1.1rem; font-style: italic;">✨ {affirmation}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # Checklist
    completed_count = 0
    for item in SELF_CARE_CHECKLIST:
        checked = st.checkbox(
            f"{item['icon']} {loc(item['label'])}",
            value=st.session_state.self_care_today.get(item['id'], False),
            key=f"selfcare_{item['id']}"
        )
        st.session_state.self_care_today[item['id']] = checked
        if checked:
            completed_count += 1

    # Save progress
    st.session_state.progress_data['self_care_today'] = st.session_state.self_care_today
    st.session_state.progress_data['self_care_date'] = today
    save_progress(st.session_state.progress_data)

    # Progress indicator
    total_items = len(SELF_CARE_CHECKLIST)
    progress_pct = (completed_count / total_items) * 100

    st.markdown(f"""
    <div style="background: #E8F5E8; padding: 1rem; border-radius: 12px; margin-top: 1rem; text-align: center;">
        <p style="margin: 0; color: #2C5530; font-weight: 600;">
            {t("sc_completed", done=completed_count, total=total_items, pct=f"{progress_pct:.0f}")}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Celebration if all complete
    if completed_count == total_items:
        st.balloons()
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #A8C5A8 0%, #C8D8C8 100%); padding: 1.5rem; border-radius: 12px; text-align: center; margin-top: 1rem;">
            <p style="font-size: 1.5rem; margin: 0;">{t("sc_all_done")}</p>
        </div>
        """, unsafe_allow_html=True)



def show_mood_tracker():
    """Mood tracker page"""

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("mt_title")}</h3>
        <p style="color: #333;">{t("mt_subtitle")}</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button(t("mt_selfcare_btn"), key="mood_selfcare", use_container_width=True):
        st.session_state.step = 'self_care'
        st.rerun()

    st.markdown(f"### {t('mt_select')}")

    cols = st.columns(4)
    selected_mood = None

    for i, mood in enumerate(MOOD_OPTIONS):
        with cols[i]:
            if st.button(
                f"{mood['emoji']}\n{loc(mood['label'])}",
                key=f"mood_{mood['id']}",
                use_container_width=True
            ):
                selected_mood = mood

    if selected_mood:
        # Save mood (store localized label for readable history)
        mood_entry = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': datetime.now().strftime('%H:%M'),
            'mood': loc(selected_mood['label']),
            'emoji': selected_mood['emoji']
        }
        st.session_state.mood_history.append(mood_entry)
        st.session_state.progress_data['mood_history'] = st.session_state.mood_history
        save_progress(st.session_state.progress_data)

        # Show response
        st.markdown(f"""
        <div style="background: {selected_mood['color']}; padding: 1.5rem; border-radius: 12px; margin-top: 1rem; text-align: center;">
            <p style="font-size: 2rem; margin: 0 0 0.5rem 0;">{selected_mood['emoji']}</p>
            <p style="color: #333; margin: 0;">{loc(selected_mood['response'])}</p>
        </div>
        """, unsafe_allow_html=True)

    # Show mood history
    if st.session_state.mood_history:
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
        st.markdown(f"### {t('mt_recent')}")

        for entry in reversed(st.session_state.mood_history[-7:]):
            st.markdown(f"{entry['emoji']} **{entry['date']}** - {entry['mood']}")



def main():
    # Show loading screen on first load
    if 'app_loaded' not in st.session_state:
        st.session_state.app_loaded = True
        st.markdown("""
        <div class="loading-screen">
            <div class="loading-icon">🌸</div>
            <div class="loading-text">Loading My Recovery Buddy</div>
        </div>
        """, unsafe_allow_html=True)

    # Initialize session state
    if 'step' not in st.session_state:
        st.session_state.step = 'welcome'
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    if 'progress_data' not in st.session_state:
        st.session_state.progress_data = load_progress()
    # UI language — restored from saved data so the choice survives a refresh.
    if 'lang' not in st.session_state:
        saved_lang = st.session_state.progress_data.get('lang', 'en')
        st.session_state.lang = saved_lang if saved_lang in LANG_LABELS else 'en'
    if 'checklist' not in st.session_state:
        st.session_state.checklist = st.session_state.progress_data.get('checklist', {})
    if 'journal_entries' not in st.session_state:
        st.session_state.journal_entries = st.session_state.progress_data.get('journal_entries', {})
    if 'celebration_shown' not in st.session_state:
        st.session_state.celebration_shown = False
    if 'celebration_style' not in st.session_state:
        st.session_state.celebration_style = "🎈 Balloons"
    if 'disclaimer_accepted' not in st.session_state:
        st.session_state.disclaimer_accepted = False
    # Enhanced data tracking
    if 'pain_history' not in st.session_state:
        st.session_state.pain_history = []  # List of {date, level, notes}
    if 'check_in_history' not in st.session_state:
        st.session_state.check_in_history = []  # List of check-ins
    if 'is_returning_user' not in st.session_state:
        # Check if user has saved data
        saved_data = st.session_state.progress_data
        st.session_state.is_returning_user = bool(saved_data.get('name') or saved_data.get('procedure'))

    # Keep the working profile + current recovery day in sync from saved data,
    # so the check-in flow uses the one-time intake instead of asking again.
    _pd = st.session_state.progress_data
    if _pd.get('onboarded'):
        st.session_state.user_data['name'] = _pd.get('name', st.session_state.user_data.get('name', ''))
        st.session_state.user_data['procedure'] = _pd.get('procedure', st.session_state.user_data.get('procedure', ''))
        _sd = _pd.get('surgery_date')
        if _sd:
            try:
                st.session_state.user_data['day'] = max(1, (datetime.now() - datetime.strptime(_sd, '%Y-%m-%d')).days + 1)
            except (TypeError, ValueError):
                pass

    if 'last_check_in' not in st.session_state:
        st.session_state.last_check_in = st.session_state.progress_data.get('last_check_in')
    if 'streak' not in st.session_state:
        st.session_state.streak = st.session_state.progress_data.get('streak', 0)

    # New feature session state
    if 'mood_history' not in st.session_state:
        st.session_state.mood_history = st.session_state.progress_data.get('mood_history', [])
    if 'self_care_today' not in st.session_state:
        # Reset daily if it's a new day
        today = datetime.now().strftime('%Y-%m-%d')
        saved_date = st.session_state.progress_data.get('self_care_date', '')
        if saved_date != today:
            st.session_state.self_care_today = {}
        else:
            st.session_state.self_care_today = st.session_state.progress_data.get('self_care_today', {})
    if 'medications' not in st.session_state:
        st.session_state.medications = st.session_state.progress_data.get('medications', [])
    if 'emergency_contacts' not in st.session_state:
        st.session_state.emergency_contacts = st.session_state.progress_data.get('emergency_contacts', {})
    if 'daily_tip_index' not in st.session_state:
        # Use day of year for consistent daily tips
        st.session_state.daily_tip_index = datetime.now().timetuple().tm_yday % len(DAILY_TIPS)
    if 'affirmation_index' not in st.session_state:
        st.session_state.affirmation_index = random.randint(0, len(loc_list(AFFIRMATIONS)) - 1)

    # Larger-text accessibility mode (opt-in, persisted)
    if st.session_state.progress_data.get('large_text'):
        st.markdown("""
        <style>
        html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
        .stButton button, .stText, label, p, li { font-size: 1.18rem !important; line-height: 1.6 !important; }
        h1 { font-size: 2.4rem !important; } h2 { font-size: 2rem !important; }
        h3 { font-size: 1.6rem !important; } h4 { font-size: 1.35rem !important; }
        </style>
        """, unsafe_allow_html=True)

    # Right-to-left layout for Arabic (and any future RTL language).
    if get_lang() in RTL_LANGS:
        st.markdown("""
        <style>
        .stApp, [data-testid="stAppViewContainer"], .main .block-container {
            direction: rtl !important;
            text-align: right !important;
        }
        .stMarkdown, .stMarkdown p, .stMarkdown li, label, .stButton button,
        .stTextInput label, .stSelectbox label, .stNumberInput label { text-align: right !important; }
        </style>
        """, unsafe_allow_html=True)

    # Show disclaimer popup on first visit
    if not st.session_state.disclaimer_accepted:
        # Language picker top-right — this is the first screen, so a non-English
        # speaker can switch languages before being asked to "Continue to App".
        _dsc_sp, _dsc_lang = st.columns([2, 1])
        with _dsc_lang:
            render_language_picker("disclaimer_language")

        st.header(t("disc_title"))

        st.warning(t("disc_warning"))

        st.write(t("disc_doesnot"))
        st.write(t("disc_b1"))
        st.write(t("disc_b2"))
        st.write(t("disc_b3"))

        st.write(t("disc_consult"))

        st.error(t("disc_emergency"))

        st.caption(t("disc_sources"))

        st.divider()

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(t("disc_accept"), key="btn_accept_disclaimer", type="primary", use_container_width=True):
                st.session_state.disclaimer_accepted = True
                st.rerun()
        return  # Don't show rest of app until disclaimer accepted


    # Render header and progress
    render_header()

    # Persistent quick access to emergency help — available on every screen,
    # so an anxious patient is always one tap away from contacts and 911 guidance.
    _, _hdr_em = st.columns([3, 1])
    with _hdr_em:
        st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
        if st.button(t("emergency"), key="header_emergency", use_container_width=True):
            st.session_state.step = 'emergency_contacts'
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # One-time 'Get to Know You' intake — collect the basics once so the app
    # never re-asks. Emergency stays reachable even before intake is complete.
    if (not st.session_state.progress_data.get('onboarded') or st.session_state.step == 'onboarding') \
            and st.session_state.step != 'emergency_contacts':
        show_onboarding()
        return

    # Check for legal pages first (they have their own layout)
    if st.session_state.step == 'terms':
        show_terms_of_service()
        return
    elif st.session_state.step == 'privacy':
        show_privacy_policy()
        return
    elif st.session_state.step == 'references':
        show_references()
        return

    # Main content
    if st.session_state.step == 'welcome':
        show_welcome()
    elif st.session_state.step == 'physical_checkin':
        show_physical_checkin()
    elif st.session_state.step == 'symptom_results':
        show_symptom_results()
    elif st.session_state.step == 'emotional_checkin':
        show_emotional_checkin()
    elif st.session_state.step == 'daily_tip':
        show_daily_tip()
    elif st.session_state.step == 'complete':
        show_complete()
    elif st.session_state.step == 'dashboard':
        show_dashboard()
    elif st.session_state.step == 'about':
        show_about()
    elif st.session_state.step == 'settings':
        show_settings()
    elif st.session_state.step == 'surgery_resources':
        show_surgery_resources()
    elif st.session_state.step == 'faq':
        show_faq()
    elif st.session_state.step == 'symptom_checker':
        show_symptom_checker_page()
    elif st.session_state.step == 'emergency_contacts':
        show_emergency_contacts()
    elif st.session_state.step == 'self_care':
        show_self_care()
    elif st.session_state.step == 'mood_tracker':
        show_mood_tracker()
    elif st.session_state.step == 'history':
        show_history()

    # Render bottom navigation bar (mobile-style)
    render_bottom_nav()


def show_welcome():
    import random

    # Check for returning user
    saved_name = st.session_state.progress_data.get('name', '')
    saved_procedure = st.session_state.progress_data.get('procedure', '')
    is_returning = bool(saved_name)

    # Calculate recovery day if surgery date is set
    recovery_day = 0
    surgery_date = st.session_state.progress_data.get('surgery_date')
    if surgery_date:
        try:
            surgery_dt = datetime.strptime(surgery_date, '%Y-%m-%d')
            recovery_day = (datetime.now() - surgery_dt).days + 1
        except:
            recovery_day = 0

    # Welcome header
    if is_returning:
        greeting = get_time_greeting(saved_name)
        st.header(greeting)

        mascot = get_mascot_message(recovery_day) if recovery_day > 0 else {"emoji": "🌸", "message": t("mascot_welcome_back")}
        st.write(f"{mascot['emoji']} *\"{mascot['message']}\"*")

        # Show recovery milestone if applicable
        if recovery_day > 0:
            milestone_days = sorted([d for d in RECOVERY_MILESTONES.keys() if d <= recovery_day], reverse=True)
            if milestone_days:
                milestone = RECOVERY_MILESTONES[milestone_days[0]]
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #F3F8F3 0%, #E8F0E8 100%);
                            border: 1px solid #CBDCCB; border-left: 4px solid #5A7A5A;
                            border-radius: 12px; padding: 1rem 1.25rem; margin: 0.5rem 0;">
                    <p style="margin: 0; color: #3D4D3D; font-weight: 600;">
                        {milestone['icon']} {loc(milestone['title'])} · {t('home_day_of_recovery', day=recovery_day)}
                    </p>
                    <p style="margin: 0.35rem 0 0 0; color: #5C6B5C; font-size: 0.92rem;">
                        {loc(milestone['message'])}
                    </p>
                </div>
                """, unsafe_allow_html=True)

        # Show stats
        last_check = st.session_state.progress_data.get('last_check_in')
        if last_check:
            col1, col2 = st.columns(2)
            with col1:
                st.metric(t("metric_last_checkin"), last_check)
            with col2:
                st.metric(t("metric_streak"), t("metric_days", n=st.session_state.streak))

    else:
        st.header(t("home_welcome_title"))
        st.write(t("home_welcome_sub"))

    # Next follow-up appointment reminder
    _appts = sorted(st.session_state.progress_data.get('appointments', []), key=lambda a: a.get('date', ''))
    _today = datetime.now().date()
    _next_appt = None
    for _a in _appts:
        try:
            if datetime.strptime(_a.get('date', ''), '%Y-%m-%d').date() >= _today:
                _next_appt = _a
                break
        except (TypeError, ValueError):
            continue
    if _next_appt:
        _d = _next_appt.get('date', '')
        try:
            _days = (datetime.strptime(_d, '%Y-%m-%d').date() - _today).days
            _when = t("when_today") if _days == 0 else t("when_tomorrow") if _days == 1 else t("when_in_days", n=_days)
        except (TypeError, ValueError):
            _when = ""
        _doc = _next_appt.get('doctor', '')
        _tm = _next_appt.get('time', '')
        _at = t("appt_at", time=_tm) if _tm else ''
        _wth = t("appt_with", doc=_doc) if _doc else ''
        st.info(f"{t('appt_next_label', when=_when)} {_d}{_at}{_wth}")

    # --- Today's reminders ---
    _name = st.session_state.progress_data.get('name', '')
    _entries = st.session_state.progress_data.get(_name, {}).get('entries', []) if _name else []
    _today_str = datetime.now().strftime('%Y-%m-%d')
    _checked_in = any(e.get('date') == _today_str for e in _entries)
    if not _checked_in:
        st.info(t("reminder_checkin"))

    # Medications still to take today
    _untaken = [m for m in st.session_state.progress_data.get('medications', [])
                if isinstance(m, dict) and _today_str not in m.get('taken_dates', [])]
    if _untaken:
        _names = ", ".join(
            (m.get('name', '') + (f" ({m.get('time')})" if m.get('time') else "")) for m in _untaken[:3]
        )
        st.warning(t("reminder_meds", names=_names))

    # Procedure-specific care tip for the current recovery day
    _proc = PROCEDURES.get(st.session_state.progress_data.get('procedure', ''), {})
    _tips = _proc.get('tips', {}) if isinstance(_proc, dict) else {}
    if _tips:
        try:
            _rday = int(st.session_state.user_data.get('day', recovery_day) or 0)
            _eligible = [d for d in _tips.keys() if int(d) <= _rday]
            if _eligible:
                _tip_day = max(_eligible, key=lambda d: int(d))
                st.success(f"{t('care_tip_label', day=_tip_day)}{_tips[_tip_day]}")
                st.caption(t("general_guidance_note"))
        except (TypeError, ValueError):
            pass

    # Gentle safety nudge based on recent check-in data
    _concern = recovery_concern_message()
    if _concern:
        st.warning(f"⚠️ {_concern}")
        if st.button(t("concern_contact_btn"), key="home_concern_contact"):
            st.session_state.step = 'emergency_contacts'
            st.rerun()

    # Your surgeon's own instructions, front and center (reinforces THEIR protocol)
    _surg_instr = st.session_state.progress_data.get('surgeon_instructions', '').strip()
    if _surg_instr:
        _instr_html = _surg_instr.replace('\n', '<br>')
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #FFFFFF 0%, #F3F8F3 100%);
                    border: 1px solid #CBDCCB; border-left: 4px solid #5A7A5A;
                    border-radius: 12px; padding: 1rem 1.25rem; margin: 0.5rem 0;">
            <p style="margin: 0 0 0.35rem 0; color: #3D4D3D; font-weight: 600;">{t("home_surgeon_instructions_h")}</p>
            <p style="margin: 0; color: #3D4D3D; line-height: 1.6;">{_instr_html}</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Two column layout
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader(t("home_affirmation_h"))
        affirmation = random.choice(loc_list(AFFIRMATIONS))
        st.info(f"*\"{affirmation}\"*")

        st.subheader(t("home_wedo_h"))
        st.write(t("home_wedo_1"))
        st.write(t("home_wedo_2"))
        st.write(t("home_wedo_3"))
        st.write(t("home_wedo_4"))

        if st.button(t("begin_checkin_btn"), key="welcome_begin_checkin", type="primary", use_container_width=True):
            st.session_state.step = 'physical_checkin'
            st.rerun()

    with col_right:
        # Daily Tip (icon from DAILY_TIPS, text localized via DAILY_TIPS_L)
        _tip_idx = st.session_state.daily_tip_index
        _tips_loc = loc_list(DAILY_TIPS_L)
        daily_tip = DAILY_TIPS[_tip_idx]
        st.subheader(f"{daily_tip['icon']} {t('tip_of_day_h')}")
        st.warning(_tips_loc[_tip_idx % len(_tips_loc)])

        # Quick mood check using radio buttons
        st.subheader(t("quick_mood_h"))
        mood_options = [t("mood_struggling"), t("mood_okay"), t("mood_good"), t("mood_great")]
        selected_mood = st.radio(
            t("mood_q"),
            options=mood_options,
            horizontal=True,
            key="quick_mood_radio",
            label_visibility="collapsed"
        )

        if st.button(t("log_mood_btn"), key="log_mood_btn"):
            # Split off the leading emoji; the rest is the (possibly multi-word) label.
            _parts = selected_mood.split(" ", 1)
            emoji = _parts[0]
            label = _parts[1] if len(_parts) > 1 else selected_mood
            mood_entry = {
                'date': datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.now().strftime('%H:%M'),
                'mood': label,
                'emoji': emoji
            }
            st.session_state.mood_history.append(mood_entry)
            st.session_state.progress_data['mood_history'] = st.session_state.mood_history
            save_progress(st.session_state.progress_data)
            st.success(t("mood_logged", mood=selected_mood))

        # Today's basics: water + rest (persisted per day)
        st.subheader(t("todays_basics_h"))
        _dl = st.session_state.progress_data.get('daily_log', {})
        _today_dl = dict(_dl.get(_today_str, {"water": 0, "rested": False}))
        st.markdown(t("water_today", n=_today_dl.get('water', 0)))
        if st.button(t("add_water_btn"), key="add_water"):
            _today_dl['water'] = _today_dl.get('water', 0) + 1
            _dl[_today_str] = _today_dl
            st.session_state.progress_data['daily_log'] = _dl
            save_progress(st.session_state.progress_data)
            st.rerun()
        _rested = st.checkbox(t("rested_today"), value=_today_dl.get('rested', False), key="rested_today")
        if _rested != _today_dl.get('rested', False):
            _today_dl['rested'] = _rested
            _dl[_today_str] = _today_dl
            st.session_state.progress_data['daily_log'] = _dl
            save_progress(st.session_state.progress_data)
            st.rerun()

    st.divider()

    # Prominent, always-available access to the warning-signs triage.
    st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
    if st.button(t("home_warning_signs_btn"), key="home_warning_signs", use_container_width=True):
        st.session_state.step = 'symptom_checker'
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # Privacy and disclaimer
    st.info(t("home_privacy"))
    st.caption(t("home_review_caption", date=LAST_MEDICAL_REVIEW))
    st.caption(t("home_disclaimer_caption"))


def show_history():
    """Read-only history of past check-ins and moods over time."""
    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("hist_title")}</h3>
        <p style="color: #3D4D3D;">{t("hist_subtitle")}</p>
    </div>
    """, unsafe_allow_html=True)

    name = st.session_state.progress_data.get('name', '')
    entries = st.session_state.progress_data.get(name, {}).get('entries', []) if name else []
    moods = st.session_state.get('mood_history', [])

    if st.button(t("hist_log_mood"), key="history_log_mood", use_container_width=True):
        st.session_state.step = 'mood_tracker'
        st.rerun()

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== Check-in history (days) =====
    st.markdown(f"### {t('hist_checkins_h')}")
    if entries:
        for e in reversed(entries):
            day = e.get('day', '?')
            date = e.get('date', '')
            pain = e.get('pain_level', 'N/A')
            mood = e.get('emotional_state', '—')
            st.markdown(f"""
            <div style="background:#FFFFFF;border:1px solid #E8F0E8;border-radius:12px;padding:0.9rem;margin-bottom:0.6rem;">
                <strong>{t('hist_day', day=day)}</strong> <span style="color:#6B7B6B;">· {date}</span><br>
                <span style="color:#3D4D3D;">{t('hist_pain', pain=pain)} · {mood}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info(t("hist_no_checkins"))

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ===== Mood history =====
    st.markdown(f"### {t('hist_moods_h')}")
    if moods:
        for m in reversed(moods[-30:]):
            st.markdown(
                f"- {m.get('emoji', '')} **{m.get('mood', '')}** "
                f"<span style='color:#6B7B6B;'>· {m.get('date', '')} {m.get('time', '')}</span>",
                unsafe_allow_html=True,
            )
    else:
        st.info(t("hist_no_moods"))


def show_onboarding():
    """One-time 'Get to Know You' intake.

    Collects the basics once (name, age, surgeon, surgery date, procedure) and
    saves them to the device, so the rest of the app never has to ask again.
    Also used (prefilled) as the 'Edit My Info' screen.
    """
    pd = st.session_state.progress_data
    editing = bool(pd.get('onboarded'))

    st.markdown(f"""
    <div class="wellness-card">
        <h3>🌸 {t('ob_title_edit') if editing else t('ob_title_new')}</h3>
        <p style="color: #3D4D3D;">{t('ob_sub_edit') if editing else t('ob_sub_new')}</p>
    </div>
    """, unsafe_allow_html=True)

    proc_keys = list(PROCEDURES.keys())

    # Prefill from any saved data (empty on first run)
    default_name = pd.get('name', '')
    try:
        default_age = int(pd.get('age', 30))
    except (TypeError, ValueError):
        default_age = 30
    default_surgeon = pd.get('surgeon_name', st.session_state.emergency_contacts.get('surgeon_name', ''))
    try:
        default_date = datetime.strptime(pd.get('surgery_date', ''), '%Y-%m-%d').date()
    except (TypeError, ValueError):
        default_date = datetime.now().date()
    default_proc_index = proc_keys.index(pd['procedure']) if pd.get('procedure') in proc_keys else 0

    with st.form("onboarding_form"):
        name = st.text_input(t("ob_name"), value=default_name, placeholder="e.g. Sarah")
        age = st.number_input(t("ob_age"), min_value=18, max_value=100, value=default_age, step=1)
        surgeon = st.text_input(t("ob_surgeon"), value=default_surgeon, placeholder="e.g. Dr. Patel")
        surgery_date = st.date_input(t("ob_surgery_date"), value=default_date, max_value=datetime.now().date())
        procedure = st.selectbox(
            t("ob_procedure"), proc_keys,
            index=default_proc_index, format_func=lambda k: PROCEDURES[k]['name']
        )
        # Surgeon's own post-op instructions — so the app reinforces THEIR
        # protocol, not just generic guidance. Stored on-device like everything else.
        surgeon_instructions = st.text_area(
            t("ob_instructions"),
            value=pd.get('surgeon_instructions', ''),
            placeholder=t("ob_instructions_ph"),
            height=110,
        )
        submitted = st.form_submit_button(
            t("ob_save") if editing else t("ob_start"),
            type="primary", use_container_width=True
        )

    if submitted:
        if not name.strip():
            st.error(t("ob_name_error"))
            return
        recovery_day = max(1, (datetime.now().date() - surgery_date).days + 1)
        pd['name'] = name.strip()
        pd['age'] = int(age)
        pd['surgeon_name'] = surgeon.strip()
        pd['surgery_date'] = surgery_date.strftime('%Y-%m-%d')
        pd['procedure'] = procedure
        pd['surgeon_instructions'] = surgeon_instructions.strip()
        pd['day'] = recovery_day
        pd['onboarded'] = True
        # Mirror surgeon into emergency contacts so the Emergency page is prefilled.
        st.session_state.emergency_contacts['surgeon_name'] = surgeon.strip()
        pd['emergency_contacts'] = st.session_state.emergency_contacts
        # Populate the working profile the check-in flow reads.
        st.session_state.user_data['name'] = name.strip()
        st.session_state.user_data['procedure'] = procedure
        st.session_state.user_data['day'] = recovery_day
        st.session_state.is_returning_user = True
        save_progress(pd)
        st.session_state.step = 'welcome'
        st.rerun()




def show_physical_checkin():
    name = st.session_state.user_data.get('name', 'there')
    day = st.session_state.user_data.get('day', 1)

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("pc_title")}</h3>
        <p style="color: #3D4D3D;">{t("pc_subtitle", day=day, name=name)}</p>
    </div>
    """, unsafe_allow_html=True)

    # Symptom checker disclaimer
    st.markdown(f"""
    <div style="background: #FFF8F0; border: 1px solid #E8B4BC; border-radius: 10px; padding: 0.75rem 1rem; margin: 0.5rem 0 1rem 0;">
        <p style="color: #5A2D3A; font-size: 0.85rem; margin: 0;">
            ⚠️ {t("pc_not_diagnosis")}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Pain level with visual scale and dynamic colors
    st.markdown(f"#### {t('pc_pain_q')}")
    pain_level = st.slider(t("pc_pain_label"), 1, 10, 5,
                           help=t("pc_pain_help"),
                           label_visibility="collapsed",
                           key="slider_pain_level")

    # Dynamic color based on pain level
    if pain_level <= 3:
        pain_color = "#2D7A2D"  # Green - doing great
        pain_bg = "#E8F5E8"
        pain_border = "#4CAF50"
    elif pain_level <= 6:
        pain_color = "#996B00"  # Orange/Yellow - moderate
        pain_bg = "#FFF8E1"
        pain_border = "#FFC107"
    else:
        pain_color = "#C62828"  # Red - high pain
        pain_bg = "#FFEBEE"
        pain_border = "#EF5350"

    pain_descriptions = {
        1: t("pd_1"), 2: t("pd_2"), 3: t("pd_3"), 4: t("pd_4"),
        5: t("pd_5"), 6: t("pd_6"), 7: t("pd_7"),
        8: t("pd_8"), 9: t("pd_9"), 10: t("pd_10")
    }

    # Pain level display with dynamic color
    st.markdown(f"""
    <div style="background: {pain_bg}; border-left: 4px solid {pain_border};
                border-radius: 12px; padding: 1rem; margin: 0.5rem 0; text-align: center;">
        <p style="margin: 0; color: {pain_color}; font-size: 1.2rem; font-weight: 600;">
            {pain_descriptions.get(pain_level, '')}
        </p>
        <p style="margin: 0.5rem 0 0 0; color: {pain_color}; font-size: 0.85rem;">
            {t('pc_pain_low') if pain_level <= 3 else t('pc_pain_mid') if pain_level <= 6 else t('pc_pain_high')}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Symptoms in a clean layout. Option VALUES stay English (downstream logic
    # compares lowercased English); only the shown labels are localized.
    st.markdown(f"#### {t('pc_symptoms_h')}")

    _sev = lambda v: t(f"sev_{v.lower()}")
    _bleed = lambda v: t(f"bleed_{v.lower()}")

    col1, col2 = st.columns(2)

    with col1:
        swelling = st.selectbox(t("pc_swelling"), ["None", "Mild", "Moderate", "Severe"], index=2, format_func=_sev, key="select_swelling")
        bleeding = st.selectbox(t("pc_bleeding"), ["None", "Spotting", "Light", "Heavy"], format_func=_bleed, key="select_bleeding")

    with col2:
        bruising = st.selectbox(t("pc_bruising"), ["None", "Mild", "Moderate", "Severe"], index=1, format_func=_sev, key="select_bruising")

    col_check1, col_check2 = st.columns(2)
    with col_check1:
        has_fever = st.checkbox(t("pc_fever"), key="check_fever")
    with col_check2:
        numbness = st.checkbox(t("pc_numbness"), key="check_numbness")

    if has_fever:
        temperature = st.text_input(t("pc_temp"), placeholder="e.g., 100.5°F", key="input_temperature")
    else:
        temperature = None

    st.markdown("---")

    other_concerns = st.text_area(t("pc_other"),
                                   placeholder=t("pc_other_ph"),
                                   height=80, key="input_concerns")

    # Store symptoms
    st.session_state.user_data['symptoms'] = {
        'pain_level': pain_level,
        'swelling': swelling.lower(),
        'bruising': bruising.lower(),
        'bleeding': bleeding.lower(),
        'fever': has_fever,
        'temperature': temperature,
        'numbness': numbness,
        'other': other_concerns if other_concerns else None
    }

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(t("pc_see_assessment"), key="btn_see_assessment", type="primary", use_container_width=True):
            st.session_state.step = 'symptom_results'
            st.rerun()


def show_symptom_results():
    procedure_key = st.session_state.user_data.get('procedure', 'other')
    day = st.session_state.user_data.get('day', 1)
    symptoms = st.session_state.user_data.get('symptoms', {})
    pain_level = symptoms.get('pain_level', 5)

    if procedure_key in PROCEDURES:
        procedure = PROCEDURES[procedure_key]

        st.markdown(f"""
        <div class="wellness-card">
            <h3>{procedure.get('emoji', '✨')} Your Day {day} Assessment</h3>
            <p style="color: #3D4D3D;">{procedure['name']} Recovery</p>
        </div>
        """, unsafe_allow_html=True)

        # Find closest day
        available_days = sorted(procedure['normal_symptoms'].keys())
        closest_day = min(available_days, key=lambda x: abs(x - day))
        expected = procedure['normal_symptoms'][closest_day]

        # Expected symptoms
        st.markdown("#### What's Typical Right Now")

        for symptom, expected_level in expected.items():
            st.markdown(f"""
            <div style="background: #F5F0E8; padding: 0.75rem 1rem; border-radius: 10px; margin: 0.5rem 0;">
                <strong style="color: #3D6B3D;">{symptom.title()}</strong>
                <span style="color: #3D4D3D; float: right;">{expected_level}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="citation-box">
            📚 Symptom data from <a href="https://www.plasticsurgery.org" target="_blank">ASPS</a>,
            <a href="https://www.realself.com" target="_blank">RealSelf</a>, and
            <a href="https://www.webmd.com" target="_blank">WebMD</a>
        </div>
        """, unsafe_allow_html=True)

        # Peak swelling notice
        if day == procedure.get('peak_swelling_day'):
            st.markdown(f"""
            <div class="warning-box">
                <p>📍 <strong>Today is typically peak swelling day!</strong></p>
                <p style="margin-top: 0.5rem;">What you see right now is NOT your final result. This is completely normal and will improve significantly over the coming days.</p>
            </div>
            """, unsafe_allow_html=True)

        # Timeline metrics - custom cards for better text display
        st.markdown("#### Your Recovery Timeline")
        st.markdown(f"""
        <div style="display: flex; gap: 1rem; margin: 1rem 0; flex-wrap: wrap;">
            <div style="flex: 1; min-width: 120px; background: #FFFFFF; border-radius: 12px; padding: 1rem; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                <p style="color: #5A7A5A; font-size: 0.85rem; margin: 0 0 0.5rem 0; font-weight: 500;">Peak Swelling</p>
                <p style="color: #2D3A2D; font-size: 1.1rem; margin: 0; font-weight: 600;">Day {procedure['peak_swelling_day']}</p>
            </div>
            <div style="flex: 1; min-width: 120px; background: #FFFFFF; border-radius: 12px; padding: 1rem; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                <p style="color: #5A7A5A; font-size: 0.85rem; margin: 0 0 0.5rem 0; font-weight: 500;">Swelling Duration</p>
                <p style="color: #2D3A2D; font-size: 1.1rem; margin: 0; font-weight: 600;">{procedure['swelling_duration'].split(',')[0]}</p>
            </div>
            <div style="flex: 1; min-width: 120px; background: #FFFFFF; border-radius: 12px; padding: 1rem; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                <p style="color: #5A7A5A; font-size: 0.85rem; margin: 0 0 0.5rem 0; font-weight: 500;">Final Results</p>
                <p style="color: #2D3A2D; font-size: 1.1rem; margin: 0; font-weight: 600;">{procedure['final_results']}</p>
            </div>
        </div>
        <div class="citation-box">
            📚 Timeline data from <a href="https://www.plasticsurgery.org" target="_blank">ASPS</a>,
            <a href="https://www.clevelandclinic.org" target="_blank">Cleveland Clinic</a>, and
            <a href="https://www.realself.com" target="_blank">RealSelf</a>
        </div>
        """, unsafe_allow_html=True)

    # Pain assessment
    st.markdown("#### Pain Assessment")

    if day <= 3 and pain_level <= 6:
        st.markdown("""
        <div class="success-box">
            <p>✅ Your pain level is manageable for this stage. Keep up with your medication schedule!</p>
        </div>
        """, unsafe_allow_html=True)
    elif day <= 3 and pain_level >= 7:
        st.markdown("""
        <div class="warning-box">
            <p>⚠️ Your pain is on the higher end, but this can be normal in the first few days. Make sure you're staying on top of your pain medication schedule.</p>
        </div>
        """, unsafe_allow_html=True)
    elif day > 3 and pain_level >= 7:
        st.markdown("""
        <div class="danger-box">
            <p>🔔 Your pain seems higher than typical for this stage. If it's not improving or getting worse, please contact your surgeon's office.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="success-box">
            <p>🌟 Low pain level - you're doing wonderfully!</p>
        </div>
        """, unsafe_allow_html=True)

    # Warning signs check
    concerns = []
    if symptoms.get('bleeding', '').lower() == 'heavy':
        concerns.append("Heavy bleeding requires attention")
    if symptoms.get('fever') and symptoms.get('temperature'):
        try:
            temp = float(symptoms['temperature'].replace('F', '').replace('f', '').replace('°', '').strip())
            if temp >= 101:
                concerns.append(f"Fever of {temp}°F needs medical evaluation")
        except:
            pass

    if concerns:
        st.markdown("""
        <div class="danger-box">
            <p>🚨 <strong>Please contact your surgeon's office about:</strong></p>
        </div>
        """, unsafe_allow_html=True)
        for concern in concerns:
            st.error(f"• {concern}")

    # Warning signs to watch - using markdown box instead of expander
    if procedure_key in PROCEDURES:
        warning_signs = PROCEDURES[procedure_key].get('warning_signs', [])
        if warning_signs:
            st.markdown("""
            <div class="warning-box">
                <h4 style="margin: 0 0 0.75rem 0; color: #5C4813;">⚠️ Warning Signs to Watch For</h4>
                <p style="margin: 0 0 0.5rem 0; color: #5C4813;"><strong>🚨 Monitor for these symptoms:</strong></p>
            </div>
            """, unsafe_allow_html=True)
            for sign in warning_signs:
                st.markdown(f"<p style='color: #5C4813; margin: 0.25rem 0; padding-left: 1rem;'>⚠️ {sign}</p>", unsafe_allow_html=True)
            st.markdown("""
            <div class="citation-box">
                📚 Warning signs from <a href="https://www.plasticsurgery.org" target="_blank">ASPS</a> and
                <a href="https://www.mayoclinic.org" target="_blank">Mayo Clinic</a>
            </div>
            """, unsafe_allow_html=True)

    # Consult doctor reminder
    st.markdown("""
    <div class="consult-doctor-reminder">
        👩‍⚕️ <strong>Remember:</strong> Always consult your surgeon if you have concerns about your symptoms.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("📚 Medical Sources", key="btn_sources_symptom", use_container_width=True):
            st.session_state.step = 'references'
            st.rerun()
    with col2:
        if st.button("Continue to Emotional Check-In", key="btn_emotional", type="primary", use_container_width=True):
            st.session_state.step = 'emotional_checkin'
            st.rerun()


def show_emotional_checkin():
    name = st.session_state.user_data.get('name', 'there')
    procedure_key = st.session_state.user_data.get('procedure', 'other')
    day = st.session_state.user_data.get('day', 1)

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("em_title")}</h3>
        <p style="color: #3D4D3D;">{t("em_subtitle", name=name)}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Mood selection with emojis - use 3 columns on first row, 2 on second for better width
    st.markdown("""
    <style>
    .mood-btn button {
        white-space: nowrap !important;
        min-width: 100px !important;
        font-size: 0.85rem !important;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    col4, col5 = st.columns(2)

    # (emoji, stable id, column). id stays English — downstream logic keys off it.
    moods = [
        ("😊", "great", col1),
        ("🙂", "good", col2),
        ("😐", "okay", col3),
        ("😔", "down", col4),
        ("😢", "struggling", col5),
    ]

    selected_mood = st.session_state.user_data.get('emotional_state', None)

    for emoji, mid, col in moods:
        with col:
            btn_style = "primary" if selected_mood == mid else "secondary"
            if st.button(f"{emoji}\n{t('em_' + mid)}", key=f"emood_{mid}", use_container_width=True):
                selected_mood = mid
                st.session_state.user_data['emotional_state'] = selected_mood
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Response based on mood
    if selected_mood:
        if selected_mood in ['down', 'struggling']:
            st.markdown(f"""
            <div class="wellness-card" style="background: linear-gradient(135deg, #FDF2F4 0%, #FFFFFF 100%);">
                <div class="emoji-large">💗</div>
                <h3 style="text-align: center;">{t("em_hear_you")}</h3>
                <p style="text-align: center; color: #3D4D3D; line-height: 1.8;">
                    {t("em_hear_you_body")}
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="info-box">
                <p><strong>{t("em_why_h")}</strong></p>
                <p style="margin-top: 0.5rem; line-height: 1.8;">
                    {t("em_why_1")}<br>
                    {t("em_why_2")}<br>
                    {t("em_why_3")}<br>
                    {t("em_why_4")}<br>
                    {t("em_why_5")}
                </p>
            </div>
            """, unsafe_allow_html=True)

            if procedure_key in PROCEDURES:
                procedure = PROCEDURES[procedure_key]
                st.markdown(f"""
                <div class="tip-card">
                    <h4>{t("em_remember_h")}</h4>
                    <p>{t("em_remember_body", name=procedure['name'], results=procedure['final_results'])}</p>
                </div>
                """, unsafe_allow_html=True)

        elif selected_mood == 'okay':
            st.markdown(f"""
            <div class="success-box">
                <p>💚 <strong>{t("em_okay_h")}</strong></p>
                <p style="margin-top: 0.5rem;">{t("em_okay_body")}</p>
            </div>
            """, unsafe_allow_html=True)

            if day <= 5:
                st.markdown(f"""
                <div class="info-box">
                    <p>{t("em_firstweek")}</p>
                </div>
                """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div class="success-box">
                <p>🌟 <strong>{t("em_positive_h")}</strong></p>
                <p style="margin-top: 0.5rem;">{t("em_positive_body")}</p>
            </div>
            """, unsafe_allow_html=True)

        # Universal reminders - rotate randomly (localized list)
        import random
        all_reminders = loc_list(EM_REMINDERS)
        # Show 4 random reminders each time
        selected_reminders = random.sample(all_reminders, 4)

        st.markdown(f"#### {t('em_gentle_h')}")
        for reminder in selected_reminders:
            st.write(reminder)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(t("em_continue_tips"), key="btn_daily_tips", type="primary", use_container_width=True):
                st.session_state.step = 'daily_tip'
                st.rerun()


def play_celebration(style=None):
    """Play the patient's chosen celebration animation. Works for first completion and replay."""
    style = style or st.session_state.get('celebration_style', '🎈 Balloons')
    if "Balloons" in style:
        st.balloons()
        return
    if "Snow" in style:
        st.snow()
        return
    emoji_map = {"Bubbles": "🫧", "Hearts": "❤️", "Confetti": "🎊", "Sparkles": "✨", "Butterflies": "🦋"}
    emoji = next((v for k, v in emoji_map.items() if k in style), "🎉")
    # Many particles with varied positions/delays/durations for a full-screen effect.
    particles = ""
    for i in range(28):
        left = (i * 37) % 100
        delay = (i % 7) * 0.25
        dur = 3.5 + (i % 5) * 0.4
        size = 1.6 + (i % 4) * 0.4
        particles += (f'<div class="celebration-particle" style="left:{left}%;'
                      f'animation-delay:{delay:.2f}s;animation-duration:{dur:.1f}s;'
                      f'font-size:{size:.1f}rem;">{emoji}</div>')
    st.markdown(f"""
    <style>
    @keyframes rb-fall {{
        0%   {{ transform: translateY(-15vh) rotate(0deg); opacity: 1; }}
        10%  {{ opacity: 1; }}
        92%  {{ opacity: 1; }}
        100% {{ transform: translateY(115vh) rotate(360deg); opacity: 0; }}
    }}
    .celebration-particle {{
        position: fixed; top: 0; z-index: 99999; pointer-events: none;
        animation-name: rb-fall; animation-timing-function: linear; animation-fill-mode: forwards;
    }}
    </style>
    {particles}
    """, unsafe_allow_html=True)


def show_daily_tip():
    procedure_key = st.session_state.user_data.get('procedure', 'other')
    day = st.session_state.user_data.get('day', 1)
    name = st.session_state.user_data.get('name', 'there')
    symptoms = st.session_state.user_data.get('symptoms', {})
    emotional_state = st.session_state.user_data.get('emotional_state', 'okay')

    # Get tip
    tip = None
    if procedure_key in PROCEDURES:
        procedure = PROCEDURES[procedure_key]
        tips = procedure.get('tips', {})

        if day in tips:
            tip = tips[day]
        else:
            available_days = sorted(tips.keys())
            closest = min(available_days, key=lambda x: abs(x - day))
            if abs(closest - day) <= 2:
                tip = tips[closest]

    if not tip:
        if day in DEFAULT_TIPS:
            tip = DEFAULT_TIPS[day]
        else:
            tip = t("dw_generic_tip")

    st.markdown(f"""
    <div class="wellness-card">
        <h3>{t("dw_title")}</h3>
        <p style="color: #3D4D3D;">{t("dw_subtitle", day=day)}</p>
    </div>
    """, unsafe_allow_html=True)

    # Main tip
    st.markdown(f"""
    <div class="tip-card">
        <h4>{t("dw_todays_tip")}</h4>
        <p>{tip}</p>
    </div>
    """, unsafe_allow_html=True)
    st.caption(t("general_guidance_note"))

    # Recovery essentials
    st.markdown(f"#### {t('dw_essentials')}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div style="background: #E8F0E8; padding: 1rem; border-radius: 12px; height: 100%;">
            <p style="margin: 0; color: #2D4A2D;"><strong>💧 Hydration</strong></p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #2D4A2D;">Water, herbal tea, clear broths</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background: #FDF2F4; padding: 1rem; border-radius: 12px; margin-top: 0.75rem;">
            <p style="margin: 0; color: #5A2D3A;"><strong>😴 Rest</strong></p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #5A2D3A;">Healing is hard work!</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="background: #F5F0E8; padding: 1rem; border-radius: 12px; height: 100%;">
            <p style="margin: 0; color: #4A3A2D;"><strong>🥩 Protein</strong></p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #4A3A2D;">Helps your body heal</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background: #E8F0E8; padding: 1rem; border-radius: 12px; margin-top: 0.75rem;">
            <p style="margin: 0; color: #2D4A2D;"><strong>🚶 Movement</strong></p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #2D4A2D;">Gentle walks prevent clots</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="citation-box">
        📚 Recovery guidance from <a href="https://www.mayoclinic.org" target="_blank">Mayo Clinic</a>,
        <a href="https://www.clevelandclinic.org" target="_blank">Cleveland Clinic</a>, and
        <a href="https://www.webmd.com" target="_blank">WebMD</a>
    </div>
    <div class="consult-doctor-reminder">
        👩‍⚕️ <strong>Tip:</strong> These are general guidelines. Your surgeon's specific instructions take priority.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== COUNTDOWN TIMERS =====
    st.markdown("#### ⏱️ Recovery Milestones")

    milestones = PROCEDURE_MILESTONES.get(procedure_key, PROCEDURE_MILESTONES["default"])

    # Find upcoming milestones
    upcoming = [m for m in milestones if m["days"] > day]
    completed = [m for m in milestones if m["days"] <= day]

    if completed:
        st.markdown(f"""
        <div class="success-box">
            <p><strong>✅ Completed:</strong> {', '.join([f"{m['icon']} {m['milestone']}" for m in completed])}</p>
        </div>
        """, unsafe_allow_html=True)

    if upcoming:
        cols = st.columns(min(len(upcoming), 3))
        for i, m in enumerate(upcoming[:3]):
            with cols[i]:
                days_until = m["days"] - day
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #FDF2F4 0%, #FFFFFF 100%);
                            padding: 1rem; border-radius: 12px; text-align: center;">
                    <div style="font-size: 2rem;">{m['icon']}</div>
                    <p style="margin: 0.5rem 0 0 0; font-weight: 600; color: #2D3A2D;">{m['milestone']}</p>
                    <p style="margin: 0.25rem 0 0 0; color: #5A2D3A; font-size: 1.2rem; font-weight: 700;">
                        {days_until} {'day' if days_until == 1 else 'days'}
                    </p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== RECOVERY CHECKLIST =====
    st.markdown("#### Daily Recovery Checklist")

    today_key = datetime.now().strftime("%Y-%m-%d")
    if today_key not in st.session_state.checklist:
        st.session_state.checklist[today_key] = {}

    # Group by time of day - using tabs instead of expanders to avoid key display bug
    morning_tab, afternoon_tab, evening_tab = st.tabs(["🌅 Morning", "☀️ Afternoon", "🌙 Evening"])

    for time_period, tab in [("morning", morning_tab), ("afternoon", afternoon_tab), ("evening", evening_tab)]:
        tasks = [t for t in DAILY_CHECKLIST if t["time"] == time_period]

        with tab:
            for idx, task in enumerate(tasks):
                task_key = f"checklist_{time_period}_{idx}_{hash(task['task']) % 10000}"
                prev = st.session_state.checklist[today_key].get(task['task'], False)
                checked = st.checkbox(
                    f"{task['icon']} {task['task']}",
                    value=prev,
                    key=task_key
                )
                if checked != prev:
                    st.session_state.checklist[today_key][task['task']] = checked
                    # Persist so the checklist survives a refresh.
                    st.session_state.progress_data['checklist'] = st.session_state.checklist
                    save_progress(st.session_state.progress_data)

    # Show completion percentage
    total_tasks = len(DAILY_CHECKLIST)
    completed_tasks = sum(1 for t in DAILY_CHECKLIST if st.session_state.checklist[today_key].get(t['task'], False))
    completion_pct = int((completed_tasks / total_tasks) * 100)

    # Replay the celebration on demand (so patients can enjoy it again).
    if st.session_state.get('replay_celebration'):
        st.session_state.replay_celebration = False
        play_celebration()

    if completion_pct == 100:
        # Show celebration once when 100% is first reached this session.
        if not st.session_state.celebration_shown:
            st.session_state.celebration_shown = True
            play_celebration()

        st.markdown("""
        <div class="success-box">
            <p>🎉 <strong>Amazing!</strong> You completed all your recovery tasks today!</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🎉 Replay celebration", key="replay_celebration_btn", use_container_width=True):
            st.session_state.replay_celebration = True
            st.rerun()
    else:
        # Reset celebration flag when not at 100% (allows celebration again tomorrow)
        st.session_state.celebration_shown = False
        st.progress(completion_pct / 100)
        st.markdown(f"<p style='text-align: center; color: #3D4D3D;'>{completed_tasks}/{total_tasks} tasks completed ({completion_pct}%)</p>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== SURGEON MESSAGE TEMPLATES =====
    st.markdown("#### Message Your Surgeon")

    show_surgeon_template = st.checkbox("📝 Click to generate a message template", key="show_surgeon_template")
    if show_surgeon_template:
        template_type = st.selectbox(
            "What do you need to communicate?",
            ["General Post-Op Update", "Concerning Symptoms", "Medication Question", "Schedule Follow-up"],
            key="select_template_type"
        )

        template_keys = {
            "General Post-Op Update": "general_update",
            "Concerning Symptoms": "concerning_symptoms",
            "Medication Question": "medication_question",
            "Schedule Follow-up": "schedule_followup"
        }

        template_key = template_keys[template_type]
        template_data = SURGEON_TEMPLATES[template_key]

        # Pre-fill template with user data
        procedure_name = PROCEDURES.get(procedure_key, {}).get('name', 'my procedure')
        pain_level = symptoms.get('pain_level', 5)
        swelling = symptoms.get('swelling', 'unknown')
        bruising = symptoms.get('bruising', 'unknown')

        filled_template = template_data["template"]
        filled_template = filled_template.replace("[NAME]", name if name else "[Your Name]")
        filled_template = filled_template.replace("[DAY]", str(day))
        filled_template = filled_template.replace("[PROCEDURE]", procedure_name)
        filled_template = filled_template.replace("[PAIN]", str(pain_level))
        filled_template = filled_template.replace("[SWELLING]", swelling.title())
        filled_template = filled_template.replace("[BRUISING]", bruising.title())

        # Use template_key in the widget key so it updates when selection changes
        st.text_area(
            "Copy and customize this message:",
            value=filled_template,
            height=300,
            key=f"surgeon_template_{template_key}"
        )

        st.markdown("""
        <p style="font-size: 0.85rem; color: #5C6B5C;">
            💡 <em>Tip: Copy this template and customize the bracketed sections before sending.</em>
        </p>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== SMART NOTIFICATIONS / CALENDAR EXPORT =====
    st.markdown("#### Medication Reminder Schedule")

    show_calendar = st.checkbox("📅 Click to create reminder schedule", key="show_calendar")
    if show_calendar:
        st.markdown("""
        <p style="color: #3D4D3D;">Enter your medication schedule to generate calendar reminders:</p>
        """, unsafe_allow_html=True)

        med_name = st.text_input("Medication name", placeholder="e.g., Pain medication", key="input_med_name")
        med_times = st.multiselect(
            "Reminder times",
            ["6:00 AM", "8:00 AM", "10:00 AM", "12:00 PM", "2:00 PM", "4:00 PM", "6:00 PM", "8:00 PM", "10:00 PM"],
            default=["8:00 AM", "2:00 PM", "8:00 PM"],
            key="multiselect_med_times"
        )
        med_days = st.slider("How many days of reminders?", 1, 14, 7, key="slider_med_days")

        if st.button("Generate Calendar File", key="btn_gen_calendar"):
            # Generate ICS content
            from datetime import timedelta
            ics_content = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//My Recovery Buddy//Medication Reminders//EN
"""
            base_date = datetime.now()

            for d in range(med_days):
                event_date = base_date + timedelta(days=d)
                for time_str in med_times:
                    hour = int(time_str.split(":")[0])
                    if "PM" in time_str and hour != 12:
                        hour += 12
                    elif "AM" in time_str and hour == 12:
                        hour = 0

                    event_datetime = event_date.replace(hour=hour, minute=0, second=0)
                    dtstart = event_datetime.strftime("%Y%m%dT%H%M%S")
                    dtend = (event_datetime + timedelta(minutes=15)).strftime("%Y%m%dT%H%M%S")

                    ics_content += f"""BEGIN:VEVENT
DTSTART:{dtstart}
DTEND:{dtend}
SUMMARY:💊 {med_name if med_name else 'Take Medication'}
DESCRIPTION:My Recovery Buddy Reminder - Day {d+1} of recovery
BEGIN:VALARM
TRIGGER:-PT5M
ACTION:DISPLAY
DESCRIPTION:Time to take your medication!
END:VALARM
END:VEVENT
"""
            ics_content += "END:VCALENDAR"

            st.download_button(
                label="📥 Download Calendar File",
                data=ics_content,
                file_name="medication_reminders.ics",
                mime="text/calendar"
            )

            st.success("Calendar file ready! Import into your phone's calendar app.")

    # Save progress
    today = datetime.now().strftime("%Y-%m-%d")
    today_entry = {
        'day': day,
        'pain_level': symptoms.get('pain_level', 5),
        'swelling': symptoms.get('swelling', 'unknown'),
        'emotional_state': emotional_state,
        'date': today
    }

    if name not in st.session_state.progress_data:
        st.session_state.progress_data[name] = {'procedure': procedure_key, 'entries': []}

    # Record one entry per day: update today's if it already exists, else add it.
    # (This block re-runs on every interaction, so a plain append would duplicate.)
    _entries = st.session_state.progress_data[name].setdefault('entries', [])
    _existing_today = next((e for e in _entries if e.get('date') == today), None)
    if _existing_today:
        _existing_today.update(today_entry)
    else:
        _entries.append(today_entry)
    save_progress(st.session_state.progress_data)

    # Progress summary
    entries = st.session_state.progress_data[name].get('entries', [])
    if len(entries) > 1:
        st.markdown("#### Your Progress")
        prev = entries[-2] if len(entries) > 1 else None
        if prev:
            prev_pain = prev.get('pain_level', 5)
            curr_pain = symptoms.get('pain_level', 5)

            if curr_pain < prev_pain:
                st.markdown(f"""
                <div class="success-box">
                    <p>📈 Your pain improved from {prev_pain} to {curr_pain}. That's progress!</p>
                </div>
                """, unsafe_allow_html=True)
            elif curr_pain > prev_pain:
                st.markdown(f"""
                <div class="warning-box">
                    <p>Pain increased from {prev_pain} to {curr_pain}. Keep monitoring and contact your doctor if it continues to rise.</p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Complete Check-In", key="btn_complete", type="primary", use_container_width=True):
            st.session_state.step = 'complete'
            st.rerun()


def show_complete():
    import random

    name = st.session_state.user_data.get('name', 'there')
    day = st.session_state.user_data.get('day', 1)

    st.markdown(f"""
    <div class="wellness-card" style="text-align: center; background: linear-gradient(135deg, #FFFFFF 0%, #E8F0E8 100%);">
        <div class="emoji-large">🌸</div>
        <h2 style="margin-bottom: 0.5rem;">{t("cp_title", name=name)}</h2>
        <p style="color: #3D4D3D; font-size: 1.1rem;">{t("cp_subtitle", day=day)}</p>
    </div>
    """, unsafe_allow_html=True)

    # Affirmation
    affirmation = random.choice(loc_list(AFFIRMATIONS))
    st.markdown(f"""
    <div class="affirmation">{affirmation}</div>
    """, unsafe_allow_html=True)

    # Reminders
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"""
        <div class="tip-card">
            <h4 style="text-align: center;">{t("cp_remember_h")}</h4>
            <p style="text-align: center; line-height: 1.8;">
                {t("cp_remember_1")}<br>
                {t("cp_remember_2")}<br>
                {t("cp_remember_3")}<br>
                {t("cp_remember_4")}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="tip-card">
            <h4 style="text-align: center;">{t("cp_next_h")}</h4>
            <p style="text-align: center; line-height: 1.8;">
                {t("cp_next_body")}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== JOURNALING PROMPTS =====
    st.markdown(f"#### {t('cp_journal_h')}")

    show_journal = st.checkbox(t("cp_journal_toggle"), key="show_journal")
    if show_journal:
        # Get random prompt - changes each time journal is opened
        import random
        import hashlib
        # Use a combination of date and session to get different prompt each session
        from datetime import datetime
        seed_str = f"{datetime.now().strftime('%Y%m%d%H')}{id(st.session_state)}"
        random.seed(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % (10**9))
        today_prompt = random.choice(JOURNALING_PROMPTS)

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #FDF2F4 0%, #FFFFFF 100%);
                    padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
            <p style="color: #5A2D3A; font-weight: 600; margin: 0;">💭 Today's Prompt:</p>
            <p style="color: #2D3A2D; font-size: 1.1rem; font-style: italic; margin: 0.5rem 0 0 0;">
                "{today_prompt['prompt']}"
            </p>
            <p style="color: #555555; font-size: 0.75rem; margin-top: 0.5rem;">
                <em>Prompts rotate randomly • {len(JOURNALING_PROMPTS)} prompts available</em>
            </p>
        </div>
        """, unsafe_allow_html=True)

        journal_key = f"journal_{name}_{day}"
        journal_entry = st.text_area(
            "Your thoughts:",
            value=st.session_state.journal_entries.get(journal_key, ""),
            height=150,
            placeholder="Write freely - this is your private space to process your recovery journey...",
            key=f"journal_input_{day}"
        )

        if st.button("Save Journal Entry", key="btn_save_journal"):
            st.session_state.journal_entries[journal_key] = journal_entry
            # Persist to the device so journals survive a refresh.
            st.session_state.progress_data['journal_entries'] = st.session_state.journal_entries
            save_progress(st.session_state.progress_data)
            st.success("Journal entry saved! 💚")

        # Show previous entries
        if len(st.session_state.journal_entries) > 0:
            st.markdown("---")
            st.markdown("**Previous Entries:**")
            for key, entry in sorted(st.session_state.journal_entries.items(), reverse=True)[:3]:
                if entry and entry.strip():
                    parts = key.split("_")
                    entry_day = parts[-1] if len(parts) >= 3 else "?"
                    st.markdown(f"""
                    <div style="background: #F5F0E8; padding: 0.75rem; border-radius: 8px; margin: 0.5rem 0;">
                        <p style="color: #5C6B5C; font-size: 0.8rem; margin: 0;">Day {entry_day}</p>
                        <p style="color: #2D3A2D; margin: 0.25rem 0 0 0; font-size: 0.9rem;">{entry[:200]}{'...' if len(entry) > 200 else ''}</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== PHOTO PROGRESS TRACKER =====
    st.markdown(f"#### {t('cp_photos_h')}")

    show_photos = st.checkbox(t("cp_photos_toggle"), key="show_photos")
    if show_photos:
        import base64

        st.markdown("""
        <div class="info-box">
            <p>📱 <strong>Privacy Note:</strong> Photos are saved only on your device (compressed),
            never uploaded to any server. This is your private healing record.</p>
        </div>
        """, unsafe_allow_html=True)

        photos = load_photos()
        day_key = str(day)

        uploaded_file = st.file_uploader(
            f"Upload Day {day} photo",
            type=['png', 'jpg', 'jpeg'],
            help="Take a photo of your surgical area to track healing progress",
            key="file_uploader_photo"
        )

        if uploaded_file is not None:
            thumb = compress_photo(uploaded_file)
            if thumb:
                photos[day_key] = {"data": thumb, "date": datetime.now().strftime('%Y-%m-%d')}
                # Respect the device storage budget: keep the most recent days only.
                if len(photos) > MAX_PHOTOS:
                    for old in sorted(photos, key=lambda k: int(k))[:-MAX_PHOTOS]:
                        photos.pop(old, None)
                    st.warning(f"Keeping your most recent {MAX_PHOTOS} photos to stay within device storage.")
                save_photos(photos)
                st.image(base64.b64decode(thumb), caption=f"Day {day} - {datetime.now().strftime('%B %d, %Y')}", use_container_width=True)
                st.success(f"Photo saved for Day {day}! 📸")
            else:
                st.error("Sorry, that image couldn't be processed. Try a JPG or PNG.")
        elif day_key in photos:
            st.image(base64.b64decode(photos[day_key]["data"]), caption=f"Day {day} (saved)", use_container_width=True)
            if st.button("🗑️ Remove this day's photo", key="del_photo_today"):
                photos.pop(day_key, None)
                save_photos(photos)
                st.rerun()

        # Show comparison if multiple photos exist
        if len(photos) > 1:
            st.markdown("---")
            st.markdown("**Compare Progress:**")

            photo_days = sorted(int(k) for k in photos.keys())
            col1, col2 = st.columns(2)
            with col1:
                day1 = st.selectbox("Compare Day:", photo_days[:-1], key="compare_day1")
            with col2:
                day2 = st.selectbox("With Day:", [d for d in photo_days if d > day1], key="compare_day2")

            if str(day1) in photos and str(day2) in photos:
                c1, c2 = st.columns(2)
                with c1:
                    st.image(base64.b64decode(photos[str(day1)]["data"]), caption=f"Day {day1}")
                with c2:
                    st.image(base64.b64decode(photos[str(day2)]["data"]), caption=f"Day {day2}")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Start New Check-In", key="btn_new_checkin", type="primary", use_container_width=True):
            st.session_state.step = 'welcome'
            st.session_state.user_data = {}
            st.rerun()

    # ===== FOOTER WITH COPYRIGHT, DISCLAIMER, LEGAL LINKS =====
    st.markdown(f"""
    <div class="app-footer">
        <p class="copyright-text">
            © 2026 My Recovery Buddy. All rights reserved.<br>
            For informational purposes only. Not a substitute for professional medical advice.
        </p>
        <p class="copyright-text">
            Created with 💚 by Ashmita Sharma
        </p>
        <p class="copyright-text">
            <a href="mailto:contact@recoverybuddy.app">Questions? Contact us</a>
        </p>
        <p class="version-text">v{APP_VERSION}</p>
    </div>
    """, unsafe_allow_html=True)

    # Medical review date
    st.markdown(f"""
    <p style="text-align: center; color: #555555; font-size: 0.75rem; margin-top: 0.5rem;">
        📚 Medical information last reviewed: {LAST_MEDICAL_REVIEW} • 🔒 Data stored locally
    </p>
    """, unsafe_allow_html=True)

    # Home and Progress live in the bottom nav; Terms/Privacy/References/About
    # live under the "More" tab — so no redundant footer button pile here.


def run_with_error_handling():
    """Wrapper to catch errors and show friendly messages"""
    try:
        main()
    except Exception as e:
        st.markdown("""
        <div class="friendly-error">
            <p style="font-size: 2rem;">😟</p>
            <p><strong>Oops! Something went wrong.</strong></p>
            <p>Please refresh the page to try again.</p>
            <p style="font-size: 0.8rem; margin-top: 1rem;">
                If this keeps happening, try clearing your browser cache<br>
                or contact us at feedback@recoverybuddy.app
            </p>
        </div>
        """, unsafe_allow_html=True)
        # Log the actual error for debugging (won't show to user)
        import logging
        logging.error(f"My Recovery Buddy Error: {str(e)}")


if __name__ == "__main__":
    run_with_error_handling()

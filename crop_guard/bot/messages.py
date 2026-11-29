"""Internationalized UI strings and localization catalogs for CropGuard."""

from typing import Any

MESSAGES: dict[str, dict[str, str]] = {
    "welcome": {
        "en": "🌱 <b>Welcome to CropGuard!</b>\n\nI help smallholder farmers diagnose crop diseases, pests, and nutrient deficiencies from photos, and provide safe, ICAR-recommended treatments.\n\nPlease select your preferred language below:",
        "hi": "🌱 <b>क्रॉपगार्ड (CropGuard) में आपका स्वागत है!</b>\n\nमैं तस्वीरों से फसलों के रोगों, कीटों और पोषक तत्वों की कमी की पहचान करने और सुरक्षित उपचार बताने में मदद करता हूँ।\n\nकृपया अपनी भाषा चुनें:",
        "kn": "🌱 <b>ಕ್ರಾಪ್‌ಗಾರ್ಡ್‌ಗೆ ಸುಸ್ವಾಗತ!</b>\n\nಬೆಳೆ ರೋಗಗಳು, ಕೀಟಗಳು ಮತ್ತು ಪೋಷಕಾಂಶಗಳ ಕೊರತೆಯನ್ನು ಫೋಟೋ ಮೂಲಕ ಗುರುತಿಸಿ ಸುರಕ್ಷಿತ ಪರಿಹಾರ ನೀಡಲು ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ.\n\nದಯವಿಟ್ಟು ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ:",
        "ta": "🌱 <b>கிராப்கார்டுக்கு வரவேற்கிறோம்!</b>\n\nபயிர்களில் ஏற்படும் நோய்கள், பூச்சிகள் மற்றும் ஊட்டச்சத்து குறைபாடுகளை புகைப்படங்கள் மூலம் கண்டறிந்து பாதுகாப்பான வழிகாட்டல்களை வழங்குகிறேன்.\n\nஉங்கள் மொழியைத் தேர்ந்தெடுக்கவும்:",
        "te": "🌱 <b>క్రాప్‌గార్డ్‌కు స్వాగతం!</b>\n\nపంట తెగుళ్ళు, పురుగులు మరియు పోషకాల లోపాలను ఫోటోల ద్వారా గుర్తించి సురక్షితమైన చికిత్సలను అందిస్తాను.\n\nదయచేసి మీ భాషను ఎంచుకోండి:",
    },
    "language_selected": {
        "en": "✅ Language set to <b>English</b>.\n\nPlease send a clear photo of your affected crop (leaf, stem, fruit, or root) along with a short message describing the crop name, how long the symptoms appeared, and what you notice.",
        "hi": "✅ भाषा <b>हिंदी</b> चुनी गई।\n\nकृपया अपनी प्रभावित फसल की एक स्पष्ट फोटो भेजें, साथ ही फसल का नाम, लक्षण कब से दिख रहे हैं और क्या समस्या है, यह भी लिखकर भेजें।",
        "kn": "✅ ಭಾಷೆಯನ್ನು <b>ಕನ್ನಡ</b> ಎಂದು ಹೊಂದಿಸಲಾಗಿದೆ.\n\nದಯವಿಟ್ಟು ಪೀಡಿತ ಬೆಳೆಯ ಸ್ಪಷ್ಟ ಫೋಟೋ ಮತ್ತು ಬೆಳೆಯ ಹೆಸರು, ರೋಗಲಕ್ಷಣಗಳ ವಿವರವನ್ನು ಕಳುಹಿಸಿ.",
        "ta": "✅ மொழி <b>தமிழ்</b> என அமைக்கப்பட்டது.\n\nதயவுசெய்து பாதிக்கப்பட்ட பயிரின் தெளிவான புகைப்படத்துடன், பயிர் பெயர் மற்றும் அறிகுறிகளை எழுதி அனுப்பவும்.",
        "te": "✅ భాష <b>తెలుగు</b>గా ఎంపిక చేయబడింది.\n\nదయచేసి బాధిత పంట స్పష్టమైన ఫోటోతో పాటు పంట పేరు, సమస్య ఎప్పటి నుండి ఉంది అనే వివరాలను పంపండి.",
    },
    "analyzing": {
        "en": "🔍 <i>Analyzing your crop photo... Please wait a moment.</i>",
        "hi": "🔍 <i>आपकी फसल की फोटो की जांच की जा रही है... कृपया प्रतीक्षा करें।</i>",
        "kn": "🔍 <i>ನಿಮ್ಮ ಬೆಳೆ ಫೋಟೋವನ್ನು ವಿಶ್ಲೇಷಿಸಲಾಗುತ್ತಿದೆ... ದಯವಿಟ್ಟು ನಿರೀಕ್ಷಿಸಿ.</i>",
        "ta": "🔍 <i>உங்கள் பயிர் புகைப்படம் பகுப்பாய்வு செய்யப்படுகிறது... தயவுசெய்து காத்திருக்கவும்.</i>",
        "te": "🔍 <i>మీ పంట ఫోటో విశ్లేషించబడుతోంది... దయచేసి వేచి ఉండండి.</i>",
    },
    "voice_not_supported": {
        "en": "🎤 I cannot process voice messages yet. Please type your message in text or send a photo of the affected crop leaf.",
        "hi": "🎤 मैं अभी वॉयस संदेशों को समझने में असमर्थ हूँ। कृपया लिखकर भेजें या फसल की स्पष्ट फोटो भेजें।",
        "kn": "🎤 ನನಗೆ ಧ್ವನಿ ಸಂದೇಶಗಳನ್ನು ಪ್ರಕ್ರಿಯೆಗೊಳಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಪಠ್ಯ ಸಂದೇಶ ಕಳುಹಿಸಿ ಅಥವಾ ಫೋಟೋ ಕಳುಹಿಸಿ.",
        "ta": "🎤 என்னால் குரல் பதிவுகளை செயலாக்க முடியாது. தயவுசெய்து தட்டச்சு செய்யவும் அல்லது பயிர் புகைப்படத்தை அனுப்பவும்.",
        "te": "🎤 నేను వాయిస్ మెసేజ్‌లను ఇంకా ప్రాసెస్ చేయలేను. దయచేసి టైప్ చేయండి లేదా పంట ఫోటో పంపండి.",
    },
    "rate_limit_exceeded": {
        "en": "⏳ <b>Rate Limit Reached</b>\nYou have reached the limit of 10 crop diagnoses per hour. Please try again later.",
        "hi": "⏳ <b>सीमा समाप्त</b>\nआप प्रति घंटे 10 निदान की सीमा तक पहुँच चुके हैं। कृपया कुछ समय बाद प्रयास करें।",
        "kn": "⏳ <b>ಮಿತಿ ತಲುಪಿದೆ</b>\nನೀವು ಗಂಟೆಗೆ 10 ರೋಗನಿರ್ಣಯಗಳ ಮಿತಿಯನ್ನು ತಲುಪಿದ್ದೀರಿ. ದಯವಿಟ್ಟು ನಂತರ ಪ್ರಯತ್ನಿಸಿ.",
        "ta": "⏳ <b>அளவு வரம்பு முடிந்தது</b>\nஒரு மணி நேரத்திற்கு 10 முறை மட்டுமே பயன்படுத்த முடியும். சிறிது நேரம் கழித்து முயற்சிக்கவும்.",
        "te": "⏳ <b>పరిమితి ముగిసింది</b>\nమీరు గంటకు 10 విశ్లేషణల పరిమితిని చేరుకున్నారు. దయచేసి కాసేపటి తర్వాత ప్రయత్నించండి.",
    },
    "disclaimer": {
        "en": "⚠️ <b>Disclaimer:</b> This is AI guidance. Please confirm with your local agriculture officer or Krishi Vigyan Kendra (KVK) before spraying, especially for severe cases.",
        "hi": "⚠️ <b>अस्वीकरण:</b> यह एआई (AI) आधारित सलाह है। किसी भी छिड़काव से पहले, विशेष रूप से गंभीर मामलों में, अपने स्थानीय कृषि अधिकारी या कृषि विज्ञान केंद्र (KVK) से अवश्य पुष्टि करें।",
        "kn": "⚠️ <b>ಹಕ್ಕುತ್ಯಾಗ:</b> ಇದು ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆಯ ಮಾರ್ಗದರ್ಶನವಾಗಿದೆ. ಯಾವುದೇ ಸಿಂಪಡಣೆಗೆ ಮುನ್ನ, ವಿಶೇಷವಾಗಿ ತೀವ್ರ ಸಂದರ್ಭಗಳಲ್ಲಿ, ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿ ಅಥವಾ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರದೊಂದಿಗೆ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        "ta": "⚠️ <b>பொறுப்புத்துறப்பு:</b> இது AI வழிகாட்டல் மட்டுமே. மருந்து தெளிப்பதற்கு முன், குறிப்பாக தீவிர பாதிப்புகளுக்கு, உள்ளூர் வேளாண்மை அலுவலர் அல்லது வேளாண் அறிவியல் மையத்தை (KVK) அணுகவும்.",
        "te": "⚠️ <b>నిరాకరణ:</b> ఇది AI మార్గదర్శకత్వం మాత్రమే. మందులు పిచికారీ చేయడానికి ముందు, ముఖ్యంగా తీవ్రమైన సందర్భాల్లో, మీ స్థానిక వ్యవసాయ అధికారి లేదా కృషి విజ్ఞాన కేంద్రాన్ని (KVK) సంప్రదించండి.",
    },
    "expert_escalation": {
        "en": "🚨 <b>Expert Escalation Recommended:</b> Because symptoms are severe or confidence is uncertain, please consult your Block Agriculture Officer or visit the nearest Krishi Vigyan Kendra immediately before spraying chemicals.",
        "hi": "🚨 <b>विशेषज्ञ सलाह अनुशंसित:</b> क्योंकि लक्षण गंभीर हैं या निदान अनिश्चित है, रासायनिक छिड़काव से पहले कृपया अपने नजदीकी कृषि विज्ञान केंद्र या कृषि अधिकारी से तुरंत संपर्क करें।",
        "kn": "🚨 <b>ತಜ್ಞರ ಸಲಹೆ ಅಗತ್ಯ:</b> ರೋಗಲಕ್ಷಣಗಳು ತೀವ್ರವಾಗಿರುವುದರಿಂದ, ರಾಸಾಯನಿಕ ಸಿಂಪಡಿಸುವ ಮೊದಲು ನಿಮ್ಮ ಹತ್ತಿರದ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "ta": "🚨 <b>நிபுணர் ஆலோசனை தேவை:</b> அறிகுறிகள் தீவிரமாக இருப்பதால், மருந்துகளை தெளிப்பதற்கு முன் உடனடியாக உங்கள் வேளாண் அறிவியல் மையம் அல்லது வேளாண் அதிகாரியை அணுகவும்.",
        "te": "🚨 <b>నిపుణుల సంప్రదింపు సిఫార్సు చేయబడింది:</b> లక్షణాలు తీవ్రంగా ఉన్నందున, రసాయనాలు పిచికారీ చేయడానికి ముందు మీ స్థానిక వ్యవసాయ అధికారి లేదా కృషి విజ్ఞాన కేంద్రాన్ని సంప్రదించండి.",
    },
    "low_confidence_intro": {
        "en": "🤔 <b>I'm not fully sure about this diagnosis.</b> Here is my best preliminary assessment, but please answer the questions below or send a closer, clearer photo:",
        "hi": "🤔 <b>मुझे इस निदान के बारे में पूरा यकीन नहीं है।</b> यहाँ मेरा प्रारंभिक अनुमान है, कृपया नीचे दिए गए प्रश्नों का उत्तर दें या अधिक स्पष्ट फोटो भेजें:",
        "kn": "🤔 <b>ನನಗೆ ಈ ರೋಗನಿರ್ಣಯದ ಬಗ್ಗೆ ಸಂಪೂರ್ಣ ಖಚಿತತೆಯಿಲ್ಲ.</b> ದಯವಿಟ್ಟು ಕೆಳಗಿನ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಿ ಅಥವಾ ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ಕಳುಹಿಸಿ:",
        "ta": "🤔 <b>இந்த நோயறிதல் குறித்து எனக்கு முழுமையான உறுதியில்லை.</b> தயவுசெய்து கீழே உள்ள கேள்விகளுக்கு பதிலளிக்கவும் அல்லது தெளிவான புகைப்படம் அனுப்பவும்:",
        "te": "🤔 <b>ఈ రోగనిర్ధారణపై నాకు పూర్తి ఖచ్చితత్వం లేదు.</b> దయచేసి క్రింది ప్రశ్నలకు సమాధానం ఇవ్వండి లేదా స్పష్టమైన ఫోటో పంపండి:",
    },
    "feedback_thanks": {
        "en": "🙏 Thank you for your feedback! It helps improve CropGuard for all farmers.",
        "hi": "🙏 आपकी प्रतिक्रिया के लिए धन्यवाद! इससे सभी किसान भाइयों के लिए सेवा में सुधार होता है।",
        "kn": "🙏 ನಿಮ್ಮ ಪ್ರತಿಕ್ರಿಯೆಗೆ ಧನ್ಯವಾದಗಳು! ಇದು ಸೇವೆಯನ್ನು ಸುಧಾರಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.",
        "ta": "🙏 உங்கள் கருத்துக்கு நன்றி! இது விவசாயிகளுக்கு சிறந்த சேவையை வழங்க உதவும்.",
        "te": "🙏 మీ అభిప్రాయానికి ధన్యవాದాలు! ఇది అందరి రైతులకు సేవను మెరుగుపరచడంలో సహాయపడుతుంది.",
    },
    "feedback_ask_label": {
        "en": "🌾 What do you think the issue actually is? Please type the correct disease or pest name:",
        "hi": "🌾 आपके विचार से वास्तव में क्या समस्या या रोग है? कृपया सही नाम लिखकर बताएं:",
        "kn": "🌾 ನಿಮ್ಮ ಪ್ರಕಾರ ನಿಜವಾದ ಸಮಸ್ಯೆ ಏನು? ದಯವಿಟ್ಟು ಸರಿಯಾದ ರೋಗ ಅಥವಾ ಕೀಟದ ಹೆಸರನ್ನು ಟೈಪ್ ಮಾಡಿ:",
        "ta": "🌾 உங்கள் கருத்துப்படி இதன் உண்மையான பாதிப்பு என்ன? சரியான நோயின் பெயரை தட்டச்சு செய்யவும்:",
        "te": "🌾 మీ ప్రకారం అసలు సమస్య ఏమిటి? దయచేసి సరైన పేరును టైప్ చేయండి:",
    },
    "feedback_label_saved": {
        "en": "✅ Recorded your observation. Our agronomists will review it. Thank you!",
        "hi": "✅ आपका सुझाव दर्ज कर लिया गया है। हमारे कृषि विशेषज्ञ इसकी समीक्षा करेंगे। धन्यवाद!",
        "kn": "✅ ನಿಮ್ಮ ಅಭಿಪ್ರಾಯ ದಾಖಲಾಗಿದೆ. ನಮ್ಮ ಕೃಷಿ ತಜ್ಞರು ಇದನ್ನು ಪರಿಶೀಲಿಸುತ್ತಾರೆ. ಧನ್ಯವಾದಗಳು!",
        "ta": "✅ உங்கள் கருத்து பதிவு செய்யப்பட்டது. எங்கள் வேளாண் நிபுணர்கள் இதை ஆய்வு செய்வார்கள். நன்றி!",
        "te": "✅ మీ పరిశీలన నమోదు చేయబడింది. మా వ్యవసాయ నిపుణులు దీనిని పరిశీలిస్తారు. ధన్యవాదాలు!",
    },
    "help_text": {
        "en": "📖 <b>How to use CropGuard:</b>\n1. Send a clear photo of an affected leaf, plant, or fruit in daylight.\n2. Add a short text description (e.g. 'Tomato, spots appeared 3 days ago').\n3. Receive diagnosis, organic & chemical treatments, and safety tips.\n\n<b>Commands:</b>\n/start - Restart bot\n/language - Change language\n/history - View your last 5 diagnoses\n/help - Instructions\n/cancel - Cancel current action\n/deletemydata - Delete your saved history",
        "hi": "📖 <b>क्रॉपगार्ड का उपयोग कैसे करें:</b>\n1. दिन के उजाले में प्रभावित पत्ती, पौधे या फल की स्पष्ट फोटो भेजें।\n2. एक संक्षिप्त विवरण लिखें (उदा. 'टमाटर, 3 दिन पहले धब्बे दिखाई दिए')।\n3. रोग की पहचान, जैविक व रासायनिक उपचार और सुरक्षा सावधानियां प्राप्त करें।\n\n<b>कमांड:</b>\n/start - पुनः प्रारंभ करें\n/language - भाषा बदलें\n/history - पिछले 5 निदान देखें\n/help - सहायता\n/cancel - रद्द करें\n/deletemydata - अपना डेटा हटाएं",
        "kn": "📖 <b>ಕ್ರಾಪ್‌ಗಾರ್ಡ್ ಬಳಸುವುದು ಹೇಗೆ:</b>\n1. ಪೀಡಿತ ಎಲೆ ಅಥವಾ ಸಸ್ಯದ ಸ್ಪಷ್ಟ ಫೋಟೋ ಕಳುಹಿಸಿ.\n2. ಸಂಕ್ಷಿಪ್ತ ವಿವರಣೆ ಬರೆಯಿರಿ.\n3. ರೋಗನಿರ್ಣಯ ಮತ್ತು ಚಿಕಿತ್ಸೆಯ ಮಾಹಿತಿ ಪಡೆಯಿರಿ.\n\n<b>ಕಮಾಂಡ್‌ಗಳು:</b>\n/start, /language, /history, /help, /cancel, /deletemydata",
        "ta": "📖 <b>பயன்படுத்துவது எப்படி:</b>\n1. பாதிக்கப்பட்ட இலை அல்லது பயிரின் தெளிவான புகைப்படத்தை அனுப்பவும்.\n2. சுருக்கமான விவரங்களை எழுதவும்.\n3. நோயறிதல் மற்றும் சிகிச்சை முறைகளைப் பெறவும்.\n\n<b>கட்டளைகள்:</b>\n/start, /language, /history, /help, /cancel, /deletemydata",
        "te": "📖 <b>ఎలా ఉపయోగించాలి:</b>\n1. బాధిత ఆకు లేదా పంట స్పష్టమైన ఫోటో పంపండి.\n2. సమస్య వివరాలను రాయండి.\n3. నిర్ధారణ మరియు చికిత్సా మార్గదర్శకాలను పొందండి.\n\n<b>కమాండ్లు:</b>\n/start, /language, /history, /help, /cancel, /deletemydata",
    },
    "history_empty": {
        "en": "📭 You do not have any past crop diagnoses yet. Send a crop photo to get started!",
        "hi": "📭 आपके पास अभी तक कोई पुराना फसल निदान नहीं है। शुरू करने के लिए फसल की फोटो भेजें!",
        "kn": "📭 ನಿಮ್ಮಲ್ಲಿ ಇನ್ನೂ ಯಾವುದೇ ಹಿಂದಿನ ರೋಗನಿರ್ಣಯಗಳಿಲ್ಲ. ಪ್ರಾರಂಭಿಸಲು ಫೋಟೋ ಕಳುಹಿಸಿ!",
        "ta": "📭 முந்தைய பதிவுகள் எதுவும் இல்லை. தொடங்க ஒரு புகைப்படத்தை அனுப்பவும்!",
        "te": "📭 మీ వద్ద ఇంకా ఎలాంటి పాత రికార్డులు లేవు. ప్రారంభించడానికి ఫోటో పంపండి!",
    },
    "history_header": {
        "en": "📋 <b>Your Recent Diagnoses (Last 5):</b>\n",
        "hi": "📋 <b>आपके हालिया निदान (अंतिम 5):</b>\n",
        "kn": "📋 <b>ನಿಮ್ಮ ಇತ್ತೀಚಿನ ರೋಗನಿರ್ಣಯಗಳು:</b>\n",
        "ta": "📋 <b>உங்கள் சமீபத்திய பதிவுகள்:</b>\n",
        "te": "📋 <b>మీ ఇటీవలి నిర్ధారణలు:</b>\n",
    },
    "cancel_text": {
        "en": "❌ Action cancelled. Send a new crop photo anytime.",
        "hi": "❌ कार्रवाई रद्द कर दी गई। आप कभी भी फसल की नई फोटो भेज सकते हैं।",
        "kn": "❌ ರದ್ದುಗೊಳಿಸಲಾಗಿದೆ. ಯಾವಾಗ ಬೇಕಾದರೂ ಹೊಸ ಫೋಟೋ ಕಳುಹಿಸಿ.",
        "ta": "❌ ரத்து செய்யப்பட்டது. எப்போது வேண்டுமானாலும் புதிய புகைப்படத்தை அனுப்பலாம்.",
        "te": "❌ రద్దు చేయబడింది. ఎప్పుడైనా కొత్త ఫోటో పంపవచ్చు.",
    },
    "delete_data_done": {
        "en": "🗑️ Your history, diagnoses, and feedback records have been permanently deleted.",
        "hi": "🗑️ आपका इतिहास, निदान और सभी रिकॉर्ड स्थायी रूप से हटा दिए गए हैं।",
        "kn": "🗑️ ನಿಮ್ಮ ಎಲ್ಲಾ ಡೇಟಾವನ್ನು ಶಾಶ್ವತವಾಗಿ ಅಳಿಸಲಾಗಿದೆ.",
        "ta": "🗑️ உங்கள் தரவு நிரந்தரமாக நீக்கப்பட்டது.",
        "te": "🗑️ మీ డేటా శాశ్వతంగా తొలగించబడింది.",
    },
    "unusable_image": {
        "en": "⚠️ <b>Photo cannot be analyzed:</b>\n{reasons}\n\n💡 <b>Tips for a good photo:</b>\n{tips}",
        "hi": "⚠️ <b>फोटो का विश्लेषण नहीं किया जा सका:</b>\n{reasons}\n\n💡 <b>सुझाव:</b>\n{tips}",
        "kn": "⚠️ <b>ಫೋಟೋ ವಿಶ್ಲೇಷಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ:</b>\n{reasons}\n\n💡 <b>ಸಲಹೆಗಳು:</b>\n{tips}",
        "ta": "⚠️ <b>புகைப்படத்தை ஆய்வு செய்ய முடியவில்லை:</b>\n{reasons}\n\n💡 <b>குறிப்புகள்:</b>\n{tips}",
        "te": "⚠️ <b>ఫోటో విశ్లేషించబడలేదు:</b>\n{reasons}\n\n💡 <b>సూచనలు:</b>\n{tips}",
    },
    "error_occurred": {
        "en": "⚠️ An unexpected error occurred while analyzing your request. Our technical team has been notified. Please try again in a few moments.",
        "hi": "⚠️ आपके अनुरोध का विश्लेषण करते समय एक अप्रत्याशित त्रुटि हुई। कृपया कुछ पलों में पुनः प्रयास करें।",
        "kn": "⚠️ ಅನಿರೀಕ್ಷಿತ ದೋಷ ಸಂಭವಿಸಿದೆ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "ta": "⚠️ எதிர்பாராத பிழை ஏற்பட்டது. தயவுசெய்து சிறிது நேரம் கழித்து மீண்டும் முயற்சிக்கவும்.",
        "te": "⚠️ ఊహించని లోపం జరిగింది. దయచేసి కాసేపటి తర్వాత మళ్లీ ప్రయత్నించండి.",
    },
    "admin_stats": {
        "en": "📊 <b>CropGuard System Statistics</b>\n• Total Users: {total_users}\n• Total Diagnoses: {total_diagnoses}\n• Diagnoses (24h): {diagnoses_24h}\n• Feedback Ratio: {helpful_count} Helpful / {not_correct_count} Not Correct\n• Avg Confidence: {avg_confidence:.1%}\n• Avg Latency: {avg_latency_ms} ms",
        "hi": "📊 <b>क्रॉपगार्ड सिस्टम सांख्यिकी</b>\n• कुल उपयोगकर्ता: {total_users}\n• कुल निदान: {total_diagnoses}\n• 24 घंटे में निदान: {diagnoses_24h}\n• प्रतिक्रिया अनुपात: {helpful_count} उपयोगी / {not_correct_count} गलत\n• औसत विश्वास: {avg_confidence:.1%}\n• औसत विलंबता: {avg_latency_ms} ms",
        "kn": "📊 <b>ಕ್ರಾಪ್‌ಗಾರ್ಡ್ ಅಂಕಿಅಂಶಗಳು</b>\n• ಬಳಕೆದಾರರು: {total_users}\n• ರೋಗನಿರ್ಣಯಗಳು: {total_diagnoses}",
        "ta": "📊 <b>புள்ளிவிவரங்கள்</b>\n• பயனர்கள்: {total_users}\n• நோயறிதல்கள்: {total_diagnoses}",
        "te": "📊 <b>గణాంకాలు</b>\n• వినియోగదారులు: {total_users}\n• నిర్ధారణలు: {total_diagnoses}",
    },
}


def get_text(key: str, lang: str = "en", **kwargs: Any) -> str:
    """Retrieve localized message string formatted with arguments."""
    lang_dict = MESSAGES.get(key, {})
    template = lang_dict.get(lang) or lang_dict.get("en", f"[{key}]")
    if kwargs:
        try:
            return template.format(**kwargs)
        except KeyError:
            return template
    return template

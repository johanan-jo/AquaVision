import 'package:translator/translator.dart';
import 'package:shared_preferences/shared_preferences.dart';

class LanguageService {
  static final GoogleTranslator _translator = GoogleTranslator();
  static String _currentLanguage = 'en';
  
  static const Map<String, String> supportedLanguages = {
    'en': 'English',
    'hi': 'हिंदी (Hindi)',
    'ta': 'தமிழ் (Tamil)',
    'te': 'తెలుగు (Telugu)',
    'kn': 'ಕನ್ನಡ (Kannada)',
    'ml': 'മലയാളം (Malayalam)',
    'gu': 'ગુજરાતી (Gujarati)',
    'mr': 'मराठी (Marathi)',
    'bn': 'বাংলা (Bengali)',
    'or': 'ଓଡିଆ (Odia)',
  };

  // Water level terms in regional languages
  static const Map<String, Map<String, String>> waterLevelTerms = {
    'hi': {
      'water_level': 'जल स्तर',
      'critical': 'गंभीर',
      'moderate': 'मध्यम',
      'good': 'अच्छा',
      'station': 'स्टेशन',
      'alert': 'चेतावनी',
      'dashboard': 'डैशबोर्ड',
      'maps': 'मानचित्र',
    },
    'ta': {
      'water_level': 'நீர் மட்டம்',
      'critical': 'முக்கியமான',
      'moderate': 'மிதமான',
      'good': 'நல்ல',
      'station': 'நிலையம்',
      'alert': 'எச்சரிக்கை',
      'dashboard': 'டாஷ்போர்டு',
      'maps': 'வரைபடங்கள்',
    },
    'te': {
      'water_level': 'నీటి మట్టం',
      'critical': 'కీలకమైన',
      'moderate': 'మధ్యస్థ',
      'good': 'మంచి',
      'station': 'స్టేషన్',
      'alert': 'హెచ్చరిక',
      'dashboard': 'డాష్‌బోర్డ్',
      'maps': 'మ్యాప్‌లు',
    },
  };

  static Future<void> setLanguage(String languageCode) async {
    _currentLanguage = languageCode;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('selected_language', languageCode);
  }

  static Future<String> getLanguage() async {
    final prefs = await SharedPreferences.getInstance();
    _currentLanguage = prefs.getString('selected_language') ?? 'en';
    return _currentLanguage;
  }

  static Future<String> translate(String text) async {
    if (_currentLanguage == 'en') return text;
    
    try {
      // First try predefined terms for accuracy
      final terms = waterLevelTerms[_currentLanguage];
      if (terms != null && terms.containsKey(text.toLowerCase().replaceAll(' ', '_'))) {
        return terms[text.toLowerCase().replaceAll(' ', '_')]!;
      }
      
      // Fallback to Google Translate
      final translation = await _translator.translate(text, to: _currentLanguage);
      return translation.text;
    } catch (e) {
      print('Translation error: $e');
      return text; // Return original text if translation fails
    }
  }

  static String getCurrentLanguage() => _currentLanguage;
  
  static String getLanguageName(String code) {
    return supportedLanguages[code] ?? 'Unknown';
  }
}
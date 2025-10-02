import 'package:speech_to_text/speech_to_text.dart';
import 'package:flutter_tts/flutter_tts.dart';

class VoiceService {
  static final SpeechToText _speechToText = SpeechToText();
  static final FlutterTts _flutterTts = FlutterTts();
  static bool _speechEnabled = false;

  // Initialize voice services
  static Future<void> initialize() async {
    _speechEnabled = await _speechToText.initialize();
    await _configureTTS();
  }

  static Future<void> _configureTTS() async {
    await _flutterTts.setLanguage('en-IN');
    await _flutterTts.setSpeechRate(0.5);
    await _flutterTts.setVolume(0.8);
    await _flutterTts.setPitch(1.0);
  }

  // Voice commands for AquaVision
  static const Map<String, Map<String, String>> voiceCommands = {
    'hi': {
      'show_dashboard': 'डैशबोर्ड दिखाओ',
      'show_maps': 'मानचित्र दिखाओ',
      'water_level': 'पानी का स्तर',
      'alerts': 'चेतावनी दिखाओ',
      'critical_stations': 'गंभीर स्टेशन',
    },
    'ta': {
      'show_dashboard': 'டாஷ்போர்டைக் காட்டு',
      'show_maps': 'வரைபடங்களைக் காட்டு',
      'water_level': 'நீர் மட்டம்',
      'alerts': 'எச்சரிக்கைகளைக் காட்டு',
      'critical_stations': 'முக்கியமான நிலையங்கள்',
    },
    'te': {
      'show_dashboard': 'డాష్‌బోర్డును చూపించు',
      'show_maps': 'మ్యాప్‌లను చూపించు',
      'water_level': 'నీటి మట్టం',
      'alerts': 'హెచ్చరికలను చూపించు',
      'critical_stations': 'కీలక స్టేషన్లు',
    },
  };

  // Listen for voice commands
  static Future<String?> listenForCommand(String language) async {
    if (!_speechEnabled) return null;

    try {
      await _speechToText.listen(
        onResult: (result) {
          // Process voice command - no return needed
        },
        localeId: _getLocaleId(language),
      );
      
      // Wait for result
      await Future.delayed(const Duration(seconds: 3));
      return _speechToText.lastRecognizedWords;
    } catch (e) {
      print('Voice recognition error: $e');
      return null;
    }
  }

  // Speak alerts in local language
  static Future<void> speakAlert(String message, String language) async {
    try {
      await _flutterTts.setLanguage(_getLanguageCode(language));
      await _flutterTts.speak(message);
    } catch (e) {
      print('TTS error: $e');
    }
  }

  // Get locale ID for speech recognition
  static String _getLocaleId(String language) {
    switch (language) {
      case 'hi': return 'hi_IN';
      case 'ta': return 'ta_IN';
      case 'te': return 'te_IN';
      case 'kn': return 'kn_IN';
      case 'ml': return 'ml_IN';
      case 'gu': return 'gu_IN';
      case 'mr': return 'mr_IN';
      case 'bn': return 'bn_IN';
      default: return 'en_IN';
    }
  }

  // Get language code for TTS
  static String _getLanguageCode(String language) {
    switch (language) {
      case 'hi': return 'hi-IN';
      case 'ta': return 'ta-IN';
      case 'te': return 'te-IN';
      case 'kn': return 'kn-IN';
      case 'ml': return 'ml-IN';
      case 'gu': return 'gu-IN';
      case 'mr': return 'mr-IN';
      case 'bn': return 'bn-IN';
      default: return 'en-IN';
    }
  }

  // Process voice command and return action
  static String? processVoiceCommand(String command, String language) {
    final commands = voiceCommands[language];
    if (commands == null) return null;

    final lowerCommand = command.toLowerCase();
    
    for (String key in commands.keys) {
      if (lowerCommand.contains(commands[key]!.toLowerCase())) {
        return key;
      }
    }
    
    return null;
  }

  // Stop listening
  static Future<void> stopListening() async {
    await _speechToText.stop();
  }

  // Stop speaking
  static Future<void> stopSpeaking() async {
    await _flutterTts.stop();
  }
}
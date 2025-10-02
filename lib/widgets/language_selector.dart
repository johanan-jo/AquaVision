import 'package:flutter/material.dart';
import '../services/language_service.dart';

class LanguageSelector extends StatefulWidget {
  final Function(String) onLanguageChanged;
  
  const LanguageSelector({
    Key? key,
    required this.onLanguageChanged,
  }) : super(key: key);

  @override
  State<LanguageSelector> createState() => _LanguageSelectorState();
}

class _LanguageSelectorState extends State<LanguageSelector> {
  String _selectedLanguage = 'en';

  @override
  void initState() {
    super.initState();
    _loadSelectedLanguage();
  }

  Future<void> _loadSelectedLanguage() async {
    final language = await LanguageService.getLanguage();
    setState(() {
      _selectedLanguage = language;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        border: Border.all(color: Colors.blue.shade300),
        borderRadius: BorderRadius.circular(8),
      ),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<String>(
          value: _selectedLanguage,
          icon: const Icon(Icons.language, color: Colors.blue),
          items: LanguageService.supportedLanguages.entries.map((entry) {
            return DropdownMenuItem<String>(
              value: entry.key,
              child: Row(
                children: [
                  Text(
                    _getLanguageFlag(entry.key),
                    style: const TextStyle(fontSize: 20),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      entry.value,
                      style: const TextStyle(fontSize: 14),
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                ],
              ),
            );
          }).toList(),
          onChanged: (String? newValue) async {
            if (newValue != null) {
              setState(() {
                _selectedLanguage = newValue;
              });
              await LanguageService.setLanguage(newValue);
              widget.onLanguageChanged(newValue);
            }
          },
        ),
      ),
    );
  }

  String _getLanguageFlag(String languageCode) {
    switch (languageCode) {
      case 'en': return '🇬🇧';
      case 'hi': return '🇮🇳';
      case 'ta': return '🏴󠁩󠁮󠁴󠁮󠁿';
      case 'te': return '🏴󠁩󠁮󠁡󠁰󠁿';
      case 'kn': return '🏴󠁩󠁮󠁫󠁡󠁿';
      case 'ml': return '🏴󠁩󠁮󠁫󠁬󠁿';
      case 'gu': return '🏴󠁩󠁮󠁧󠁪󠁿';
      case 'mr': return '🏴󠁩󠁮󠁭󠁨󠁿';
      case 'bn': return '🏴󠁩󠁮󠁷󠁢󠁿';
      case 'or': return '🏴󠁩󠁮󠁯󠁲󠁿';
      default: return '🌐';
    }
  }
}

// Translatable Text Widget
class TranslatableText extends StatefulWidget {
  final String text;
  final TextStyle? style;
  final TextAlign? textAlign;
  final int? maxLines;
  final TextOverflow? overflow;

  const TranslatableText(
    this.text, {
    Key? key,
    this.style,
    this.textAlign,
    this.maxLines,
    this.overflow,
  }) : super(key: key);

  @override
  State<TranslatableText> createState() => _TranslatableTextState();
}

class _TranslatableTextState extends State<TranslatableText> {
  String _translatedText = '';
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _translateText();
  }

  @override
  void didUpdateWidget(TranslatableText oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.text != widget.text) {
      _translateText();
    }
  }

  Future<void> _translateText() async {
    setState(() => _isLoading = true);
    try {
      final translated = await LanguageService.translate(widget.text);
      if (mounted) {
        setState(() {
          _translatedText = translated;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _translatedText = widget.text;
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return Text(
        widget.text,
        style: widget.style?.copyWith(color: Colors.grey) ?? 
               const TextStyle(color: Colors.grey),
        textAlign: widget.textAlign,
        maxLines: widget.maxLines,
        overflow: widget.overflow,
      );
    }

    return Text(
      _translatedText.isEmpty ? widget.text : _translatedText,
      style: widget.style,
      textAlign: widget.textAlign,
      maxLines: widget.maxLines,
      overflow: widget.overflow,
    );
  }
}
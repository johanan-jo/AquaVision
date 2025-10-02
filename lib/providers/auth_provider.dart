import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../models/user.dart';

class AuthProvider with ChangeNotifier {
  User? _currentUser;
  bool _isAuthenticated = false;
  bool _isLoading = false;
  String? _errorMessage;
  String? _authToken;

  User? get currentUser => _currentUser;
  bool get isAuthenticated => _isAuthenticated;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  AuthProvider() {
    _loadUserFromStorage();
  }

  Future<void> _loadUserFromStorage() async {
    _isLoading = true;
    notifyListeners();

    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('auth_token');
      final userDataJson = prefs.getString('user_data');
      
      if (token != null && userDataJson != null) {
        _authToken = token;
        final userData = json.decode(userDataJson);
        _currentUser = User(
          id: userData['id'].toString(),
          name: userData['full_name'],
          email: userData['email'],
          role: _parseUserRole(userData['role']),
          organization: userData['organization'] ?? 'Not specified',
          location: userData['location'] ?? 'India',
        );
        _isAuthenticated = true;
      }
    } catch (e) {
      debugPrint('Error loading user from storage: $e');
      // Clear corrupted data and reset state
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove('auth_token');
      await prefs.remove('user_data');
      _currentUser = null;
      _isAuthenticated = false;
      _authToken = null;
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<bool> login(String email, String password, UserRole role) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      debugPrint('Attempting login to: http://10.106.0.242:5000/api/auth/login');
      debugPrint('Login username: $email');
      
      final response = await http.post(
        Uri.parse('http://10.106.0.242:5000/api/auth/login'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'username': email, // Use the input as-is (can be username or email)
          'password': password,
        }),
      );

      debugPrint('Response status: ${response.statusCode}');
      debugPrint('Response headers: ${response.headers}');
      
      final data = json.decode(response.body);

      if (response.statusCode == 200) {
        _authToken = data['data']['access_token'];
        final userData = data['data']['user'];
        
        _currentUser = User(
          id: userData['id'].toString(),
          name: userData['full_name'],
          email: userData['email'],
          role: _parseUserRole(userData['role']),
          organization: userData['organization'] ?? 'Not specified',
          location: userData['location'] ?? 'India',
        );

        _isAuthenticated = true;

        // Store user session
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('auth_token', _authToken!);
        await prefs.setString('user_data', json.encode(userData));

        _isLoading = false;
        notifyListeners();
        return true;
      } else {
        debugPrint('Login failed with status: ${response.statusCode}');
        debugPrint('Response body: ${response.body}');
        _errorMessage = data['message'] ?? 'Login failed - Status ${response.statusCode}';
      }
    } catch (e) {
      debugPrint('Login error: $e');
      debugPrint('Error type: ${e.runtimeType}');
      if (e.toString().contains('SocketException') || e.toString().contains('Connection')) {
        _errorMessage = 'Cannot connect to server. Check network and server status.';
      } else if (e.toString().contains('TimeoutException')) {
        _errorMessage = 'Connection timeout. Server may be slow or unreachable.';
      } else {
        _errorMessage = 'Network error: ${e.toString()}';
      }
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<bool> register({
    required String username,
    required String email,
    required String fullName,
    required String password,
    required String role,
  }) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await http.post(
        Uri.parse('http://10.106.0.242:5000/api/auth/register'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'username': username,
          'email': email,
          'full_name': fullName,
          'password': password,
          'role': role,
        }),
      );

      final data = json.decode(response.body);

      if (response.statusCode == 201) {
        // Registration successful, now log in
        final loginSuccess = await login(email, password, _parseUserRole(role));
        return loginSuccess;
      } else {
        _errorMessage = data['message'] ?? 'Registration failed';
      }
    } catch (e) {
      debugPrint('Registration error: $e');
      _errorMessage = 'Network error. Please check your connection.';
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<void> logout() async {
    _isLoading = true;
    notifyListeners();

    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.clear();
      
      _currentUser = null;
      _isAuthenticated = false;
      _authToken = null;
      _errorMessage = null;
    } catch (e) {
      debugPrint('Logout error: $e');
    }

    _isLoading = false;
    notifyListeners();
  }

  UserRole _parseUserRole(String role) {
    switch (role.toLowerCase()) {
      case 'admin':
        return UserRole.policymaker;
      case 'operator':
        return UserRole.researcher;
      default:
        return UserRole.farmer;
    }
  }
}
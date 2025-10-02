enum UserRole { farmer, researcher, policymaker }

class User {
  final String id;
  final String name;
  final String email;
  final UserRole role;
  final String? organization;
  final String? location;

  User({
    required this.id,
    required this.name,
    required this.email,
    required this.role,
    this.organization,
    this.location,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      name: json['name'],
      email: json['email'],
      role: UserRole.values.firstWhere(
        (e) => e.toString().split('.').last == json['role'],
      ),
      organization: json['organization'],
      location: json['location'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'email': email,
      'role': role.toString().split('.').last,
      'organization': organization,
      'location': location,
    };
  }
}
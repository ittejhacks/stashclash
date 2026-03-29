import 'package:flutter_dotenv/flutter_dotenv.dart';

/// Central config — reads from .env file at startup.
/// Keys: API_BASE_URL, SUPABASE_URL, SUPABASE_ANON_KEY
class ApiConstants {
  ApiConstants._();

  static String get supabaseUrl =>
      dotenv.env['SUPABASE_URL'] ?? 'https://essefzgyzajlauqecxpk.supabase.co';

  static String get supabaseAnonKey =>
      dotenv.env['SUPABASE_ANON_KEY'] ?? '';

  static String get backendBase =>
      dotenv.env['API_BASE_URL'] ?? 'http://10.0.2.2:8000';

  static String get baseUrl => '$backendBase/api/v1';
}
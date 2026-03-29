import 'package:flutter_dotenv/flutter_dotenv.dart';

class Env {
  static String get supabaseUrl => dotenv.env['https://essefzgyzajlauqecxpk.supabase.co'] ?? '';
  static String get supabaseAnonKey => dotenv.env['sb_publishable_r6SXu0NGaV6-C2ePZII3ZA_SdYzL8jN'] ?? '';
  static String get apiBaseUrl => dotenv.env['http://192.168.X.X:8000/api/v1'] ?? '';
  static String get appMode => dotenv.env['APP_MODE'] ?? 'demo';
}
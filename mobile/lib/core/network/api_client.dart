import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../constants/api_constants.dart';

final apiClientProvider = Provider<ApiClient>((ref) => ApiClient());

class ApiClient {
  late final Dio _dio;

  ApiClient() {
    _dio = Dio(
      BaseOptions(
        baseUrl: ApiConstants.baseUrl,
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 15),
        headers: {'Content-Type': 'application/json'},
      ),
    );
    _dio.interceptors.add(_AuthInterceptor());
  }

  Future<Map<String, dynamic>> get(
      String path, {
        Map<String, dynamic>? query,
      }) async {
    final res = await _dio.get(path, queryParameters: query);
    return res.data is Map<String, dynamic>
        ? Map<String, dynamic>.from(res.data)
        : {};
  }

  Future<List<dynamic>> getList(
      String path, {
        Map<String, dynamic>? query,
      }) async {
    final res = await _dio.get(path, queryParameters: query);
    return res.data is List ? List<dynamic>.from(res.data) : [];
  }

  Future<Map<String, dynamic>> post(
      String path, {
        Map<String, dynamic>? data,
      }) async {
    final res = await _dio.post(path, data: data);
    return res.data is Map<String, dynamic>
        ? Map<String, dynamic>.from(res.data)
        : {};
  }
}

class _AuthInterceptor extends Interceptor {
  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    final session = Supabase.instance.client.auth.currentSession;
    if (session != null) {
      options.headers['Authorization'] = 'Bearer ${session.accessToken}';
    }
    handler.next(options);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    if (err.response?.statusCode == 401) {
      Supabase.instance.client.auth.signOut();
    }
    handler.next(err);
  }
}
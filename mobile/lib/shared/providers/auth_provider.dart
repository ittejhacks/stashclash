import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/network/api_client.dart';

enum AuthStatus { loading, unauthenticated, needsOnboarding, authenticated }

class AuthState {
  final AuthStatus status;
  final Map<String, dynamic>? user;
  final String? error;

  const AuthState({this.status = AuthStatus.loading, this.user, this.error});

  AuthState copyWith({AuthStatus? status, Map<String, dynamic>? user, String? error}) =>
      AuthState(status: status ?? this.status, user: user ?? this.user, error: error);
}

class AuthNotifier extends StateNotifier<AuthState> {
  final ApiClient _api;
  AuthNotifier(this._api) : super(const AuthState()) {
    _init();
  }

  SupabaseClient get _sb => Supabase.instance.client;

  Future<void> _init() async {
    final session = _sb.auth.currentSession;
    if (session == null) {
      state = state.copyWith(status: AuthStatus.unauthenticated);
      return;
    }
    await _syncUser();
    // Listen for auth changes
    _sb.auth.onAuthStateChange.listen((data) {
      if (data.event == AuthChangeEvent.signedOut) {
        state = state.copyWith(status: AuthStatus.unauthenticated, user: null);
      }
    });
  }

  Future<void> signUp(String email, String password, String name) async {
    state = state.copyWith(status: AuthStatus.loading, error: null);
    try {
      final res = await _sb.auth.signUp(email: email, password: password);
      if (res.user == null) throw Exception('Sign up failed');
      // Register with backend
      final user = await _api.post('/auth/register', data: {
        'email': email,
        'display_name': name,
        'supabase_uid': res.user!.id,
      });
      state = state.copyWith(
        status: user['onboarding_complete'] == true
            ? AuthStatus.authenticated
            : AuthStatus.needsOnboarding,
        user: user,
      );
    } catch (e) {
      state = state.copyWith(status: AuthStatus.unauthenticated, error: e.toString());
    }
  }

  Future<void> signIn(String email, String password) async {
    state = state.copyWith(status: AuthStatus.loading, error: null);
    try {
      await _sb.auth.signInWithPassword(email: email, password: password);
      await _syncUser();
    } catch (e) {
      state = state.copyWith(status: AuthStatus.unauthenticated, error: e.toString());
    }
  }

  Future<void> _syncUser() async {
    try {
      final user = await _api.get('/auth/me');
      state = state.copyWith(
        status: user['onboarding_complete'] == true
            ? AuthStatus.authenticated
            : AuthStatus.needsOnboarding,
        user: user,
      );
    } catch (_) {
      // User might not exist yet in backend
      final sbUser = _sb.auth.currentUser;
      if (sbUser != null) {
        try {
          final user = await _api.post('/auth/register', data: {
            'email': sbUser.email ?? '',
            'display_name': sbUser.email?.split('@').first ?? 'User',
            'supabase_uid': sbUser.id,
          });
          state = state.copyWith(
            status: user['onboarding_complete'] == true
                ? AuthStatus.authenticated
                : AuthStatus.needsOnboarding,
            user: user,
          );
        } catch (e) {
          state = state.copyWith(status: AuthStatus.unauthenticated, error: e.toString());
        }
      } else {
        state = state.copyWith(status: AuthStatus.unauthenticated);
      }
    }
  }

  Future<void> completeOnboarding(String persona, int income, String source) async {
    final user = await _api.post('/onboarding/complete', data: {
      'persona': persona,
      'monthly_income': income,
      'income_source': source,
    });
    state = state.copyWith(status: AuthStatus.authenticated, user: user);
  }

  Future<void> signOut() async {
    await _sb.auth.signOut();
    state = const AuthState(status: AuthStatus.unauthenticated);
  }
}

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier(ref.read(apiClientProvider));
});

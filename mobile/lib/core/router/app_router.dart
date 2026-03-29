import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/providers/auth_provider.dart';
import '../../features/auth/screens/login_screen.dart';
import '../../features/auth/screens/signup_screen.dart';
import '../../features/onboarding/screens/onboarding_screen.dart';
import '../../features/onboarding/screens/league_reveal_screen.dart';
import '../../features/dashboard/screens/home_shell.dart';
import '../../features/dashboard/screens/dashboard_screen.dart';
import '../../features/vault/screens/vault_screen.dart';
import '../../features/invest/screens/invest_screen.dart';
import '../../features/profile/screens/profile_screen.dart';
import '../../features/leaderboard/screens/leaderboard_screen.dart';
import '../../features/wrapped/screens/wrapped_screen.dart';
import '../../features/notifications/screens/notifications_screen.dart';
import '../../features/settings/screens/settings_screen.dart';

final _rootNavKey = GlobalKey<NavigatorState>();
final _shellNavKey = GlobalKey<NavigatorState>();

final routerProvider = Provider<GoRouter>((ref) {
  final auth = ref.watch(authProvider);

  return GoRouter(
    navigatorKey: _rootNavKey,
    initialLocation: '/',
    redirect: (context, state) {
      final loggedIn = auth.status == AuthStatus.authenticated;
      final onboarding = auth.status == AuthStatus.needsOnboarding;
      final path = state.uri.path;

      if (auth.status == AuthStatus.loading) return null;

      if (auth.status == AuthStatus.unauthenticated) {
        if (path == '/login' || path == '/signup') return null;
        return '/login';
      }

      if (onboarding) {
        if (path == '/onboarding' || path == '/league-reveal') return null;
        return '/onboarding';
      }

      if (loggedIn && (path == '/login' || path == '/signup' || path == '/onboarding')) {
        return '/';
      }

      return null;
    },
    routes: [
      GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
      GoRoute(path: '/signup', builder: (_, __) => const SignupScreen()),
      GoRoute(path: '/onboarding', builder: (_, __) => const OnboardingScreen()),
      GoRoute(
        path: '/league-reveal',
        builder: (_, state) => LeagueRevealScreen(league: state.uri.queryParameters['league'] ?? 'pocket'),
      ),
      // Bottom-nav shell
      ShellRoute(
        navigatorKey: _shellNavKey,
        builder: (_, __, child) => HomeShell(child: child),
        routes: [
          GoRoute(path: '/', builder: (_, __) => const DashboardScreen()),
          GoRoute(path: '/vault', builder: (_, __) => const VaultScreen()),
          GoRoute(path: '/invest', builder: (_, __) => const InvestScreen()),
          GoRoute(path: '/profile', builder: (_, __) => const ProfileScreen()),
        ],
      ),
      GoRoute(path: '/leaderboard', builder: (_, __) => const LeaderboardScreen()),
      GoRoute(path: '/wrapped', builder: (_, __) => const WrappedScreen()),
      GoRoute(path: '/notifications', builder: (_, __) => const NotificationsScreen()),
      GoRoute(path: '/settings', builder: (_, __) => const SettingsScreen()),
    ],
  );
});

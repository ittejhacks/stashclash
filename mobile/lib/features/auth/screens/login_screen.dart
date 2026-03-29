import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../shared/providers/auth_provider.dart';
import '../../../shared/widgets/stash_button.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});
  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _email = TextEditingController();
  final _pass = TextEditingController();
  bool _loading = false;

  Future<void> _login() async {
    if (_email.text.isEmpty || _pass.text.isEmpty) return;
    setState(() => _loading = true);
    await ref.read(authProvider.notifier).signIn(_email.text.trim(), _pass.text);
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    final error = ref.watch(authProvider).error;

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 28),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Spacer(flex: 2),
              Text('StashClash', style: AppTypography.h1.copyWith(fontSize: 36))
                  .animate().fadeIn(duration: 500.ms).slideY(begin: -0.2),
              const SizedBox(height: 8),
              Text('Your savings game starts here.', style: AppTypography.bodyMedium)
                  .animate().fadeIn(delay: 200.ms, duration: 400.ms),
              const Spacer(flex: 2),
              TextField(
                controller: _email,
                style: AppTypography.bodyLarge,
                decoration: const InputDecoration(hintText: 'Email', prefixIcon: Icon(Icons.email_outlined, size: 20)),
                keyboardType: TextInputType.emailAddress,
              ),
              const SizedBox(height: 14),
              TextField(
                controller: _pass,
                style: AppTypography.bodyLarge,
                obscureText: true,
                decoration: const InputDecoration(hintText: 'Password', prefixIcon: Icon(Icons.lock_outline, size: 20)),
              ),
              if (error != null) ...[
                const SizedBox(height: 12),
                Text(error, style: AppTypography.bodySmall.copyWith(color: AppColors.danger)),
              ],
              const SizedBox(height: 28),
              StashButton(label: 'Log In', loading: _loading, onPressed: _login),
              const SizedBox(height: 16),
              Center(
                child: TextButton(
                  onPressed: () => context.go('/signup'),
                  child: RichText(
                    text: TextSpan(
                      text: "Don't have an account? ",
                      style: AppTypography.bodyMedium,
                      children: [
                        TextSpan(text: 'Sign up', style: AppTypography.bodyMedium.copyWith(color: AppColors.purple, fontWeight: FontWeight.w600)),
                      ],
                    ),
                  ),
                ),
              ),
              const Spacer(flex: 3),
            ],
          ),
        ),
      ),
    );
  }
}

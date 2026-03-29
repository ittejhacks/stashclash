import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../shared/providers/auth_provider.dart';
import '../../../shared/widgets/stash_button.dart';

class SignupScreen extends ConsumerStatefulWidget {
  const SignupScreen({super.key});
  @override
  ConsumerState<SignupScreen> createState() => _SignupScreenState();
}

class _SignupScreenState extends ConsumerState<SignupScreen> {
  final _name = TextEditingController();
  final _email = TextEditingController();
  final _pass = TextEditingController();
  bool _loading = false;

  Future<void> _signup() async {
    if (_name.text.isEmpty || _email.text.isEmpty || _pass.text.length < 6) return;
    setState(() => _loading = true);
    await ref.read(authProvider.notifier).signUp(_email.text.trim(), _pass.text, _name.text.trim());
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
              Text('Join the clash', style: AppTypography.h1),
              const SizedBox(height: 8),
              Text("Let's build your financial future.", style: AppTypography.bodyMedium),
              const Spacer(),
              TextField(controller: _name, style: AppTypography.bodyLarge, decoration: const InputDecoration(hintText: 'Display name', prefixIcon: Icon(Icons.person_outline, size: 20))),
              const SizedBox(height: 14),
              TextField(controller: _email, style: AppTypography.bodyLarge, decoration: const InputDecoration(hintText: 'Email', prefixIcon: Icon(Icons.email_outlined, size: 20)), keyboardType: TextInputType.emailAddress),
              const SizedBox(height: 14),
              TextField(controller: _pass, style: AppTypography.bodyLarge, obscureText: true, decoration: const InputDecoration(hintText: 'Password (6+ chars)', prefixIcon: Icon(Icons.lock_outline, size: 20))),
              if (error != null) ...[
                const SizedBox(height: 12),
                Text(error, style: AppTypography.bodySmall.copyWith(color: AppColors.danger)),
              ],
              const SizedBox(height: 28),
              StashButton(label: 'Create Account', loading: _loading, onPressed: _signup),
              const SizedBox(height: 16),
              Center(
                child: TextButton(
                  onPressed: () => context.go('/login'),
                  child: RichText(text: TextSpan(text: 'Already have an account? ', style: AppTypography.bodyMedium, children: [TextSpan(text: 'Log in', style: AppTypography.bodyMedium.copyWith(color: AppColors.purple, fontWeight: FontWeight.w600))])),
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

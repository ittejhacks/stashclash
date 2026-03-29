import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../shared/providers/auth_provider.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).user;

    return Scaffold(
      appBar: AppBar(title: const Text('Settings')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          // User info
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.surfaceLight),
            child: Row(children: [
              CircleAvatar(backgroundColor: AppColors.purple.withOpacity(0.2), radius: 28, child: Text(
                (user?['display_name'] ?? 'U')[0].toUpperCase(),
                style: AppTypography.h2.copyWith(color: AppColors.purple),
              )),
              const SizedBox(width: 16),
              Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(user?['display_name'] ?? '', style: AppTypography.bodyLarge.copyWith(fontWeight: FontWeight.w600)),
                Text(user?['email'] ?? '', style: AppTypography.bodySmall),
                if (user?['league'] != null) Text('${user!['league'].toString().toUpperCase()} LEAGUE', style: AppTypography.pill.copyWith(color: AppColors.purple)),
              ])),
            ]),
          ),
          const SizedBox(height: 24),

          _Section('App', [
            _SettingsTile(icon: Icons.color_lens_outlined, label: 'Theme', value: 'Dark Drip'),
            _SettingsTile(icon: Icons.notifications_outlined, label: 'Notifications', value: 'Enabled'),
          ]),
          const SizedBox(height: 16),
          _Section('About', [
            _SettingsTile(icon: Icons.info_outline, label: 'Version', value: '1.0.0-beta'),
            _SettingsTile(icon: Icons.code, label: 'Built for', value: 'Hackathon MVP'),
          ]),
          const SizedBox(height: 32),

          // Sign out
          GestureDetector(
            onTap: () {
              showDialog(context: context, builder: (_) => AlertDialog(
                backgroundColor: AppColors.surface,
                title: Text('Sign out?', style: AppTypography.h3),
                content: Text('You can always sign back in.', style: AppTypography.bodyMedium),
                actions: [
                  TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
                  TextButton(
                    onPressed: () { Navigator.pop(context); ref.read(authProvider.notifier).signOut(); },
                    child: Text('Sign Out', style: TextStyle(color: AppColors.danger)),
                  ),
                ],
              ));
            },
            child: Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(14), color: AppColors.danger.withOpacity(0.08), border: Border.all(color: AppColors.danger.withOpacity(0.15))),
              child: Center(child: Text('Sign Out', style: AppTypography.bodyLarge.copyWith(color: AppColors.danger, fontWeight: FontWeight.w600))),
            ),
          ),
          const SizedBox(height: 32),
        ],
      ),
    );
  }
}

class _Section extends StatelessWidget {
  final String title; final List<Widget> children;
  const _Section(this.title, this.children);
  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(title.toUpperCase(), style: AppTypography.label.copyWith(letterSpacing: 1.2)),
    const SizedBox(height: 8),
    ...children,
  ]);
}

class _SettingsTile extends StatelessWidget {
  final IconData icon; final String label; final String value;
  const _SettingsTile({required this.icon, required this.label, required this.value});
  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.only(bottom: 6),
    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(12), color: AppColors.surfaceLight),
    child: Row(children: [
      Icon(icon, color: AppColors.textSecondary, size: 20),
      const SizedBox(width: 12),
      Text(label, style: AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary)),
      const Spacer(),
      Text(value, style: AppTypography.bodySmall),
    ]),
  );
}

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../shared/providers/auth_provider.dart';
import '../../../shared/widgets/stash_button.dart';
import '../../../shared/widgets/glass_card.dart';

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});
  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  int _step = 0;
  String? _persona;
  double _income = 5000;
  String? _source;
  bool _loading = false;

  final _personas = [
    {'key': 'student', 'icon': '🎓', 'label': 'Student'},
    {'key': 'intern', 'icon': '💼', 'label': 'Intern'},
    {'key': 'early_jobber', 'icon': '🚀', 'label': 'Early Jobber'},
    {'key': 'mid_level', 'icon': '🏢', 'label': 'Mid-Level'},
  ];

  final _sources = [
    {'key': 'allowance', 'label': 'Allowance'},
    {'key': 'stipend', 'label': 'Stipend'},
    {'key': 'freelance', 'label': 'Freelance'},
    {'key': 'salary', 'label': 'Salary'},
    {'key': 'other', 'label': 'Other'},
  ];

  Future<void> _submit() async {
    if (_persona == null || _source == null) return;
    setState(() => _loading = true);
    try {
      await ref.read(authProvider.notifier).completeOnboarding(_persona!, _income.toInt(), _source!);
      if (mounted) {
        final user = ref.read(authProvider).user;
        context.go('/league-reveal?league=${user?['league'] ?? 'pocket'}');
      }
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(28),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Progress
              Row(children: List.generate(3, (i) => Expanded(child: Container(
                height: 3, margin: const EdgeInsets.symmetric(horizontal: 3),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(2),
                  color: i <= _step ? AppColors.purple : AppColors.cardBorder,
                ),
              )))),
              const SizedBox(height: 32),

              if (_step == 0) ..._buildPersona(),
              if (_step == 1) ..._buildIncome(),
              if (_step == 2) ..._buildSource(),

              const Spacer(),
              StashButton(
                label: _step < 2 ? 'Continue' : 'Start Clashing',
                loading: _loading,
                onPressed: () {
                  if (_step == 0 && _persona == null) return;
                  if (_step == 2 && _source == null) return;
                  if (_step < 2) { setState(() => _step++); return; }
                  _submit();
                },
              ),
              if (_step > 0) ...[
                const SizedBox(height: 12),
                Center(child: TextButton(onPressed: () => setState(() => _step--), child: Text('Back', style: AppTypography.bodyMedium))),
              ],
            ],
          ),
        ),
      ),
    );
  }

  List<Widget> _buildPersona() => [
    Text('Who are you?', style: AppTypography.h2).animate().fadeIn(duration: 300.ms),
    const SizedBox(height: 8),
    Text("This helps us match you with the right league.", style: AppTypography.bodyMedium),
    const SizedBox(height: 24),
    ...(_personas.map((p) => Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: GestureDetector(
        onTap: () => setState(() => _persona = p['key']),
        child: GlassCard(
          glowColor: _persona == p['key'] ? AppColors.purple : null,
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
          child: Row(children: [
            Text(p['icon']!, style: const TextStyle(fontSize: 28)),
            const SizedBox(width: 16),
            Text(p['label']!, style: AppTypography.bodyLarge),
            const Spacer(),
            if (_persona == p['key']) const Icon(Icons.check_circle, color: AppColors.purple, size: 22),
          ]),
        ),
      ),
    ))),
  ];

  List<Widget> _buildIncome() => [
    Text('Monthly income range?', style: AppTypography.h2).animate().fadeIn(duration: 300.ms),
    const SizedBox(height: 8),
    Text("We'll never see your bank account. This is for fair league matching.", style: AppTypography.bodyMedium),
    const SizedBox(height: 32),
    Center(child: Text('₹${_income.toInt().toString().replaceAllMapped(RegExp(r'(\d)(?=(\d{3})+$)'), (m) => '${m[1]},')}', style: AppTypography.numLarge.copyWith(color: AppColors.purple))),
    const SizedBox(height: 16),
    SliderTheme(
      data: SliderThemeData(activeTrackColor: AppColors.purple, thumbColor: AppColors.violet, inactiveTrackColor: AppColors.cardBorder, overlayColor: AppColors.purple.withOpacity(0.1)),
      child: Slider(min: 0, max: 100000, divisions: 20, value: _income, onChanged: (v) => setState(() => _income = v)),
    ),
    Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8),
      child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        Text('₹0', style: AppTypography.bodySmall),
        Text('₹1,00,000', style: AppTypography.bodySmall),
      ]),
    ),
  ];

  List<Widget> _buildSource() => [
    Text('Primary income source?', style: AppTypography.h2).animate().fadeIn(duration: 300.ms),
    const SizedBox(height: 24),
    Wrap(spacing: 10, runSpacing: 10, children: _sources.map((s) => GestureDetector(
      onTap: () => setState(() => _source = s['key']),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(999),
          color: _source == s['key'] ? AppColors.purple.withOpacity(0.2) : AppColors.surfaceLight,
          border: Border.all(color: _source == s['key'] ? AppColors.purple : AppColors.cardBorder),
        ),
        child: Text(s['label']!, style: AppTypography.bodyMedium.copyWith(color: _source == s['key'] ? AppColors.purple : AppColors.textSecondary)),
      ),
    )).toList()),
  ];
}

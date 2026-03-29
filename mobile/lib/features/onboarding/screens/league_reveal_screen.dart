import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:go_router/go_router.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/stash_button.dart';

class LeagueRevealScreen extends StatelessWidget {
  final String league;
  const LeagueRevealScreen({super.key, required this.league});

  @override
  Widget build(BuildContext context) {
    final color = AppColors.leagueColor(league);

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Spacer(flex: 2),
              Text(Fmt.leagueEmoji(league), style: const TextStyle(fontSize: 72))
                  .animate().scale(begin: const Offset(0, 0), end: const Offset(1, 1), duration: 600.ms, curve: Curves.elasticOut),
              const SizedBox(height: 24),
              Text('Welcome to', style: AppTypography.bodyLarge)
                  .animate().fadeIn(delay: 400.ms, duration: 400.ms),
              const SizedBox(height: 8),
              Text(Fmt.leagueLabel(league), style: AppTypography.h1.copyWith(color: color, fontSize: 34))
                  .animate().fadeIn(delay: 600.ms, duration: 500.ms).slideY(begin: 0.3),
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(16),
                  color: color.withOpacity(0.1),
                  border: Border.all(color: color.withOpacity(0.2)),
                ),
                child: Text(
                  _leagueVibe(league),
                  style: AppTypography.bodyMedium.copyWith(color: color),
                  textAlign: TextAlign.center,
                ),
              ).animate().fadeIn(delay: 900.ms, duration: 400.ms),
              const Spacer(flex: 3),
              StashButton(label: "Let's Go 🚀", onPressed: () => context.go('/'))
                  .animate().fadeIn(delay: 1200.ms, duration: 400.ms).slideY(begin: 0.3),
            ],
          ),
        ),
      ),
    );
  }

  String _leagueVibe(String l) {
    switch (l) {
      case 'pocket': return 'Every rupee you save today\nis a flex tomorrow.';
      case 'grind': return 'The hustle is real.\nTime to make it count.';
      case 'hustle': return "You're earning, now start building.\nLet's go.";
      case 'builder': return 'Builder mindset activated.\nTime to compound.';
      default: return 'Welcome aboard.';
    }
  }
}

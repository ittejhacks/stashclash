import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';
import '../../core/theme/app_typography.dart';
import '../../core/utils/formatters.dart';

class TierBadge extends StatelessWidget {
  final String tier;
  final bool large;
  const TierBadge({super.key, required this.tier, this.large = false});

  @override
  Widget build(BuildContext context) {
    final color = AppColors.tierColor(tier);
    return Container(
      padding: EdgeInsets.symmetric(horizontal: large ? 16 : 10, vertical: large ? 8 : 4),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(999),
        color: color.withOpacity(0.15),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Text(
        '${Fmt.tierEmoji(tier)} ${Fmt.tierLabel(tier)}',
        style: (large ? AppTypography.bodyMedium : AppTypography.pill).copyWith(color: color),
      ),
    );
  }
}

class LeagueBadge extends StatelessWidget {
  final String league;
  const LeagueBadge({super.key, required this.league});

  @override
  Widget build(BuildContext context) {
    final color = AppColors.leagueColor(league);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(999),
        color: color.withOpacity(0.12),
        border: Border.all(color: color.withOpacity(0.25)),
      ),
      child: Text(
        '${Fmt.leagueEmoji(league)} ${Fmt.leagueLabel(league)}',
        style: AppTypography.pill.copyWith(color: color),
      ),
    );
  }
}

class StreakBadge extends StatelessWidget {
  final int streak;
  const StreakBadge({super.key, required this.streak});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(streak > 0 ? '🔥' : '❄️', style: const TextStyle(fontSize: 18)),
        const SizedBox(width: 4),
        Text(
          '$streak day${streak == 1 ? '' : 's'}',
          style: AppTypography.bodyMedium.copyWith(
            color: streak > 0 ? AppColors.warning : AppColors.textTertiary,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }
}
